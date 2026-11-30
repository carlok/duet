"""Blind (review of bd131ec; PREREGISTRATION.md, "Blind" and its details): an error rate for the close look (level 8).
Post hoc; nothing here enters the search.

    python -m soup.blind build --jobs 3 [--set twelve]   -> check/blind_set.json or blind12_set.json (never shown to a studier)
    python -m soup.blind export           -> a tar on stdout: sN/theory.txt and sN/theory.p for every study
    tar -cf - sN/answer.json | python -m soup.blind check     -> E checks of the studiers' claims, check/blind_checks.json
    tar -cf - *.jsonl | python -m soup.blind scan     -> transcript hits for the project's names (each hit is then read)

The set: C3's 5 level-7 fragments, a9295908 and 71fd2cc6 (the 7 known), and 2 of N2's level-7 theories nobody has
looked at closely, drawn with seed 2911. Each is shown as a disguise: an E-proved equivalent set of laws chosen among
its union-corpus-implied laws (not its own), under a relabelling that is not the identity, with the operations written
* and #. A studier's answer.json is checked here by E alone, 300 s per law; whether the named structure's axioms match
its source, whether the terms are non-degenerate, and whether it is a BR/BA/DL fragment are read by hand.
"""
import argparse
import io
import json
import random
import re
import sys
import tarfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

SEED = 2911
KNOWN = ('a9295908', '71fd2cc6')
MEMOS = ('x6_top4.md', 'n1_ranks4-6.md', 'rediscovery.md')
VARS = 'xyzwuv'
# Blind12 (PREREGISTRATION.md, "Blind12"): the twelve at level 8 on 29 Nov 2026, in the funnel's order
TWELVE = ('1f430506', '1238c063', 'bc43fd42', 'de0c0cf3', 'd0e963d9', 'd14ced44', '3818b88f', '55cb2c91', '1d0a5211',
          '742cc445', '97a7dfcf', '71fd2cc6')
SETS = {'blind': {'seed': SEED, 'file': 'blind_set.json', 'checks': 'blind_checks.json', 'prefix': 's'},
        'twelve': {'seed': 3011, 'file': 'blind12_set.json', 'checks': 'blind12_checks.json', 'prefix': 't'}}
CONF = SETS['blind']          # set by --set; every command reads and writes the chosen set's files


# ---------------------------------------------------------------- rendering

def show(t, top=True):
    """A law tree with · as * and ∘ as #, fully bracketed below the top."""
    if t[0] == 'v': return VARS[t[1]]
    s = f"{show(t[1], False)} {'*' if t[0] == 'f' else '#'} {show(t[2], False)}"
    return s if top else f'({s})'


def tptp(t):
    if t[0] == 'v': return VARS[t[1]].upper()
    return ('s' if t[0] == 'f' else 'h') + '(' + tptp(t[1]) + ',' + tptp(t[2]) + ')'


def law_text(i):
    from .data import TREES
    L, R = TREES[i]
    return f'{show(L)} = {show(R)}'


def law_fof(i, name, role='axiom'):
    from .data import TREES
    L, R = TREES[i]
    a, b = tptp(L), tptp(R)
    vs = sorted(set(re.findall(r'[XYZWUV]', a + b)))
    q = f"! [{','.join(vs)}] : " if vs else ''
    return f'fof({name},{role},{q}({a} = {b})).'


# ---------------------------------------------------------------- the set

def studied(notes_dir):
    """8-character keys that a close look has touched: per-key memos and the keys named in the other memos."""
    import pathlib
    nd = pathlib.Path(notes_dir)
    keys = {p.stem for p in nd.glob('*.md') if re.fullmatch(r'[0-9a-f]{8}', p.stem)}
    for m in MEMOS:
        keys |= set(re.findall(r'\b([0-9a-f]{8})\b', (nd / m).read_text()))
    return keys


def draw(l7, eleven, seen):
    pool = sorted(k for k, _ in l7 if k[:8] not in seen and k[:8] not in {e[:8] for e in eleven})
    return random.Random(SEED).sample(pool, 2), len(pool)


def theory_set(notes_dir='/notes'):
    from .mark import theory_sets
    from .paths import data
    s = theory_sets()
    cands = {c['key']: c for c in json.load(open(data('check', 'candidates.json')))}
    full = lambda p: next(k for k in cands if k.startswith(p))
    l7 = dict(s['n2_level7'])
    pick, npool = draw(s['n2_level7'], [k for k, _ in s['level8']], studied(notes_dir))
    items = ([(k, sorted(T), 'c3_level7') for k, T in s['c3_level7']]
             + [(full(p), sorted(cands[full(p)]['T']), 'known') for p in KNOWN]
             + [(k, sorted(l7[k]), 'unstudied') for k in pick])
    assert len(items) == 9 and sum(g != 'unstudied' for _, _, g in items) == 7
    return items, npool


# ---------------------------------------------------------------- the disguise

def _e(T, goal, secs):
    from .provers import prove_e
    return prove_e(sorted(T), goal, processed_limit=10_000_000, cpu_limit=secs)['status'] == 'proved'


def disguise(C, rows, T, secs=60, k=8, rounds=5, log=None):
    """An E-proved equivalent of T among its corpus-implied laws other than its own (PREREGISTRATION, Blind)."""
    from .scv import greedy
    log = [] if log is None else log
    imp = C.implied(T)
    base, ext = C.sat(T)
    satT = np.concatenate([base, ext])
    out = set(T)
    P = []
    for rnd in range(rounds):
        cand = np.array([i for i in np.flatnonzero(imp) if i not in out], dtype=np.int64)
        P, complete = greedy(rows, satT, cand, k)
        bad = [p for p in P if not _e(T, p, secs)]
        log.append({'round': rnd, 'P': P, 'complete': complete, 'not_proved_from_T': bad})
        if not bad: break
        out |= set(bad)
    P = [p for p in P if p not in out or p in T]
    missing = [t for t in T if not _e(P, t, secs)] if P else list(T)
    P = P + missing
    log.append({'added_from_T': missing})
    for p in sorted(P, key=lambda q: (q not in T, -P.index(q))):     # T's own laws first, then the greedy's in reverse
        rest = [q for q in P if q != p]
        if rest and _e(rest, p, 30):
            P = rest; log.append({'dropped': p})
    assert all(_e(P, t, secs) for t in T if t not in P), 'disguise no longer implies T'
    return sorted(P), log


def twelve_set():
    from .paths import data
    cands = {c['key']: c for c in json.load(open(data('check', 'candidates.json')))}
    full = lambda p: next(k for k in cands if k.startswith(p))
    return [(full(p), sorted(cands[full(p)]['T']), 'level8') for p in TWELVE], None


def build(jobs=3, which='blind'):
    from .dedupe import union_corpus
    from .paths import data
    from .relabel import relabel_law, relabellings
    from .scv import all_rows
    conf = SETS[which]
    seed = conf['seed']
    items, npool = theory_set() if which == 'blind' else twelve_set()
    C = union_corpus()
    rows = all_rows(C)
    rels = [r for r in relabellings() if r[0] != 'as written']
    print(f'set {which}, seed {seed}: union corpus {len(C)}; pool {npool}', flush=True)

    def one(i):
        key, T, group = items[i]
        log = []
        P, log = disguise(C, rows, T, log=log)
        name, r = rels[random.Random(seed + i).randrange(len(rels))]
        shown = [relabel_law(p, r) for p in P]
        assert None not in shown
        print(f'  {group:10s} {key[:8]} |T| {len(T)} -> |P| {len(P)}, shared with T {len(set(P) & set(T))}, {name}',
              flush=True)
        return {'key': key, 'group': group, 'T': T, 'P': P, 'shared_with_T': sorted(set(P) & set(T)),
                'relabelling': name, 'shown': sorted(set(shown)), 'log': log}

    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(one, range(len(items))))
    order = list(range(len(res)))
    random.Random(seed).shuffle(order)
    studies = {f"{conf['prefix']}{n + 1}": res[i] for n, i in enumerate(order)}
    for s, r in studies.items():
        r['text'] = [law_text(i) for i in r['shown']]
    json.dump({'set': which, 'seed': seed, 'pool': npool, 'studies': studies}, open(data('check', conf['file']), 'w'),
              indent=1)
    return studies


def export():
    from .paths import data
    st = json.load(open(data('check', CONF['file'])))['studies']
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w') as tf:
        for s, r in st.items():
            txt = ('Laws (all variables universally quantified; * and # are binary operations):\n\n'
                   + '\n'.join(f'  ({k + 1}) {t}' for k, t in enumerate(r['text'])) + '\n')
            p = (f'% The theory of {s}/theory.txt: s(X,Y) is X * Y, h(X,Y) is X # Y.\n'
                 + '\n'.join(law_fof(i, f't{k + 1}') for k, i in enumerate(r['shown'])) + '\n')
            for name, body in (('theory.txt', txt), ('theory.p', p)):
                b = body.encode()
                ti = tarfile.TarInfo(f'{s}/{name}'); ti.size = len(b)
                tf.addfile(ti, io.BytesIO(b))
    sys.stdout.buffer.write(buf.getvalue())


# ---------------------------------------------------------------- checking an answer

def _fofs(lines, prefix):
    out = []
    for k, line in enumerate(lines):
        m = re.fullmatch(r'\s*fof\(\s*[^,]+,\s*\w+\s*,(.*)\)\.\s*', line, re.S)
        body = m.group(1) if m else line
        out.append(f'fof({prefix}{k},axiom,{body}).')
    return out


def _upvars(t):
    """The terms are binary (! [X,Y] : s(X,Y) = star), so only a lone x or y is a variable. Any other letter is a
    function symbol or a constant and stays (answers have named an operation w and a constant z)."""
    return re.sub(r'\b([xy])\b(?!\s*\()', lambda m: m.group(1).upper(), t)


def check_answer(r, ans, secs=300):
    """E checks of one claim. Returns per-law statuses; 'holds' only if every law is proved."""
    from .provers import prove_e
    goals = [law_fof(i, 'goal', 'conjecture') for i in r['shown']]
    axioms = [law_fof(i, f't{k}') for k, i in enumerate(r['shown'])]
    rel = (ans.get('relation') or '').lower()
    run = lambda ax, g: prove_e([], '\n'.join(ax + [g]) + '\n', processed_limit=10_000_000, cpu_limit=secs)['status']
    if rel == 'equivalent':
        E = _fofs(ans['equivalent_laws'], 'q')
        to_K = [run(axioms, re.sub(r'fof\(q\d+,axiom,', 'fof(goal,conjecture,', e)) for e in E]
        from_K = [run(E, g) for g in goals]
        return {'relation': 'equivalent', 'theory_to_claim': to_K, 'claim_to_theory': from_K,
                'holds': all(s == 'proved' for s in to_K + from_K)}
    if rel == 'fragment':
        fr = ans['fragment']
        K = _fofs(fr['axioms'], 'k')
        star, hsh = (_upvars(fr[n]) for n in ('star', 'hash'))
        defs = [f'fof(def_s,axiom,! [X,Y] : (blind_s(X,Y) = {star})).',
                f'fof(def_h,axiom,! [X,Y] : (blind_h(X,Y) = {hsh})).']
        ren = lambda g: re.sub(r'\bh\(', 'blind_h(', re.sub(r'\bs\(', 'blind_s(', g))
        st = [run(K + defs, ren(g)) for g in goals]
        return {'relation': 'fragment', 'laws': st, 'holds': all(s == 'proved' for s in st)}
    return {'relation': rel or None, 'holds': False}


def check_chain(r, ans, chain, secs=300):
    """A fragment claim through a lemma chain (deviation 20): the base is the answer's axioms with their own names,
    plus ds: s(X,Y) = star and dh: h(X,Y) = hash (a definitional extension: s and h occur nowhere else). Each lemma
    [name, formula, uses] is proved by E from the base and the earlier lemmas, or from the named subset of them; then
    each law of the theory as shown, from all of them or from chain['goal_uses'][k] (k = 1, 2, ...)."""
    from .provers import prove_e
    fr = ans['fragment']
    up = _upvars
    db = {}
    for line in fr['axioms']:
        m = re.fullmatch(r'\s*fof\(\s*([^,\s]+)\s*,\s*\w+\s*,(.*)\)\.\s*', line, re.S)
        db[m.group(1)] = f'fof({m.group(1)},axiom,{m.group(2)}).'
    db['ds'] = f"fof(ds,axiom,! [X,Y] : (s(X,Y) = {up(fr['star'])}))."
    db['dh'] = f"fof(dh,axiom,! [X,Y] : (h(X,Y) = {up(fr['hash'])}))."
    run = lambda use, name, body: prove_e([], '\n'.join(db[k] for k in use) + f'\nfof({name},conjecture,{body}).\n',
                                          processed_limit=10_000_000, cpu_limit=secs)['status']
    steps = []
    for name, body, uses in chain['lemmas']:
        st = run(uses or list(db), name, body)
        steps.append([name, st])
        if st != 'proved': return {'relation': 'fragment (chain)', 'steps': steps, 'holds': False}
        db[name] = f'fof({name},axiom,{body}).'
    laws = []
    for k, i in enumerate(r['shown']):
        body = re.fullmatch(r'fof\(goal,conjecture,(.*)\)\.', law_fof(i, 'goal', 'conjecture')).group(1)
        laws.append(run(chain.get('goal_uses', {}).get(str(k + 1)) or list(db), f'law{k + 1}', body))
    return {'relation': 'fragment (chain)', 'steps': steps, 'laws': laws, 'holds': all(s == 'proved' for s in laws)}


def check(stream):
    from .paths import data
    st = json.load(open(data('check', CONF['file'])))['studies']
    out_path = data('check', CONF['checks'])
    try: out = json.load(open(out_path))
    except FileNotFoundError: out = {}
    with tarfile.open(fileobj=io.BytesIO(stream.read()), mode='r:*') as tf:
        for m in tf.getmembers():
            if not m.isfile() or m.name.split('/')[-1] != 'answer.json': continue      # not macOS's ._answer.json
            s = m.name.split('/')[-2]
            ans = json.load(tf.extractfile(m))
            res = check_answer(st[s], ans) if ans.get('verdict') == 'identified' else {'holds': False}
            out.setdefault(s, {}).update({'answer': ans, 'check': res})       # keeps a chain or presentation check
            print(f"{s}: verdict {ans.get('verdict')}, relation {ans.get('relation')}, "
                  f"structure {ans.get('structure')!r}: E {'holds' if res['holds'] else 'does not hold'} {res}",
                  flush=True)
    json.dump(out, open(out_path, 'w'), indent=1)


# ---------------------------------------------------------------- the transcript check

PATTERNS = ['carlok', 'scratch/duet', 'tmp/duet', 'duet-release', 'softwareheritage', 'localhost/soup', r'\bsoup[:.\-/ ]',
            'REPORT.md', 'PREREGISTRATION', 'two-operation theor', 'genetic search over']


def scan(files, keys):
    """files: (name, text) pairs. Every match of a pattern, with 120 characters of context on each side."""
    pats = [re.compile(p, re.I) for p in PATTERNS] + [re.compile(k[:8]) for k in keys]
    hits = []
    for name, text in files:
        for n, line in enumerate(text.splitlines()):
            for rx in pats:
                for m in rx.finditer(line):
                    hits.append({'file': name, 'line': n + 1, 'pattern': rx.pattern,
                                 'context': line[max(0, m.start() - 120): m.end() + 120]})
    return hits


def _tar_texts(stream):
    with tarfile.open(fileobj=io.BytesIO(stream.read()), mode='r:*') as tf:
        return [(m.name, tf.extractfile(m).read().decode('utf-8', 'replace')) for m in tf.getmembers()
                if m.isfile() and not m.name.split('/')[-1].startswith('._')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['build', 'export', 'check', 'chain', 'scan'])
    ap.add_argument('files', nargs='*')
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--set', choices=sorted(SETS), default='blind', help='blind (seed 2911) or twelve (Blind12, 3011)')
    a = ap.parse_args()
    global CONF
    CONF = SETS[a.set]
    if a.cmd == 'build': build(a.jobs, a.set)
    elif a.cmd == 'export': export()
    elif a.cmd == 'check': check(sys.stdin.buffer)
    elif a.cmd == 'chain':                     # chain sN: answer.json from the tar on stdin, check/blind_chain_sN.json
        from .paths import data
        s = a.files[0]
        st = json.load(open(data('check', CONF['file'])))['studies']
        ans = json.loads(dict(_tar_texts(sys.stdin.buffer))[f'{s}/answer.json'])
        res = check_chain(st[s], ans, json.load(open(data('check', f'blind_chain_{s}.json'))))
        out = json.load(open(data('check', CONF['checks'])))
        out[s]['chain'] = res
        json.dump(out, open(data('check', CONF['checks']), 'w'), indent=1)
        print(f'{s}: chain {res}')
    else:
        from .paths import data
        st = json.load(open(data('check', CONF['file'])))['studies']
        files = [(f, open(f, errors='replace').read()) for f in a.files] if a.files else _tar_texts(sys.stdin.buffer)
        hits = scan(files, [r['key'] for r in st.values()])
        print(json.dumps(hits, indent=1, ensure_ascii=False))
        print(f'{len(hits)} hits in {len(files)} files', file=sys.stderr)


if __name__ == '__main__':
    main()

"""Settle: machine check of what the offline solvers returned (PREREGISTRATION.md "Rotations and Settle").

    COPYFILE_DISABLE=1 tar -C "$OFFLINE/settle" -cf - s1 s2 ... | podman run --rm -i -e PYTHONPATH=/app \
        -v "$PWD/work:/data" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes/settle_check.py:/c.py:ro" \
        -v "$PWD/notes/settle:/out" soup:fn python3 -I /c.py

The solvers' folders come in as a tar on stdin: nothing of theirs is mounted or executed, only parsed as data. The laws
always come from the census's own law trees, never from the solvers' files. Per item, by the files present:
  <id>_model.json         check_finite (law vector included): A and B hold, L fails
  <id>.p, <id>_lemmaN.p   axioms must be A, B or a lemma proved in an earlier file; E, then Vampire, then Twee, 300 s
                          each; axioms beyond those are listed as EXTRA and the proof counts only as a conditional one
  <id>_finite.p         the same, but an axiom may also be a finiteness fact of a law already established in that chain:
                          if s = C[D[y]] = y and C does not contain y, then D[y := C[h]] = h holds in every finite model.
                          The facts are generated here and compared; such a proof shows "true in every finite model"
  <id>_strengthen.p       a0, a1, goal are replaced by the census's A, B, L; the s* axioms kept; soup.confluence decides
  <pair>.lean             copied to /out/lean with a generated file that states A, B and not L from the census's trees
                          over the solver's model and proves them from the solver's theorems; lean is run separately
Writes /out/check.json and prints a table.
"""
import io
import json
import re
import sys
import tarfile

sys.path.insert(0, '/app')
from soup.check_offline import check_finite                                                    # noqa: E402
from soup.confluence import check, parse_term                                                 # noqa: E402
from soup.data import fof, meta                                                               # noqa: E402
from soup.laws import canon_vars                                                              # noqa: E402
from soup.pairs_gpu import deep                                                               # noqa: E402
from soup.provers import prove_e, prove_twee, prove_vampire                                   # noqa: E402

TREES = meta['law_trees']
ITS = {it['id']: it for it in deep.items()}
FOF = re.compile(r'fof\(\s*(\w+)\s*,\s*(\w+)\s*,(.*?)\)\s*\.\s*(?=fof\(|$)', re.S)


def formulas(text):
    text = re.sub(r'%[^\n]*', '', text)
    return [(n, role, ' '.join(body.split())) for n, role, body in FOF.findall(text.strip())]


def tree(t, names):
    if t[0] == 'v': return ('v', names.setdefault(t[1], len(names)))
    if t[0] not in ('f', 'g') or len(t[1]) != 2: raise ValueError('not a law in f and g')
    return (t[0], tree(t[1][0], names), tree(t[1][1], names))


def law_tree(body):
    """The two sides of a universally quantified equation in f and g; None if it is anything else."""
    b = re.sub(r'^!\s*\[[^\]]*\]\s*:\s*', '', body.strip())
    while b.startswith('(') and b.endswith(')'):
        d, ok = 0, True
        for k, c in enumerate(b):
            d += (c == '(') - (c == ')')
            if d == 0 and k < len(b) - 1: ok = False; break
        if not ok: break
        b = b[1:-1].strip()
    if '!=' in b or any(c in b for c in '&|~?') or '=>' in b or b.count('=') != 1: return None
    try:
        l, r = b.split('='); names = {}
        L, R = tree(parse_term(l.strip())[0], names), tree(parse_term(r.strip())[0], names)
    except Exception:
        return None
    return L, R


def tkey(L, R): return min(repr(canon_vars(L, R)), repr(canon_vars(R, L)))


def law_of(body):
    t = law_tree(body)
    return tkey(*t) if t else None


def key(i): return tkey(*TREES[i])


def occ(t, v): return int(t[1] == v) if t[0] == 'v' else occ(t[1], v) + occ(t[2], v)


def subst(t, v, s):
    if t[0] == 'v': return s if t[1] == v else t
    return (t[0], subst(t[1], v, s), subst(t[2], v, s))


def finite_facts(L, R):
    """Keys of D[y := C[h]] = h for every split s = C[D[y]] of a law s = y in which C does not contain y."""
    out, h = set(), ('v', 99)
    def go(t, wrap, y):
        if t[0] == 'v': return
        for k in (1, 2):
            if occ(t[3 - k], y): continue
            w = (lambda u, t=t, k=k, wrap=wrap: wrap((t[0], u, t[2]) if k == 1 else (t[0], t[1], u)))
            if t[k][0] != 'v' and occ(t[k], y): out.add(tkey(subst(t[k], y, w(h)), h))
            go(t[k], w, y)
    for s, y in ((L, R), (R, L)):
        if y[0] == 'v' and s[0] != 'v': go(s, lambda u: u, y[1])
    return out


def prove(src):
    for name, f in (('E', lambda: prove_e([], src, processed_limit=10 ** 8, cpu_limit=300)),
                    ('Vampire', lambda: prove_vampire([], src, cpu_limit=300, extra=('--mode', 'casc'))),
                    ('Twee', lambda: prove_twee([], src, seconds=300))):
        r = f()
        if r['status'] == 'proved': return name, r.get('proof_steps')
    return None, None


def check_proof(it, files, stem, last=None):
    """Every file proved, every axiom A, B, an earlier conjecture or a finiteness fact; the last conjecture is L."""
    known = {key(it['A']): 'A', key(it['B']): 'B'}
    facts = finite_facts(*TREES[it['A']]) | finite_facts(*TREES[it['B']])
    extra, by, fin = [], [], []
    lem = sorted((f for f in files if re.fullmatch(re.escape(stem) + r'_lemma\d+\.p', f)),
                 key=lambda f: int(re.search(r'(\d+)\.p$', f)[1]))
    for f in lem + [last or stem + '.p']:
        fs = formulas(files[f])
        goals = [b for _, role, b in fs if role == 'conjecture']
        if len(goals) != 1: return {'ok': False, 'why': f'{f}: {len(goals)} conjectures'}
        for n, role, b in fs:
            if role == 'conjecture': continue
            k = law_of(b)
            if (k or b) in known: continue
            if k in facts:
                fin.append(f'{f}: {b}'); known[k] = 'finite'; facts |= finite_facts(*law_tree(b))
            else: extra.append(f'{f}: {b}')
        who, steps = prove('\n'.join(f'fof({n},{role},{b}).' for n, role, b in fs) + '\n')
        by.append([f, who, steps])
        if who is None: return {'ok': False, 'why': f'{f}: not proved at 300 s', 'by': by}
        known[law_of(goals[0]) or goals[0]] = f
        if law_tree(goals[0]): facts |= finite_facts(*law_tree(goals[0]))
    ok = law_of(goals[0]) == key(it['L'])
    return {'ok': ok and not extra, 'uses_finiteness': fin, 'conditional': ok and bool(extra), 'extra': extra, 'by': by,
            'why': None if ok else 'the last conjecture is not L'}


def check_strengthen(it, text):
    S = [f'fof({n},{role},{b}).' for n, role, b in formulas(text) if role == 'axiom' and n.startswith('s')]
    src = '\n'.join([fof(it['A'], 'a0', 'axiom'), fof(it['B'], 'a1', 'axiom'), *S, fof(it['L'], 'goal', 'conjecture')]) + '\n'
    c = check(None, None, cpu=60, src=src)
    return {'ok': bool(c.get('ok')), 'why': c.get('why'), 'rules': c.get('rules'), 'S': S}


def lean_law(i, f, g, M):
    def t(u): return 'xyzwuv'[u[1]] if u[0] == 'v' else f'({f if u[0] == "f" else g} {t(u[1])} {t(u[2])})'
    L, R = TREES[i]
    vs = ' '.join(sorted({c for c in re.findall(r"\('v', (\d)\)", repr(TREES[i]))}, key=int))
    return f"∀ {' '.join('xyzwuv'[int(v)] for v in vs.split())} : {M}, {t(L)} = {t(R)}"


def main():
    files = {}
    with tarfile.open(fileobj=io.BytesIO(sys.stdin.buffer.read())) as tf:
        for m in tf:
            p = m.name.lstrip('./').split('/')
            if m.isfile() and len(p) == 2 and not p[1].startswith('._') and m.size < 5_000_000:
                files.setdefault(p[0], {})[p[1]] = tf.extractfile(m).read().decode('utf8', 'replace')
    out = []
    for who in sorted(files):
        fs = files[who]
        if 'result.json' not in fs: print(who, 'no result.json'); continue
        for r in json.loads(fs['result.json']):
            it = ITS.get(r['id'])
            rec = {'solver': who, 'id': r['id'], 'claimed': r['verdict'], 'finite_only': r.get('finite_only'), 'checks': {}}
            if it is None: rec['checks']['id'] = {'ok': False, 'why': 'unknown item'}; out.append(rec); continue
            stem = r['id'].replace(':', '_'); pair = r['id'].split(':')[0]
            if stem + '_model.json' in fs:
                m = json.loads(fs[stem + '_model.json'])
                c = check_finite([it['A'], it['B']], [it['L']], m['F'], m['G'])
                rec['checks']['finite'] = {'ok': bool(c['ok'] and c.get('law_vector_agrees')), 'n': m['n']}
            if stem + '.p' in fs:
                c = rec['checks']['proof'] = check_proof(it, fs, stem)
                if c['ok'] and c['uses_finiteness']: rec['checks']['true_in_finite'] = rec['checks'].pop('proof')
            if stem + '_finite.p' in fs: rec['checks']['true_in_finite'] = check_proof(it, fs, stem, stem + '_finite.p')
            if stem + '_strengthen.p' in fs: rec['checks']['strengthen'] = check_strengthen(it, fs[stem + '_strengthen.p'])
            leans = [f for f in fs if f.endswith('.lean') and pair in f]
            if leans:
                rec['checks']['lean'] = {'ok': None, 'files': leans,
                                         'statements': {k: lean_law(it[k], 'F', 'G', 'M') for k in 'ABL'}}
            out.append(rec)
            print(who, r['id'], r['verdict'], {k: (v.get('ok'), v.get('n') or v.get('rules') or v.get('why') or v.get('by'))
                                               for k, v in rec['checks'].items()}, flush=True)
    json.dump(out, open('/out/check.json', 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__': main()

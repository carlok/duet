"""Cores (PREREGISTRATION.md, "Cores"; post hoc, nothing here enters the search): why synergy happens.

    python -m soup.cores run [--jobs 4] [--wall S] [--batch 150] [--runs x4,x5] [--limit N]   -> check/cores.json
    python -m soup.cores report                                                              -> the outcomes

A *core* of a theory T for an emergent law L (proved from T, by no single law of T) is a minimal subset S of T,
|S| >= 2, with S |- L. For each structured theory (F1, check/families.json) and each proved emergent law, every
minimal core is found by trying the subsets of T by size, skipping supersets of cores already found:
  1. the corpus filter: if a corpus model satisfies S and not L, S does not prove L (exact);
  2. otherwise E, 10 s and 500,000 processed clauses: 'proved' makes S a core; 'countersatisfiable' (a saturation)
     refutes it; anything else leaves S 'unknown'. A core with an unknown proper subset is flagged not certainly minimal.
Proof status is invariant under the 8 relabellings, so results are cached by the canonical form of (S, L): the least,
over the relabellings, of (sorted relabelled S, relabelled L).

Outcomes (report):
  C1 coverage: the share of held-out (theory, L) pairs whose theory contains, up to relabelling, a training core with
     the same L, i.e. some subset S of T with canon(S, L) a training core. Training runs: up to x10; held out: x11,
     x12-f5, x12-f6.
  C2 concentration: the share of training pairs explained by the 20 commonest training cores.
  C3 family pressure: the share of held-out pairs explained by no training core, x12-f6 against x12-f5 (Fisher).
"""
import argparse
import itertools
import json
import os
import subprocess
import sys
import time

import numpy as np

from .paths import data

TRAIN = ['.', 't4-prior', 't4-noprior', 'x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'x7', 'x8', 'x9', 'x10']
HELD = ['x11', 'x12-f5', 'x12-f6']
E_SECS, E_PROCESSED = 10, 500_000

_RELS = None


def _rels():
    global _RELS
    if _RELS is None:
        from .relabel import relabellings
        _RELS = [r for _, r in relabellings()]
    return _RELS


_RL = {}


def _relabel(i, r):
    k = (i, r)
    if k not in _RL:
        from .relabel import relabel_law
        _RL[k] = relabel_law(i, r)
    return _RL[k]


def canon(S, L):
    """The least, over the relabellings that keep every law in the table, of (sorted relabelled S, relabelled L)."""
    best = None
    for r in _rels():
        rS = [_relabel(int(s), r) for s in S]; rL = _relabel(int(L), r)
        if rL is None or None in rS: continue
        k = (tuple(sorted(rS)), rL)
        if best is None or k < best: best = k
    return best


def ckey(k):
    return f"{','.join(map(str, k[0]))}|{k[1]}"


def minimal_cores(T, L, C, cache, secs=E_SECS):
    """All minimal S subset of T (|S| >= 2) with S |- L; returns (cores, unknown subsets, E calls, minimal_certain)."""
    from .provers import prove_e
    T = sorted(int(t) for t in T); L = int(L)
    found, unknown, calls = [], [], 0
    for k in range(2, len(T) + 1):
        for S in itertools.combinations(T, k):
            s = set(S)
            if any(set(c) <= s for c in found): continue
            imp = C.implied(list(S))
            if imp is not None and not imp[L]: continue
            key = ckey(canon(S, L))
            st = cache.get(key)
            if st is None:
                st = prove_e(list(S), L, processed_limit=E_PROCESSED, cpu_limit=secs)['status']
                cache[key] = st; calls += 1
            if st == 'proved': found.append(S)
            elif st != 'countersatisfiable': unknown.append(S)
    certain = [not any(set(u) < set(c) for u in unknown) for c in found]
    return found, unknown, calls, certain


# ---------------------------------------------------------------- the run

def structured(runs=None):
    fam = json.load(open(data('check', 'families.json')))['theories']
    out = [t for t in fam if t['primary'] == 'structured' and t['proved'] and (runs is None or t['run'] in runs)]
    return out


def others(runs=None):
    """The extension (PREREGISTRATION.md "Night of 30 Nov"): every theory with a proved emergent law that F1 does not
    call structured (diagonal, argument-ignoring, known). Descriptive only; C1-C3 stay on the structured run."""
    fam = json.load(open(data('check', 'families.json')))['theories']
    return [t for t in fam if t['primary'] != 'structured' and t['proved'] and (runs is None or t['run'] in runs)]


def one(infile, outfile, cachefile):
    from .taxonomy import union_corpus
    items = json.load(open(infile))
    cache = json.load(open(cachefile)) if cachefile and os.path.exists(cachefile) else {}
    t0 = time.time()
    C = union_corpus(str(data()))
    t_load = time.time() - t0
    res, new = [], {}
    for t in items:
        ts = time.time(); pairs = []
        for L in t['proved']:
            before = set(cache)
            cores, unk, calls, cert = minimal_cores(t['T'], L, C, cache)
            for k in set(cache) - before: new[k] = cache[k]
            pairs.append({'L': int(L), 'cores': [list(c) for c in cores], 'canon': [ckey(canon(c, L)) for c in cores],
                          'certain': cert, 'unknown': [list(u) for u in unk], 'e_calls': calls})
        res.append({'run': t['run'], 'key': t['key'], 'family': t['family'], 'T': t['T'], 'pairs': pairs,
                    'secs': round(time.time() - ts, 2)})
    json.dump({'theories': res, 'cache_new': new, 'load_secs': round(t_load, 1)}, open(outfile, 'w'))


def run(jobs, wall, batch, runs=None, limit=None, select='structured', outname='cores.json'):
    items = structured(runs) if select == 'structured' else others(runs)
    if limit: items = items[:limit]
    path = data('check', outname)
    out = json.load(open(path)) if path.exists() else {'params': {'e_secs': E_SECS, 'e_processed': E_PROCESSED,
                                                                  'train': TRAIN, 'held': HELD}, 'theories': {}}
    cpath = data('check', 'cores_cache.json')
    cache = json.load(open(cpath)) if cpath.exists() else {}
    todo = [t for t in items if f"{t['run']}/{t['key']}" not in out['theories']]
    batches = [todo[i:i + batch] for i in range(0, len(todo), batch)]
    t0 = time.time(); running = []
    print(f'cores: {len(items)} theories, {len(todo)} to do in {len(batches)} batches', flush=True)
    def start(b, n):
        inf = data('check', f'cores_in_{n}.json'); of = data('check', f'cores_out_{n}.json')
        json.dump(b, open(inf, 'w'))
        json.dump(cache, open(cpath, 'w'))
        err = open(str(of) + '.err', 'w')
        p = subprocess.Popen([sys.executable, '-m', 'soup.cores', 'one', '--infile', str(inf), '--outfile', str(of),
                              '--cachefile', str(cpath)], stdout=subprocess.DEVNULL, stderr=err)
        running.append((p, inf, of, b, n))
    n = 0
    while batches or running:
        while batches and len(running) < jobs and time.time() - t0 < wall:
            start(batches.pop(0), n); n += 1
        if not running: break
        time.sleep(2)
        for item in list(running):
            p, inf, of, b, k = item
            if p.poll() is None: continue
            running.remove(item)
            if p.returncode == 0 and os.path.exists(of):
                r = json.load(open(of))
                for t in r['theories']: out['theories'][f"{t['run']}/{t['key']}"] = t
                cache.update(r['cache_new'])
                os.remove(of)
            else:
                errtxt = open(str(of) + '.err').read()[-2000:] if os.path.exists(str(of) + '.err') else ''
                print(f'  batch {k} crashed (rc {p.returncode}): {errtxt}', flush=True)
            for f in (inf, str(of) + '.err'):
                if os.path.exists(f): os.remove(f)
            json.dump(out, open(path, 'w'))
            json.dump(cache, open(cpath, 'w'))
            done = len(out['theories'])
            print(f'  batch {k}: {len(b)} theories; {done} done; cache {len(cache)}; '
                  f'{time.time() - t0:.0f} s', flush=True)
    out['not_run'] = [f"{t['run']}/{t['key']}" for t in items if f"{t['run']}/{t['key']}" not in out['theories']]
    json.dump(out, open(path, 'w'))
    print(f"cores: {len(out['theories'])} theories done, {len(out['not_run'])} not run, {time.time() - t0:.0f} s",
          flush=True)


# ---------------------------------------------------------------- the outcomes

def explained(T, L, keys):
    """Does T contain, up to relabelling, a core in keys with this L?"""
    T = sorted(int(t) for t in T)
    for k in range(2, len(T) + 1):
        for S in itertools.combinations(T, k):
            c = canon(S, L)
            if c is not None and ckey(c) in keys: return True
    return False


def fisher2(a, b, c, d):
    import math
    n1, n2, k = a + b, c + d, a + c
    def p(x): return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(n1 + n2, k)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= p0 * (1 + 1e-9)))


def report():
    from .blind import law_text
    o = json.load(open(data('check', 'cores.json')))
    th = o['theories']
    pairs = [(t, p) for t in th.values() for p in t['pairs']]
    train = [(t, p) for t, p in pairs if t['run'] in TRAIN]; held = [(t, p) for t, p in pairs if t['run'] in HELD]
    count = {}
    for t, p in train:
        for c in set(p['canon']): count[c] = count.get(c, 0) + 1
    tkeys = set(count)
    print(f"theories {len(th)} (not run {len(o.get('not_run', []))}); pairs: training {len(train)}, held out {len(held)}")
    nocore = sum(not p['cores'] for _, p in pairs); unc = sum(not all(p['certain']) for _, p in pairs if p['cores'])
    print(f"pairs with no core found {nocore}; with a core not certainly minimal {unc}")
    print(f"distinct training cores {len(tkeys)}; sizes " +
          str({s: sum(1 for c in tkeys if len(c.split('|')[0].split(',')) == s) for s in range(2, 7)}))
    ex = [explained(t['T'], p['L'], tkeys) for t, p in held]
    k, n = sum(ex), len(ex)
    print(f"C1 coverage: {k} of {n} held-out pairs explained by a training core ({k / max(1, n):.1%})")
    top = sorted(count, key=lambda c: -count[c])[:20]
    k2 = sum(any(c in set(top) for c in p['canon']) for _, p in train)
    print(f"C2 concentration: the top 20 training cores explain {k2} of {len(train)} training pairs "
          f"({k2 / max(1, len(train)):.1%})")
    f5 = [e for (t, p), e in zip(held, ex) if t['run'] == 'x12-f5']; f6 = [e for (t, p), e in zip(held, ex) if t['run'] == 'x12-f6']
    a, b = sum(not e for e in f6), sum(e for e in f6); c, d = sum(not e for e in f5), sum(e for e in f5)
    print(f"C3 new mechanisms: unexplained pairs x12-f6 {a} of {a + b} ({a / max(1, a + b):.1%}), x12-f5 {c} of "
          f"{c + d} ({c / max(1, c + d):.1%}); two-sided Fisher p = {fisher2(a, b, c, d):.3g}")
    print('\nTop training cores (theories, families):')
    fams = {}
    for t, p in train:
        for c in set(p['canon']): fams.setdefault(c, set()).add(t['family'])
    for c in top:
        S, L = c.split('|')
        print(f"  {count[c]:4d} theories, {len(fams[c]):3d} families: "
              f"{' ; '.join(law_text(int(s)).replace('*', '·').replace('#', '∘') for s in S.split(','))}  ⊢  "
              f"{law_text(int(L)).replace('*', '·').replace('#', '∘')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['run', 'one', 'report'])
    ap.add_argument('--jobs', type=int, default=4); ap.add_argument('--wall', type=int, default=28_800)
    ap.add_argument('--batch', type=int, default=150); ap.add_argument('--runs'); ap.add_argument('--limit', type=int)
    ap.add_argument('--infile'); ap.add_argument('--outfile'); ap.add_argument('--cachefile')
    ap.add_argument('--select', choices=['structured', 'others'], default='structured')
    ap.add_argument('--out', default='cores.json', help='output file under check/')
    a = ap.parse_args()
    if a.cmd == 'run':
        run(a.jobs, a.wall, a.batch, a.runs.split(',') if a.runs else None, a.limit, a.select, a.out)
    elif a.cmd == 'one': one(a.infile, a.outfile, a.cachefile)
    else: report()


if __name__ == '__main__':
    main()

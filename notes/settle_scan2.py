"""Settling, exploratory follow-up (12 Dec 2026): every verified theory, the reply law, and who contains whom.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/settle_scan2.py > notes/settle_scan2.out

Part 1: S, W10, W01 and the reply law x·(x∘y) = y∘x (in any of the 8 relabellings) over all verified theories, by F1
category. Corpus-implied only. Part 2: containment up to relabelling among N2's level-7 theories and 71fd2cc6: corpus
filter, then E (20 s per law). "A < B" means every model of A, relabelled, is a model of B.
"""
import json
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soup.blind import law_text
from soup.dedupe import union_corpus
from soup.duality import theory_key
from soup.mark import theory_sets
from soup.named import law_index
from soup.probes import build
from soup.provers import prove_e
from soup.relabel import relabel_law, relabellings

C = union_corpus()
tabs = [(b[1], np.asarray(b[2]), np.asarray(b[3])) for b in build()] + [(n, F, G) for _, n, F, G in C.tables]
ORI = ['·', '· rev', '∘', '∘ rev']
KIND = {0: '-', 1: 'S', 3: 'S+W10', 5: 'S+W01', 7: 'both'}
tx = lambda T: ' ; '.join(law_text(i).replace('*', '·').replace('#', '∘') for i in sorted(T))
REL = list(relabellings())
REPLY = sorted({relabel_law(law_index('x·(x∘y) = y∘x'), r) for _, r in REL})


def three(g, n):
    i = np.arange(n); x, y = np.meshgrid(i, i, indexing='ij')
    a, b = g[x, y], g[y, x]
    if not (g[a, b] == b).all(): return 0
    za, zb = g[:, a], g[:, b]
    return 1 | 2 * bool((g[za, b[None]] == b[None]).all()) | 4 * bool((g[a[None], zb] == zb).all())


BIT = np.array([[three(g, n) for g in (F, F.T, G, G.T)] for n, F, G in tabs], np.uint8)
fam = json.load(open('/data/check/families.json'))['theories']
cnt, rep, n_by, hits, seen = defaultdict(Counter), Counter(), Counter(), [], set()
for t in fam:
    k = theory_key(t['T'])
    if k in seen: continue
    seen.add(k); n_by[t['primary']] += 1
    b, e = C.sat(sorted(t['T']))
    rows = BIT[np.concatenate([b, e])]
    if not len(rows): continue
    v = np.bitwise_and.reduce(rows, axis=0)
    imp = C.implied(sorted(t['T'])); r = bool(imp[REPLY].any())
    rep[t['primary']] += r
    ks = {KIND[int(q)] for q in v if q}
    for q in ks: cnt[t['primary']][q] += 1
    if {'S+W10', 'both'} & ks: hits.append((t['primary'], t['run'], t['key'][:8], {ORI[o]: KIND[int(q)] for o, q in enumerate(v) if q}, r, t['T']))
print('Part 1: distinct verified theories, by F1 category')
for p in n_by: print(f'  {p:18s} {n_by[p]:5d}   {dict(cnt[p])}   reply law: {rep[p]}')
print(f'\n  with W10 (S+W10 or both): {len(hits)}')
for h in sorted(hits, key=lambda h: (h[0], h[2]))[:70]: print(f"    {h[0]:17s} {h[1]:8s} {h[2]} {h[3]} {'reply' if h[4] else ''} | {tx(h[5])}")

print('\nPart 2: containment')
L7 = [(k[:8], sorted(T)) for k, T in theory_sets()['n2_level7']]
L7.append(('71fd2cc6', sorted(law_index(s) for s in ('x·y = y·x', 'x∘(x·y) = y∘x', '(x∘y)·z = y·(z·x)'))))
I = {k: C.implied(T) for k, T in L7}
jobs = []
for a, TA in L7:
    for b, TB in L7:
        if a == b: continue
        for nm, r in REL:
            R = [relabel_law(i, r) for i in TB]
            if None not in R and all(I[a][i] for i in R): jobs.append((a, TA, b, nm, R))
print(f'  {len(jobs)} (pair, relabelling) items pass the corpus filter', flush=True)


def run(j):
    a, TA, b, nm, R = j
    return (a, b, nm, all(i in TA or prove_e(TA, i, processed_limit=500_000, cpu_limit=20)['status'] == 'proved' for i in R))


below = defaultdict(dict); unk = set()
with ThreadPoolExecutor(3) as ex:
    for a, b, nm, ok in ex.map(run, jobs):
        if ok: below[b].setdefault(a, nm)
        else: unk.add((a, b))
for b in sorted(below, key=lambda b: -len(below[b])):
    print(f'  {b} contains {len(below[b])}: ' + ', '.join(f'{a} ({nm})' for a, nm in below[b].items()))
unk = {(a, b) for a, b in unk if a not in below[b]}
print(f'  not proved in 20 s: {len(unk)}: ' + ', '.join(f'{a}<{b}' for a, b in sorted(unk)))
inside = {a for b in below for a in below[b] if b not in below.get(a, {})}
print(f'  maximal (inside no other of the {len(L7)}): {len(L7) - len(inside)}')

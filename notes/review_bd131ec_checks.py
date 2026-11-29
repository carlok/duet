"""Checks of the claims in the external review of bd131ec and in a correspondent's reply on de0c0cf3/3818b88f
(29 Nov 2026). Post hoc, read-only, nothing here feeds the search or any preregistered ranking.

    podman run -i --rm -v "$PWD/work:/data:ro" soup:fn python3 - < notes/review_bd131ec_checks.py \
        > notes/review_bd131ec_checks.out

1. Review item 2: the 2-element models of the eleven level-8 theories (all 256 table pairs, law_vector).
2. Review item 3: the six pairs soup.dedupe --union left unknown, with soup.profile's model counts (up to
   isomorphism, which the 8 relabellings preserve), and level 5's lower end if the pairs whose counts differ are
   separated.
3. The reply's count: on a labelled totally symmetric quasigroup (x·y = y·x, x·(x·y) = y) with m non-idempotent
   elements, de0c0cf3 (TSQ, y∘y = y, (x·y)∘y = x∘y; E both ways, notes/de0c0cf3.md) has n^k operations ∘ with
   k = n(n-1)/2, and 3818b88f in the same orientation (plus x∘(x·x) = x) has n^(k-m). Counted here from the laws
   by union-find over the cells of ∘, on every labelled TSQ with n <= 6, independently of the formula.
4. Review item 4: C3's level-7 hits per structure, and a bootstrap over structures (10,000 resamples, seed 0).
"""
import itertools
import json
import random
from collections import Counter

import numpy as np

from soup.core import law_vector
from soup.dedupe import classes_of

cands = json.load(open('/data/check/candidates.json'))
bykey = {c['key']: c for c in cands}
full = lambda short: next(k for k in bykey if k.startswith(short))
prof = {p['key']: p for p in json.load(open('/data/check/profile_candidates.json'))}

ELEVEN = ['1f430506', '1238c063', 'bc43fd42', 'd0e963d9', 'd14ced44', 'de0c0cf3', '3818b88f', '55cb2c91',
          '1d0a5211', '742cc445', '97a7dfcf']
NAMES = {(0, 0, 0, 1): 'x&y', (0, 0, 1, 0): 'x&~y', (0, 1, 0, 0): '~x&y', (0, 1, 1, 0): 'x^y', (0, 1, 1, 1): 'x|y',
         (1, 0, 0, 0): '~(x|y)', (1, 0, 0, 1): '~(x^y)', (1, 0, 1, 1): 'x|~y', (1, 1, 0, 1): '~x|y',
         (1, 1, 1, 0): '~(x&y)'}                                # the 10 essentially binary ones; F[x][y]
TABLES = [np.array(v, np.int64).reshape(2, 2) for v in itertools.product((0, 1), repeat=4)]
name = lambda F: NAMES.get(tuple(int(v) for v in F.ravel()))

print('1. two-element models of the eleven (non-degenerate: both operations essentially binary, · != ∘)')
with_bool = 0
for s in ELEVEN:
    T = bykey[full(s)]['T']
    models = [(F, G) for F in TABLES for G in TABLES if law_vector(F, G, 2)[T].all()]
    nd = [(name(F), name(G)) for F, G in models if name(F) and name(G) and not np.array_equal(F, G)]
    with_bool += bool(nd)
    print(f'  {s}: {len(models)} models on 2 elements, {len(nd)} non-degenerate: {nd}')
print(f'  with a non-degenerate 2-element model: {with_bool} of {len(ELEVEN)}')
print()

print('2. the unknown pairs of soup.dedupe --union (model counts up to isomorphism by size, soup.profile)')
d = json.load(open('/data/check/dedupe2_candidates.json'))
spec = lambda k: {n: (v['iso'], 'c' if v['complete'] else 'capped') for n, v in (prof[k].get('spectrum') or {}).items()}
separated_by_count = []
for u in d['unknown']:
    a, b = u['a'], u['b']
    sa, sb = spec(a), spec(b)
    differ = [n for n in sa if n in sb and sa[n][1] == sb[n][1] == 'c' and sa[n][0] != sb[n][0]]
    if differ: separated_by_count.append((a, b))
    print(f"  {a[:8]} {b[:8]} via {u['relabellings']}: {sa} | {sb}; complete counts differ at {differ or 'no size'}")
# Labelled counts on 4 elements from notes/1238c063.md (parts 2 and 3): 3,641,632 against 3,643,552.
memo_sep = [(full('1f430506'), full('1238c063'))]
print(f'  also separated by the memo\'s labelled 4-element counts (3,641,632 against 3,643,552): 1f430506 1238c063')
keys = sorted(bykey)                                     # all 318, as soup.dedupe uses them
eq = [(p['a'], p['b']) for p in d['equivalent']] if isinstance(d['equivalent'], list) else \
    [tuple(k.split('|')) for k in d['equivalent']]
unk = [(u['a'], u['b']) for u in d['unknown']]
print(f"  recorded level 5: {d['level5']}")
for label, extra in (('unknown merged (as recorded)', unk),
                     ('unknown merged, pairs separated by isomorphism counts left apart',
                      [p for p in unk if p not in separated_by_count]),
                     ('unknown merged, those and the memo pair left apart',
                      [p for p in unk if p not in separated_by_count + memo_sep])):
    print(f'  {label}: {classes_of(keys, eq + extra)[1]}')
print(f'  upper end (equivalent pairs only): {classes_of(keys, eq)[1]}')
print()

print('3. selectors on totally symmetric quasigroups, counted from the laws')


def tsqs(n):
    M = [[-1] * n for _ in range(n)]
    pairs = [(x, y) for x in range(n) for y in range(x, n)]

    def place(x, y, z):
        cells = {(x, y): z, (y, x): z, (x, z): y, (z, x): y, (y, z): x, (z, y): x}
        if any(M[a][b] not in (-1, c) for (a, b), c in cells.items()): return None
        new = [(a, b) for (a, b) in cells if M[a][b] == -1]
        for (a, b), c in cells.items(): M[a][b] = c
        return new

    def rec(i):
        while i < len(pairs) and M[pairs[i][0]][pairs[i][1]] != -1: i += 1
        if i == len(pairs):
            yield [row[:] for row in M]; return
        x, y = pairs[i]
        for z in range(n):
            new = place(x, y, z)
            if new is None: continue
            yield from rec(i + 1)
            for a, b in new: M[a][b] = -1
    yield from rec(0)


def count(M, n, extra):
    parent = list(range(n * n)); const = {}
    def find(c):
        while parent[c] != c: parent[c] = parent[parent[c]]; c = parent[c]
        return c
    def join(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[rb] = ra
    cell = lambda a, b: a * n + b
    fixed = [(cell(y, y), y) for y in range(n)]                       # y∘y = y
    for x in range(n):
        for y in range(n): join(cell(M[x][y], y), cell(x, y))         # (x·y)∘y = x∘y
    if extra: fixed += [(cell(x, M[x][x]), x) for x in range(n)]     # x∘(x·x) = x
    for c, v in fixed:
        r = find(c)
        if const.get(r, v) != v: return 0
        const[r] = v
    roots = {find(c) for c in range(n * n)}
    return n ** (len(roots) - len({find(c) for c, _ in fixed}))


memo = {2: (4, 2), 3: (81, 29), 4: (65536, 1024)}
for n in range(2, 7):
    k = n * (n - 1) // 2; tot = [0, 0]; bad = 0; ms = Counter()
    for M in tsqs(n):
        m = sum(M[x][x] != x for x in range(n)); ms[m] += 1
        a, b = count(M, n, False), count(M, n, True)
        tot[0] += a; tot[1] += b
        bad += (a != n ** k) + (b != n ** (k - m))
    print(f'  n={n}: {sum(ms.values())} labelled TSQs (by m: {dict(sorted(ms.items()))}); de0c0cf3 {tot[0]:,}, '
          f'3818b88f {tot[1]:,}; bases where a count differs from n^k or n^(k-m): {bad}'
          + (f'; memo {memo[n][0]:,} and {memo[n][1]:,}' if n in memo else ''))
print()

print('4. C3: level-7 hits per structure, and a bootstrap over structures')
g = json.load(open('/data/fn-test/check/fn_gate.json'))['fragments']
per = {}
for o in g: per.setdefault(o['structure'], [0, 0]); per[o['structure']][0] += o['level'] == 7; per[o['structure']][1] += 1
print('  ', {s: f'{h}/{t}' for s, (h, t) in per.items()}, f'; structures with a hit: {sum(h > 0 for h, _ in per.values())} of {len(per)}')
rng = random.Random(0); S = list(per.values()); rates = []
for _ in range(10000):
    pick = [rng.choice(S) for _ in S]
    rates.append(sum(h for h, _ in pick) / sum(t for _, t in pick))
rates.sort()
print(f'  bootstrap over the {len(S)} structures: 95% percentile interval {rates[249]:.3f}-{rates[9749]:.3f}, '
      f'share of resamples with rate 0: {sum(r == 0 for r in rates) / len(rates):.3f}')

print()
print("5. Review item 7: the five level-7 fragments' verified scores against each run's top-20 cut")
cut = {}
for c in cands:
    if c['source'] == 'pilot': continue
    cut.setdefault(c['source'], []).append(c['score'])
cut = {s: min(v) for s, v in cut.items()}
for o in g:
    if o['level'] != 7: continue
    sc = json.load(open(f"/data/fn-test/results/{o['key']}.json"))['score']
    above = sorted(s for s, v in cut.items() if sc >= v)
    print(f"  {o['key'][:8]} {o['structure']:10s} score {sc:.3f}: at or above the 20th score of {len(above)} of {len(cut)} runs")
print('  cuts:', {s: round(v, 3) for s, v in sorted(cut.items())})

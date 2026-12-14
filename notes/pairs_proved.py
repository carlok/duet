"""Pairs, round 1's prover check (post hoc, descriptive): which emergent laws were proved, and in which pairs.
Run: podman run --rm -i -v "$PWD/work:/data:ro" -e PYTHONPATH=/app soup:fn python3 - < notes/pairs_proved.py
(output: notes/pairs_proved.out)."""
import collections
import json

from soup.data import LAWS, TREES, nvars_tree

R = [json.loads(l) for l in open('/data/pairs/check/check.jsonl')]
ops = lambda s: ('·' in s) + 2 * ('∘' in s)            # 1: · only, 2: ∘ only, 3: bridge
OPN = {0: 'none', 1: '·', 2: '∘', 3: 'bridge'}


def nvars(i):
    t = TREES[i]
    return max(nvars_tree(t[0]), nvars_tree(t[1]))


for smp in ('S1', 'S2'):
    rs = [r for r in R if r['sample'] == smp]
    print(f'== {smp}: {len(rs)} laws checked')
    for oc in ('proved', 'refuted', 'open'):
        xs = [r for r in rs if r['outcome'] == oc]
        if not xs:
            continue
        v = collections.Counter(nvars(r['L']) for r in xs)
        o = collections.Counter(OPN[ops(LAWS[r['L']])] for r in xs)
        print(f'  {oc}: {len(xs)}; variables in L {dict(sorted(v.items()))}; operations in L {dict(o)}')
P = [r for r in R if r['outcome'] == 'proved']
print(f'\nproved: {len(P)} (pair, law) items in {len({r["pidx"] for r in P})} pairs, {len({r["L"] for r in P})} distinct laws')
c = collections.Counter(r['L'] for r in P)
print('most often proved emergent laws:')
for L, k in c.most_common(12):
    print(f'  {k:3d}  {LAWS[L]}')
pt = collections.Counter(tuple(sorted((OPN[ops(LAWS[r['A']])], OPN[ops(LAWS[r['B']])]))) for r in {r['pidx']: r for r in P}.values())
print('confirmed pairs by type of (A, B):', dict(pt.most_common()))
allS2 = {r['pidx']: r for r in R if r['sample'] == 'S2'}.values()
pt2 = collections.Counter(tuple(sorted((OPN[ops(LAWS[r['A']])], OPN[ops(LAWS[r['B']])]))) for r in allS2)
print('all S2 pairs by type:', dict(pt2.most_common()))
one = sum(nvars(r['L']) == 1 for r in P)
print(f'proved laws in one variable: {one} of {len(P)}')
print('\nten confirmed pairs (A | B => L):')
seen = set()
for r in sorted(P, key=lambda r: (len(LAWS[r['A']]) + len(LAWS[r['B']]), r['pidx'])):
    if r['pidx'] in seen:
        continue
    seen.add(r['pidx'])
    print(f'  {LAWS[r["A"]]}  |  {LAWS[r["B"]]}  =>  {LAWS[r["L"]]}')
    if len(seen) == 10:
        break

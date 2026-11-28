"""N2 against N1, side by side (REPORT, "N2"; PREREGISTRATION.md, N2). Reads N1's and N2's rankings and the inputs of
N2's corrections C1-C5 from check/. Read-only.

    podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - < notes/n2_compare.py > notes/n2_compare.out
"""
import json
from collections import Counter

import numpy as np

from soup.paths import data


def load(f): return json.load(open(data('check', f)))


n1, n2 = load('novelty_ranking.json'), load('novelty2_ranking.json')
dd1, dd2 = load('dedupe_candidates.json'), load('dedupe2_candidates.json')
dec, rep = load('decide_n2.json'), load('reprove_n2.json')
cands = load('candidates.json')
R1 = {r['key']: r for r in n1['ranked']}
R2 = {r['key']: r for r in n2['ranked']}
def l7(r): return bool(r.get('offdiag_laws')) and not r.get('classical_models') and not r.get('related')
L7a, L7b = {k for k, r in R1.items() if l7(r)}, {k for k, r in R2.items() if l7(r)}
und6 = {k for k, r in R2.items() if r['undecided']}

# level 5: varieties among the 318 (N1: E-proved pairs on N1's corpus; N2: union corpus, a range)
def n_classes(keys, classes):
    seen = set(keys)
    return len(seen) - sum(len([k for k in c if k in seen]) - 1 for c in classes if len([k for k in c if k in seen]) > 1)
keys = [c['key'] for c in cands]
print(f"pool: {len(keys)} candidates")
print(f"level 5   N1 {n_classes(keys, dd1['classes'])}   N2 {dd2['level5']['lower']}-{dd2['level5']['upper']} "
      f"(lower: unknown pairs merged)")
print(f"level 6   N1 {len(R1)}   N2 {len(R2)} (of which undecided {len(und6)})")
print(f"level 7   N1 {len(L7a)}   N2 {len(L7b)} (of which undecided {len(L7b & und6)})")
print()

print('C1 + C2 + C3: left level 6 (N2 gate: known)')
why = Counter()
for k, t in n2['left_n1'].items():
    c = 'C1' if 'definitional with a parameter' in t else ('C2, propagated to its dedupe class' if 'same variety as' in t
                                                           else 'C2')
    why[c] += 1
    print(f"  {k[:8]} N1 rank {R1[k]['n1_rank']:3}, level 7 {'yes' if k in L7a else 'no '}: {c}")
print(f"  {dict(why)}; entered level 6: {len(n2['entered'])}")
# ledger row 7 records a duplicate (69dfbd8e is the variety of the earlier candidate 2dc27508), not an identification
# with something known; C2's propagation makes the representative 2dc27508 'known' through its own duplicate
art = [k for k, t in n2['left_n1'].items() if t.startswith('ledger: the variety of 2dc27508')]
print(f"  of these, through ledger row 7 (a duplicate, not an identification): {[k[:8] for k in art]}; level 6 "
      f"without it: {len(R2) + len(art)}")
print()

print('level 7: N1 against N2')
for k in sorted(L7a - L7b, key=lambda k: R1[k]['n1_rank']):
    if k not in R2: print(f"  left  {k[:8]} (N1 rank {R1[k]['n1_rank']}): left level 6"); continue
    a, b = R1[k], R2[k]
    d = [f"{f}: {a.get(f)!r} -> {b.get(f)!r}" for f in ('offdiag_laws', 'classical_models', 'related') if a.get(f) != b.get(f)]
    print(f"  left  {k[:8]} (N1 rank {a['n1_rank']}): " + '; '.join(d))
for k in sorted(L7b - L7a, key=lambda k: R2[k]['n2_rank']):
    print(f"  entered {k[:8]} (N2 rank {R2[k]['n2_rank']})")
print()

print('C3: dedupe on the union corpus')
p1 = {frozenset((x['a'], x['b'])) for x in dd1['pairs']} if dd1['pairs'] and isinstance(dd1['pairs'][0], dict) else None
p2 = {frozenset((x['a'], x['b'])) for x in dd2['equivalent']}
print(f"  union corpus {dd2['corpus']} structures; never compared {len(dd2['never_compared'])}; pairs separated "
      f"{dd2['separated']}, equivalent {len(dd2['equivalent'])}, unknown {len(dd2['unknown'])}")
print(f"  classes with more than one candidate: N1 {len(dd1['classes'])}, N2 {len(dd2['classes'])} "
      f"(unknown merged: {len(dd2['classes_with_unknown_merged'])})")
if p1 is not None:
    print(f"  equivalent pairs: N1 {len(p1)}, N2 {len(p2)}; in N1 not N2 {len(p1 - p2)}; in N2 not N1 {len(p2 - p1)}")
c1 = {frozenset(c) for c in dd1['classes']}
c2 = {frozenset(c) for c in dd2['classes']}
print(f"  classes identical in both: {len(c1 & c2)}; N1 only {len(c1 - c2)}; N2 only {len(c2 - c1)}")
for c in sorted(c2 - c1, key=len, reverse=True):
    sub = [k[:8] for k in c]
    print(f"    N2 class of {len(c)}: {' '.join(sorted(sub))}")
for u in dd2['unknown']:
    print(f"  unknown pair {u['a'][:8]} {u['b'][:8]} ({len(u['relabellings'])} relabellings)")
print()

print('C4: undecided flags (soup.decide)')
sp = Counter(str(v.get('split')) for v in dec.values() if 'split' in v)
r1 = Counter(d['outcome'] for v in dec.values() for d in v.get('r1', []))
print(f"  {len(dec)} candidates decided; split {dict(sp)}; R1 relations {dict(r1)}")
f1 = Counter(len(r['flags']) > 0 for r in R1.values())
print(f"  N1 level 6 with a flag: {f1[True]}; N2 level 6 still undecided: {len(und6)}, open flags "
      f"{sum(len(r['flags']) > 0 for r in R2.values())}")
nd = [k for k, r in R1.items() if r['flags'] and k not in dec]
print(f"  N1-flagged, not given to soup.decide: {len(nd)} "
      + ', '.join(f"{k[:8]} ({'left level 6' if k not in R2 else R2[k]['flags'] or R2[k]['undecided'] or 'no flag in N2'})"
                  for k in nd))
print(f"  N1 flags by kind: {dict(Counter(f.split(' (')[0].split(' of ')[0] for r in R1.values() for f in r['flags']))}")
print('  undecided at N2 level 6: ' + ', '.join(f"{k[:8]}{' (L7)' if k in L7b else ''}" for k in sorted(und6)))
print(f"  undecided reasons: {dict(Counter(u.split(' (')[0] for r in R2.values() for u in r['undecided']))}")
print()

print('C5: second prover (soup.reprove)')
det = rep['details']
tot = sum(len(v) for v in det.values())
by = Counter('vampire' if x.get('vampire') == 'proved' else ('twee' if x.get('twee') == 'proved' else 'none')
             for v in det.values() for x in v.values())
unc = {k: r['unconfirmed'] for k, r in R2.items() if r.get('unconfirmed')}
print(f"  E-proved claims rechecked: {tot} in {len(det)} theories; confirmed by Vampire {by['vampire']}, by Twee "
      f"{by['twee']}, by neither {by['none']}")
print(f"  N2 level 6 theories with an unconfirmed claim: {len(unc)} ({sum(map(len, unc.values()))} claims)")
for k, v in sorted(unc.items(), key=lambda kv: R2[kv[0]]['n2_rank']):
    print(f"    {k[:8]} (N2 rank {R2[k]['n2_rank']}{', L7' if k in L7b else ''}): {'; '.join(v)}")
od = [k for k in R2 if k in R1 and R1[k].get('offdiag_laws') != R2[k].get('offdiag_laws')]
print(f"  off-diagonal key changed: {len(od)}; works changed: "
      f"{sum(1 for k in R2 if k in R1 and R1[k]['works'] != R2[k]['works'])}")
for k in od:
    print(f"    {k[:8]}: {R1[k].get('offdiag_laws')} -> {R2[k].get('offdiag_laws')}")
print()

print('order: N1 against N2')
common = [k for k in R2 if k in R1]
a = np.array([R1[k]['n1_rank'] for k in common]).argsort().argsort()
b = np.array([R2[k]['n2_rank'] for k in common]).argsort().argsort()
print(f"  Spearman rank correlation on the {len(common)} common theories: {np.corrcoef(a, b)[0, 1]:.4f}")
t1 = [r['key'] for r in sorted(R1.values(), key=lambda r: r['n1_rank'])[:10]]
t2 = [r['key'] for r in sorted(R2.values(), key=lambda r: r['n2_rank'])[:10]]
print(f"  top 10 overlap {len(set(t1) & set(t2))}")
print('  rank  N1        N2')
for i, (x, y) in enumerate(zip(t1, t2), 1):
    print(f"  {i:4}  {x[:8]}  {y[:8]} (N1 rank {R1[y]['n1_rank'] if y in R1 else '-'})")

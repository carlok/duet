"""C3, post hoc and descriptive (written after notes/fn_gate.out was read).

    podman run -i --rm -v "$PWD/work:/data:ro" soup:fn python3 - < notes/fn_extra.py > notes/fn_extra.out

1. The fragments at level 6 and 7: laws, off-diagonal laws, non-degenerate sizes, the classical model that stopped
   level 6.
2. Is any level-7 fragment the same variety as one of the 318 candidates? Model filter on the union corpus (with
   fn-test's corpus): a structure that satisfies one theory and not the other, under each of the 8 relabellings, separates
   them.
3. Level-3-and-up comparison: the share of fragments past the named-theory check that reach level 7, beside the
   search's candidates under N2.
"""
import json

import numpy as np

from soup.paths import data

fn = lambda *p: data('fn-test', *p)
gate = json.load(open(fn('check', 'fn_gate.json')))
cands = {c['key']: c for c in json.load(open(fn('check', 'candidates.json')))}
prof = {p['key']: p for p in json.load(open(fn('check', 'profile_candidates.json')))}
pre = {r['key']: r for r in json.load(open(fn('check', 'n2_pre.json')))}

from soup.core import Corpus                                        # noqa: E402
from soup.dedupe import union_corpus                                # noqa: E402

print('1. fragments at levels 6 and 7')
for o in gate['fragments']:
    if o['level'] < 6: continue
    p = prof.get(o['key'], {})
    nd = {k: v.get('nondeg') for k, v in (p.get('spectrum') or {}).items()}
    print(f"  {o['key'][:8]} {o['structure']:10s} level {o['level']} ({o['stopped']}); non-degenerate models by size {nd}")
    for law in o['laws']: print(f'      {law}')
print()

print('2. level-7 fragments against the 318 candidates (union corpus model filter)')
C = union_corpus()
Cf = Corpus(store=fn('corpus'))
from soup.relabel import relabellings, relabel_law                  # noqa: E402
allc = json.load(open(data('check', 'candidates.json')))
real = [c for c in allc if c['source'] != 'pilot']
imp = {}


def implied(T):
    k = json.dumps(sorted(T))
    if k not in imp:
        a, b = C.implied(sorted(T)), Cf.implied(sorted(T))
        imp[k] = a & b
    return imp[k]


rels = list(relabellings())
for o in gate['fragments']:
    if o['level'] != 7: continue
    T = cands[o['key']]['T']
    same = []
    for c in real:
        ic = implied(c['T'])
        for rname, r in rels:
            RT = [relabel_law(t, r) for t in T]
            if None in RT: continue
            if np.array_equal(implied(RT), ic): same.append((c['key'][:8], c['source'], rname))
    print(f"  {o['key'][:8]} {o['structure']}: not separated from {len(same)} (candidate, relabelling) pairs {same[:5]}")
print()

print('3. past the named-theory check (level >= 3) and at level 7')
past = [o for o in gate['fragments'] if o['level'] >= 3]
print(f"  fragments: {sum(o['level'] == 7 for o in past)} of {len(past)}")
n2 = json.load(open(data('check', 'novelty2_ranking.json')))
print(f"  search candidates (N2): level 7 {n2['levels']['7']['all']} of {len(real)} candidates; "
      f"level 6 {n2['levels']['6']['all']}")

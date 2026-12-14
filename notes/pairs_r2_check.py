"""Pairs round 2: the second prover check (R2b's S1' and S2') against round 1's (S1, S2). Q4 with two-sided Fisher
p-values; the proved laws and pairs (descriptive); a lower bound on the share of all pairs with a proved emergent law.
Run: podman run --rm -i -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -e PYTHONPATH=/app soup:fn python3 - \
  < notes/pairs_r2_check.py  (output: notes/pairs_r2_check.out)."""
import collections
import json

from soup.data import LAWS, TREES, nvars_tree
from soup.pairs_gpu.check import clopper_pearson
from soup.stats import fisher_two_sided

N = 2546731396
OPN = {0: 'none', 1: '·', 2: '∘', 3: 'bridge'}
ops = lambda s: ('·' in s) + 2 * ('∘' in s)
nvars = lambda i: max(nvars_tree(TREES[i][0]), nvars_tree(TREES[i][1]))
rows = {r: [json.loads(l) for l in open(f'/data/pairs/{p}/check.jsonl')] for r, p in (('R1', 'check'), ('R2b', 'r2b/check'))}
summ = {r: json.load(open(f'/data/pairs/{p}/summary.json')) for r, p in (('R1', 'check'), ('R2b', 'r2b/check'))}
n3 = {'R1': 142665949, 'R2b': 257183051}

print('Q4: refuted / checked laws, round 1 against R2b')
for s in ('S1', 'S2'):
    a, b = summ['R1'][s]['laws'], summ['R2b'][s]['laws']
    p = fisher_two_sided(a['refuted'], a['checked'] - a['refuted'], b['refuted'], b['checked'] - b['refuted'])
    print(f"  {s}: {a['refuted']}/{a['checked']} = {a['refuted_over_checked']:.1%} -> {s}': {b['refuted']}/{b['checked']} = "
          f"{b['refuted_over_checked']:.1%} (95% {b['ci_checked'][0]:.1%}-{b['ci_checked'][1]:.1%}); Fisher two-sided p = {p:.2e}; "
          f"holds: {b['refuted_over_checked'] < a['refuted_over_checked']}")
    print(f"      proved {a['proved']} -> {b['proved']}, open {a['open']} -> {b['open']}; pairs confirmed {summ['R1'][s]['pairs']['confirmed']} -> "
          f"{summ['R2b'][s]['pairs']['confirmed']}, false {summ['R1'][s]['pairs']['false']} -> {summ['R2b'][s]['pairs']['false']} "
          f"of {summ['R2b'][s]['pairs']['planned']}")

print('\nA lower bound on pairs with a proved emergent law (a law that A and B prove, refuted by a probe for A alone and for B alone):')
for r in ('R1', 'R2b'):
    c, n = summ[r]['S2']['pairs']['confirmed'], summ[r]['S2']['pairs']['planned']
    lo, hi = clopper_pearson(c, n)
    sh = n3[r] / N
    print(f'  {r}: class 3 {sh:.3%} x confirmed {c}/{n} = {sh * c / n:.2%} of all pairs (95% {sh * lo:.2%}-{sh * hi:.2%}), '
          f'about {n3[r] * c / n / 1e6:.0f}M pairs')

for s in ('S1', 'S2'):
    xs = [r for r in rows['R2b'] if r['sample'] == s]
    print(f"\n== R2b {s}': {len(xs)} laws")
    for oc in ('proved', 'refuted', 'open'):
        ys = [r for r in xs if r['outcome'] == oc]
        if ys:
            v = collections.Counter(nvars(r['L']) for r in ys)
            o = collections.Counter(OPN[ops(LAWS[r['L']])] for r in ys)
            print(f'  {oc}: {len(ys)}; variables {dict(sorted(v.items()))}; operations {dict(o)}')
    P = [r for r in xs if r['outcome'] == 'proved']
    pr = {r['pidx']: r for r in P}
    allp = {r['pidx']: r for r in xs}
    ty = lambda r: tuple(sorted((OPN[ops(LAWS[r['A']])], OPN[ops(LAWS[r['B']])])))
    print('  confirmed pairs by type:', dict(collections.Counter(ty(r) for r in pr.values()).most_common()),
          ' all pairs:', dict(collections.Counter(ty(r) for r in allp.values()).most_common()))
    lc = collections.Counter(r['A'] for r in allp.values()) + collections.Counter(r['B'] for r in allp.values())
    print(f'  distinct laws among the pairs: {len(lc)}; commonest:', [(LAWS[k], v) for k, v in lc.most_common(3)])
    print('  commonest proved laws:', [(LAWS[k], v) for k, v in collections.Counter(r['L'] for r in P).most_common(4)])
    print('  shortest confirmed pairs (A | B => L):')
    for r in sorted(pr.values(), key=lambda r: (len(LAWS[r['A']]) + len(LAWS[r['B']]), r['pidx']))[:6]:
        print(f'    {LAWS[r["A"]]}  |  {LAWS[r["B"]]}  =>  {LAWS[r["L"]]}')

print('\nDefinitional pairs (A or B is x∘y = a term in · alone, or the reverse; duet\'s search skips these):')
from soup.stream.searcher import DEFN
for r in ('R1', 'R2b'):
    for s in ('S1', 'S2'):
        xs = [x for x in rows[r] if x['sample'] == s]
        allp = {x['pidx']: x for x in xs}
        conf = {x['pidx'] for x in xs if x['outcome'] == 'proved'}
        d = {p for p, x in allp.items() if DEFN[x['A']] or DEFN[x['B']]}
        print(f'  {r} {s}: definitional {len(d)} of {len(allp)} pairs; confirmed {len(conf)}, of them definitional {len(conf & d)}, '
              f'not definitional {len(conf - d)}')
        if s == 'S2':
            c, n = len(conf - d), len(allp)
            lo, hi = clopper_pearson(c, n)
            sh = n3[r] / N
            print(f'    lower bound without definitional pairs: {sh * c / n:.2%} of all pairs (95% {sh * lo:.2%}-{sh * hi:.2%})')

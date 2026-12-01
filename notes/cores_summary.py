"""Cores (PREREGISTRATION.md, "Cores" and "Night of 30 Nov to 1 Dec 2026"): the preregistered outcomes C1-C3 with their
intervals and test, the extension's descriptive numbers, and post hoc descriptions (marked as such).

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/cores_summary.py > notes/cores_summary.out

Inputs: check/cores.json (structured theories), check/cores_others.json (the extension), check/families.json.
No prover runs here; the second checks are notes/cores_check.py.
"""
import json
import math
import os
from collections import Counter, defaultdict

from soup import cores as cr
from soup.blind import law_text

D = '/data/check/'


def cp(k, n, a=0.05):
    """Clopper-Pearson interval, by bisection on the binomial tail."""
    if n == 0: return (0.0, 1.0)
    def term(p, i):              # binomial pmf in log space (n here is in the thousands)
        if p <= 0: return 1.0 if i == 0 else 0.0
        if p >= 1: return 1.0 if i == n else 0.0
        return math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                        + i * math.log(p) + (n - i) * math.log1p(-p))
    def tail_ge(p, k):
        return sum(term(p, i) for i in range(k, n + 1))
    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    return (0.0 if k == 0 else solve(lambda p: tail_ge(p, k) < a / 2),
            1.0 if k == n else solve(lambda p: 1 - tail_ge(p, k + 1) > a / 2))


def pct(k, n): return f'{k} of {n} ({k / max(1, n):.1%})'


def ci(k, n):
    lo, hi = cp(k, n); return f'{pct(k, n)}, 95% {lo:.3f}-{hi:.3f}'


def txt(i): return law_text(int(i)).replace('*', '·').replace('#', '∘')


def ops(i):
    t = law_text(int(i)); return frozenset(o for o in '*#' if o in t)


def show(c):
    S, L = c.split('|'); return f"{' ; '.join(txt(s) for s in S.split(','))}  ⊢  {txt(L)}"


def kind(c):
    """'one-op' if every law of the core uses one and the same operation, else 'bridge' (some law mixes both, or the
    laws use different operations). Invariant under the relabellings, so it is read off the canonical key."""
    S, L = c.split('|'); S = S.split(',')
    if any(len(ops(s)) == 2 for s in S): return 'bridge'
    return 'one-op' if len(set().union(*[ops(s) for s in S])) == 1 else 'two one-op laws'


fam = {f"{t['run']}/{t['key']}": t for t in json.load(open(D + 'families.json'))['theories']}
o = json.load(open(D + 'cores.json'))
th = o['theories']
pairs = [(t, p) for t in th.values() for p in t['pairs']]
train = [(t, p) for t, p in pairs if t['run'] in cr.TRAIN]
held = [(t, p) for t, p in pairs if t['run'] in cr.HELD]

print('== Cores: structured theories (preregistered outcomes) ==')
print(f"theories {len(th)}, not run {len(o.get('not_run', []))}; pairs {len(pairs)}: training {len(train)}, "
      f"held out {len(held)}")
print(f"pairs with no core found: {sum(not p['cores'] for _, p in pairs)}; pairs with a core not certainly minimal "
      f"(an unknown proper subset): {sum(bool(p['cores']) and not all(p['certain']) for _, p in pairs)}")
print(f"E calls in all: {sum(p['e_calls'] for _, p in pairs)}; unknown subsets in all: "
      f"{sum(len(p['unknown']) for _, p in pairs)}")
count = Counter(c for _, p in train for c in set(p['canon']))
tkeys = set(count)
allc = Counter(c for _, p in pairs for c in set(p['canon']))
print(f'distinct cores: training {len(tkeys)}, all {len(allc)}; sizes (all) '
      f"{dict(sorted(Counter(len(c.split('|')[0].split(',')) for c in allc).items()))}")

ex = [cr.explained(t['T'], p['L'], tkeys) for t, p in held]
print(f'\nC1 coverage (predicted >= 50%): {ci(sum(ex), len(ex))}')
for r in cr.HELD:
    e = [x for (t, _), x in zip(held, ex) if t['run'] == r]
    print(f'   {r}: {ci(sum(e), len(e))}')
top = [c for c, _ in count.most_common(20)]
k2 = sum(any(c in set(top) for c in p['canon']) for _, p in train)
print(f'C2 concentration (descriptive): the 20 commonest training cores explain {ci(k2, len(train))} training pairs')
f5 = [x for (t, _), x in zip(held, ex) if t['run'] == 'x12-f5']; f6 = [x for (t, _), x in zip(held, ex) if t['run'] == 'x12-f6']
a, b, c, d = sum(not x for x in f6), sum(f6), sum(not x for x in f5), sum(f5)
print(f'C3 unexplained held-out pairs (predicted higher in x12-f6, Fisher p < 0.05): x12-f6 {ci(a, a + b)}; '
      f'x12-f5 {ci(c, c + d)}; two-sided Fisher p = {cr.fisher2(a, b, c, d):.3g}')

print('\n== Post hoc: what C1 depends on (not preregistered) ==')
order = cr.TRAIN + cr.HELD
seen, rows = set(), []
for r in order:
    rp = [(t, p) for t, p in pairs if t['run'] == r]
    if rp:
        e = [cr.explained(t['T'], p['L'], seen) for t, p in rp]
        rows.append((r, sum(e), len(e)))
    seen |= {c for _, p in rp for c in p['canon']}
print('coverage of each run by the cores of all earlier runs (chronological order; the first session first):')
for r, k, n in rows: print(f'   {r:11s} {pct(k, n)}')
hk = {c for _, p in held for c in p['canon']}
print(f'distinct held-out cores that are also training cores: {pct(len(hk & tkeys), len(hk))}')
hT = {(t['run'], t['key']) for t, _ in held}
hx = {(t['run'], t['key']) for (t, _), e in zip(held, ex) if e}
print(f'held-out theories with at least one explained pair: {pct(len(hx), len(hT))}')
tL = {int(c.split('|')[1]) for c in tkeys}
from soup.relabel import relabellings, relabel_law
rels = [r for _, r in relabellings()]
def L_seen(L): return any(relabel_law(int(L), r) in tL for r in rels)
k = sum(L_seen(p['L']) for _, p in held)
print(f'held-out pairs whose law L (up to relabelling) is the law of some training core: {pct(k, len(held))}')

print('\n== Post hoc: does the core need a bridge? ==')
def pair_kind(p):
    ks = {kind(c) for c in p['canon']}
    if not ks: return 'no core'
    if 'bridge' in ks and len(ks) == 1: return 'every core has a bridge'
    if 'bridge' in ks: return 'some cores with a bridge, some without'
    return 'no core has a bridge'
for name, ps in (('training', train), ('held out', held), ('all', pairs)):
    kc = Counter(pair_kind(p) for _, p in ps)
    print(f'   {name}: ' + '; '.join(f'{k} {pct(v, len(ps))}' for k, v in sorted(kc.items())))
kc = Counter(kind(c) for c in allc)
print('   distinct cores: ' + '; '.join(f'{k} {pct(v, len(allc))}' for k, v in sorted(kc.items())))
lk = Counter(('L one-op' if len(ops(p['L'])) == 1 else 'L a bridge', pair_kind(p)) for _, p in pairs)
for k, v in sorted(lk.items()): print(f'   {k[0]}, {k[1]}: {v}')
nb_t = defaultdict(lambda: [0, 0])
for t, p in pairs:
    key = f"{t['run']}/{t['key']}"
    nb_t[key][0] += 1; nb_t[key][1] += pair_kind(p) == 'no core has a bridge'
whole = sum(1 for v in nb_t.values() if v[1] == v[0]); part = sum(1 for v in nb_t.values() if 0 < v[1] < v[0])
print(f'   theories whose every emergent law has a core without a bridge: {pct(whole, len(nb_t))}; '
      f'some laws but not all: {part}')

print('\n== Top 20 training cores (theories, families, kind) ==')
fams = defaultdict(set)
for t, p in train:
    for c in set(p['canon']): fams[c].add(t['family'])
for c in top: print(f'  {count[c]:4d} theories, {len(fams[c]):3d} families, {kind(c):15s} {show(c)}')
topb = [c for c, _ in count.most_common() if kind(c) == 'bridge'][:10]
print('\n== Top 10 training cores with a bridge ==')
for c in topb: print(f'  {count[c]:4d} theories, {len(fams[c]):3d} families: {show(c)}')
ff = Counter({c: len(fams[c]) for c in tkeys})
print('\n== The 10 training cores in the most families ==')
for c, n in ff.most_common(10): print(f'  {n:3d} families, {count[c]:4d} theories, {kind(c):15s} {show(c)}')

print('\n== The extension: theories with synergy that F1 does not call structured (descriptive) ==')
if not os.path.exists(D + 'cores_others.json'):
    print('cores_others.json missing')
else:
    x = json.load(open(D + 'cores_others.json'))
    xt = x['theories']
    xp = [(t, p) for t in xt.values() for p in t['pairs']]
    prim = lambda t: fam[f"{t['run']}/{t['key']}"]['primary']
    print(f"theories {len(xt)}, not run {len(x.get('not_run', []))}; pairs {len(xp)}")
    for pr in sorted({prim(t) for t in xt.values()}):
        ps = [p for t, p in xp if prim(t) == pr]
        sz = Counter(len(c) for p in ps for c in p['cores'])
        print(f"   {pr}: theories {sum(prim(t) == pr for t in xt.values())}, pairs {len(ps)}, no core "
              f"{sum(not p['cores'] for p in ps)}, not certainly minimal {sum(bool(p['cores']) and not all(p['certain']) for p in ps)}; "
              f"core sizes {dict(sorted(sz.items()))}; "
              + '; '.join(f'{k} {v}' for k, v in sorted(Counter(pair_kind(p) for p in ps).items())))
    for pr in ('diagonal', 'argument-ignoring'):
        cc = Counter(c for t, p in xp if prim(t) == pr for c in set(p['canon']))
        print(f'\n   top 10 cores of {pr} theories (theories):')
        for c, n in cc.most_common(10): print(f'    {n:4d}  {kind(c):15s} {show(c)}')
    ok = set(c for _, p in xp for c in p['canon'])
    print(f'\n   distinct structured cores that also occur in other families: {pct(len(set(allc) & ok), len(allc))}')
    print(f'   structured pairs with a core that also occurs in other families: '
          f"{pct(sum(any(c in ok for c in p['canon']) for _, p in pairs), len(pairs))}")
    print(f"   E calls in the extension: {sum(p['e_calls'] for _, p in xp)}")

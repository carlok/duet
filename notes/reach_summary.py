"""Reach (PREREGISTRATION.md, "Reach"): the counts, intervals and tests of the preregistered outcomes.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" soup python3 - < notes/reach_summary.py \
        > notes/reach_summary.out

Inputs: check/reach_library.json and check/reach_{controls,n2,null}.json.
"""
import json
import math
import os

D = '/data/check/'


def cp(k, n, a=0.05):
    """Clopper-Pearson interval, by bisection on the binomial tail."""
    if n == 0: return (0.0, 1.0)
    def tail_ge(p, k):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    return (0.0 if k == 0 else solve(lambda p: tail_ge(p, k) < a / 2),
            1.0 if k == n else solve(lambda p: 1 - tail_ge(p, k + 1) > a / 2))


def fisher2(a, b, c, d):
    """Two-sided Fisher exact test on [[a, b], [c, d]]."""
    n1, n2, k = a + b, c + d, a + c
    def p(x): return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(n1 + n2, k)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= p0 * (1 + 1e-9)))


lib = json.load(open(D + 'reach_library.json'))
tiers = {}
for m in lib['members']: tiers[m['tier']] = tiers.get(m['tier'], 0) + 1
print(f"Library: {len(lib['members'])} SI members, tiers {tiers}, built {lib['built']}")
by_cls = {}
for m in lib['members']:
    by_cls.setdefault(m['classes'][0], {}).setdefault(m['tier'], 0)
    by_cls[m['classes'][0]][m['tier']] += 1
print('  by primary class:', {c: v for c, v in sorted(by_cls.items())})

sets = {s: json.load(open(D + f'reach_{s}.json')) for s in ('controls', 'n2', 'null') if os.path.exists(D + f'reach_{s}.json')}


def verdicts(th):
    out = {}
    for r in th.values(): out[r['verdict']] = out.get(r['verdict'], 0) + 1
    return out


ctrl_keys = set(sets['controls']['theories']) if 'controls' in sets else set()
for s, o in sets.items():
    th = o['theories']
    print(f"\n{s}: {len(th)} theories, not run {len(o.get('not_run', []))}, verdicts {verdicts(th)}")
    for k, r in th.items():
        if s == 'null': continue
        h = (r.get('hits') or [{}])[0]
        t2 = r.get('tier2')
        t2s = '' if t2 is None else ' tier2 ' + ', '.join(f"{x['class']}:{'proved' if x['all'] else 'no'}" for x in t2)
        print(f"  {k[:12]:12s} {r['verdict']:12s} {h.get('member', '')} [{h.get('tier', '')}] "
              f"{h.get('t1', '')} | {h.get('t2', '')}{t2s}")

if 'controls' in sets:
    th = sets['controls']['theories']
    ab = sum(r['verdict'] in ('A', 'B') for r in th.values()); a = sum(r['verdict'] == 'A' for r in th.values())
    lo, hi = cp(a, len(th))
    print(f"\nGate: controls in A or B {ab} of {len(th)} ({'passes' if ab >= 15 else 'FAILS'}; needs 15). "
          f"A-recall {a} of {len(th)} (95% {lo:.2f}-{hi:.2f}).")

if 'n2' in sets:
    th = sets['n2']['theories']
    prim = {k: r for k, r in th.items() if not any(k.startswith(c[:8]) or c.startswith(k[:8]) for c in ctrl_keys)}
    for label, S in (('primary (77 minus controls)', prim), ('all 77', th)):
        a = sum(r['verdict'] == 'A' for r in S.values()); ab = sum(r['verdict'] in ('A', 'B') for r in S.values())
        lo, hi = cp(a, len(S)); lo2, hi2 = cp(ab, len(S))
        print(f"N2 level 7, {label}: n = {len(S)}; Reach_A {a} ({a / max(1, len(S)):.0%}, 95% {lo:.2f}-{hi:.2f}); "
              f"Reach_A+B {ab} ({ab / max(1, len(S)):.0%}, 95% {lo2:.2f}-{hi2:.2f})")
    if 'null' in sets:
        nl = sets['null']['theories']
        an = sum(r['verdict'] == 'A' for r in nl.values()); nn = len(nl)
        ap = sum(r['verdict'] == 'A' for r in prim.values()); npr = len(prim)
        p = fisher2(ap, npr - ap, an, nn - an)
        print(f"Random (T3): n = {nn}; Reach_A {an} ({an / max(1, nn):.0%}); A+B "
              f"{sum(r['verdict'] in ('A', 'B') for r in nl.values())}. Fisher (primary vs random, A): p = {p:.3g}")
        share_p, share_r = ap / max(1, npr), an / max(1, nn)
        if share_p >= 0.5 or share_p >= share_r or p >= 0.05:
            g = 'against X13 as prepared (Reach_A >= 50%, or not below the base rate)'
        elif share_p <= 0.2 and share_p < share_r and p < 0.05:
            g = 'for X13 (Reach_A <= 20% and below the base rate, p < 0.05)'
        else:
            g = 'in between: X13 optional, Reach as a post-run screen'
        print(f"Decision guideline: {g}. The user decides.")

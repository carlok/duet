"""Deep, exploratory (15 Dec 2026): the FIN test on the items Deep left open (PREREGISTRATION "Deep").

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/deep_fin.py > notes/deep_fin.out

The 6 Dec test (notes/survivors_austin.py) chose its finiteness axioms by hand. Here they are mechanical.
Take a law s = y of the pair, where the variable y occurs exactly once in s, and a subterm D of s strictly between
the root and y on y's path: s = C[D[y]]. With the other variables fixed, y -> D[y] has the left inverse
w -> C[w], so it is one-to-one; on a finite set it is onto, and then C is also its right inverse:
    FIN:  D[y := C[H]] = H   for all values of the other variables and H.
FIN holds in every finite model of the law. If E proves L from A, B and the FIN axioms, L holds in every finite
model of {A, B}, so no finite search can refute it (L may still be a plain theorem nobody proved).
Soundness check: every FIN axiom is evaluated on every finite model Deep found for any pair having that law.
E: all FIN axioms of the pair together, 120 s; if not proved, each alone, 60 s. Also E on {A, B} + FIN for L's
negation is not run: FIN cannot refute anything.
"""
import json
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soup.data import meta, tptp
from soup.pairs_gpu import deep
from soup.provers import prove_e

TREES = meta['law_trees']
OUT = 'pairs/r2b/deep'


def occ(t, v):
    return (t == ('v', v)) if t[0] == 'v' else occ(t[1], v) + occ(t[2], v)


def path(t, v):
    """Subterms on the path from t (exclusive) to the variable v (exclusive), with a builder for the hole."""
    out = []
    def go(t, wrap):
        if t[0] == 'v': return
        for k in (1, 2):
            c = t[k]
            if occ(c, v):
                w = (lambda h, t=t, k=k, wrap=wrap: wrap((t[0], h, t[2]) if k == 1 else (t[0], t[1], h)))
                if c[0] != 'v': out.append((c, w))
                go(c, w)
    go(t, lambda h: h)
    return out


def subst(t, v, s):
    if t[0] == 'v': return s if t[1] == v else t
    return (t[0], subst(t[1], v, s), subst(t[2], v, s))


H = ('v', 9)


def tp(t):
    return 'H' if t == H else tptp(t)


def tp_full(t):
    if t == H: return 'H'
    if t[0] == 'v': return 'XYZWUV'[t[1]]
    return ('f' if t[0] == 'f' else 'g') + '(' + tp_full(t[1]) + ',' + tp_full(t[2]) + ')'


def fins(i):
    """FIN axioms of law i as (lhs, rhs) trees with H the fresh variable."""
    L, R = TREES[i]
    res = []
    for s, y in ((L, R), (R, L)):
        if y[0] != 'v' or occ(s, y[1]) != 1: continue
        for D, wrap in path(s, y[1]):
            C_H = wrap(H)
            res.append((subst(D, y[1], C_H), H))
    return res


def fof(name, lhs, rhs):
    body = tp_full(lhs) + ' = ' + tp_full(rhs)
    vs = sorted({c for c in body if c in 'XYZWUVH'})
    return f"fof({name},axiom,![{','.join(vs)}]: ({body}))."


def ev(t, F, G, env):
    if t[0] == 'v': return env[t[1]]
    a, b = ev(t[1], F, G, env), ev(t[2], F, G, env)
    return F[a][b] if t[0] == 'f' else G[a][b]


def holds(lhs, rhs, F, G):
    n = len(F)
    vs = sorted({v for v in range(10) if occ(lhs, v) or occ(rhs, v)})
    for vals in np.ndindex(*([n] * len(vs))):
        env = dict(zip(vs, vals))
        if ev(lhs, F, G, env) != ev(rhs, F, G, env): return False
    return True


its = {it['id']: it for it in deep.items()}
res = deep.outcomes(OUT, list(its.values()))
# DEEP_SET=certified: the items Deep refuted by a certified convergent system (PREREGISTRATION "Rotations", R3)
WANT = os.environ.get('DEEP_SET', 'open')
open_ids = [k for k, v in res.items() if (v['outcome'] == 'open' if WANT == 'open' else
                                         v['outcome'] == 'refuted' and v['stage'] == 'e')]
steps = [json.loads(l) for l in open(f'/data/{OUT}/steps.jsonl') if l.strip()]

# soundness: FIN axioms on the finite models found by Deep (tables kept for n <= 13)
models = [(its[s['id']], s['model']) for s in steps if s.get('model', {}).get('F')]
checked = bad = 0
for it, m in models:
    for law in (it['A'], it['B']):
        for lhs, rhs in fins(law):
            if m['n'] > 9 and len({v for v in range(10) if occ(lhs, v) or occ(rhs, v)}) > 4: continue
            checked += 1
            if not holds(lhs, rhs, m['F'], m['G']):
                bad += 1; print('UNSOUND', it['id'], law, m['n'])
print(f'soundness: {checked} (FIN axiom, finite model) checks, {bad} failures, on {len(models)} models')


def law_str(i):
    def s(t): return 'xyzwuv'[t[1]] if t[0] == 'v' else '(' + s(t[1]) + (' · ' if t[0] == 'f' else ' ∘ ') + s(t[2]) + ')'
    L, R = TREES[i]
    return (s(L)[1:-1] if L[0] != 'v' else s(L)) + ' = ' + (s(R)[1:-1] if R[0] != 'v' else s(R))


def job(iid):
    it = its[iid]
    ax = [(lhs, rhs) for law in (it['A'], it['B']) for lhs, rhs in fins(law)]
    base = '\n'.join([deep_fof(it['A'], 'a0'), deep_fof(it['B'], 'a1')])
    goal = conj(it['L'])
    if not ax: return iid, 0, 'no FIN axiom', None
    src = base + '\n' + '\n'.join(fof(f'fin{k}', l, r) for k, (l, r) in enumerate(ax)) + '\n' + goal + '\n'
    e = prove_e([], src, processed_limit=10 ** 8, cpu_limit=120)
    if e['status'] == 'proved': return iid, len(ax), 'proved (all FIN)', e.get('proof_steps')
    for k, (l, r) in enumerate(ax):
        e = prove_e([], base + '\n' + fof('fin', l, r) + '\n' + goal + '\n', processed_limit=10 ** 8, cpu_limit=60)
        if e['status'] == 'proved': return iid, len(ax), f'proved (FIN {k} alone)', e.get('proof_steps')
    return iid, len(ax), 'open', None


def deep_fof(i, name):
    from soup.data import fof as f
    return f(i, name, 'axiom')


def conj(i):
    from soup.data import fof as f
    return f(i, 'goal', 'conjecture')


print(f'{WANT} items: {len(open_ids)} in {len({its[i]["pidx"] for i in open_ids})} pairs')
rows = []
with ThreadPoolExecutor(4) as ex:
    for iid, nax, st, steps_ in ex.map(job, sorted(open_ids)):
        rows.append((iid, nax, st, steps_))
from collections import Counter
print('outcomes:', dict(Counter(r[2].split(' (')[0] for r in rows)))
print('items with at least one FIN axiom:', sum(r[1] > 0 for r in rows))
pairs_fin = {its[r[0]]['pidx'] for r in rows if r[2].startswith('proved')}
pairs_all = {its[r[0]]['pidx'] for r in rows}
print(f'pairs: {len(pairs_fin)} of {len(pairs_all)} have an item proved with FIN')
print('\nid | FIN axioms | outcome | E steps | A ; B ; L')
for iid, nax, st, s in sorted(rows, key=lambda r: (not r[2].startswith('proved'), r[0])):
    it = its[iid]
    print(f"{iid} | {nax} | {st} | {s or ''} | {law_str(it['A'])} ; {law_str(it['B'])} ; {law_str(it['L'])}")

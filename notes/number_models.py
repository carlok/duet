"""Post hoc, 20 Dec 2026: which of Deep's 77 open items fall to a piecewise-linear model on the rationals?

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/number_models.py > notes/number_models.out

Prompted by pair 471060994, where ∘ = + and · = |x − y| do the work of Wenlin Zhang and Haobo Ma's unordered trees. Each operation is
a·x + b·y + c·|x − y| with a, b in {−2, −3/2, ..., 2} and c in {−1, −1/2, 0, 1/2, 1}: 405 operations (max, min, +, −,
|x − y| among them), 164,025 ordered pairs. Two domains: all rationals, and the rationals >= 0 (both operations must
stay in it). Filter: 60 random points with exact dyadic floats. Then z3 (linear real arithmetic, so a decision) proves both
laws, and closure for the second domain; the goal's failing point is evaluated exactly. A hit is an infinite model.
"""
import itertools
from collections import defaultdict
from fractions import Fraction

import numpy as np
import z3

from soup.data import meta
from soup.pairs_gpu import deep

TREES = meta['law_trees']
OPS = [(a / 2, b / 2, c / 2) for a in range(-4, 5) for b in range(-4, 5) for c in range(-2, 3)]
OPS.sort(key=lambda o: (sum(abs(v) for v in o), o))          # simplest first
C = np.array(OPS)
I, J = (m.ravel() for m in np.meshgrid(np.arange(len(OPS)), np.arange(len(OPS)), indexing='ij'))
rng = np.random.default_rng(2012)


def nv(law): return 1 + max(int(c) for c in repr(law) if c.isdigit())


def ev(t, i, j, env):
    if t[0] == 'v': return env[t[1]]
    x, y = ev(t[1], i, j, env), ev(t[2], i, j, env)
    o = C[i if t[0] == 'f' else j]
    return o[:, 0] * x + o[:, 1] * y + o[:, 2] * np.abs(x - y)


def ev1(t, op, env, ab):
    if t[0] == 'v': return env[t[1]]
    x, y = ev1(t[1], op, env, ab), ev1(t[2], op, env, ab)
    a, b, c = op[t[0]]
    return a * x + b * y + c * ab(x - y)


def zab(e): return z3.If(e >= 0, e, -e)


def z3_holds(law, op, pos):
    vs = z3.Reals(' '.join(f'v{k}' for k in range(nv(law))))
    q = {k: tuple(z3.RealVal(str(Fraction(c))) for c in v) for k, v in op.items()}
    s = z3.Solver(); s.set('timeout', 60000)
    if pos: s.add(*[v >= 0 for v in vs])
    s.add(ev1(law[0], q, vs, zab) != ev1(law[1], q, vs, zab))
    return s.check() == z3.unsat


def closed(o):                                               # homogeneous: check the extreme rays of the two cones
    a, b, c = o
    return a + c >= 0 and b + c >= 0 and a + b >= 0


def show(o):
    a, b, c = (Fraction(v) for v in o)
    return f'{a}x + {b}y + {c}|x−y|'


its = {it['id']: it for it in deep.items()}
res = deep.outcomes('pairs/r2b/deep', list(its.values()))
todo = defaultdict(list)
for k, v in res.items():
    if v['outcome'] == 'open': todo[(its[k]['A'], its[k]['B'])].append(its[k])
print(f'{sum(map(len, todo.values()))} open items in {len(todo)} pairs; {len(I)} pairs of operations')
hits = {}
for pos in (True, False):
    ok = np.array([closed(o) for o in OPS])
    i0, j0 = (I[ok[I] & ok[J]], J[ok[I] & ok[J]]) if pos else (I, J)
    for (A, B), goals in sorted(todo.items()):
        i, j = i0, j0
        for law in (TREES[A], TREES[B]):
            for _ in range(60):
                env = [float(v) for v in rng.integers(0 if pos else -12, 13, nv(law))]
                d = ev(law[0], i, j, env) == ev(law[1], i, j, env)
                d = np.broadcast_to(d, i.shape)
                i, j = i[d], j[d]
                if not len(i): break
            if not len(i): break
        order = np.argsort([sum(map(abs, OPS[a])) + sum(map(abs, OPS[b])) for a, b in zip(i, j)], kind='stable')
        for a, b in zip(i[order], j[order]):
            op = {'f': OPS[a], 'g': OPS[b]}
            new = []
            for it in goals:
                if it['id'] in hits: continue
                G = TREES[it['L']]
                for w in itertools.product((0, 1, 2) if pos else (0, 1, -1, 2), repeat=nv(G)):
                    l, r = ev1(G[0], op, w, abs), ev1(G[1], op, w, abs)
                    if l != r: new.append((it, w, l, r)); break
            if new and all(z3_holds(TREES[t], op, pos) for t in (A, B)):
                for it, w, l, r in new:
                    hits[it['id']] = 1
                    print(f"{it['id']} refuted on ℚ{'≥0' if pos else ''}: · = {show(op['f'])}, ∘ = {show(op['g'])}; "
                          f"goal at {w}: {l:g} ≠ {r:g}", flush=True)
print(f'{len(hits)} of the open items refuted, in {len({k.split(":")[0] for k in hits})} pairs')

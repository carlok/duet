"""Wenlin Zhang and Haobo Ma's three infinite countermodels (by email, received by 20 Dec 2026), checked by evaluation.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/wenlin_trees.py > notes/wenlin_trees.out

Independent of lean/Duet/FiniteOnly.lean, which proves the same for all trees. Here each operation is written from
the email's rules, every rule that matches is collected, and two matching rules with different values are an error
(the email's "no overlap" claims). The laws and goals come from the census's own law trees, not retyped. The laws are
evaluated on every tuple of trees up to the size stated; the goals at the email's points.
"""
import itertools

from soup.data import meta
from soup.pairs_gpu import deep

TREES = meta['law_trees']


def ordered(n, leaves):
    """Ordered full binary trees with at most n leaves."""
    by = {1: list(leaves)}
    for k in range(2, n + 1):
        by[k] = [(a, b) for i in range(1, k) for a in by[i] for b in by[k - i]]
    return [t for k in by for t in by[k]]


def one(vals, default):
    assert len(set(vals)) <= 1, ('two rules disagree', vals)
    return vals[0] if vals else default


pair = lambda a, b: (a, b)
isn = lambda t: isinstance(t, tuple)


def g1(x, y):
    v = []
    if isn(x) and y == 0: v.append(x)
    if isn(x) and y == x[1]: v.append((x[0], 0))
    if isn(y) and y[1] == x: v.append(y[0])
    return one(v, 0)


def g2(x, w):
    v = []
    if isn(w) and isn(w[0]) and isn(w[0][1]) and w[0][1][0] == w[1] and w[0][1][1] == x: v.append(w[0][0])
    return one(v, 0)


def node(a, b): return tuple(sorted((a, b), key=repr))      # unordered: one canonical order


def g3(x, y):
    return y if x == 0 else x if y == 0 else node(x, y)


def f3(x, y):
    if x == 0: return y
    if y == 0: return x
    v = []
    for s, t in ((x, y), (y, x)):                            # s = t∘w
        if isn(s):
            if s[0] == t: v.append(s[1])
            if s[1] == t: v.append(s[0])
    return one(v, 0)


def ev(t, f, g, env):
    if t[0] == 'v': return env[t[1]]
    a, b = ev(t[1], f, g, env), ev(t[2], f, g, env)
    return f(a, b) if t[0] == 'f' else g(a, b)


def nv(law): return 1 + max(int(c) for c in repr(law) if c.isdigit())


def fails(law, f, g, dom):
    L, R = law
    for vals in itertools.product(dom, repeat=nv(law)):
        if ev(L, f, g, vals) != ev(R, f, g, vals): return vals
    return None


unordered = [0] + sorted({t for t in (lambda c: [c(t) for t in ordered(6, [1])])(
    lambda t: (lambda r: r(r, t))(lambda r, t: node(r(r, t[0]), r(r, t[1])) if isn(t) else t))}, key=repr)
absd = lambda x, y: abs(x - y)
add = lambda x, y: x + y
its = {it['id']: it for it in deep.items()}
MODELS = [
    ('407886234', 'ordered trees, email', pair, g1, ordered(4, [0, 1]), [0, 1]),
    ('461635251', 'ordered trees, email', pair, g2, ordered(4, [0, 1]), [0, 1]),
    ('471060994', 'unordered trees with 0, email', f3, g3, unordered, [0, 1]),
    ('471060994', 'ℕ: · = |x−y|, ∘ = +', absd, add, range(25), range(3)),
    ('407886234', 'ℕ: · = +, ∘ = |x−y|', add, absd, range(25), range(3)),
]
for pid, name, f, g, dom, pts in MODELS:
    dom = list(dom); mine = [it for k, it in sorted(its.items()) if k.startswith(pid + ':')]
    print(f'{pid}  {name}; laws on all tuples from {len(dom)} elements')
    for role in ('A', 'B'):
        law = TREES[mine[0][role]]
        bad = fails(law, f, g, dom)
        print(f'  law {role}: {"holds on " + str(len(dom) ** nv(law)) + " tuples" if bad is None else "FAILS at " + str(bad)}')
    for it in mine:
        w = fails(TREES[it['L']], f, g, pts)
        if w is None: print(f"  goal {it['L']}: not refuted on {list(pts)}"); continue
        L, R = TREES[it['L']]
        print(f"  goal {it['L']}: fails at {w}: {ev(L, f, g, w)} ≠ {ev(R, f, g, w)}")

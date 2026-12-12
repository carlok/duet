"""The two survivors, second look (12 Dec 2026): a relative and two classical models. For notes/settle.md.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/settle_models.py > notes/settle_models.out

Part 1 (E, Mace4): 55cb2c91, relabelled, is 1d0a5211 plus N: (z∘y)∘x = y∘x.
Part 2 (z3, linear real arithmetic): 1d0a5211 on the reals, x·y = x ∨ (−y) and x∘y = y ∨ (y − x)/2.
Part 3 (E, and all topologies on 1-4 points): 71fd2cc6 in interior algebras, x·y = □◊x ∧ □◊y and x∘y = ◊(x·y).
"""
import itertools
import re
import subprocess

import z3

from soup.data import tptp
from soup.named import parse
from soup.provers import PROVER_MB, _ladr, prove_e

A, B = 'x·(x∘y) = y∘x', '(x∘(y·z))∘z = z'
N = '(z∘y)∘x = y∘x'
K = '(y·x)∘x = x'                                   # 55cb2c91's x·(x∘y) = x      with x·y -> y∘x, x∘y -> y·x
M = 'y∘x = x·(x∘(z∘y))'                             # 55cb2c91's x·y = ((y·z)·x)∘x, the same relabelling
P1, P2, P3 = 'x·y = y·x', 'x∘(x·y) = y∘x', '(x∘y)·z = y·(z·x)'


def sides(s): return [parse(q) for q in s.split('=')]


def fol(s):
    l, r = (tptp(t) for t in sides(s))
    return f"![{','.join(sorted(set(re.findall(r'[A-Z][A-Za-z0-9]*', l + ' ' + r))))}]: ({l} = {r})"


def e(name, axioms, goal, secs=60):
    src = '\n'.join(f'fof(a{i},axiom,{a}).' for i, a in enumerate(axioms)) + f'\nfof(goal,conjecture,{goal}).\n'
    r = prove_e([], src, processed_limit=2_000_000, cpu_limit=secs)
    print(f"  {r['status']:8s} {name}" + (f" ({r['proof_steps']} steps)" if r['status'] == 'proved' else ''), flush=True)
    return r['status'] == 'proved'


print('Part 1')
for g, nm in ((K, 'K'), (M, 'M')): e(f'A, B, N |- {nm}: {g}', [fol(x) for x in (A, B, N)], fol(g))
for g, nm in ((A, 'A'), (B, 'B'), (N, 'N')): e(f'K, M |- {nm}: {g}', [fol(x) for x in (K, M)], fol(g))
lad = lambda s: '{} = {}.'.format(*map(_ladr, sides(s)))
m = subprocess.run(['mace4', '-n', '2', '-N', '5', '-t', '60', '-b', str(PROVER_MB)], capture_output=True, text=True,
                   input=f'formulas(assumptions).\n{lad(A)}\n{lad(B)}\nend_of_list.\nformulas(goals).\n{lad(N)}\nend_of_list.\n').stdout
k = re.search(r'interpretation\( (\d+),', m)
print(f'  Mace4: a model of A, B without N on {k.group(1) if k else "? (none on 2-5)"} elements')

print('Part 2')
x, y, z, w = z3.Reals('x y z w')


def ev(t, F, G):
    if t[0] == 'v': return (x, y, z, w)[t[1]]
    return (F if t[0] == 'f' else G)(ev(t[1], F, G), ev(t[2], F, G))


def holds(s, F, G):
    l, r = (ev(t, F, G) for t in sides(s))
    q = z3.Solver(); q.set('timeout', 60000); q.add(l != r)
    return {'unsat': 'holds for all reals', 'sat': 'FAILS'}.get(str(q.check()), 'unknown')


S, W10, W01 = '(x∘y)∘(y∘x) = y∘x', '(z∘(x∘y))∘(y∘x) = y∘x', '(x∘y)∘(z∘(y∘x)) = z∘(y∘x)'
for c in (z3.Q(1, 2), z3.Q(2, 3), z3.Q(3, 4), z3.Q(9, 10), z3.Q(1, 1), z3.Q(1, 3)):
    neg = lambda a, b: z3.If(a + b < 0, -a - b, z3.RealVal(0))           # the deficit of the constraint a + b >= 0
    G = lambda a, b, c=c: b + c * neg(a, b)                             # b moves by c times the deficit
    d = z3.simplify(c / (1 - c)) if str(z3.simplify(1 - c)) != '0' else z3.RealVal(0)
    F = lambda a, b, d=d: a + d * neg(a, b)
    print(f'  step c = {c}: ' + ', '.join(f'{nm} {holds(s, F, G)}' for nm, s in (('A', A), ('B', B), ('S', S), ('W10', W10), ('W01', W01))))
F = lambda a, b: z3.If(a >= -b, a, -b)
G = lambda a, b: z3.If(b >= (b - a) / 2, b, (b - a) / 2)
print('  x·y = max(x, -y), x∘y = max(y, (y-x)/2): ' + ', '.join(f'{nm} {holds(s, F, G)}' for nm, s in (('A', A), ('B', B), ('N', N))))

print('Part 3')
BA = ['![X,Y]: m(X,Y) = m(Y,X)', '![X,Y,Z]: m(X,m(Y,Z)) = m(m(X,Y),Z)', '![X]: m(X,X) = X', '![X]: n(n(X)) = X',
      '![X]: m(X,n(X)) = zero', '![X]: m(X,zero) = zero', '![X]: m(X,one) = X', 'n(zero) = one',
      '![X,Y]: ((m(X,n(Y)) = zero) <=> (m(X,Y) = X))',
      '![X]: m(b(X),X) = b(X)', '![X]: b(b(X)) = b(X)', '![X,Y]: b(m(X,Y)) = m(b(X),b(Y))', 'b(one) = one',
      '![X]: d(X) = n(b(n(X)))', '![X]: r(X) = b(d(X))', '![X,Y]: f(X,Y) = m(r(X),r(Y))', '![X,Y]: g(X,Y) = d(f(X,Y))']
LEM = [('◊ is monotone', '![X,Y]: (m(X,Y) = X => m(d(X),d(Y)) = d(X))'), ('□ is monotone', '![X,Y]: (m(X,Y) = X => m(b(X),b(Y)) = b(X))'),
       ('x ≤ ◊x', '![X]: m(X,d(X)) = X'), ('◊◊x = ◊x', '![X]: d(d(X)) = d(X)'), ('□◊□◊x = □◊x', '![X]: r(r(X)) = r(X)'),
       ('□◊(□◊x ∧ □◊y) = □◊x ∧ □◊y', '![X,Y]: r(f(X,Y)) = f(X,Y)'), ('□◊◊(x·y) = x·y', '![X,Y]: r(g(X,Y)) = f(X,Y)')]
SL = BA[:3]                                          # the meet semilattice alone; every other line below was proved above
DEF = ['![X,Y]: f(X,Y) = m(r(X),r(Y))', '![X,Y]: g(X,Y) = d(f(X,Y))']
R0, MONO = '![X]: r(r(X)) = r(X)', '![X,Y]: (m(X,Y) = X => m(r(X),r(Y)) = r(X))'
STEPS = [
    ('□◊ is monotone', [LEM[0][1], LEM[1][1], '![X]: r(X) = b(d(X))'], MONO),
    ('x·y is open', ['![X,Y]: b(m(X,Y)) = m(b(X),b(Y))', '![X]: b(b(X)) = b(X)', '![X]: r(X) = b(d(X))', DEF[0]], '![X,Y]: b(f(X,Y)) = f(X,Y)'),
    ('an open x is below □◊x', [LEM[1][1], LEM[2][1], '![X]: r(X) = b(d(X))'], '![X]: (b(X) = X => m(X,r(X)) = X)'),
    ('x·y ≤ □◊(x·y)', ['![X,Y]: b(f(X,Y)) = f(X,Y)', '![X]: (b(X) = X => m(X,r(X)) = X)'], '![X,Y]: m(f(X,Y),r(f(X,Y))) = f(X,Y)'),
    ('□◊(x·y) ≤ x·y', SL + [R0, MONO, DEF[0]], '![X,Y]: m(r(f(X,Y)),f(X,Y)) = r(f(X,Y))'),
    ('□◊(x·y) = x·y', SL + ['![X,Y]: m(f(X,Y),r(f(X,Y))) = f(X,Y)', '![X,Y]: m(r(f(X,Y)),f(X,Y)) = r(f(X,Y))'], LEM[5][1]),
    ('□◊◊(x·y) = x·y', [LEM[3][1], LEM[5][1], '![X]: r(X) = b(d(X))', DEF[1]], LEM[6][1]),
    ('law 1: x·y = y·x', SL + DEF, fol(P1)),
    ('law 2: x∘(x·y) = y∘x', SL + DEF + [LEM[5][1]], fol(P2)),
    ('law 3: (x∘y)·z = y·(z·x)', SL + DEF + [LEM[5][1], LEM[6][1]], fol(P3))]
ax = list(BA)
for nm, s in LEM[:5]:
    if e(f'interior algebra |- {nm}', ax, s, 120): ax.append(s)
for nm, a, s in STEPS: e(f'from the lines above |- {nm}', a, s, 60)


def topologies(n):
    full = (1 << n) - 1; subs = [s for s in range(1, full)]
    for k in range(1 << len(subs)):
        o = {0, full} | {s for i, s in enumerate(subs) if k >> i & 1}
        if all(a | b in o and a & b in o for a in o for b in o): yield o


def ops(o, n):
    full = (1 << n) - 1
    box = [max((u for u in o if u & ~s == 0), key=lambda u: bin(u).count('1')) for s in range(full + 1)]
    dia = [full & ~box[full & ~s] for s in range(full + 1)]
    f = [[box[dia[a]] & box[dia[b]] for b in range(full + 1)] for a in range(full + 1)]
    return f, [[dia[v] for v in row] for row in f]


def val(t, e_, f, g):
    if t[0] == 'v': return e_[t[1]]
    return (f if t[0] == 'f' else g)[val(t[1], e_, f, g)][val(t[2], e_, f, g)]


for n in (1, 2, 3, 4):
    tot = ok = nd = 0
    for o in topologies(n):
        f, g = ops(o, n); tot += 1; R = range(1 << n)
        ok += all(val(sides(s)[0], e_, f, g) == val(sides(s)[1], e_, f, g) for s in (P1, P2, P3) for e_ in itertools.product(R, repeat=3))
        nd += f != g
    print(f'  {n} points: {tot} topologies, laws hold in {ok}, · ≠ ∘ in {nd}')
o = {0, 1, 2, 3, 7}; f, g = ops(o, 3)
names = {0: '∅', 1: 'a', 2: 'b', 3: 'ab', 4: 'c', 5: 'ac', 6: 'bc', 7: 'abc'}
ess = lambda t: len({tuple(r) for r in t}) > 1 and len({tuple(c) for c in zip(*t)}) > 1
print(f"  witness: opens ∅, a, b, ab, abc (largest proper open set ab, so subdirectly irreducible): "
      f"a·a = {names[f[1][1]]}, a∘a = {names[g[1][1]]}; both essentially binary: {ess(f) and ess(g)}")


def monolith():
    """Congruences of the 8-element interior algebra of that space (∧, complement, □): the least one above equality."""
    box = [max((u for u in o if u & ~s == 0), key=lambda u: bin(u).count('1')) for s in range(8)]
    out = None
    for a, b in itertools.combinations(range(8), 2):
        p = list(range(8))
        def find(v):
            while p[v] != v: v = p[v]
            return v
        p[find(a)] = find(b); ch = True
        while ch:
            ch = False
            for u, v in itertools.combinations(range(8), 2):
                if find(u) != find(v): continue
                for s, t in [(7 & ~u, 7 & ~v), (box[u], box[v])] + [(u & w_, v & w_) for w_ in range(8)]:
                    if find(s) != find(t): p[find(s)] = find(t); ch = True
        rel = {(u, v) for u in range(8) for v in range(8) if u != v and find(u) == find(v)}
        out = rel if out is None else out & rel
    return out


mo = monolith()
print(f'  its congruences other than equality all identify: {sorted((names[u], names[v]) for u, v in mo if u < v)} (not empty: subdirectly irreducible)')

"""Survivors, post hoc (6 Dec 2026): statements true in every finite model and false in an infinite one.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/survivors_austin.py > notes/survivors_austin.out

For notes/survivors.md. f is ·, g is ∘, ld the left division of ∘.

Part 1 (E, 60 s per goal). Each finite-only proof has one step that needs finiteness: a map with a one-sided
inverse on a finite set has that inverse on both sides (or: a one-to-one map of a finite set into itself is onto).
That step is added as an axiom FIN, and E proves the goal from the laws plus FIN. FIN holds in every finite model
of the laws, and it is not a consequence of them.
  LQ   left quasigroup with L1: (x∘(u∘y))∘(y∘u) = y∘u. Goal x∘y = y. Lemmas first, then the goal with
       FIN: u∘p fixes q on the left only if p does (the rows map {p : p∘q = q} into itself, one-to-one).
  A-D  the pilot's four implications (CLAUDE.md, REPORT "T2"), goal x·x = x; refuted in general on 21 Nov by
       saturations with a convergence check.
Part 2 (z3, linear real arithmetic, no quantifiers): the model on the rationals
  x∘y = y if x + y >= 0, else (y − 3x)/4;   x·y = x if x + y >= 0, else −2x − 3y
satisfies A and B of 1d0a5211, ∘ has the left division x\\y = y if x + y >= 0, else 4y + 3x, and ∘ is not a
projection. Each identity is checked by asking for a counterexample to it.
"""
from concurrent.futures import ThreadPoolExecutor

import z3

from soup.provers import prove_e

LQ = ('![X,U,Y]: g(g(X,g(U,Y)),g(Y,U)) = g(Y,U)', '![X,Y]: g(X,ld(X,Y)) = Y', '![X,Y]: ld(X,g(X,Y)) = Y')
A = ('![X]: f(X,g(X,X)) = X', '![X,Y]: g(X,g(X,Y)) = Y', '![X,Y]: f(g(g(X,Y),X),Y) = X')
B = ('![X,Y]: f(f(X,Y),Y) = X', '![X]: g(f(X,X),X) = X', '![X,Y]: g(X,f(Y,f(X,Y))) = Y')
C = ('![X]: f(X,f(X,X)) = X', '![X,Y]: f(f(X,Y),Y) = X', '![X,Y]: f(g(X,Y),g(Y,X)) = Y')
D = ('![X]: f(X,g(X,X)) = X', '![X,Y]: f(g(X,Y),X) = Y', '![X,Y]: f(X,g(g(Y,Y),X)) = X')
IDEM = '![X]: f(X,X) = X'
JOBS = [
    ('LQ |- (u∘y)∘(y∘u) = y∘u', LQ, '![U,Y]: g(g(U,Y),g(Y,U)) = g(Y,U)'),
    ('LQ |- p∘q = q gives q∘p = p', LQ, '![P,Q]: (g(P,Q) = Q => g(Q,P) = P)'),
    ('LQ |- p∘q = q gives (x∘p)∘q = q', LQ, '![P,Q,X]: (g(P,Q) = Q => g(g(X,P),Q) = Q)'),
    ('LQ |- ((y\\q)∘y)∘q = q', LQ, '![Y,Q]: g(g(ld(Y,Q),Y),Q) = Q'),
    ('LQ + FIN |- x∘y = y', LQ + ('![U,P,Q]: (g(g(U,P),Q) = Q => g(P,Q) = Q)',), '![X,Y]: g(X,Y) = Y'),
    ('LQ |- x∘y = y (no FIN; not a theorem, by Part 2)', LQ, '![X,Y]: g(X,Y) = Y'),
    ('A + FIN |- x·x = x', A + ('![W,Y]: g(g(f(W,Y),Y),f(W,Y)) = W',), IDEM),
    ('B + FIN |- x·x = x', B + ('![X,W]: f(g(X,W),f(X,g(X,W))) = W',), IDEM),
    ('C + FIN |- x·x = x', C + ('![A,B,C,D]: ((f(B,A) = f(D,C) & f(A,B) = f(C,D)) => (A = C & B = D))',), IDEM),
    ('D + FIN |- x·x = x', D + ('![X,W]: g(X,f(W,X)) = W',), IDEM),
]


def run(job):
    name, axioms, goal = job
    src = ''.join(f'fof(a{k},axiom,{a}).\n' for k, a in enumerate(axioms)) + f'fof(goal,conjecture,{goal}).\n'
    r = prove_e([], src, processed_limit=1_000_000, cpu_limit=60)
    return name, r['status'], r.get('proof_steps')


print('Part 1: E')
with ThreadPoolExecutor(1) as ex:
    for name, st, steps in ex.map(run, JOBS):
        print(f'{st:18s} {name}' + (f'  ({steps} steps)' if steps else ''), flush=True)

x, y, z, u = z3.Reals('x y z u')


def circ(a, b): return z3.If(a + b >= 0, b, (b - 3 * a) / 4)
def dot(a, b): return z3.If(a + b >= 0, a, -2 * a - 3 * b)
def ld(a, b): return z3.If(a + b >= 0, b, 4 * b + 3 * a)


CHECKS = [
    ('A: x·(x∘y) = y∘x', dot(x, circ(x, y)) == circ(y, x)),
    ('B: (x∘(y·z))∘z = z', circ(circ(x, dot(y, z)), z) == z),
    ('x∘(x\\y) = y', circ(x, ld(x, y)) == y),
    ('x\\(x∘y) = y', ld(x, circ(x, y)) == y),
    ('L1: (x∘(u∘y))∘(y∘u) = y∘u', circ(circ(x, circ(u, y)), circ(y, u)) == circ(y, u)),
    ('x·y = (x\\y)∘x', dot(x, y) == circ(ld(x, y), x)),
    ('x∘y >= y', circ(x, y) >= y),
]
print('\nPart 2: z3, the model on the rationals')
for name, claim in CHECKS:
    s = z3.Solver(); s.set('timeout', 60000); s.add(z3.Not(claim))
    r = s.check()
    print(f"{'holds for all reals' if r == z3.unsat else 'NOT shown: ' + str(r):22s} {name}")
print('(-1)∘0 =', z3.simplify(circ(z3.RealVal(-1), z3.RealVal(0))), ' (-1)·0 =', z3.simplify(dot(z3.RealVal(-1), z3.RealVal(0))))

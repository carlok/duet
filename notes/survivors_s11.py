"""Survivors, post hoc (6 Dec 2026): S11's three claims hold in every finite model. For notes/survivors.md.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/survivors_s11.py > notes/survivors_s11.out

S11 (f5321de4, prompts/survivors.md): six laws; claims x·x = x, x∘x = x, x·x = x∘x; refuted on the integers
(· = max and ∘ = min off the diagonal, x·x = x + 1, x∘x = x − 1). f is ·, g is ∘, p(x) = x·x, q(x) = x∘x.
Laws 3 and 4 make p and q inverse to each other. The proof: for every k >= 1,
    P_k: z·p^k(z) = p^k(z) and p^k(z)·z = p^k(z);     Q_k: z∘q^k(z) = q^k(z) and q^k(z)∘z = q^k(z).
E proves P_1 and Q_1 from the laws, and the step from k − 1 to k with k1 = p^(k−1) and h1 = q^(k−1) as new function
symbols (inverse to each other, commuting with p and q). In a finite model p^m is the identity for some m >= 1,
and P_m then reads z·z = z. So x·x = x, and x∘x = x since q is the inverse of p.
"""
from concurrent.futures import ThreadPoolExecutor

from soup.provers import prove_e

S11 = ('![X,Y]: f(X,g(g(X,X),Y)) = X', '![X,Y]: g(X,f(f(X,X),Y)) = X', '![X]: f(g(X,X),g(X,X)) = X',
       '![X]: g(f(X,X),f(X,X)) = X', '![X,Y]: f(g(X,g(Y,Y)),Y) = Y', '![X,Y]: g(f(X,f(Y,Y)),Y) = Y')
HYP = ('![Z]: g(Z,h1(Z)) = h1(Z)', '![Z]: g(h1(Z),Z) = h1(Z)', '![Z]: f(Z,k1(Z)) = k1(Z)', '![Z]: f(k1(Z),Z) = k1(Z)',
       '![Z]: h1(k1(Z)) = Z', '![Z]: k1(h1(Z)) = Z',
       '![Z]: h1(g(Z,Z)) = g(h1(Z),h1(Z))', '![Z]: h1(f(Z,Z)) = f(h1(Z),h1(Z))',
       '![Z]: k1(g(Z,Z)) = g(k1(Z),k1(Z))', '![Z]: k1(f(Z,Z)) = f(k1(Z),k1(Z))')
JOBS = [
    ('S11 |- p(q(x)) = x and q(p(x)) = x', S11, '![X]: (f(g(X,X),g(X,X)) = X & g(f(X,X),f(X,X)) = X)'),
    ('S11 |- P_1: z·p(z) = p(z)', S11, '![Z]: f(Z,f(Z,Z)) = f(Z,Z)'),
    ('S11 |- P_1: p(z)·z = p(z)', S11, '![Z]: f(f(Z,Z),Z) = f(Z,Z)'),
    ('S11 |- Q_1: z∘q(z) = q(z)', S11, '![Z]: g(Z,g(Z,Z)) = g(Z,Z)'),
    ('S11 |- Q_1: q(z)∘z = q(z)', S11, '![Z]: g(g(Z,Z),Z) = g(Z,Z)'),
    ('S11 + P_(k-1), Q_(k-1) |- P_k: z·p^k(z) = p^k(z)', S11 + HYP, '![Z]: f(Z,f(k1(Z),k1(Z))) = f(k1(Z),k1(Z))'),
    ('S11 + P_(k-1), Q_(k-1) |- P_k: p^k(z)·z = p^k(z)', S11 + HYP, '![Z]: f(f(k1(Z),k1(Z)),Z) = f(k1(Z),k1(Z))'),
    ('S11 + P_(k-1), Q_(k-1) |- Q_k: z∘q^k(z) = q^k(z)', S11 + HYP, '![Z]: g(Z,g(h1(Z),h1(Z))) = g(h1(Z),h1(Z))'),
    ('S11 + P_(k-1), Q_(k-1) |- Q_k: q^k(z)∘z = q^k(z)', S11 + HYP, '![Z]: g(g(h1(Z),h1(Z)),Z) = g(h1(Z),h1(Z))'),
    ('S11 |- x·x = x (not a theorem: the model on the integers)', S11, '![X]: f(X,X) = X'),
]


def run(job):
    name, axioms, goal = job
    src = ''.join(f'fof(a{k},axiom,{a}).\n' for k, a in enumerate(axioms)) + f'fof(goal,conjecture,{goal}).\n'
    r = prove_e([], src, processed_limit=1_000_000, cpu_limit=60)
    return name, r['status'], r.get('proof_steps')


with ThreadPoolExecutor(3) as ex:
    for name, st, steps in ex.map(run, JOBS):
        print(f'{st:18s} {name}' + (f'  ({steps} steps)' if steps else ''), flush=True)

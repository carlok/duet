"""Ledger row 25, second class: 1d0a5211 in Jónsson–Tarski algebras, by E directly (12 Dec 2026; see notes/settle.md).

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/settle_ledger.py > notes/settle_ledger.out

The terms are row 19's (55cb2c91) carried through x·y → y∘x, x∘y → y·x. c is the pairing, p and q its projections.
"""
from soup.provers import prove_e

JT = ['![X,Y]: p(c(X,Y)) = X', '![X,Y]: q(c(X,Y)) = Y', '![X]: c(p(X),q(X)) = X']
TM = ['![X,Y]: f(X,Y) = c(c(q(Y),q(p(X))),p(p(Y)))', '![X,Y]: g(X,Y) = c(p(Y),p(p(X)))']
for nm, g in (('law A', '![X,Y]: f(X,g(X,Y)) = g(Y,X)'), ('law B', '![X,Y,Z]: g(g(X,f(Y,Z)),Z) = Z')):
    src = '\n'.join(f'fof(a{i},axiom,{a}).' for i, a in enumerate(JT + TM)) + f'\nfof(goal,conjecture,{g}).\n'
    r = prove_e([], src, processed_limit=1_000_000, cpu_limit=60); print(nm, r['status'], r.get('proof_steps'))
for nm, hyp in (('x·y = x∘y', '![X,Y]: f(X,Y) = g(X,Y)'), ('· ignores x', '![X,Y,Z]: f(X,Z) = f(Y,Z)'), ('· ignores y', '![X,Y,Z]: f(X,Y) = f(X,Z)'),
                ('∘ ignores x', '![X,Y,Z]: g(X,Z) = g(Y,Z)'), ('∘ ignores y', '![X,Y,Z]: g(X,Y) = g(X,Z)')):
    src = '\n'.join(f'fof(a{i},axiom,{a}).' for i, a in enumerate(JT + TM + [hyp])) + '\nfof(goal,conjecture,![X,Y]: X = Y).\n'
    r = prove_e([], src, processed_limit=1_000_000, cpu_limit=60); print(f'if {nm}, then one element:', r['status'], r.get('proof_steps'))

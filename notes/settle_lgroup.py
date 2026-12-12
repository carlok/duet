"""The two survivors, second look (12 Dec 2026): 1d0a5211 in abelian l-groups with halves, and where S, W10, W01 live.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/settle_lgroup.py > notes/settle_lgroup.out

For notes/settle.md. p is +, i is −, j is ∨, m is ∧, h is half. x·y = x ∨ (−y), x∘y = y ∨ (y − x)/2. E, with a chain of
lemmas: each line uses only axioms and earlier lines. One standard theorem is taken as an axiom: the lattice of an
l-group is distributive.
"""
from soup.provers import prove_e

print('Part 1: abelian l-groups with halves (E)')
LG = ['![X,Y]: p(X,Y) = p(Y,X)', '![X,Y,Z]: p(X,p(Y,Z)) = p(p(X,Y),Z)', '![X]: p(X,zero) = X', '![X]: p(X,i(X)) = zero',
      '![X,Y]: j(X,Y) = j(Y,X)', '![X,Y,Z]: j(X,j(Y,Z)) = j(j(X,Y),Z)', '![X]: j(X,X) = X', '![X,Y,Z]: p(X,j(Y,Z)) = j(p(X,Y),p(X,Z))',
      '![X]: p(h(X),h(X)) = X', '![X,Y]: h(p(X,Y)) = p(h(X),h(Y))', '![X,Y]: h(j(X,Y)) = j(h(X),h(Y))', '![X]: h(i(X)) = i(h(X))']
TM = ['![X,Y]: f(X,Y) = j(X,i(Y))', '![X,Y]: g(X,Y) = j(Y,h(p(Y,i(X))))']


def e(nm, ax, goal, secs=120):
    src = '\n'.join(f'fof(a{i},axiom,{a}).' for i, a in enumerate(ax)) + f'\nfof(goal,conjecture,{goal}).\n'
    r = prove_e([], src, processed_limit=3_000_000, cpu_limit=secs)
    print(f"  {r['status']:8s} {nm}" + (f" ({r['proof_steps']} steps)" if r['status'] == 'proved' else ''), flush=True)
    return r['status'] == 'proved'


keep = list(LG)
for nm, s in [('translation keeps ≤', '![X,Y,Z]: (j(X,Y) = Y => j(p(Z,X),p(Z,Y)) = p(Z,Y))'),
              ('− reverses ≤', '![X,Y]: (j(X,Y) = Y => j(i(Y),i(X)) = i(X))'),
              ('−−x = x', '![X]: i(i(X)) = X'),
              ('if −z ≤ w then (z − w)/2 ≤ z', '![Z,W]: (j(i(Z),W) = W => j(h(p(Z,i(W))),Z) = Z)'),
              ('z ∨ −z-free form of K: −z ≤ w gives w∘z = z', '![Z,W]: (j(i(Z),W) = W => j(Z,h(p(Z,i(W)))) = Z)')]:
    if e(nm, keep, s): keep.append(s)
e('law B', keep[-1:] + LG[4:7] + TM, '![X,Y,Z]: g(g(X,f(Y,Z)),Z) = Z')
MT = '![X,Y]: m(X,Y) = i(j(i(X),i(Y)))'
base = keep + [MT]
DIST = '![X,Y,Z]: j(X,m(Y,Z)) = m(j(X,Y),j(X,Z))'
if not e('the lattice of an abelian l-group is distributive', base, DIST, 60):
    print('           (a standard theorem of l-groups; taken as an axiom below)')
MID = '![X,Y]: j(h(p(X,Y)),j(X,Y)) = j(X,Y)'
e('(x + y)/2 ≤ x ∨ y', LG, MID, 300)
NEG = '![X,Y]: i(j(Y,h(p(Y,i(X))))) = m(i(Y),h(p(X,i(Y))))'
e('−(y ∨ (y − x)/2) = −y ∧ (x − y)/2', LG + ['![X]: i(i(X)) = X', MT], NEG, 300)
MLE = '![X,Y]: (j(X,Y) = Y => m(X,Y) = X)'
e('x ≤ y gives x ∧ y = x', base, MLE, 120)
MCOM, GEN = '![X,Y]: m(X,Y) = m(Y,X)', '![X,U,W]: (j(W,j(X,U)) = j(X,U) => j(X,m(U,W)) = j(X,W))'
e('∧ is commutative', [LG[4], MT], MCOM)
e('w ≤ x ∨ u gives x ∨ (u ∧ w) = x ∨ w', LG[4:7] + [MLE, DIST, MCOM], GEN, 120)
e('x ∨ (−y ∧ (x − y)/2) = x ∨ (x − y)/2', [GEN, MID], '![X,Y]: j(X,m(i(Y),h(p(X,i(Y))))) = j(X,h(p(X,i(Y))))')
e('law A', TM + [NEG, '![X,Y]: j(X,m(i(Y),h(p(X,i(Y))))) = j(X,h(p(X,i(Y))))'], '![X,Y]: f(X,g(X,Y)) = g(Y,X)')

print('Part 2: where the three laws already live (E)')
S_, W1, W0 = '![X,Y]: g(g(X,Y),g(Y,X)) = g(Y,X)', '![X,Y,Z]: g(g(Z,g(X,Y)),g(Y,X)) = g(Y,X)', '![X,Y,Z]: g(g(X,Y),g(Z,g(Y,X))) = g(Z,g(Y,X))'
HIL = ['![X]: g(X,X) = one', '![X]: g(one,X) = X', '![X,Y,Z]: g(X,g(Y,Z)) = g(g(X,Y),g(X,Z))', '![X,Y]: g(g(X,Y),g(g(Y,X),X)) = g(g(Y,X),g(g(X,Y),Y))']
CBCK = ['![X]: s(X,X) = zero', '![X]: s(X,zero) = X', '![X,Y,Z]: s(s(X,Y),Z) = s(s(X,Z),Y)', '![X,Y]: s(X,s(X,Y)) = s(Y,s(Y,X))', '![X,Y]: g(X,Y) = s(Y,X)']
for nm, ax in (('Hilbert algebras, x∘y = x → y', HIL), ('commutative BCK-algebras with S, x∘y = y ⊖ x', CBCK + [S_])):
    for k, q in (('S', S_), ('W10', W1), ('W01', W0)): e(f'{nm} |- {k}', ax, q)

"""The two survivors, second look (12 Dec 2026): 1d0a5211 in abelian l-groups with halves, and where S, W10, W01 live.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/settle_lgroup.py > notes/settle_lgroup.out

For notes/settle.md. p is +, i is −, j is ∨, m is ∧, h is half. x·y = x ∨ (−y), x∘y = y ∨ (y − x)/2. E, with a chain of
lemmas: each line uses only axioms and earlier lines, so A and B are proved from the axioms of the class (LG below).
"""
from soup.provers import prove_e

print('Part 1: abelian l-groups with halves (E)')
LG = ['![X,Y]: p(X,Y) = p(Y,X)', '![X,Y,Z]: p(X,p(Y,Z)) = p(p(X,Y),Z)', '![X]: p(X,zero) = X', '![X]: p(X,i(X)) = zero',
      '![X,Y]: j(X,Y) = j(Y,X)', '![X,Y,Z]: j(X,j(Y,Z)) = j(j(X,Y),Z)', '![X]: j(X,X) = X', '![X,Y,Z]: p(X,j(Y,Z)) = j(p(X,Y),p(X,Z))',
      '![X]: p(h(X),h(X)) = X', '![X,Y]: h(p(X,Y)) = p(h(X),h(Y))', '![X,Y]: h(j(X,Y)) = j(h(X),h(Y))', '![X]: h(i(X)) = i(h(X))']
TM = ['![X,Y]: f(X,Y) = j(X,i(Y))', '![X,Y]: g(X,Y) = j(Y,h(p(Y,i(X))))']


FAILED = []


def e(nm, ax, goal, secs=120):
    src = '\n'.join(f'fof(a{i},axiom,{a}).' for i, a in enumerate(ax)) + f'\nfof(goal,conjecture,{goal}).\n'
    r = prove_e([], src, processed_limit=3_000_000, cpu_limit=secs)
    print(f"  {r['status']:8s} {nm}" + (f" ({r['proof_steps']} steps)" if r['status'] == 'proved' else ''), flush=True)
    if r['status'] != 'proved': FAILED.append(nm)
    return r['status'] == 'proved'


keep = list(LG)
for nm, s in [('translation keeps ≤', '![X,Y,Z]: (j(X,Y) = Y => j(p(Z,X),p(Z,Y)) = p(Z,Y))'),
              ('− reverses ≤', '![X,Y]: (j(X,Y) = Y => j(i(Y),i(X)) = i(X))'),
              ('−−x = x', '![X]: i(i(X)) = X'),
              ('if −z ≤ w then (z − w)/2 ≤ z', '![Z,W]: (j(i(Z),W) = W => j(h(p(Z,i(W))),Z) = Z)'),
              ('−z ≤ w gives w∘z = z', '![Z,W]: (j(i(Z),W) = W => j(Z,h(p(Z,i(W)))) = Z)')]:
    if e(nm, keep, s): keep.append(s)
e('law B', keep[-1:] + LG[4:7] + TM, '![X,Y,Z]: g(g(X,f(Y,Z)),Z) = Z')
MT = '![X,Y]: m(X,Y) = i(j(i(X),i(Y)))'
base = keep + [MT]
# distributivity: u = (x ∨ y) ∧ (x ∨ z), b = y ∧ z, w = (x − b) ∨ 0; u ≤ y + w and u ≤ z + w, so u ≤ b + w = x ∨ b
MCOM, MLE = '![X,Y]: m(X,Y) = m(Y,X)', '![X,Y]: (j(X,Y) = Y => m(X,Y) = X)'
GRP, TR, NN = LG[:4], keep[len(LG)], '![X]: i(i(X)) = X'
DIST = '![X,Y,Z]: j(X,m(Y,Z)) = m(j(X,Y),j(X,Z))'
e('∧ is commutative', [LG[4], MT], MCOM)
LOW = '![X,Y]: j(m(X,Y),X) = X'
e('a ≤ a ∨ b', LG[4:7], '![X,Y]: j(X,j(X,Y)) = j(X,Y)')
REV = keep[len(LG) + 1]
e('y ∧ z ≤ y', ['![X,Y]: j(X,j(X,Y)) = j(X,Y)', REV, MT, NN], LOW)
GLB = '![U,X,Y]: ((j(U,X) = X & j(U,Y) = Y) => j(U,m(X,Y)) = m(X,Y))'
REV = keep[len(LG) + 1]
e('∧ is the greatest lower bound', LG[4:7] + [MT, NN, REV], GLB)
SH = '![X,Y]: j(X,Y) = p(Y,j(p(X,i(Y)),zero))'
e('x ∨ y = y + ((x − y) ∨ 0)', GRP + [LG[4], LG[7]], SH)
MON = '![X,Y,Z]: (j(X,Y) = Y => j(j(X,Z),j(Y,Z)) = j(Y,Z))'
e('x ≤ y gives x ∨ z ≤ y ∨ z', LG[4:7], MON)
TRS = '![X,Y,Z]: ((j(X,Y) = Y & j(Y,Z) = Z) => j(X,Z) = Z)'
e('≤ is transitive', LG[4:7], TRS)
UP = '![X,Y,B]: (j(B,Y) = Y => j(j(p(X,i(Y)),zero),j(p(X,i(B)),zero)) = j(p(X,i(B)),zero))'
e('b ≤ y gives (x − y) ∨ 0 ≤ (x − b) ∨ 0', [TR, REV, MON], UP)
D1 = '![X,Y,B]: (j(B,Y) = Y => j(j(X,Y),p(Y,j(p(X,i(B)),zero))) = p(Y,j(p(X,i(B)),zero)))'
e('b ≤ y gives x ∨ y ≤ y + ((x − b) ∨ 0)', [UP, TR, SH], D1)
SUB = '![U,Y,W]: (j(U,p(Y,W)) = p(Y,W) <=> j(p(U,i(W)),Y) = Y)'
e('u ≤ y + w if and only if u − w ≤ y', GRP + [TR], SUB)
D2 = '![U,Y,Z,W]: ((j(U,p(Y,W)) = p(Y,W) & j(U,p(Z,W)) = p(Z,W)) => j(U,p(m(Y,Z),W)) = p(m(Y,Z),W))'
e('u ≤ y + w and u ≤ z + w give u ≤ (y ∧ z) + w', [SUB, GLB], D2)
D3 = '![X,Y,Z]: j(m(j(X,Y),j(X,Z)),p(Y,j(p(X,i(m(Y,Z))),zero))) = p(Y,j(p(X,i(m(Y,Z))),zero))'
e('(x ∨ y) ∧ (x ∨ z) ≤ y + ((x − (y ∧ z)) ∨ 0)', [LOW, D1, TRS], D3)
D4 = '![X,Y,Z]: j(m(j(X,Y),j(X,Z)),j(X,m(Y,Z))) = j(X,m(Y,Z))'
e('(x ∨ y) ∧ (x ∨ z) ≤ x ∨ (y ∧ z)', [D3, D2, SH, MCOM], D4)
D5 = '![X,Y,Z]: j(j(X,m(Y,Z)),m(j(X,Y),j(X,Z))) = m(j(X,Y),j(X,Z))'
e('x ∨ (y ∧ z) ≤ (x ∨ y) ∧ (x ∨ z)', LG[4:7] + [LOW, MCOM, GLB], D5)
e('the lattice is distributive', [D4, D5, LG[4]], DIST)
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
print('not proved:', FAILED or 'none')

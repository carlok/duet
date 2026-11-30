"""Blind12, SI check for t4 and t6 (preregistered rule: the terms must be non-degenerate on a subdirectly irreducible
member of the named class). Same congruence code as blind12_si_t1-t3.out.

    podman run --rm -i -v "$PWD/work:/data:ro" soup:fn python3 - < notes/blind12_si_t4_t6.py
"""
import json
import numpy as np
from soup.core import law_vector, is_nondeg
from soup.provers import prove_e

st = json.load(open('/data/check/blind12_set.json'))['studies']


def partitions(n):
    def rec(i, blocks):
        if i == n: yield [list(b) for b in blocks]; return
        for b in blocks: b.append(i); yield from rec(i + 1, blocks); b.pop()
        blocks.append([i]); yield from rec(i + 1, blocks); blocks.pop()
    yield from rec(0, [])


def congruences(n, ops):
    out = []
    for P in partitions(n):
        lab = [0] * n
        for k, b in enumerate(P):
            for e in b: lab[e] = k
        ok = True
        for ar, T in ops:
            if ar == 1:
                ok &= all(lab[T[a]] == lab[T[b]] for a in range(n) for b in range(n) if lab[a] == lab[b])
            else:
                ok &= all(lab[T[a][c]] == lab[T[b][d]] for a in range(n) for b in range(n) if lab[a] == lab[b]
                          for c in range(n) for d in range(n) if lab[c] == lab[d])
            if not ok: break
        if ok: out.append(tuple(lab))
    return out


def si(n, ops):
    C = congruences(n, ops)
    nontriv = [c for c in C if len(set(c)) < n]
    pairs = lambda c: {(a, b) for a in range(n) for b in range(n) if c[a] == c[b] and a != b}
    meet = set.intersection(*[pairs(c) for c in nontriv]) if nontriv else set()
    return len(C), bool(meet)


def report(name, s, F, G, n, ops):
    v = np.asarray(law_vector(np.array(F, np.int8), np.array(G, np.int8), n))
    v = np.unpackbits(v).astype(bool) if v.dtype == np.uint8 else v.astype(bool)
    ncong, is_si = si(n, ops)
    print(f'{name} ({s}, {st[s]["key"][:8]}): laws hold {[bool(v[i]) for i in st[s]["shown"]]}; '
          f'non-degenerate {bool(is_nondeg(np.array(F, np.int8), np.array(G, np.int8), n))}; '
          f'congruences {ncong}, subdirectly irreducible {is_si}')
    print('   * =', F, ' # =', G)


# t4: the 3-element pseudocomplemented semilattice 0 < a < 1 (0, 1, 2); m = min, c(0) = 2, c(else) = 0;
# x # y = y ∧ x*, x * y = (y ∧ x*)**. Signature (m, c, 0); the constant needs nothing.
m = [[min(a, b) for b in range(3)] for a in range(3)]; c = [2, 0, 0]
hsh = [[m[y][c[x]] for y in range(3)] for x in range(3)]
star = [[c[c[hsh[x][y]]] for y in range(3)] for x in range(3)]
report('t4, p-semilattice 3-chain', 't4', star, hsh, 3, [(2, m), (1, c)])

# t6: Jonsson-Tarski algebras have no finite member with more than one element (A ≅ A×A), so no finite SI member.
# Instead: each degeneracy of the terms, added to the JT axioms, forces A = B. Then the terms are non-degenerate on
# every non-trivial JT algebra, and a non-trivial JT algebra has a non-trivial SI quotient (Birkhoff 1944; JT is a
# variety), which is again a JT algebra.
JT = ['fof(jt1,axiom,![A1,A2]: p1(w(A1,A2)) = A1).',
      'fof(jt2,axiom,![A1,A2]: p2(w(A1,A2)) = A2).',
      'fof(jt3,axiom,![A]: w(p1(A),p2(A)) = A).',
      'fof(ds,axiom,![X,Y]: s(X,Y) = w(w(p2(X),p2(p1(Y))),p1(p1(X)))).',
      'fof(dh,axiom,![X,Y]: h(X,Y) = w(p1(X),p1(p1(Y)))).']
DEG = {'# ignores x': '![X,X2,Y]: h(X,Y) = h(X2,Y)', '# ignores y': '![X,Y,Y2]: h(X,Y) = h(X,Y2)',
       '* ignores x': '![X,X2,Y]: s(X,Y) = s(X2,Y)', '* ignores y': '![X,Y,Y2]: s(X,Y) = s(X,Y2)',
       '* = #': '![X,Y]: s(X,Y) = h(X,Y)'}
key = st['t6']['key'][:8]
for name, d in DEG.items():
    prob = '\n'.join(JT + [f'fof(deg,axiom,{d}).', 'fof(triv,conjecture,![A,B]: A = B).']) + '\n'
    print(f't6 ({key}), JT + ({name}) proves A = B: {prove_e([], prob, processed_limit=10_000_000, cpu_limit=60)["status"]}')
# sanity: without a degeneracy, JT does not prove A = B
prob = '\n'.join(JT + ['fof(triv,conjecture,![A,B]: A = B).']) + '\n'
print(f't6 ({key}), JT alone proves A = B (expected: not proved): {prove_e([], prob, processed_limit=10_000_000, cpu_limit=60)["status"]}')

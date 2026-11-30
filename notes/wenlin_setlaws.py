"""Wenlin Zhang's set-law observations (email of 30 Nov 2026, the reply to our question on the laws each theory lacks
against its set model), checked by machine. Post hoc; nothing here enters the search.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" soup python3 - < notes/wenlin_setlaws.py \
        > notes/wenlin_setlaws.out

A = · and B = ∘, as in the paper's Table 2. The set models (docs/candidates.md): (x∖y, y∖x) for bc43fd42, d0e963d9,
d14ced44; (y∖x, ∩) for 1f430506, 1238c063; (△, ∪) for 3818b88f, de0c0cf3.
1. The three difference candidates share x·(y·z) = x·(z∘y): A(y,z) and B(z,y) index the same column of A. With the
   overlap law x·(x·y) = y·(y·x) (on sets u∖(u∖v) = v∖(v∖u)) distinct elements index distinct columns, because every
   square is a right identity of ·; so the theory then proves x∘y = y·x. Not automatic: on {0,1,2}, A(x,y) = x for
   y = 0 and 0 otherwise, B(x,y) = 1 for x = 0, y != 0 and 0 otherwise satisfies all three, with B(0,2) = 1, A(2,0) = 2.
2. The reversed-difference/intersection pair proves neither idempotence nor associativity of ∘.
3. The selector pair proves neither associativity of · nor commutativity of ∘.
Proofs: E (soup.provers.prove_e). Non-implications: Mace4 countermodels (soup.provers.mace4), each re-checked with
law_vector. The set models are checked as positive controls.
"""
import json

import numpy as np

from soup.core import law_vector
from soup.named import law_index
from soup.provers import mace4, prove_e

L = lambda s: law_index(s.replace(' ', ''))
cands = json.load(open('/data/check/candidates.json'))
T = lambda k: sorted(next(c for c in cands if c['key'].startswith(k))['T'])
R = range(4)
SETS = {'diff': (lambda x, y: x & ~y & 3, lambda x, y: y & ~x & 3),          # subsets of {0, 1} as bitmasks
        'rdiff-cap': (lambda x, y: y & ~x & 3, lambda x, y: x & y),
        'symdiff-cup': (lambda x, y: x ^ y, lambda x, y: x | y)}
table = lambda f: np.array([[f(x, y) for y in R] for x in R], np.int64)


def setmodel(name):
    a, b = SETS[name]; return table(a), table(b)


def refute(t, goal, label):
    r = mace4(t, goal, 2, 8, 300)
    if r['size'] is None:
        return f"{label}: no countermodel on 2-8 elements ({r['reason']}, searched to {r['searched_to']})"
    F, G = (np.array(x, np.int64) for x in r['tables'])
    lv = law_vector(F, G, r['size'])
    ok = bool(lv[t].all()) and not bool(lv[goal])
    return f"{label}: countermodel on {r['size']} elements (re-checked: T holds {bool(lv[t].all())}, law fails {not lv[goal]})" \
           + ('' if ok else '  <-- RE-CHECK FAILED')


overlap, transp, sqright = L('x·(x·y) = y·(y·x)'), L('x∘y = y·x'), L('x·(y·y) = x')
print('1. bc43fd42, d0e963d9, d14ced44 (set model: x∖y, y∖x)')
A = np.array([[x if y == 0 else 0 for y in range(3)] for x in range(3)], np.int64)
B = np.array([[1 if (x == 0 and y != 0) else 0 for y in range(3)] for x in range(3)], np.int64)
Fs, Gs = setmodel('diff'); ls = law_vector(Fs, Gs, 4)
print(f"   set model (positive control): overlap {bool(ls[overlap])}, x∘y = y·x {bool(ls[transp])}")
for k in ('bc43fd42', 'd0e963d9', 'd14ced44'):
    t = T(k)
    print(f"   {k}: set model satisfies T {bool(ls[t].all())}")
    print(f"     E: T proves x·(y·y) = x: {prove_e(t, sqright, cpu_limit=60)['status']}; "
          f"T + overlap proves x∘y = y·x: {prove_e(t + [overlap], transp, cpu_limit=120)['status']}")
    lv = law_vector(A, B, 3)
    print(f"     her 3-element model: T holds {bool(lv[t].all())}; x∘y = y·x {bool(lv[transp])}; overlap "
          f"{bool(lv[overlap])}; B(0,2) = {B[0, 2]}, A(2,0) = {A[2, 0]}")
    print('     ' + refute(t, transp, 'T alone and x∘y = y·x (Mace4)'))

for name, keys, goals in (('2. 1f430506, 1238c063 (set model: y∖x, ∩)', ('1f430506', '1238c063'),
                           (('∘ idempotent', 'x∘x = x'), ('∘ associative', '(x∘y)∘z = x∘(y∘z)'))),
                          ('3. 3818b88f, de0c0cf3 (set model: △, ∪)', ('3818b88f', 'de0c0cf3'),
                           (('· associative', '(x·y)·z = x·(y·z)'), ('∘ commutative', 'x∘y = y∘x')))):
    print(name)
    Fs, Gs = setmodel('rdiff-cap' if '1f43' in name else 'symdiff-cup'); ls = law_vector(Fs, Gs, 4)
    for k in keys:
        t = T(k)
        print(f"   {k}: set model satisfies T {bool(ls[t].all())}")
        for label, g in goals:
            gi = L(g)
            print(f"     set model satisfies {label}: {bool(ls[gi])}; E on T: "
                  f"{prove_e(t, gi, cpu_limit=60)['status']}; " + refute(t, gi, label))

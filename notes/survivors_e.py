"""Survivors, post hoc (6 Dec 2026): E proofs behind notes/survivors.md.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/survivors_e.py > notes/survivors_e.out

f is ·, g is ∘. Each line: axioms |- goal, E 60 s (1M processed clauses). ld and rd are new symbols.
"""
import json
from concurrent.futures import ThreadPoolExecutor

from soup.data import fof
from soup.named import law_index
from soup.provers import prove_e

hits = {h['key'][:8]: h['T'] for h in json.load(open('/data/check/det_scan_hits.json'))}
T1 = [law_index('x · (x ∘ y) = y ∘ x'), law_index('(x ∘ (y · z)) ∘ z = z')]          # 1d0a5211
T6 = hits['6c18738a']
T4 = hits['48c8f156']


def ax(T, extra=()):
    s = '\n'.join(fof(a, f'a{k}', 'axiom') for k, a in enumerate(T))
    return s + ''.join(f'\nfof(e{k},axiom,{e}).' for k, e in enumerate(extra))


JOBS = [
    # 1d0a5211
    ('1d0a5211: T |- (x∘y)∘(y∘x) = y∘x', T1, (), '![X,Y]: g(g(X,Y),g(Y,X)) = g(Y,X)'),
    ('1d0a5211: T |- (z∘(x∘y))∘(y∘x) = y∘x', T1, (), '![X,Y,Z]: g(g(Z,g(X,Y)),g(Y,X)) = g(Y,X)'),
    ('1d0a5211: T + ∘ has left division |- x∘y = y', T1,
     ('![X,Y]: g(X,ld(X,Y)) = Y', '![X,Y]: ld(X,g(X,Y)) = Y'), '![X,Y]: g(X,Y) = Y'),
    ('1d0a5211: T + every row of ∘ is onto |- x∘y = y', T1, ('![X,Y]: g(X,ld(X,Y)) = Y',), '![X,Y]: g(X,Y) = Y'),
    ('1d0a5211: T + every row of ∘ is one-to-one |- x∘y = y', T1, ('![X,Y]: ld(X,g(X,Y)) = Y',),
     '![X,Y]: g(X,Y) = Y'),
    ('1d0a5211: T + every column of · is onto |- x∘y = y', T1, ('![X,Y]: f(rd(Y,X),X) = Y',), '![X,Y]: g(X,Y) = Y'),
    ('1d0a5211: T + x∘y = y |- x·y = x', T1, ('![X,Y]: g(X,Y) = Y',), '![X,Y]: f(X,Y) = X'),
    # 6c18738a
    ('6c18738a: T |- x·y = (x·x)∘y', T6, (), '![X,Y]: f(X,Y) = g(f(X,X),Y)'),
    ('6c18738a: T |- (x∘y)·(x∘y) = x∘y', T6, (), '![X,Y]: f(g(X,Y),g(X,Y)) = g(X,Y)'),
    ('6c18738a: T |- (x∘y)·z = (x∘y)∘z', T6, (), '![X,Y,Z]: f(g(X,Y),Z) = g(g(X,Y),Z)'),
    ('6c18738a: T |- (x∘y)∘(x∘y) = x∘y', T6, (), '![X,Y]: g(g(X,Y),g(X,Y)) = g(X,Y)'),
    ('6c18738a: T |- p∘(p∘z) = p∘z for p = x∘y', T6, (), '![X,Y,Z]: g(g(X,Y),g(g(X,Y),Z)) = g(g(X,Y),Z)'),
    ('6c18738a: T |- x∘(y∘z) = (x·x)∘(y∘z)', T6, (), '![X,Y,Z]: g(X,g(Y,Z)) = g(f(X,X),g(Y,Z))'),
    ('6c18738a: T |- (x·x)∘(x∘y) = x∘y', T6, (), '![X,Y]: g(f(X,X),g(X,Y)) = g(X,Y)'),
    ('6c18738a: T |- x·y = (x·x)∘(y·y)', T6, (), '![X,Y]: f(X,Y) = g(f(X,X),f(Y,Y))'),
    # 48c8f156
    ('48c8f156: T |- (y·x)·x = y', T4, (), '![X,Y]: f(f(Y,X),X) = Y'),
    ('48c8f156: T |- x·(z∘y) = x·(y·z)', T4, (), '![X,Y,Z]: f(X,g(Z,Y)) = f(X,f(Y,Z))'),
    ('48c8f156: T |- (x·x)∘y = x·(y·x)', T4, (), '![X,Y]: g(f(X,X),Y) = f(X,f(Y,X))'),
    ("48c8f156: T' |- law 2", [], ('![X,Y]: f(X,f(Y,Y)) = X', '![X,Y]: f(f(Y,X),X) = Y',
                                  '![X,Y,Z]: f(X,g(Z,Y)) = f(X,f(Y,Z))', '![X,Y]: g(f(X,X),Y) = f(X,f(Y,X))'),
     '![X,Y,Z]: f(f(X,f(Y,Z)),g(Z,Y)) = X'),
    ("48c8f156: T' |- law 3", [], ('![X,Y]: f(X,f(Y,Y)) = X', '![X,Y]: f(f(Y,X),X) = Y',
                                  '![X,Y,Z]: f(X,g(Z,Y)) = f(X,f(Y,Z))', '![X,Y]: g(f(X,X),Y) = f(X,f(Y,X))'),
     '![X,Y]: f(g(f(X,X),Y),f(Y,X)) = X'),
]


def run(job):
    name, T, extra, goal = job
    src = ax(T, extra) + f'\nfof(goal,conjecture,{goal}).\n'
    r = prove_e(T, src, processed_limit=1_000_000, cpu_limit=60)
    return name, r['status'], r.get('proof_steps')


with ThreadPoolExecutor(4) as ex:
    for name, st, steps in ex.map(run, JOBS):
        print(f'{st:18s} {name}' + (f'  ({steps} steps)' if steps else ''))

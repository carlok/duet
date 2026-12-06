"""Survivors, post hoc (6 Dec 2026): without twins, three of the four theories are one-operation theories.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/survivors_faith.py > notes/survivors_faith.out

For notes/survivors.md. f is ·, g is ∘. "No row twins": a·z = b·z for all z gives a = b. "No column twins": the same
with z·a = z·b. Part 1: E, 60 s (1M processed clauses) per goal. Part 2: the models of 1d0a5211 on 2-4 elements
(Mace4, up to isomorphism) that have no twins of either kind in either operation.
"""
import json
from concurrent.futures import ThreadPoolExecutor

from soup.data import fof
from soup.named import law_index
from soup.profile import all_models
from soup.provers import prove_e

hits = {h['key'][:8]: h['T'] for h in json.load(open('/data/check/det_scan_hits.json'))}
T6, T4 = hits['6c18738a'], hits['48c8f156']
A71 = ('![X,Y]: f(X,Y) = f(Y,X)', '![X,Y]: g(X,f(X,Y)) = g(Y,X)', '![X,Y,Z]: f(g(X,Y),Z) = f(Y,f(Z,X))')
ROW = '![A,B]: ((![Z]: f(A,Z) = f(B,Z)) => A = B)'
COL = '![A,B]: ((![Z]: f(Z,A) = f(Z,B)) => A = B)'
STEINER = ('![X,Y]: f(X,Y) = f(Y,X)', '![X,Y]: f(X,f(X,Y)) = Y', '![X,Y]: f(X,f(Y,Y)) = X',
           '![X,Y]: g(X,Y) = f(X,Y)')
SL2 = ('![X,Y]: g(X,Y) = g(Y,X)', '![X]: g(X,X) = X', '![X,Y]: g(X,g(X,Y)) = g(X,Y)', '![X,Y]: f(X,Y) = g(X,Y)')
SEMI = ('![X,Y]: f(X,Y) = f(Y,X)', '![X]: f(X,X) = X', '![X,Y,Z]: f(X,f(Y,Z)) = f(f(X,Y),Z)',
        '![X,Y]: g(X,Y) = f(X,Y)')


def ax(T, extra=()):
    s = '\n'.join(fof(a, f'a{k}', 'axiom') for k, a in enumerate(T))
    return s + ''.join(f'\nfof(e{k},axiom,{e}).' for k, e in enumerate(extra))


JOBS = [
    ('71fd2cc6: T |- (x∘y)·z = (x·y)·z', [], A71, '![X,Y,Z]: f(g(X,Y),Z) = f(f(X,Y),Z)'),
    ('71fd2cc6: T + no row twins |- x∘y = x·y', [], A71 + (ROW,), '![X,Y]: g(X,Y) = f(X,Y)'),
    ('71fd2cc6: T + no row twins |- x·x = x', [], A71 + (ROW,), '![X]: f(X,X) = X'),
    ('71fd2cc6: T |- x·(y·z) = (x·y)·z', [], A71, '![X,Y,Z]: f(X,f(Y,Z)) = f(f(X,Y),Z)'),
    ('71fd2cc6: semilattice with ∘ = · |- law 2', [], SEMI, '![X,Y]: g(X,f(X,Y)) = g(Y,X)'),
    ('71fd2cc6: semilattice with ∘ = · |- law 3', [], SEMI, '![X,Y,Z]: f(g(X,Y),Z) = f(Y,f(Z,X))'),
    ('48c8f156: T + no column twins |- x∘y = y·x', T4, (COL,), '![X,Y]: g(X,Y) = f(Y,X)'),
    ('48c8f156: T + no column twins |- x·y = y·x', T4, (COL,), '![X,Y]: f(X,Y) = f(Y,X)'),
    ('48c8f156: T + no column twins |- x∘y = x·y', T4, (COL,), '![X,Y]: g(X,Y) = f(X,Y)'),
    ('48c8f156: T + no column twins |- x·(x·y) = y', T4, (COL,), '![X,Y]: f(X,f(X,Y)) = Y'),
    ('48c8f156: T + no column twins |- x·x = y·y', T4, (COL,), '![X,Y]: f(X,X) = f(Y,Y)'),
    ('48c8f156: T + no column twins |- (x·x)·y = y', T4, (COL,), '![X,Y]: f(f(X,X),Y) = Y'),
    ('48c8f156: Steiner loop with ∘ = · |- law 2', [], STEINER, '![X,Y,Z]: f(f(X,f(Y,Z)),g(Z,Y)) = X'),
    ('48c8f156: Steiner loop with ∘ = · |- law 3', [], STEINER, '![X,Y]: f(g(f(X,X),Y),f(Y,X)) = X'),
    ('6c18738a: T |- (x·x)·z = x·z', T6, (), '![X,Z]: f(f(X,X),Z) = f(X,Z)'),
    ('6c18738a: T + no row twins |- x·x = x', T6, (ROW,), '![X]: f(X,X) = X'),
    ('6c18738a: T + no row twins |- x·y = x∘y', T6, (ROW,), '![X,Y]: f(X,Y) = g(X,Y)'),
    ('6c18738a: T + no row twins |- x∘(x∘y) = x∘y', T6, (ROW,), '![X,Y]: g(X,g(X,Y)) = g(X,Y)'),
    ('6c18738a: 2-semilattice with · = ∘ |- x·(y∘x) = y∘x', [], SL2, '![X,Y]: f(X,g(Y,X)) = g(Y,X)'),
    ('6c18738a: 2-semilattice with · = ∘ |- x·y = (y·y)∘x', [], SL2, '![X,Y]: f(X,Y) = g(f(Y,Y),X)'),
]


def run(job):
    name, T, extra, goal = job
    r = prove_e(T, ax(T, extra) + f'\nfof(goal,conjecture,{goal}).\n', processed_limit=1_000_000, cpu_limit=60)
    return name, r['status'], r.get('proof_steps')


print('Part 1: E')
with ThreadPoolExecutor(1) as ex:
    for name, st, steps in ex.map(run, JOBS):
        print(f'{st:18s} {name}' + (f'  ({steps} steps)' if steps else ''), flush=True)

T1 = [law_index('x · (x ∘ y) = y ∘ x'), law_index('(x ∘ (y · z)) ∘ z = z')]


def no_twins(M, n):
    return len({tuple(M[i][j] for j in range(n)) for i in range(n)}) == n and \
        len({tuple(M[i][j] for i in range(n)) for j in range(n)}) == n


print('\nPart 2: 1d0a5211, models up to isomorphism with no row or column twins in · and in ∘')
for n in (2, 3, 4):
    ms, complete, err = all_models(T1, n, 60000, 900)
    good = sum(no_twins(F, n) and no_twins(G, n) for _, F, G in ms)
    print(f'n={n}: {len(ms)} models (complete: {complete}), {good} with no twins', flush=True)

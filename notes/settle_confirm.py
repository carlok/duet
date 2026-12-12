"""Settling: E (30 s) on S, W10 and W01 for the level-7 hits of notes/settle_scan.out, as preregistered (12 Dec 2026).

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/settle_confirm.py > notes/settle_confirm.out
"""
from soup.data import fof
from soup.mark import theory_sets
from soup.named import law_index
from soup.provers import prove_e

HITS = {'55cb2c91': ['· rev'], '1d0a5211': ['∘'], 'b171c8f9': ['∘', '∘ rev'], '4ce437a9': ['·', '· rev'], 'd3dd46a7': ['·', '· rev'],
        'ec877ad6': ['·', '· rev'], 'b2bb6498': ['∘ rev'], '6f829371': ['·', '· rev'], '71fd2cc6': ['∘', '∘ rev']}
TERM = {'·': lambda a, b: f'f({a},{b})', '· rev': lambda a, b: f'f({b},{a})', '∘': lambda a, b: f'g({a},{b})', '∘ rev': lambda a, b: f'g({b},{a})'}
L7 = {k[:8]: sorted(T) for k, T in theory_sets()['n2_level7']}
L7['71fd2cc6'] = sorted(law_index(s) for s in ('x·y = y·x', 'x∘(x·y) = y∘x', '(x∘y)·z = y·(z·x)'))
for k, oris in HITS.items():
    for o in oris:
        q = TERM[o]; a, b = q('X', 'Y'), q('Y', 'X')
        goals = {'S': f'![X,Y]: {q(a, b)} = {b}', 'W10': f"![X,Y,Z]: {q(q('Z', a), b)} = {b}", 'W01': f"![X,Y,Z]: {q(a, q('Z', b))} = {q('Z', b)}"}
        r = {}
        for nm, g in goals.items():
            src = '\n'.join(fof(i, f'a{n}', 'axiom') for n, i in enumerate(L7[k])) + f'\nfof(g,conjecture,{g}).\n'
            r[nm] = prove_e([], src, processed_limit=1_000_000, cpu_limit=30)['status']
        print(f'{k} {o:6s} ' + ', '.join(f'{n} {v}' for n, v in r.items()), flush=True)

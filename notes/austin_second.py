"""Second prover for the finite side of notes/austin.py: Vampire, then Twee, on the same problems (law + FIN axioms => x = y).

    podman run --rm -i --cpus 8 -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes:/n:ro" \
        soup:fn python3 - < notes/austin_second.py > notes/austin_second.out
"""
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from soup.provers import prove_twee, prove_vampire

g = {'__name__': 'austin'}; exec(open('/n/austin.py').read(), g)
R = [r for r in map(json.loads, open('/n/austin.jsonl')) if r['finite'] == 'trivial']


def one(r):
    p = g['src'](r['law'], g['fin'](r['law']))
    if prove_vampire(None, p, 60)['status'] == 'proved': return r['law'], 'vampire'
    return r['law'], 'twee' if prove_twee(None, p, 60)['status'] == 'proved' else 'none'


with ThreadPoolExecutor(8) as ex: A = dict(ex.map(one, R))
print('classes', len(A), dict(Counter(A.values())), [g['LAWS'][i] for i, v in A.items() if v == 'none'])
import numpy as np
F = [r for r in map(json.loads, open('/n/austin.jsonl')) if r['finite'] != 'trivial']
ok = [g['holds'](*g['TREES'][r['law']], *(np.zeros_like(np.array(r['tables'][0])) if t is None else np.array(t) for t in r['tables'])) for r in F]
print('finite models evaluated on their tables:', len(ok), 'hold:', sum(ok), 'sizes:', dict(Counter(len(r['tables'][0]) for r in F)))

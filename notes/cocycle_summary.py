"""soup.cocycle on the census's 152 items, against what Deep and Settle found (REPORT, "Rotations and Settle").

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes:/notes:ro" \
        soup:fn python3 - < notes/cocycle_summary.py
"""
import json
import re
from collections import Counter

from soup.pairs_gpu import deep

its = {i['id']: i for i in deep.items()}
D = deep.outcomes('pairs/r2b/deep', list(its.values()))
S = {l.split(' | ')[0]: l.split(' | ')[1] for l in open('/notes/settle_summary.out') if re.match(r'\d+:\d+ ', l)}
R = {r['id']: r for r in map(json.loads, open('/data/check/cocycle.jsonl'))}
print('items', len(R), 'of', len(its), dict(Counter(r['outcome'] for r in R.values())),
      '| seconds', round(sum(r['secs'] for r in R.values())))
hit = [k for k, r in R.items() if r['outcome'] == 'refuted']
print('how', dict(Counter(R[k]['how'] for k in hit)), '| median seconds of a refutation', sorted(R[k]['secs'] for k in hit)[len(hit) // 2])
lab = lambda k: f"Deep {D[k]['outcome']}" + (f" ({D[k].get('stage') or D[k].get('by') or ''})" if D[k]['outcome'] != 'open' else f' -> {S.get(k)}')
tab = Counter((lab(k), R[k]['outcome']) for k in R)
for k, n in sorted(tab.items()): print(f'  {n:3d}  {k[0]:70s} {k[1]}')
bad = [k for k in hit if D[k]['outcome'] == 'proved' or S.get(k, '').startswith(('finite-only', 'open, true'))]
print('CONTROL: hits on goals proved, or true in every finite model:', len(bad), bad)
for k in hit:
    if '(e)' in lab(k) or D[k]['outcome'] == 'open': print('  finite model for', k, lab(k), R[k]['how'], R[k].get('n', R[k].get('q')))

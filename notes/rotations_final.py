"""The rotation census after the path criterion and steps 3b and 3c (PREREGISTRATION "Rotations and Settle", amendment).

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes:/notes:ro" \
        soup:fn python3 - < notes/rotations_final.py
A rotation holds in every finite model of its law (lean/Duet/Rotation.lean), so a refuted pair is finite-only.
"""
import json
from collections import Counter

from soup.rotations import path, simple

rows = [json.loads(l) for l in open('/data/check/rotations.jsonl')]
st = {}
for l in open('/notes/strengthen_rotations.jsonl'):
    r = json.loads(l); st[r['id']] = r['outcome']
assert 'stopped' not in st.values(), 'step 3b did not finish'
names = {r['id'] for r in map(json.loads, open('/notes/strengthen_names.jsonl')) if r['outcome'] == 'refuted'}
out, how, missing = Counter(), Counter(), 0
for r in rows:
    k, o = f"{r['i']}>{r['j']}", r['outcome']
    if o in ('open', 'saturated'):
        if simple(path(r['i'])) and path(r['i']) != path(r['j']): o, w = 'finite_only', 'path criterion'
        elif st.get(k) == 'refuted': o, w = 'finite_only', 'strengthening (3b)'
        elif k in names: o, w = 'finite_only', 'named terms (3c)'
        else:
            missing += k not in st; o, w = 'open', '-'
    else: w = 'census'
    out[o] += 1; how[o, w] += 1
print('pairs', len(rows), dict(out), '| not tried by 3b:', missing)
for k, n in sorted(how.items()): print(f'  {n:5d}  {k[0]:12s} {k[1]}')

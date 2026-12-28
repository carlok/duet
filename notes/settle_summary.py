"""Settle: the state of the 77 items Deep left open, from the machine checks only (PREREGISTRATION "Rotations and Settle").

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes:/notes:ro" \
        -v "$PWD/lean:/lean:ro" soup:fn python3 -I - < notes/settle_summary.py
Sources: notes/deep_fin.out (E from the mechanical finiteness facts), notes/strengthen.jsonl (certified convergent systems),
notes/settle/check.json (notes/settle_check.py), notes/settle/models_check.json (notes/settle_models.py), lean/Settled (lean/check_settled.sh must pass), lean/Duet/FiniteOnly.lean.
"""
import json
import re
from collections import Counter
from pathlib import Path

N = Path('/notes')
THREE = ('407886234', '461635251', '471060994')   # models of Wenlin Zhang and Haobo Ma, 20 Dec 2026 (lean/Duet/FiniteOnly.lean)
FOURTH = '713501167'                               # their fourth, 28 Dec, after the agents' run (lean/Settled/Infinite713501167.lean)
THEIRS = 'Lean (Wenlin Zhang and Haobo Ma)'
fin = {}
for l in open(N / 'deep_fin.out'):
    p = [x.strip() for x in l.split(' | ')]
    if re.fullmatch(r'\d+:\d+', p[0]): fin[p[0]] = p[2]
items = {k: {'inf': set(), 'finmodel': None, 'infin': set(), 'proof': False} for k in fin}
for k, v in fin.items():
    if v.startswith('proved'): items[k]['infin'].add('E, mechanical facts')
    if k.split(':')[0] in THREE: items[k]['inf'].add(THEIRS)
for l in open(N / 'strengthen.jsonl'):
    r = json.loads(l)
    if r['outcome'] == 'refuted': items[r['id']]['inf'].add('strengthening')
for r in json.load(open(N / 'settle/check.json')):
    it, c = items.get(r['id']), r['checks']
    if it is None: continue
    ok = lambda k: c.get(k, {}).get('ok')
    if ok('strengthen'): it['inf'].add('strengthening, solver')
    if ok('true_in_finite'): it['infin'].add('E, checked facts')
    if ok('proof'): it['proof'] = True
for r in json.load(open(N / 'settle/models_check.json')):
    if r['refutes'] and r['id'] in items: items[r['id']]['finmodel'] = r['n']
for f in Path('/lean/Settled').glob('*.lean'):
    pair, text = re.sub(r'\D', '', f.stem), f.read_text()
    for n in re.findall(r'^theorem settled_(\d+)', text, re.M): items[f'{pair}:{n}']['inf'].add(THEIRS if pair == FOURTH else 'Lean')
    for n in re.findall(r'^theorem settled_finite_(\d+)', text, re.M): items[f'{pair}:{n}']['infin'].add('Lean')


def state(v):
    bad = (v['proof'] and (v['inf'] or v['finmodel'])) or (v['finmodel'] and v['infin'])
    assert not bad, v
    if v['proof']: return 'proved'
    if v['finmodel']: return 'refuted by a finite model'
    if v['inf']: return 'finite-only' if v['infin'] else 'infinite model, finite models undecided'
    return 'open, true in every finite model' if v['infin'] else 'open'


st = {k: state(v) for k, v in items.items()}
print('items:', len(items))
for s, n in Counter(st.values()).most_common(): print(f'  {n:3d}  {s}')
left = [k for k, v in items.items() if k.split(':')[0] not in THREE and 'strengthening' not in v['inf']]
done = [k for k in left if not st[k].startswith('open') and THEIRS not in items[k]['inf']]
print(f'S1: settled by the agents {len(done)} of {len(left)} items that step 3 left')
inf = [k for k in items if st[k] in ('finite-only', 'infinite model, finite models undecided')]
print(f'S2: refuted by an infinite model and by no finite one: {len(inf)} ; proved true in every finite model: '
      f"{sum(st[k] == 'finite-only' for k in inf)} ; undecided: {sum(st[k] != 'finite-only' for k in inf)}")
for k in sorted(items, key=lambda k: (st[k], k)):
    v = items[k]
    print(f"{k} | {st[k]} | {', '.join(sorted(v['inf'])) or '-'} | {', '.join(sorted(v['infin'])) or '-'} | {v['finmodel'] or '-'}")

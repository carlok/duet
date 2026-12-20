"""Does the path alone decide whether a rotation follows? No: the same two paths can give a theorem for one law and a
finite-only rotation for another. (lean/Duet/Rotation.lean says when NO law with a given path implies the rotation.)

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn python3 - \
        < notes/rotations_path.py
"""
import json
from collections import defaultdict, Counter
from soup.rotations import path, simple
from soup.data import fof
rows=[json.loads(l) for l in open('/data/check/rotations.jsonl')]
d=defaultdict(lambda: defaultdict(list))
for r in rows: d[(str(path(r['i'])),str(path(r['j'])))][r['outcome']].append((r['i'],r['j']))
mixed={k:v for k,v in d.items() if v['proved'] and v['finite_only']}
print('path pairs',len(d),'with both proved and finite-only:',len(mixed))
c=Counter((simple(path(r['i'])),r['outcome']) for r in rows if path(r['i'])!=path(r['j'])); print(c)
c=Counter(r['outcome'] for r in rows if path(r['i'])==path(r['j'])); print('same path',c)
for k,v in list(mixed.items())[:3]:
    print(k); 
    for o in ('proved','finite_only'):
        i,j=v[o][0]; print(' ',o,fof(i,'a','axiom'),fof(j,'b','axiom'))

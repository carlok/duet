"""Rotations: the one-operation slice, to compare with the Equational Theories Project's decided graph.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/rotations_etp.py
Prints the counts over the laws in · alone, and the class, pair and outcome counts for laws with both operations.
"""
import json
from collections import Counter

from soup.paths import data
from soup.rotations import TREES, orbit

d = json.load(open(data('check/rotations.json')))
ops = lambda i: {c for c in repr(TREES[i]) if c in 'fg'}
out = {}
for r in map(json.loads, open(data('check/rotations.jsonl'))):
    for p in orbit(r['i'], r['j']): out[p] = r['outcome']
for name, want in (('· alone', {'f'}), ('both operations', {'f', 'g'})):
    cls = [c for c in d['cls'] if ops(c[0]) == want]
    ps = [(i, j) for c in cls for i in c for j in c if i != j]
    print(name, '| classes', len(cls), '| laws', sum(map(len, cls)), '| ordered pairs', len(ps), '|', dict(Counter(out.get(p) for p in ps)))

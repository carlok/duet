"""Pairs round 2: the (A ; B ; L) items of the second prover check's random sample S2' that stayed open, as a plain list.
Run: podman run --rm -i -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" -e PYTHONPATH=/app soup:fn python3 - \
  < notes/pairs_open_items.py > notes/pairs_open_items.txt"""
import json

from soup.data import LAWS

rows = [json.loads(l) for l in open('/data/pairs/r2b/check/check.jsonl')]
xs = [r for r in rows if r['sample'] == 'S2' and r['outcome'] == 'open']
print(f"# {len(xs)} open items of the second prover check (duet Pairs round 2, sample S2 prime), 14 Dec 2026")
print('# each line: law A ; law B ; goal L. L holds in every probe structure that satisfies A and B, and a finite probe')
print('# refutes it for A alone and for B alone. Do A and B imply L? E 3.2.5 (20 s), Mace4 2-8 elements (30 s) and Vampire FMB (30 s)')
print(f"# settled none of them. Operations: x · y and x ∘ y. Pairs: {len({r['pidx'] for r in xs})}.")
for r in sorted(xs, key=lambda r: (r["pidx"], r["L"])):
    print(f"{LAWS[r['A']]} ; {LAWS[r['B']]} ; {LAWS[r['L']]}")

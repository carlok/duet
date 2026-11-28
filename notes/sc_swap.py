"""C4: how many SC verdicts rely on a proved commutativity (a swapped pair). Reads check/sc_n1.json, sc_n2.json.

    podman run -i --rm -v "$PWD/work:/data:ro" soup python3 - < notes/sc_swap.py > notes/sc_swap.out
"""
import json
from collections import Counter
from soup.paths import data
from soup.sc import needs_comm
for s, src in (('n1', 'novelty_ranking.json'), ('n2', 'novelty2_ranking.json')):
    rows = {r['key']: r for r in json.load(open(data('check', src)))['ranked']}
    sc = json.load(open(data('check', f'sc_{s}.json')))
    for name, op in (('circ_given_dot', 'g'), ('dot_given_circ', 'f')):
        c = Counter((r[name], needs_comm(rows[r['key']]['T'], op)) for r in sc if r[name] != 'neither')
        print(s, name, {f'{k[0]}{" (uses commutativity)" if k[1] else ""}': v for k, v in sorted(c.items())})

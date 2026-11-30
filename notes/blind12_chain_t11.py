"""Blind12 t11: the lemma-chain check (deviation 20's rule) for both laws, from the study's own route (its notes.md,
work/ring/z4r_I1.p, z4r_I2.p, r_t2.p). I1 and I2 are proved by E from the answer's full axioms (the Z/4Z tables, domain
closure and the commutative ring axioms); law (2) from the commutative ring axioms, I1, I2 and the definitions ds, dh
only; law (1) from the Z/4Z part alone (domain closure, distinctness, the two tables, ds, dh), as in the
study's z4_t1.p: with every axiom at once E returned unknown in 300 s (first run, 12:19 UTC). The answer.json is read as a tar on stdin; the result goes to blind12_chain_t11.json
and is merged into blind12_checks.json under 't11' -> 'chain' after the main check has written that file.

    (cd <study folders> && COPYFILE_DISABLE=1 tar -cf - t11/answer.json) | podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data" \
        -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes/blind12_chain_t11.py:/tmp/c.py:ro" soup:fn python3 /tmp/c.py
"""
import io
import json
import sys
import tarfile

import soup.blind as blind
from soup.paths import data

blind.CONF = blind.SETS['twelve']
st = json.load(open(data('check', blind.CONF['file'])))['studies']
with tarfile.open(fileobj=io.BytesIO(sys.stdin.buffer.read()), mode='r:*') as tf:
    ans = json.load(tf.extractfile('t11/answer.json'))
Z4 = ['dom', 'dist'] + [f'{o}{a}{b}' for o in 'pt' for a in range(4) for b in range(4)] + ['ds', 'dh']
RING = ['add_assoc', 'add_comm', 'add_zero', 'add_inv', 'mul_assoc', 'mul_comm', 'distrib']
chain = {'lemmas': [['i1', '! [X,Y] : times(plus(X,times(X,X)),plus(Y,times(Y,Y))) = zero', []],
                    ['i2', '! [X] : plus(plus(X,times(X,X)),plus(X,times(X,X))) = zero', []]],
         'goal_uses': {'1': Z4, '2': RING + ['i1', 'i2', 'ds', 'dh']}}
res = blind.check_chain(st['t11'], ans, chain, secs=300)
res['lemmas'] = chain['lemmas']; res['goal_uses'] = chain['goal_uses']
json.dump(res, open(data('check', 'blind12_chain_t11.json'), 'w'), indent=1)
print(json.dumps({k: res[k] for k in ('steps', 'laws', 'holds')}))

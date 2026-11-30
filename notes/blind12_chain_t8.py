"""Blind12 t8: the lemma-chain check (deviation 20's rule) from the study's own step files, read as a tar on stdin
(t8/answer.json, t8/g/chain.lst, t8/g/P_<step>.p). Premise names def_h, def_s become check_chain's dh, ds, which it
builds from the answer's own star and hash. Each law of the theory as shown is then proved from the studier's
statements of T's three laws (t1, t2, t3). It prints the result, which was stored under 't8' -> 'chain' in blind12_checks.json.

    (cd <study folders> && COPYFILE_DISABLE=1 tar -cf - t8/answer.json t8/g/chain.lst t8/g/P_*.p) | \
        podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data" -v "$PWD/soup:/app/soup:ro" \
            -v "$PWD/notes/blind12_chain_t8.py:/tmp/c.py:ro" soup:fn python3 /tmp/c.py
"""
import io
import json
import re
import sys
import tarfile

import soup.blind as blind
from soup.paths import data

blind.CONF = blind.SETS['twelve']
st = json.load(open(data('check', blind.CONF['file'])))['studies']
files = {}
with tarfile.open(fileobj=io.BytesIO(sys.stdin.buffer.read()), mode='r:*') as tf:
    for m in tf.getmembers():
        if m.isfile() and not m.name.split('/')[-1].startswith('._'):
            files[m.name.split('/')[-1]] = tf.extractfile(m).read().decode()
ans = json.loads(files['answer.json'])
REN = {'def_h': 'dh', 'def_s': 'ds'}
lemmas = []
for name in files['chain.lst'].split():
    prem, body = [], None
    for line in files[f'P_{name}.p'].splitlines():
        m = re.fullmatch(r'\s*fof\(\s*([^,\s]+)\s*,\s*(\w+)\s*,(.*)\)\.\s*', line)
        if not m: continue
        if m.group(2) == 'conjecture':
            assert m.group(1) == name; body = m.group(3)
        else:
            prem.append(REN.get(m.group(1), m.group(1)))
    lemmas.append([name, body, prem])
chain = {'lemmas': lemmas, 'goal_uses': {str(k + 1): ['t1', 't2', 't3'] for k in range(len(st['t8']['shown']))}}
res = blind.check_chain(st['t8'], ans, chain, secs=300)
print(json.dumps(res))
out_path = data('check', blind.CONF['checks'])
out = json.load(open(out_path))
out.setdefault('t8', {})['chain'] = dict(res, lemmas=lemmas)
json.dump(out, open(out_path, 'w'), indent=1)

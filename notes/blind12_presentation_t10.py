"""Blind12 t10: the E check of its simpler presentation (descriptive; t10 answered "not identified", so no rule needs
it). t10's summary, transcribed: T is equivalent to (x#y)*y = y#x together with x#((x*y)#z) = x.
s is *, h is #. Stored under 't10' -> 'presentation_check' in blind12_checks.json.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes/blind12_presentation_t10.py:/tmp/c.py:ro" soup:fn \
        python3 /tmp/c.py
"""
import json

import soup.blind as blind
from soup.paths import data

blind.CONF = blind.SETS['twelve']
st = json.load(open(data('check', blind.CONF['file'])))['studies']
laws = ['fof(p1,axiom,![X,Y]: s(h(X,Y),Y)=h(Y,X)).',                  # (x#y)*y = y#x
        'fof(p2,axiom,![X,Y,Z]: h(X,h(s(X,Y),Z))=X).']                # x#((x*y)#z) = x
res = blind.check_answer(st['t10'], {'relation': 'equivalent', 'equivalent_laws': laws}, secs=300)
out = json.load(open(data('check', blind.CONF['checks'])))
out['t10']['presentation_check'] = {'laws': laws, 'source': "t10's summary, transcribed", 'result': res}
json.dump(out, open(data('check', blind.CONF['checks']), 'w'), indent=1)
print(json.dumps(res))

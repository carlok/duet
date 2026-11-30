"""Blind12 t5: the E check of its "related" finding (PREREGISTRATION.md "Blind12": a related finding is reported with its
E check), as Blind's s8. t5's summary, transcribed: T is equivalent to a commutative g-dimonoid (Loday's dimonoid axioms
without D3, both operations commutative) with # as the left operation and * as the right one, plus (x*y)*(x*y) = x*y.
s is *, h is #. Stored under 't5' -> 'presentation_check' in blind12_checks.json.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data" -v "$PWD/soup:/app/soup:ro" -v "$PWD/notes/blind12_presentation_t5.py:/tmp/c.py:ro" soup:fn \
        python3 /tmp/c.py
"""
import json

import soup.blind as blind
from soup.paths import data

blind.CONF = blind.SETS['twelve']
st = json.load(open(data('check', blind.CONF['file'])))['studies']
laws = ['fof(c1,axiom,![X,Y]: h(X,Y)=h(Y,X)).',                       # # commutative
        'fof(c2,axiom,![X,Y]: s(X,Y)=s(Y,X)).',                       # * commutative
        'fof(d1,axiom,![X,Y,Z]: h(h(X,Y),Z)=h(X,h(Y,Z))).',           # D1 (x -| y) -| z = x -| (y -| z)
        'fof(d2,axiom,![X,Y,Z]: h(h(X,Y),Z)=h(X,s(Y,Z))).',           # D2 (x -| y) -| z = x -| (y |- z)
        'fof(d4,axiom,![X,Y,Z]: s(h(X,Y),Z)=s(X,s(Y,Z))).',           # D4 (x -| y) |- z = x |- (y |- z)
        'fof(d5,axiom,![X,Y,Z]: s(s(X,Y),Z)=s(X,s(Y,Z))).',           # D5 (x |- y) |- z = x |- (y |- z)
        'fof(e,axiom,![X,Y]: s(s(X,Y),s(X,Y))=s(X,Y)).']              # the extra law
res = blind.check_answer(st['t5'], {'relation': 'equivalent', 'equivalent_laws': laws}, secs=300)
out = json.load(open(data('check', blind.CONF['checks'])))
out['t5']['presentation_check'] = {'laws': laws, 'source': "t5's summary, transcribed", 'result': res}
json.dump(out, open(data('check', blind.CONF['checks']), 'w'), indent=1)
print(json.dumps(res))

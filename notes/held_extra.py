"""Held, post hoc reading (REPORT "Held"; not preregistered): why most fragments stop at level 2.

For each of Held's six structures: the bridges of the law table that hold on its Mace4 models (as in generation), and
how many of them hold in every bisemilattice (two semilattices on one set, no law linking them) and in every lattice.
A bridge counts as holding when it is true on the Mace4 models of that class (sizes 2-6, 200 per size) and E (30 s,
then Vampire) proves it from the class's axioms. Also: whether distributivity is in the law table (order <= 4).

    podman run --rm -i -v "$PWD/work:/data" soup:held python3 - < notes/held_extra.py > notes/held_extra.out
"""
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import soup.fn as fn
import soup.held as held
from soup.data import LAWS, TREES
from soup.interp import translate
from soup.named import law_index
from soup.verify import BRIDGE

SEMI = ['m(m(x,y),z) = m(x,m(y,z))', 'm(x,y) = m(y,x)', 'm(x,x) = x',
        'j(j(x,y),z) = j(x,j(y,z))', 'j(x,y) = j(y,x)', 'j(x,x) = x']
CLASSES = {'bisemilattice': SEMI, 'lattice': SEMI + ['m(x,j(x,y)) = x', 'j(x,m(x,y)) = x']}
for c, ax in CLASSES.items():
    fn.STRUCTURES[c] = {'sig': {'m': 2, 'j': 2}, 'terms': (('m', 'x', 'y'), ('j', 'x', 'y')), 'source': c, 'ax': ax}


def job(c, t):
    return c, t, fn._prove(c, translate(TREES[t], *fn.STRUCTURES[c]['terms']), 30)


def main():
    for s in ['x∘(y·z)=(x∘y)·(x∘z)', '(x·y)∘z=(x∘z)·(y∘z)']:
        print(f'distributivity {s}: law index {law_index(s)} (None = not in the table of order <= 4)')
    on = {c: fn.true_on_models(c)[0] for c in CLASSES}
    for c in CLASSES: print(f'{c}: {int(on[c].sum())} laws true on its Mace4 models')
    bridges = {}
    for name in held.HELD:
        acc, n, sizes = fn.true_on_models(name)
        bridges[name] = [int(t) for t in np.flatnonzero(acc) if BRIDGE[t]]
    todo = sorted({(c, t) for c in CLASSES for b in bridges.values() for t in b if on[c][t]})
    proved = {}
    with ProcessPoolExecutor(3) as ex:
        for f in as_completed([ex.submit(job, c, t) for c, t in todo]):
            c, t, ok = f.result(); proved[(c, t)] = ok
    print(f'{len(todo)} E jobs')
    print()
    print('| Structure | True bridges | Hold in every bisemilattice | Hold in every lattice | Hold in neither |')
    print('| --- | ---: | ---: | ---: | ---: |')
    for name, B in bridges.items():
        semi = [t for t in B if proved.get(('bisemilattice', t))]
        lat = [t for t in B if proved.get(('lattice', t))]
        print(f'| {name} | {len(B)} | {len(semi)} | {len(lat)} | {len(set(B) - set(lat) - set(semi))} |')
    print()
    for name, B in bridges.items():
        lat_only = [t for t in B if proved.get(('lattice', t)) and not proved.get(('bisemilattice', t))]
        neither = [t for t in B if not proved.get(('lattice', t)) and not proved.get(('bisemilattice', t))]
        print(f'{name}: examples in lattices only: {[LAWS[t] for t in lat_only[:3]]}')
        print(f'{name}: examples in neither: {[LAWS[t] for t in neither[:3]]}')


if __name__ == '__main__':
    main()

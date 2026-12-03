"""Det scan, post hoc: the D3 theories that notes/det_d3_division.py did not explain.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/det_d3_residue.py > notes/det_d3_residue.out

A. The four division terms that E did not prove in 30 s (terms from notes/det_d3_division.out): E 300 s (2M processed
   clauses), then Vampire (portfolio casc, 300 s), on T plus the quasigroup axioms for the fixed operation.
B. For each theory still unexplained: Mace4 model counts on 2-6 elements (cap 5,000, 60 s per size; a capped or timed
   out size is marked +), and which of the 11 property laws of soup.taxonomy (for both operations) and a few laws
   linking the squares E proves from T (30 s each, 500k processed clauses).
Exploratory: no prediction was registered.
"""
import json
from concurrent.futures import ThreadPoolExecutor

from soup.blind import law_text
from soup.data import fof
from soup.named import law_index
from soup.profile import all_models
from soup.provers import prove_e, prove_vampire
from soup.taxonomy import PROPS

D = '/data/check/'
hits = {h['key'][:8]: h for h in json.load(open(D + 'det_scan_hits.json'))}

# key prefix, fixed op P, determined op Q, the term (TPTP) found on the models with P Latin
TERMS = [('6f87fe8b', 'f', 'g', 'ld(ld(X,X),ld(Y,Y))', '(x \\ x) \\ (y \\ y)'),
         ('e4451427', 'f', 'g', 'rd(f(X,X),f(Y,Y))', '(x · x) / (y · y)'),
         ('7f55d3ca', 'f', 'g', 'rd(X,f(X,f(X,Y)))', 'x / (x · (x · y))'),
         ('68c5926e', 'f', 'g', 'rd(X,f(X,f(X,Y)))', 'x / (x · (x · y))')]


def division_problem(T, P, Q, term):
    ax = '\n'.join(fof(a, f'a{k}', 'axiom') for k, a in enumerate(T))
    ax += (f"\nfof(q1,axiom,![X,Y]: ld(X,{P}(X,Y)) = Y).\nfof(q2,axiom,![X,Y]: {P}(X,ld(X,Y)) = Y)."
           f"\nfof(q3,axiom,![X,Y]: rd({P}(Y,X),X) = Y).\nfof(q4,axiom,![X,Y]: {P}(rd(Y,X),X) = Y).")
    return ax + f"\nfof(goal,conjecture,![X,Y]: {Q}(X,Y) = {term}).\n"


def part_a(row):
    k, P, Q, term, shown = row
    T = hits[k]['T']
    src = division_problem(T, P, Q, term)
    e = prove_e(T, src, processed_limit=2_000_000, cpu_limit=300)
    v = prove_vampire(T, src, cpu_limit=300, extra=('--mode', 'portfolio', '--schedule', 'casc')) \
        if e['status'] != 'proved' else {'status': 'not run'}
    return k, shown, e['status'], v['status']


with ThreadPoolExecutor(4) as ex:
    A = list(ex.map(part_a, TERMS))
print('A. Division terms, E 300 s then Vampire casc 300 s (T + quasigroup axioms for the fixed operation):')
for k, shown, e, v in A:
    print(f'  {k}  ∘ = {shown}:  E {e}, Vampire {v}')

explained = {k for k, _, e, v in A if 'proved' in (e, v)}
residue = ['6c18738a', '48c8f156'] + [k for k, *_ in TERMS if k not in explained]
EXTRA = ['x · x = x ∘ x', '(x · x) · (x · x) = x · x', '(x ∘ x) ∘ (x ∘ x) = x ∘ x', 'x ∘ (x · x) = x · x',
         '(x · x) ∘ x = x · x', 'x · (x ∘ x) = x ∘ x', '(x ∘ x) · x = x ∘ x', '(x · x) ∘ y = (y · y) ∘ x',
         'x · y = (x · y) ∘ (x · y)', 'x ∘ y = (x ∘ y) · (x ∘ y)']
LAWS = [(f'{op}:{n}', s.replace('·', op)) for op in '·∘' for n, s in PROPS] + [(s, s) for s in EXTRA]


def part_b(k):
    T = hits[k]['T']
    counts = []
    for n in range(2, 7):
        ms, complete, err = all_models(T, n, 5000, 60)
        counts.append(f'{len(ms)}{"" if complete else "+"}')
    proved = []
    for name, s in LAWS:
        i = law_index(s)
        if i is None: continue
        if i in T: proved.append(name); continue
        if prove_e(T, i, processed_limit=500_000, cpu_limit=30)['status'] == 'proved': proved.append(name)
    return k, counts, proved


with ThreadPoolExecutor(4) as ex:
    B = list(ex.map(part_b, residue))
print('\nB. The theories still unexplained:')
for k, counts, proved in B:
    h = hits[k]
    print(f"\n  {h['key']} ({h['run']}), family {h['family']}")
    for t in h['T']: print('     ', law_text(t))
    print('    models on 2-6 elements (up to isomorphism; + = capped or timed out):', ', '.join(counts))
    print('    E proves:', '; '.join(proved) or 'none of the laws tried')

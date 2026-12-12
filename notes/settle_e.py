"""The two survivors, second look (12 Dec 2026): when does the pair update (x, y) -> (y∘x, x∘y) settle?

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/settle_e.py > notes/settle_e.out

Reading: x∘y is the new state of y after it meets x. S: one meeting settles a pair. W(i,j): it stays settled when the
two sides are updated i and j more times by others. For notes/settle.md. Each goal: E (60 s, 1M processed clauses),
then Mace4 on 2-6 elements (60 s) if E does not prove it.
"""
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

from soup.data import tptp
from soup.named import parse
from soup.provers import PROVER_MB, _ladr, prove_e

T1 = ['x·(x∘y) = y∘x', '(x∘(y·z))∘z = z']                       # 1d0a5211
T2 = ['x·y = y·x', 'x∘(x·y) = y∘x', '(x∘y)·z = y·(z·x)']        # 71fd2cc6
S = '(x∘y)∘(y∘x) = y∘x'
W = {'W(1,0)': '(z∘(x∘y))∘(y∘x) = y∘x',
     'W(0,1)': '(x∘y)∘(z∘(y∘x)) = z∘(y∘x)',
     'W(1,1)': '(z∘(x∘y))∘(w∘(y∘x)) = w∘(y∘x)',
     'W(2,0)': '(w∘(z∘(x∘y)))∘(y∘x) = y∘x',
     'W(0,2)': '(x∘y)∘(w∘(z∘(y∘x))) = w∘(z∘(y∘x))',
     'W(2,1)': '(w∘(z∘(x∘y)))∘(u∘(y∘x)) = u∘(y∘x)'}


def trees(s):
    l, r = s.split('=')
    return parse(l), parse(r)


def fol(s):
    l, r = trees(s)
    v = sorted(set(re.findall(r'X\d+|[A-Z]\w*', tptp(l) + ' ' + tptp(r))))
    return f"![{','.join(v)}]: ({tptp(l)} = {tptp(r)})"


def check(name, axioms, goal, secs=60):
    src = '\n'.join(f'fof(a{k},axiom,{fol(a)}).' for k, a in enumerate(axioms)) + f'\nfof(g,conjecture,{fol(goal)}).\n'
    r = prove_e([], src, processed_limit=1_000_000, cpu_limit=secs)
    if r['status'] == 'proved': return f"proved ({r['proof_steps']} steps)   {name}"
    lad = lambda s: '{} = {}.'.format(*(_ladr(t) for t in trees(s)))
    inp = 'formulas(assumptions).\n' + '\n'.join(map(lad, axioms)) + '\nend_of_list.\nformulas(goals).\n' + lad(goal) + \
          '\nend_of_list.\n'
    m = subprocess.run(['mace4', '-n', '2', '-N', '6', '-t', str(secs), '-b', str(PROVER_MB)], input=inp,
                       capture_output=True, text=True, timeout=secs + 60).stdout
    k = re.search(r'interpretation\( (\d+),', m)
    if k:
        rows = {op: re.search(op + r'\(_,_\), \[([\d,\s]+)\]', m) for op in 'fg'}
        t = ' '.join(f"{'·' if o == 'f' else '∘'}=" + re.sub(r'\s+', '', v.group(1)) for o, v in rows.items() if v)
        return f'FALSE (model on {k.group(1)})   {name}   {t}'
    return f"open (E {r['szs']}; no model on 2-{max([int(x) for x in re.findall(r'DOMAIN SIZE (\d+)', m)] or [0])}, last size maybe unfinished)   {name}"


JOBS = []
for n, T in (('1d0a5211', T1), ('71fd2cc6', T2)):
    JOBS.append((f'{n} |- S', T, S))
    JOBS.append((f'{n} |- S for ·', T, S.replace('∘', '·')))
    JOBS += [(f'{n} |- {k}', T, g) for k, g in W.items()]
L1 = W['W(1,0)']
JOBS += [('W(1,0) |- S', [L1], S)] + [(f'W(1,0) |- {k}', [L1], g) for k, g in W.items() if k != 'W(1,0)']
JOBS += [(f'S, W(1,0), W(0,1) |- {k}', [S, L1, W['W(0,1)']], W[k]) for k in ('W(1,1)', 'W(2,0)', 'W(0,2)', 'W(2,1)')]
JOBS += [(f'S, W(1,1) |- {k}', [S, W['W(1,1)']], W[k]) for k in ('W(1,0)', 'W(0,1)', 'W(2,0)', 'W(0,2)', 'W(2,1)')]

if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex:
        for line in ex.map(lambda j: check(*j), JOBS): print(line, flush=True)

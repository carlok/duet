r"""Survivors, post hoc (6 Dec 2026): the left-division question on 1d0a5211 as a question about one operation.

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/survivors_lq1.py > notes/survivors_lq1.out

g is ∘, ld its left division. If every row of ∘ is a permutation, law A makes x·y = (x\y)∘x and law B becomes
L1: (x∘(u∘y))∘(y∘u) = y∘u. So the models of 1d0a5211 with left division are the left quasigroups with L1.
Question: is x∘y = y the only one? Mace4 on 2-10 elements (900 s), E and Vampire (casc) 600 s each.
"""
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

from soup.provers import PROVER_MB, prove_e, prove_vampire

LADR = """formulas(assumptions).
g(g(x,g(u,y)),g(y,u)) = g(y,u).
g(x,ld(x,y)) = y.
ld(x,g(x,y)) = y.
g(c1,c2) != c2.
end_of_list.
"""
TPTP = """fof(l1,axiom,![X,U,Y]: g(g(X,g(U,Y)),g(Y,U)) = g(Y,U)).
fof(q1,axiom,![X,Y]: g(X,ld(X,Y)) = Y).
fof(q2,axiom,![X,Y]: ld(X,g(X,Y)) = Y).
fof(goal,conjecture,![X,Y]: g(X,Y) = Y).
"""


def mace():
    r = subprocess.run(['mace4', '-n', '2', '-N', '10', '-t', '900', '-b', str(PROVER_MB)], input=LADR,
                       capture_output=True, text=True, timeout=1000)
    out = r.stdout + r.stderr
    sizes = re.findall(r'DOMAIN SIZE (\d+)', out)
    reason = re.findall(r'exit \((\w+)\)', out) or re.findall(r'Exiting with .*', out)
    return f"Mace4 2-10, 900 s: sizes started {sizes}, {reason[-1:] or 'no exit line'}" + \
           ('\n' + out[out.find('interpretation('):][:1500] if 'interpretation(' in out else '; no model')


def e(): return 'E 600 s: ' + prove_e([], TPTP, processed_limit=5_000_000, cpu_limit=600)['status']
def v(): return 'Vampire casc 600 s: ' + prove_vampire([], TPTP, cpu_limit=600,
                                                       extra=('--mode', 'portfolio', '--schedule', 'casc'))['status']


with ThreadPoolExecutor(3) as ex:
    fs = {ex.submit(mace): 'mace', ex.submit(e): 'e', ex.submit(v): 'v'}
    from concurrent.futures import as_completed
    for f in as_completed(fs): print(f.result(), flush=True)

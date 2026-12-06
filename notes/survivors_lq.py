"""Survivors, post hoc (6 Dec 2026): 1d0a5211 with a left division for ∘ (every row of ∘ a permutation).

    podman run --rm -i -e PYTHONPATH=/app -v "$PWD/work:/data:ro" -v "$PWD/soup:/app/soup:ro" soup:fn \
        python3 - < notes/survivors_lq.py > notes/survivors_lq.out

Question: is the pair of projections the only such model? Mace4 looks for another one on 5-9 elements (600 s), E
(300 s, 2M processed clauses) and Vampire (casc, 300 s) for a proof of x∘y = y.
"""
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

from soup.provers import PROVER_MB, prove_e, prove_vampire

LADR = """formulas(assumptions).
f(x,g(x,y)) = g(y,x).
g(g(x,f(y,z)),z) = z.
g(x,ld(x,y)) = y.
ld(x,g(x,y)) = y.
g(c1,c2) != c2.
end_of_list.
"""
TPTP = """fof(a,axiom,![X,Y]: f(X,g(X,Y)) = g(Y,X)).
fof(b,axiom,![X,Y,Z]: g(g(X,f(Y,Z)),Z) = Z).
fof(l1,axiom,![X,Y]: g(X,ld(X,Y)) = Y).
fof(l2,axiom,![X,Y]: ld(X,g(X,Y)) = Y).
fof(goal,conjecture,![X,Y]: g(X,Y) = Y).
"""


def mace():
    r = subprocess.run(['mace4', '-n', '5', '-N', '9', '-t', '600', '-b', str(PROVER_MB)], input=LADR,
                       capture_output=True, text=True, timeout=700)
    out = r.stdout + r.stderr
    sizes = re.findall(r'DOMAIN SIZE (\d+)', out)
    reason = re.findall(r'exit \((\w+)\)', out) or re.findall(r'Exiting with .*', out)
    model = re.search(r'interpretation\(.*?\)\.\s*$', out, re.S | re.M)
    return f"Mace4 5-9, 600 s: sizes started {sizes}, {reason[-1:] or 'no exit line'}" + \
           ('\n' + out[out.find('interpretation('):][:1500] if 'interpretation(' in out else '; no model')


def e(): return 'E 300 s: ' + prove_e([], TPTP, processed_limit=2_000_000, cpu_limit=300)['status']
def v(): return 'Vampire casc 300 s: ' + prove_vampire([], TPTP, cpu_limit=300,
                                                       extra=('--mode', 'portfolio', '--schedule', 'casc'))['status']


with ThreadPoolExecutor(3) as ex:
    for f in [ex.submit(mace), ex.submit(e), ex.submit(v)]: print(f.result(), flush=True)

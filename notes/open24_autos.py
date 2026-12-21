r"""Open24, exploratory (21 Dec, after both blocks): singlelektron's finite proof for E13102 rests on an automorphism B of the
loop with (xy)B(x) = y, B the right inverse x\e. Which of these maps is an automorphism of an E20911 loop, and which of the
identities collapses it to one element? For each candidate I: does every E20911 loop satisfy I ("holds"), and does I force
x = e ("collapses")? E and Vampire, 60 s each, 3 at a time. Output: notes/open24_autos.out.
Read after the run: rho = x\e is t's inverse, the j of notes/open24.py, so "rho is an automorphism" repeats "J is an
automorphism" there, and rho t = t rho = identity in every loop (their two "holds" are sanity checks, not findings).
  podman run --rm -i -v "$PWD/notes:/n:ro" soup-sat python3 - < notes/open24_autos.py > notes/open24_autos.out
"""
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.argv = ['x']
exec(open('/n/open24.py').read().split("if __name__ == '__main__':")[0])

B = QUASI + LAW + LEFT
MAPS = {'rho = x\\e': 'l({},e)', 'rho^2': 'l(l({},e),e)', 't^2': 't(t({}))', 'rho t': 'l(t({}),e)', 't rho': 't(l({},e))'}
IDS = {}
for name, f in MAPS.items():
    F = f.format
    IDS[f'{name} is an automorphism'] = f'{F("m(X,Y)")}=m({F("X")},{F("Y")})'
IDS['rho is an anti-automorphism'] = 'l(m(X,Y),e)=m(l(Y,e),l(X,e))'
IDS['(xy) rho(x) = y'] = 'm(m(X,Y),l(X,e))=Y'
IDS['x (y rho(x)) = y'] = 'm(X,m(Y,l(X,e)))=Y'

jobs = []
for name, f in IDS.items():
    for prover in ('E', 'V'):
        jobs.append((name, 'holds', B, f'![X,Y]: {f}', prover))
        jobs.append((name, 'collapses', B + f'fof(i,axiom,![X,Y]: {f}).\n', '![X]: X=e', prover))
out = {}
with ThreadPoolExecutor(3) as ex:
    fut = {ex.submit(prove, f'{n} {q}', a, g, p, 60): (n, q, p) for n, q, a, g, p in jobs}
    for f in as_completed(fut):
        n, q, p = fut[f]
        _, _, status, secs = f.result()
        out[(n, q, p)] = f'{status} ({secs} s)'
        print(f'# {n:32} {q:9} {p}: {status} ({secs} s)', file=sys.stderr, flush=True)
for n in IDS:
    for q in ('holds', 'collapses'):
        print(f'{n:32} {q:9} E: {out[(n, q, "E")]:18} V: {out[(n, q, "V")]}')

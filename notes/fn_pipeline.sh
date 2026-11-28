# C3 (review item C3): the post-run pipeline and N2's gate on the fragments, with work/fn-test as the data root, so
# nothing is written to work/check. Run from the repository root after the verifier run, one step at a time:
#   bash notes/fn_pipeline.sh 2>&1 | tee notes/fn_pipeline.out
set -e
R="podman run --rm -v $PWD/work:/data -e SOUP_DATA=/data/fn-test -e NUMBA_CACHE_DIR=/data/.cache/numba soup:fn python3 -m"
step() { echo "== $(date -u +%H:%M:%S) $*"; $R "$@"; }
step soup.fragments                                     # fragments of the 10 named theories -> fragments.json
step soup.dossier candidates --sources . --top 100000   # every fragment is a candidate (no top-20 cut)
step soup.profile --set candidates --jobs 3             # spectrum (non-degenerate sizes) and the rest of the profile
step soup.hidden --set candidates                       # one operation a term in the other
step soup.hidden --set candidates --param               # the same with a constant square (N2's C1)
step soup.relabel --set candidates                      # named theories under the 8 relabellings
step soup.rediscover --sources . --jobs 3               # R1: catalogue relations
step soup.fn split                                      # split, 300 s per candidate
step soup.dedupe --union --out dedupe2 --jobs 3         # N2's C3: union corpus (fn-test's corpus is the union fork)
step soup.novelty2 --stage pre                          # the gate before decide -> check/n2_pre.json
step soup.decide --jobs 2                               # N2's C4: flags decided
step soup.reprove --jobs 2                              # N2's C5: a second prover for every E-proved claim
step soup.fn gate                                       # levels, stops, the false-novelty rate -> check/fn_gate.json

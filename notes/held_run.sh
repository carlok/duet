# Held (PREREGISTRATION.md, "Held" and "Held: details fixed before generation"): the whole overnight run, unattended.
# Run from the repository root, alone (no stream run, no other prover jobs):
#   bash notes/held_run.sh > notes/held_run.out 2>&1
# Steps: generation (3 structures at a time, one process each) -> a run directory forked from the union corpus ->
# a verifier run (V8, no searchers, no stage c, 2 h cap) -> C3's post-run pipeline with work/held as the data root ->
# Held's gate (check/held_gate.json). Every step prints its start time (UTC); the budget is 12 h from the first.
set -u
IMG=soup:held
W="$PWD/work"
step() { echo "== $(date -u +%H:%M:%S) $*"; }

step "generate (soup.held generate --jobs 3)"
podman run --rm --name soup-held-gen -v "$W:/data" "$IMG" python3 -m soup.held generate --jobs 3 || { echo "generate failed"; exit 1; }

step "run directory work/held: matrix linked, main corpus copied, then every run's corpus (cp -n)"
[ -e "$W/held" ] && { echo "work/held exists already: stop"; exit 1; }
podman run --rm -v "$W:/data" "$IMG" python3 -m soup.t4_setup --dir held || exit 1
for d in t4-prior t4-noprior x1 x2 x3 x4 x4a x5 x6 x7 x8 x9 x10 x11 x12-f5 x12-f6; do
    [ -d "$W/$d/corpus" ] && cp -Rn "$W/$d/corpus/." "$W/held/corpus/"
done
echo "corpus files in work/held/corpus: $(ls "$W/held/corpus" | wc -l)"
podman run --rm -v "$W:/data" "$IMG" python3 -m soup.held setup --dir held || exit 1

step "verifier run (V8, 2 verifiers, no searchers, no stage c, budget 7200 s)"
podman run --name soup-held-v -v "$W:/data" -e SOUP_DATA=/data/held -e SOUP_VERIFIER=V8 "$IMG" \
    python3 -m soup.stream.supervisor --searchers 0 --verifiers 2 --rebalance 1e9 --drain-c 7200 --budget 7200 \
    --recycle-mb 1600 --mem-stop-mb 1000 --run held
echo "verifier exit $?; results: $(ls "$W/held/results" 2>/dev/null | wc -l); pending: $(ls "$W/held/queue/pending" 2>/dev/null | wc -l)"

R="podman run --rm -v $W:/data -e SOUP_DATA=/data/held -e NUMBA_CACHE_DIR=/data/.cache/numba $IMG python3 -m"
pstep() { step "$*"; $R "$@" || echo "step failed: $*"; }
pstep soup.fragments
pstep soup.dossier candidates --sources . --top 100000
pstep soup.profile --set candidates --jobs 3
pstep soup.hidden --set candidates
pstep soup.hidden --set candidates --param
pstep soup.relabel --set candidates
pstep soup.rediscover --sources . --jobs 3
pstep soup.fn split
pstep soup.dedupe --union --out dedupe2 --jobs 3
pstep soup.novelty2 --stage pre
pstep soup.decide --jobs 2
pstep soup.reprove --jobs 2
pstep soup.held gate
step "done"

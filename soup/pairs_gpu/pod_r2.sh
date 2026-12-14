#!/bin/sh
# Pairs round 2 on the GPU pod (PREREGISTRATION.md "Pairs, round 2"). Run from /root/app with nohup; log on stdout.
# Expects under /root/data/pairs/:
#   r2a/ and r2b/: probes.npz, stores.json, gates_expected.npz
#   check/check.jsonl (round 1's prover check, for gate 4); gpu/manifest.json (round 1's GPU manifest)
#   r1ref/bundle.json and r1ref/I.sha256 (round 1's bundle hashes and the sha256 of its I.npy)
# Every gate exits non-zero at its first mismatch, and set -e stops the script there.
set -e
export SOUP_DATA=/root/data NUMBA_CACHE_DIR=/root/data/.numba NUMBA_NUM_THREADS=${NUMBA_NUM_THREADS:-16} PYTHONPATH=/root/app
PY=/root/venv/bin/python
D=/root/data/pairs
step() { echo "== $* $(date -u +%FT%TZ)"; }

step "round 1 bundle from R2a's first rows"
PAIRS_ROOT=pairs/r1 $PY -m soup.pairs_gpu.prep build --src pairs/r2a --base > /dev/null
$PY -c "
import json; a = json.load(open('$D/r1ref/bundle.json')); b = json.load(open('$D/r1/bundle.json'))
bad = [k for k in a if a[k] != b.get(k)]; print('round 1 bundle arrays differing:', bad); raise SystemExit(1 if bad else 0)"
PAIRS_ROOT=pairs/r1 $PY -m soup.pairs_gpu.ref implied
if [ "$($PY -c "import numpy as np, hashlib; print(hashlib.sha256(np.load('$D/r1/I.npy').tobytes()).hexdigest())")" = "$(cut -c1-64 $D/r1ref/I.sha256)" ]; then echo "round 1 I sha256 (array bytes) equal"; else echo "round 1 I.npy differs"; exit 1; fi

step "regression: new kernel on round 1, all 26 tiles"
PAIRS_ROOT=pairs/r1 $PY -m soup.pairs_gpu.run regress --manifest pairs/gpu/manifest.json --tiles 26 --out pairs/r1/gpu \
  > $D/r1/regress.log
grep -v '"tile"' $D/r1/regress.log | cut -c1-300

for X in r2a r2b; do
  step "$X build"
  PAIRS_ROOT=pairs/$X $PY -m soup.pairs_gpu.prep build > $D/$X/build.log; cut -c1-200 $D/$X/build.log
  PAIRS_ROOT=pairs/$X $PY -m soup.pairs_gpu.ref implied
  step "$X gate 0 (CPU reference against duet)"
  PAIRS_ROOT=pairs/$X $PY -m soup.pairs_gpu.gates cpu
  step "$X gate 4 (round 1's refutations)"
  PAIRS_ROOT=pairs/$X $PY -m soup.pairs_gpu.gates store --check pairs/check
  step "$X gates 1-3"
  PAIRS_ROOT=pairs/$X $PY -m soup.pairs_gpu.run gates
  step "$X bench"
  PAIRS_ROOT=pairs/$X $PY -m soup.pairs_gpu.run bench --rows 400
done

step "budget"
$PY -c "
import json; h = sum(json.load(open(f'$D/{x}/bench.json'))['est_hi_gpu_hours'] for x in ('r2a', 'r2b'))
print('projected GPU-hours, both arms, +3 SE:', round(h, 3)); raise SystemExit(1 if h > 3 else 0)"

for X in r2a r2b; do
  step "$X sweep"
  PAIRS_ROOT=pairs/$X $PY -m soup.pairs_gpu.run sweep --out pairs/$X/gpu > $D/$X/sweep.log
  grep -v '"tile"' $D/$X/sweep.log | cut -c1-600
done

step "r2b first tile of 2e7 pairs, GPU and CPU"
PAIRS_ROOT=pairs/r2b $PY -m soup.pairs_gpu.run sweep --out pairs/r2b/t0gpu --tile 2e7 --tiles 1 > /dev/null
PAIRS_ROOT=pairs/r2b $PY -m soup.pairs_gpu.sweep_cpu --out pairs/r2b/t0cpu --tile 2e7 --tiles 1 > /dev/null
$PY -c "
import json; g = json.load(open('$D/r2b/t0gpu/manifest.json'))['tiles'][0]; c = json.load(open('$D/r2b/t0cpu/manifest.json'))['tiles'][0]
ks = ('a0', 'a1', 'n', 'nsyn', 'packed', 'syn_pidx', 'syn_hash', 'syn_aux'); bad = [k for k in ks if g[k] != c[k]]
print('r2b tile 0 (rows', g['a0'], '-', g['a1'], ') GPU vs CPU differing:', bad); raise SystemExit(1 if bad else 0)"

step "transition tables"
PAIRS_ROOT=pairs/r2b $PY -m soup.pairs_gpu.compare --a pairs/r1/gpu --b pairs/r2a/gpu --out pairs/r2a/vs_r1.json
PAIRS_ROOT=pairs/r2b $PY -m soup.pairs_gpu.compare --a pairs/r1/gpu --b pairs/r2b/gpu --out pairs/r2b/vs_r1.json
PAIRS_ROOT=pairs/r2b $PY -m soup.pairs_gpu.compare --a pairs/r2a/gpu --b pairs/r2b/gpu --out pairs/r2b/vs_r2a.json

step "compress"
for X in r2a r2b; do
  cd $D/$X/gpu
  zstd -T16 -q -f -k packed.u32 syn_aux.u64 syn_hash.u64 syn_pidx.i64
  sha256sum packed.u32 syn_aux.u64 syn_hash.u64 syn_pidx.i64 > SHA256SUMS.raw
  cp ../bench.json ../stores.json ../bundle.json . ; cp ../vs_*.json . 2>/dev/null || true
  sha256sum *.zst *.npz *.npy *.json *.jsonl > SHA256SUMS
done
step done

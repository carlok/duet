#!/bin/sh
# Open24, after the search: CaDiCaL on Kissat's quick "none" results, the prover facts, the summary.
# Run from the repository root, under caffeinate, once the container soup-open24 has ended.
set -e
podman wait soup-open24 > /dev/null
RUN="podman run --rm -i -e PYTHONPATH=/app -v $PWD/soup:/app/soup:ro -v $PWD/work:/data soup-sat python3 -"
$RUN again /data/orbits/again.jsonl < notes/open24.py > notes/open24_again.out 2>&1
$RUN facts < notes/open24.py > notes/open24_facts.out 2>&1
$RUN summary < notes/open24.py > notes/open24.out 2>&1
date -u >> notes/open24.out

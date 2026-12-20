#!/bin/sh
# Compile every file in Settled/ (core Lean 4.35.0, no Mathlib) and list the axioms of the theorems stated from the census's laws:
#   podman run --rm --network none -v "$PWD/lean:/src:ro" soup-lean sh /src/check_settled.sh
# Fails on any error, on `sorryAx`, and on any axiom other than propext, Classical.choice and Quot.sound.
cd "$(dirname "$0")/Settled" || exit 2
bad=0; n=0
for f in *.lean; do
  out=$(timeout 900 lean -DmaxHeartbeats=1000000 "$f" 2>&1) || { echo "FAILED $f"; bad=1; }
  ax=$(echo "$out" | grep "CensusCheck\.settled")
  n=$((n + $(echo "$ax" | grep -c .)))
  if echo "$ax" | grep -oE '\[.*\]' | tr -d '[] ' | tr ',' '\n' | grep -qvE '^(propext|Classical\.choice|Quot\.sound)$'; then echo "AXIOMS $f"; bad=1; fi
  echo "$f: $(echo "$ax" | grep -c .) theorems"
done
echo "$n theorems, failures: $bad"
exit $bad

#!/bin/sh
# Check the modules that import no Mathlib (FiniteOnly, Rotation, RotationSets), with the same axiom audit as check.sh. Needs only Lean 4.35.0:
#   podman run --rm -v "$PWD/lean:/src:ro" soup-lean sh /src/check_core.sh
set -eu
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
build=$(mktemp -d)
mkdir -p "$build/Duet"
export LEAN_PATH="$build"
cd "$src"
for f in Duet/*.lean; do
  grep -q '^import' "$f" && continue
  m=$(basename "$f" .lean)
  lean -DwarningAsError=true -o "$build/Duet/$m.olean" "$f" > /dev/null
  echo "import Duet.$m" >> "$build/Duet.lean"
  echo "checked Duet.$m"
done
(cd "$build" && lean -DwarningAsError=true -o "$build/Duet.olean" Duet.lean)
lean -DwarningAsError=true verification/Audit.lean

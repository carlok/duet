#!/bin/sh
# Manifest of the local data (work/), for an OpenTimestamps stamp. Runs in the soup-ots image, from the dated folder
# (see stamps/README.md):
#   podman run --rm -v "$PWD/work:/data:ro" -v "$PWD/work/stamps/$D:/lists" -v "$PWD/stamps:/s" soup-ots \
#       sh -c "cd /s/$D && sh /s/manifest.sh $(git rev-parse HEAD)"
# Writes SHA256SUMS in the current folder: the git commit, then one line per entry of work/ (files: their SHA-256;
# directories: the SHA-256 of the sorted per-file list, kept locally in /lists/<dir>.sha256 and reproducible from the
# data). work/stamps itself is left out.
set -eu
out="$(pwd)/SHA256SUMS"
cd /data
printf 'commit %s\n' "$1" > "$out"
for e in $(ls -A | LC_ALL=C sort); do
  [ "$e" = stamps ] && continue
  if [ -f "$e" ]; then
    sha256sum "$e" >> "$out"
  else
    find "$e" -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum > "/lists/$e.sha256"
    printf '%s  %s/  files=%s\n' "$(sha256sum < "/lists/$e.sha256" | cut -d' ' -f1)" "$e" "$(wc -l < "/lists/$e.sha256")" >> "$out"
  fi
done

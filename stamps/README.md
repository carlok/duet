# Timestamps of the local data

The repository holds the code, the preregistrations, the journals and every reported number. The result files and
corpora behind them (`work/`, 4.6 GB on 29 Nov 2026) stay local. To fix their content in time without publishing them,
each dated folder here holds:

- `SHA256SUMS`: the git commit at stamping time, then one SHA-256 per entry of `work/`. For a directory, it is the
  SHA-256 of its sorted per-file checksum list (`find <dir> -type f | sort | xargs sha256sum`), kept locally in
  `work/stamps/<date>/` and reproducible from the data.
- `SHA256SUMS.ots`: an [OpenTimestamps](https://opentimestamps.org) proof for `SHA256SUMS`. Only its hash leaves the
  machine, sent to the public calendar servers. They anchor it in the Bitcoin blockchain within hours.

Commands (Podman only; image `soup-ots` from `stamps/Containerfile`, opentimestamps-client 0.7.2):

    podman build -t soup-ots stamps
    D=2026-11-29; mkdir -p "work/stamps/$D" "stamps/$D"
    podman run --rm -v "$PWD/work:/data:ro" -v "$PWD/work/stamps/$D:/lists" -v "$PWD/stamps:/s" soup-ots \
        sh -c "cd /s/$D && sh /s/manifest.sh $(git rev-parse HEAD)"
    podman run --rm -v "$PWD/stamps/$D:/out" soup-ots ots stamp SHA256SUMS
    podman run --rm -v "$PWD/stamps/$D:/out" soup-ots ots upgrade SHA256SUMS.ots    # hours later: the Bitcoin attestation
    podman run --rm -v "$PWD/stamps/$D:/out" soup-ots ots info SHA256SUMS.ots

To check the data against a stamp: regenerate the per-directory lists from `work/` and compare the digests with
`SHA256SUMS`, then check the proof with `ots verify` (a Bitcoin node) or by comparing the attested block's Merkle root
with a block explorer.

Also archived: the repository itself, by Software Heritage (save request 2706350, 29 Nov 2026).

## 2026-11-29

- `SHA256SUMS`: `work/` at commit 849e7f2 (after Phase 1 of the review of bd131ec), 37 entries; manifest built in 16.6 min.
- `release-SHA256SUMS`: the assets of the GitHub release `data-2026-11-29` (results 15.2 MiB, corpora 57.9 MiB).
- Both stamped on 29 Nov 2026 (calendars a.pool and b.pool.opentimestamps.org, a.pool.eternitywall.com,
  ots.btc.catallaxy.com). The `.ots` files are pending until `ots upgrade` adds the Bitcoin attestation.

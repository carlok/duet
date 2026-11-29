"""Build the assets of a data release from work/ (read-only), in a container:

    podman run --rm -e PRIVATE_PATTERNS="..." -v "$PWD/work:/data:ro" -v "$OUT:/out" -v "$PWD/stamps:/s:ro" soup \
        python3 /s/release.py 2026-11-29

Assets (each under 1.9 GiB, GitHub's limit is 2 GiB per file; larger ones are split into numbered parts):
- duet-results-<date>.tar.gz: every result, check and run file in JSON or text form (results/, check/, runs/,
  journal/ of every run directory, the top-level JSON files). Left out: logs and post-run traces (*.log, *.err: some
  hold local paths), queues, the build matrices (reproducible, tests/matrix.sha256), work/check/orig and
  work/check/smoke (old copies), work/census (not published), work/stamps.
- duet-corpora-<date>.tar.gz: every corpus structure once (corpus/<n>_<hash>.npz; forks copy files under the same
  name), and corpus-lists/<dir>.txt, the files each run directory's corpus held.
- SHA256SUMS of the assets, and contents-<asset>.txt listings.
Any file whose text matches a private pattern is left out and listed in excluded.txt.
"""
import glob
import hashlib
import os
import re
import sys
import tarfile

DATA, OUT = '/data', '/out'
PRIVATE = re.compile(os.environ['PRIVATE_PATTERNS'].encode())     # a regex given at run time; never committed
SKIP_DIRS = {'census', 'stamps', 'logs', 'queue', 'corpus'}
SKIP_PATHS = {'check/orig', 'check/smoke'}
TEXT = ('.json', '.jsonl', '.txt', '.md', '.out')
LIMIT = 1900 * 2 ** 20


def result_files():
    out = []
    for root, dirs, files in os.walk(DATA):
        rel = os.path.relpath(root, DATA)
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and os.path.normpath(os.path.join(rel, d)) not in SKIP_PATHS)
        for f in sorted(files):
            if f.endswith(TEXT): out.append(os.path.normpath(os.path.join(rel, f)))
    return out


def corpus_dirs():
    return ['corpus'] + sorted(os.path.relpath(p, DATA) for p in glob.glob(f'{DATA}/*/corpus') if 'census' not in p)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def split(path):
    if os.path.getsize(path) <= LIMIT: return [path]
    parts = []
    with open(path, 'rb') as fh:
        for k in range(1000):
            b = fh.read(LIMIT)
            if not b: break
            p = f'{path}.part{k:02d}'
            open(p, 'wb').write(b); parts.append(p)
    os.unlink(path)
    return parts


def main(date):
    excluded, assets = [], []
    files = result_files()
    keep = []
    for f in files:
        if PRIVATE.search(open(os.path.join(DATA, f), 'rb').read()): excluded.append(f)
        else: keep.append(f)
    name = f'{OUT}/duet-results-{date}.tar.gz'
    with tarfile.open(name, 'w:gz') as tar:
        for f in keep: tar.add(os.path.join(DATA, f), arcname=f)
    open(f'{OUT}/contents-results.txt', 'w').write('\n'.join(keep) + '\n')
    assets += split(name)
    print(f'results: {len(keep)} files ({len(excluded)} excluded)', flush=True)

    seen, lists = {}, {}
    for d in corpus_dirs():
        fs = sorted(os.listdir(os.path.join(DATA, d)))
        lists[d] = fs
        for f in fs: seen.setdefault(f, d)
    name = f'{OUT}/duet-corpora-{date}.tar.gz'
    with tarfile.open(name, 'w:gz') as tar:
        for f, d in sorted(seen.items()): tar.add(os.path.join(DATA, d, f), arcname=f'corpus/{f}')
        os.makedirs('/tmp/lists', exist_ok=True)
        for d, fs in lists.items():
            p = f"/tmp/lists/{d.replace('/', '_')}.txt"
            open(p, 'w').write('\n'.join(fs) + '\n')
            tar.add(p, arcname=f"corpus-lists/{d.replace('/', '_')}.txt")
    assets += split(name)
    print(f'corpora: {len(seen)} unique structures from {len(lists)} directories', flush=True)

    open(f'{OUT}/excluded.txt', 'w').write('\n'.join(excluded) + '\n')
    with open(f'{OUT}/SHA256SUMS', 'w') as fh:
        for a in assets + [f'{OUT}/contents-results.txt']:
            fh.write(f'{sha256(a)}  {os.path.basename(a)}\n')
    for a in assets: print(f'  {os.path.basename(a)}: {os.path.getsize(a) / 2 ** 20:.1f} MiB')


if __name__ == '__main__':
    main(sys.argv[1])

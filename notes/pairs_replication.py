"""Pairs: the CPU replication (work/pairs/cpu, Mac, 8 threads) against the GPU sweep (work/pairs/gpu).
Overall stream hashes, the 26 GPU tiles re-hashed from the CPU's raw streams at the GPU's boundaries, and every array
of the aggregates. Run: podman run --rm -i -v "$PWD/work:/data:ro" soup:fn python3 - < notes/pairs_replication.py"""
import hashlib, json, os
import numpy as np
A = os.environ.get("PAIRS_ARM", "")   # round 2: -e PAIRS_ARM=r2a/ (output notes/pairs_r2a_replication.out)
g = json.load(open(f'/data/pairs/{A}gpu/manifest.json')); c = json.load(open(f'/data/pairs/{A}cpu/manifest.json'))
print('overall streams equal:', g['streams'] == c['streams'], {k: v[:16] for k, v in c['streams'].items()})
print('GPU tiles', len(g['tiles']), 'CPU tiles', len(c['tiles']), 'CPU backend', c['backend'], c.get('threads'),
      'CPU secs', c['secs'], 'GPU secs', g['secs'])
W = {'packed.u32': 4, 'syn_pidx.i64': 8, 'syn_hash.u64': 8, 'syn_aux.u64': 8}
bad, s = [], 0
fh = {k: open(f'/data/pairs/{A}cpu/{k}', 'rb') for k in W}
for t in g['tiles']:
    for k, w in W.items():
        n = t['n'] if k == 'packed.u32' else t['nsyn']
        h = hashlib.sha256(fh[k].read(n * w)).hexdigest()
        if h != t[k.split('.')[0]]: bad.append((t['tile'], k))
print('GPU tiles re-hashed from CPU streams: mismatches', bad, '(of', 4 * len(g['tiles']), ')')
print('trailing bytes left:', {k: len(f.read(1)) for k, f in fh.items()})
for f in ('cnt.npy', 'first.npy', 'last.npy'):
    a, b = np.load(f'/data/pairs/{A}gpu/{f}'), np.load(f'/data/pairs/{A}cpu/{f}')
    print(f, 'equal' if a.shape == b.shape and np.array_equal(a, b) else 'DIFFER')
for f in ('hist.npz', 'lists.npz', 'distinct.npz'):
    a, b = np.load(f'/data/pairs/{A}gpu/{f}'), np.load(f'/data/pairs/{A}cpu/{f}')
    d = [k for k in a.files if k not in b.files or not np.array_equal(a[k], b[k])]
    print(f, 'arrays', len(a.files), 'differ:', d, 'missing in cpu:', sorted(set(a.files) - set(b.files)))

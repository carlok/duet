"""Pairs: the data release (PREREGISTRATION.md "Pairs"). Writes work/pairs/release/:

  sets.npz     for the 10,000 reservoir pairs and the two top-1000 lists: pidx, A, B, |M|, nd (M has a non-degenerate
               probe), and M (duet's original probe numbers), I(A,B) and E(A,B) as CSR arrays (<name>_ptr, <name>_idx).
               Every pair is recomputed by the CPU reference; |I| and the hash of I must equal the reference's record.
  the aggregates of the sweep (hist.npz, lists.npz, distinct.npz, cnt.npy, first.npy, last.npy, manifest.json,
               log.jsonl), the pod's versions.txt, pip_freeze.txt, gates.log, bench.json, sweep.log;
  SHA256SUMS   over the files here and the compressed streams in pairs/gpu/ (*.zst).

  python3 -m soup.pairs_gpu.release [--src pairs/gpu]     (round 2: PAIRS_ROOT=pairs/r2b ... --src pairs/r2b/gpu)
"""
import hashlib
import shutil
import sys

import numpy as np

from ..paths import data
from .root import P
from .check import unpair

SMALL = ['hist.npz', 'lists.npz', 'distinct.npz', 'cnt.npy', 'first.npy', 'last.npy', 'manifest.json', 'log.jsonl',
         'versions.txt', 'pip_freeze.txt', 'gates.log', 'bench.json', 'sweep.log', 'sweep_start.txt',
         'bundle.json', 'stores.json', 'SHA256SUMS.raw', 'vs_r1.json', 'vs_r2a.json']                # round 2


def _bits(words, n):
    return np.unpackbits(np.ascontiguousarray(words).view(np.uint8), bitorder='little')[:n].astype(bool)


def sets(R, pidx):
    b = R.b
    NL, NP = R.NL, len(b['perm'])
    A, B = unpair(pidx, NL)
    cols = {k: [] for k in ('M', 'I', 'E')}
    nm, nd = [], []
    for a, c in zip(A.tolist(), B.tolist()):
        rec, E = R.E(a, c)
        M = np.sort(b['perm'][_bits(b['LMw'][a] & b['LMw'][c], NP)])
        I = np.union1d(np.union1d(np.flatnonzero(_bits(R.I[a], NL)), np.flatnonzero(_bits(R.I[c], NL))), E)
        assert len(M) == rec[0] and len(I) == rec[7], (a, c)
        h = np.uint64(0)
        with np.errstate(over='ignore'):
            h = np.sum(R.HL[I], dtype=np.uint64)
        assert h == np.int64(rec[12]).view(np.uint64), (a, c)
        cols['M'].append(M); cols['I'].append(I); cols['E'].append(np.sort(E))
        nm.append(rec[0]); nd.append(rec[1] > 0)
    out = {'pidx': np.asarray(pidx, np.int64), 'A': A, 'B': B, 'nm': np.array(nm, np.int32), 'nd': np.array(nd)}
    for k, v in cols.items():
        out[k + '_ptr'] = np.concatenate([[0], np.cumsum([len(x) for x in v])]).astype(np.int64)
        out[k + '_idx'] = np.concatenate(v).astype(np.int32)
    return out


def main(argv):
    from .ref import Ref, load
    src = data(argv[argv.index('--src') + 1] if '--src' in argv else 'pairs/gpu')
    out = P('release')                                   # pairs/release; round 2: PAIRS_ROOT=pairs/r2a, pairs/r2b
    out.mkdir(parents=True, exist_ok=True)
    R = Ref(load(P('bundle.npz')), np.load(P('I.npy')))
    L = np.load(src / 'lists.npz')
    parts = {}
    for name, key, val in (('reservoir', 'res_pidx', 'res_key'), ('top_E', 'top_E', 'top_E_n'),
                           ('top_4', 'top_4', 'top_4_n')):
        o = np.lexsort((L[key], L[val])) if name == 'reservoir' else np.lexsort((L[key], -L[val]))
        s = sets(R, L[key][o])
        parts.update({f'{name}_{k}': v for k, v in s.items()})
        parts[f'{name}_{"key" if name == "reservoir" else "value"}'] = L[val][o]
        print(name, len(o), 'pairs; median |E|', float(np.median(np.diff(s['E_ptr']))), flush=True)
    np.savez_compressed(out / 'sets.npz', **parts)
    for f in SMALL:
        if (src / f).exists():
            shutil.copy2(src / f, out / f)
    lines = []
    for p in sorted(out.iterdir()) + sorted(src.glob('*.zst')):
        if p.name in ('SHA256SUMS', 'README.txt') or p.name.startswith('.'):
            continue
        h = hashlib.sha256()
        with open(p, 'rb') as fh:
            for chunk in iter(lambda: fh.read(1 << 24), b''):
                h.update(chunk)
        lines.append(f'{h.hexdigest()}  {p.name}')
    (out / 'SHA256SUMS').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main(sys.argv[1:])

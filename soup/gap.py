"""Gap (review of bd131ec; PREREGISTRATION.md, "Review of bd131ec"): distance to the variety of the 2-element models.
Post hoc; nothing here enters the search.

    python -m soup.gap measure --set calib|candidates   -> check/gap_<set>.json
    python -m soup.gap test                             -> the calibration tests (needs gap_calib.json)
    python -m soup.gap prove --set candidates           -> E checks the covers on a sample (deviation 19)

L2(T): the laws (order <= 4) true in every 2-element model of T; exact, since all 256 pairs of 2-element tables are
base probes. gap(T) = L2(T) minus the laws true in every union-corpus model of T (the corpus includes the base probes,
so that set lies inside L2(T)); each gap law fails in a corpus model of T, so T does not imply it. The cover: gap laws
added greedily, each time the one after which the corpus implies the most gap laws, until it implies all of L2(T). The
E step then proves every other gap law from T + cover; the cover is checked only where E proves all of them.
"""
import argparse
import json
import sys

import numpy as np

R1 = None   # R1's 13 entries: the catalogue without the two g-dimonoid entries added after 126c5f6


def r1_entries():
    from .catalogue import KNOWN, laws_of
    return {name: laws_of(name) for name in KNOWN if 'g-dimonoid' not in name}


def t3_random():
    from .calib import jobs
    return [(f'{name}#{i}', T) for i, (name, kind, T) in enumerate(jobs(30, 11)) if kind == 'null']


def two_element(T):
    """Indices of the 2-element base probes that satisfy T, and of those the non-degenerate ones."""
    from .data import NONDEG, SIZES, sat_base, unpack_probes
    sat = unpack_probes(sat_base(T)) & (SIZES == 2)
    return np.flatnonzero(sat), np.flatnonzero(sat & NONDEG)


def l2(T):
    from .data import PM, unpack_laws
    idx, _ = two_element(T)
    if not len(idx): return None
    return unpack_laws(np.bitwise_and.reduce(PM[idx], axis=0))


def structures(C, T):
    """Packed law rows of the corpus structures (base and found) that satisfy T."""
    from .data import PM
    base, ext = C.sat(T)
    return np.vstack([PM[base], C.XP[ext]])


def cover(rows, gap_idx):
    """Greedy cover over the corpus: returns (cover law indices, gap laws still not implied)."""
    if not len(gap_idx): return [], []
    bits = np.unpackbits(rows, axis=1)[:, gap_idx].astype(np.float32)          # structures x gap laws: holds?
    keep = bits.min(axis=1) < 1                                                  # structures failing some gap law
    B = bits[keep]
    chosen, alive = [], np.ones(len(B), bool)
    left = np.ones(len(gap_idx), bool)
    while True:
        Bm = B[alive]
        implied = Bm.min(axis=0) >= 1 if len(Bm) else np.ones(len(gap_idx), bool)
        left = ~implied
        if not left.any(): break
        N = Bm.T @ (1 - Bm)                                                      # N[g, h]: structures with g, not h
        score = (N == 0).sum(axis=1).astype(float)
        score[~left] = -1                                                         # only laws not yet implied
        g = int(np.argmax(score))
        if score[g] < 0: break
        chosen.append(g)
        alive &= B[:, g] >= 1
    return [int(gap_idx[g]) for g in chosen], [int(gap_idx[h]) for h in np.flatnonzero(left)]


def measure_one(C, T):
    from .data import SIZES
    idx, nd = two_element(T)
    row = {'T': sorted(T), 'two_element_models': int(len(idx)), 'nondeg_two_element': int(len(nd))}
    L = l2(T)
    if L is None: return dict(row, l2=None, gap=None)
    imp = C.implied(T)
    g = L & ~imp
    gi = np.flatnonzero(g)
    cov, left = cover(structures(C, T), gi)
    return dict(row, l2=int(L.sum()), gap=int(len(gi)), gap_laws=[int(x) for x in gi], cover=cov, cover_size=len(cov),
                not_covered=left)


def sets(name):
    from .paths import data
    if name == 'calib':
        return [(n, T, 'catalogue') for n, T in r1_entries().items()] + [(n, T, 'random') for n, T in t3_random()]
    n2 = json.load(open(data('check', 'novelty2_ranking.json')))
    eleven = ('1f430506', '1238c063', 'bc43fd42', 'd0e963d9', 'd14ced44', 'de0c0cf3', '3818b88f', '55cb2c91',
              '1d0a5211', '742cc445', '97a7dfcf')
    l7 = {r['key'] for r in n2['ranked'] if r['offdiag_laws'] and not r['classical_models'] and r['related'] is None}
    return [(r['key'], r['T'], 'level8' if r['key'][:8] in eleven else 'level7' if r['key'] in l7 else 'level6')
            for r in n2['ranked']]


def measure(setname):
    from .dedupe import union_corpus
    from .paths import data
    C = union_corpus()
    print(f'union corpus: {len(C)} found structures', flush=True)
    out = []
    for name, T, group in sets(setname):
        r = dict(measure_one(C, T), name=name, group=group)
        out.append(r)
        print(f"  {group:9s} {name[:24]:24s} 2-el {r['two_element_models']:3d} (nd {r['nondeg_two_element']:2d}) "
              f"L2 {r['l2']} gap {r['gap']} cover {r.get('cover_size')}", flush=True)
    json.dump(out, open(data('check', f'gap_{setname}.json'), 'w'), indent=1)
    return out


def test():
    from .paths import data
    from .stats import fisher_two_sided, mannwhitney
    rows = json.load(open(data('check', 'gap_calib.json')))
    cat = [r for r in rows if r['group'] == 'catalogue']; rnd = [r for r in rows if r['group'] == 'random']
    a = sum(r['nondeg_two_element'] > 0 for r in cat); c = sum(r['nondeg_two_element'] > 0 for r in rnd)
    pf = fisher_two_sided(a, len(cat) - a, c, len(rnd) - c)
    x = [r['gap'] for r in cat if r['nondeg_two_element'] > 0]; y = [r['gap'] for r in rnd if r['nondeg_two_element'] > 0]
    U, p, mx, my = mannwhitney(x, y) if x and y else (None, None, None, None)
    res = {'nondeg_2el': {'catalogue': f'{a}/{len(cat)}', 'random': f'{c}/{len(rnd)}', 'fisher_p': pf},
           'gap_mannwhitney': {'n': [len(x), len(y)], 'U': U, 'p': p, 'median_catalogue': mx, 'median_random': my},
           'separates': p is not None and p < 0.01}
    json.dump(res, open(data('check', 'gap_test.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))
    return res


def prove(setname, group='level8', sample=50, seed=0, secs=30):
    """Deviation 19: E checks the cover on `sample` gap laws (seed) of each theory in `group`, and the 3-element model
    counts (up to isomorphism) of T and T + cover are recorded."""
    import random
    from .paths import data
    from .profile import all_models
    from .provers import prove_e
    rows = json.load(open(data('check', f'gap_{setname}.json')))
    for r in rows:
        if r['group'] != group or not r.get('gap') or 'proved' in r: continue
        rest = [g for g in r['gap_laws'] if g not in r['cover']]
        pick = sorted(random.Random(seed).sample(rest, min(sample, len(rest))))
        ok = [prove_e(sorted(r['T'] + r['cover']), g, cpu_limit=secs)['status'] == 'proved' for g in pick]
        m0, c0, _ = all_models(sorted(r['T']), 3); m1, c1, _ = all_models(sorted(set(r['T'] + r['cover'])), 3)
        r.update(proved=int(sum(ok)), sampled=len(pick), sample_seed=seed, cover_checked_on_sample=all(ok),
                 models3={'T': len(m0), 'T_complete': c0, 'T_plus_cover': len(m1), 'cover_complete': c1})
        print(f"  {r['name'][:24]:24s} cover {r['cover_size']}: E proves {sum(ok)} of {len(pick)} sampled gap laws; "
              f"3-element models {len(m0)} -> {len(m1)}", flush=True)
        json.dump(rows, open(data('check', f'gap_{setname}.json'), 'w'), indent=1)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['measure', 'test', 'prove'])
    ap.add_argument('--set', default='calib', choices=['calib', 'candidates'])
    ap.add_argument('--group', default='level8')
    ap.add_argument('--sample', type=int, default=50)
    a = ap.parse_args()
    if a.cmd == 'measure': measure(a.set)
    elif a.cmd == 'test': test()
    else: prove(a.set, a.group, a.sample)


if __name__ == '__main__':
    main()

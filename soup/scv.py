"""SCV (review of bd131ec; PREREGISTRATION.md, "Review of bd131ec"): SC as a property of the variety. Post hoc;
nothing here enters the search.

    python -m soup.scv run        -> check/scv.json and the test (check/scv_test.json)

For a theory T and an operation op (∘ given ·, or · given ∘), an SC presentation is a set P of at most 6 laws, each
of an SC kind for op (soup.sc.law_kind: free, constraint, tie; constraint-swap only when T proves op commutative),
with P equivalent to T (E, 30 s per law, both ways). T as written is tried first (soup.sc.classify). Otherwise P is
chosen greedily among T's union-corpus-implied laws of an SC kind: each step adds the law that excludes the most
corpus structures satisfying P but not T, until none is left (then E is asked) or 6 laws are used (then: none found).
Sets: R1's 13 entries, T3's 120 random theories, N2's level 6 (164). Reading fixed in the preregistration: SC is a
candidate disguise class if N2's level 6 has SC more often than both the catalogue and the random sample (Fisher, both
p < 0.01); otherwise descriptive.
"""
import argparse
import json

import numpy as np

KINDS_OK = ('free', 'constraint', 'tie')


def kind_masks():
    """Per op: the SC kind of every law ('constraint-swap' kept apart)."""
    from .data import TREES
    from .sc import law_kind
    out = {}
    for op in ('g', 'f'):
        k = [law_kind(L, R, op) for L, R in TREES]
        out[op] = (np.array([x in KINDS_OK for x in k]), np.array([x == 'constraint-swap' for x in k]))
    return out


def all_rows(C):
    """Packed law rows of every corpus structure, base probes first."""
    from .data import PM
    return np.vstack([np.asarray(PM), C.XP])


def bits(rows, laws):
    laws = np.asarray(laws)
    return ((rows[:, laws // 8] >> (7 - laws % 8)) & 1).astype(bool)


def greedy(rows, satT, cand, k=6):
    """Up to k laws from cand that together exclude every row satisfying them but not T; (laws, complete)."""
    if not len(cand): return [], False
    B = bits(rows[~satT], cand)                     # rows not satisfying T x candidate laws: holds?
    alive = np.ones(len(B), bool)
    P = []
    while alive.any() and len(P) < k:
        fails = (~B[alive]).sum(axis=0)
        j = int(np.argmax(fails))
        if fails[j] == 0: break
        P.append(int(cand[j])); alive &= B[:, j]
    return P, not alive.any()


def presentation(C, rows, T, op, masks, secs=30):
    from .named import law_index
    from .provers import prove_e
    from .sc import COMM, classify
    imp = C.implied(T)
    comm = False
    g = law_index(COMM[op])
    if imp is not None and imp[g]:
        comm = g in T or prove_e(sorted(T), g, processed_limit=500_000, cpu_limit=secs)['status'] == 'proved'
    as_written = classify(T, op, comm)
    if as_written != 'neither': return {'status': as_written, 'how': 'as written', 'P': sorted(T)}
    if imp is None: return {'status': 'neither', 'how': 'no corpus model'}
    ok, swap = masks[op]
    cand = np.flatnonzero(imp & (ok | (swap & comm)))
    base, ext = C.sat(T)
    satT = np.concatenate([base, ext])
    P, complete = greedy(rows, satT, cand)
    if not complete: return {'status': 'neither', 'how': f'greedy stopped at {len(P)} laws', 'P': P}
    fwd = all(prove_e(sorted(T), p, processed_limit=500_000, cpu_limit=secs)['status'] == 'proved' for p in P if p not in T)
    bwd = fwd and all(prove_e(sorted(P), t, processed_limit=500_000, cpu_limit=secs)['status'] == 'proved'
                      for t in T if t not in P)
    if fwd and bwd:
        return {'status': classify(P, op, comm), 'how': 'found (E both ways)', 'P': P}
    return {'status': 'neither', 'how': 'E did not prove the equivalence', 'P': P}


def sets():
    from .gap import r1_entries, t3_random
    from .paths import data
    n2 = json.load(open(data('check', 'novelty2_ranking.json')))
    return ([(n, T, 'catalogue') for n, T in r1_entries().items()] + [(n, T, 'random') for n, T in t3_random()]
            + [(r['key'], r['T'], 'n2_level6') for r in n2['ranked']])


def test(rows):
    from .stats import fisher_two_sided
    sc = lambda r: r['circ_given_dot']['status'] != 'neither' or r['dot_given_circ']['status'] != 'neither'
    grp = {g: [r for r in rows if r['group'] == g] for g in ('catalogue', 'random', 'n2_level6')}
    k = {g: sum(sc(r) for r in rs) for g, rs in grp.items()}
    n = {g: len(rs) for g, rs in grp.items()}
    p_cat = fisher_two_sided(k['n2_level6'], n['n2_level6'] - k['n2_level6'], k['catalogue'], n['catalogue'] - k['catalogue'])
    p_rnd = fisher_two_sided(k['n2_level6'], n['n2_level6'] - k['n2_level6'], k['random'], n['random'] - k['random'])
    share = {g: k[g] / n[g] for g in k}
    disguise = (p_cat < 0.01 and p_rnd < 0.01 and share['n2_level6'] > share['catalogue']
                and share['n2_level6'] > share['random'])
    found = {g: sum(r['circ_given_dot'].get('how') == 'found (E both ways)' or
                    r['dot_given_circ'].get('how') == 'found (E both ways)' for r in rs) for g, rs in grp.items()}
    return {'SC (some direction)': {g: f'{k[g]}/{n[g]}' for g in k}, 'of them found beyond the written laws': found,
            'fisher_p_vs_catalogue': p_cat, 'fisher_p_vs_random': p_rnd,
            'reading': 'candidate disguise class' if disguise else 'descriptive only'}


def run():
    from .dedupe import union_corpus
    from .paths import data
    C = union_corpus()
    rows_all = all_rows(C)
    masks = kind_masks()
    print(f'union corpus: {len(C)} found structures; SC-kind laws: '
          f'∘ {int(masks["g"][0].sum())} (+{int(masks["g"][1].sum())} swap), '
          f'· {int(masks["f"][0].sum())} (+{int(masks["f"][1].sum())} swap)', flush=True)
    out = []
    for name, T, group in sets():
        r = {'name': name, 'T': sorted(T), 'group': group,
             'circ_given_dot': presentation(C, rows_all, sorted(T), 'g', masks),
             'dot_given_circ': presentation(C, rows_all, sorted(T), 'f', masks)}
        out.append(r)
        print(f"  {group:9s} {name[:24]:24s} ∘|·: {r['circ_given_dot']['status']} ({r['circ_given_dot']['how']}); "
              f"·|∘: {r['dot_given_circ']['status']} ({r['dot_given_circ']['how']})", flush=True)
        json.dump(out, open(data('check', 'scv.json'), 'w'), indent=1)
    res = test(out)
    json.dump(res, open(data('check', 'scv_test.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['run'])
    ap.parse_args()
    run()


if __name__ == '__main__':
    main()

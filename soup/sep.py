"""Sep (review of bd131ec; PREREGISTRATION.md, "Review of bd131ec"): a model search before a pair is called unknown.
Post hoc; nothing here enters the search.

    python -m soup.sep run        -> check/sep.json, summary on stdout

For each pair that soup.dedupe --union left unknown and that model counts do not separate (fixed in the
preregistration), in both directions, under each relabelling the corpus filter passed, and for each law l of the
target: Mace4 on source + {not l} on sizes 2-6 (60 s), then Vampire FMB (60 s). A model must satisfy the source and fail
l, re-checked by soup.check_offline.check_finite. A pair is separated when every passing relabelling is refuted in at
least one direction; otherwise it stays unknown.
"""
import json
import sys

PAIRS = [('7baa92ae', 'af1aa275'), ('7baa92ae', '07aaa4d8'), ('7e9c798d', '725830a5'), ('98c6b324', 'cf580ad5')]


def refute(source, target, secs=60):
    """A checked model of source failing some law of target, or None. Returns (model dict or None, log)."""
    from .check_offline import check_finite
    from .provers import mace4, prove_vampire
    log = []
    for law in target:
        if law in source: continue
        m = mace4(sorted(source), goal=law, start=2, end=6, seconds=secs)
        F, G, how = (m['tables'][0], m['tables'][1], 'mace4') if m.get('tables') else (None, None, None)
        log.append({'law': law, 'mace4': {k: m.get(k) for k in ('size', 'searched_to', 'reason', 'secs')}})
        if F is None:
            v = prove_vampire(sorted(source), law, cpu_limit=secs, extra=('-sa', 'fmb'))
            log[-1]['vampire_fmb'] = {k: v.get(k) for k in ('status', 'secs')}
            if v.get('model') and v['model'].get('g') is not None:
                F, G, how = v['model']['f'], v['model']['g'], 'vampire fmb'
        if F is not None:
            chk = check_finite(sorted(source), [law], F, G)
            log[-1]['check'] = {k: chk.get(k) for k in ('ok', 'n', 'nondeg')}
            if chk['ok']:
                return {'law': law, 'found_by': how, 'n': len(F), 'F': F, 'G': G}, log
    return None, log


def run(secs=60):
    from .paths import data
    from .relabel import relabellings, relabel_law
    rels = dict(relabellings())
    cands = {c['key']: c for c in json.load(open(data('check', 'candidates.json')))}
    full = lambda s: next(k for k in cands if k.startswith(s))
    unknown = {(u['a'], u['b']): u['relabellings'] for u in json.load(open(data('check', 'dedupe2_candidates.json')))['unknown']}
    out = []
    for sa, sb in PAIRS:
        a, b = full(sa), full(sb)
        names = unknown.get((a, b)) or unknown.get((b, a))
        assert names is not None, (sa, sb)
        if (a, b) not in unknown: a, b = b, a
        A = cands[a]['T']; per = []
        for rn in names:
            RB = [relabel_law(t, rels[rn]) for t in cands[b]['T']]
            m1, log1 = refute(A, RB, secs)
            m2, log2 = (None, []) if m1 else refute(RB, A, secs)
            per.append({'relabelling': rn, 'separated': bool(m1 or m2),
                        'model': (dict(m1, direction='a fails a law of b') if m1 else
                                  dict(m2, direction='b fails a law of a') if m2 else None),
                        'log': log1 + log2})
            print(f"  {sa} {sb} {rn}: {'separated by ' + (m1 or m2)['found_by'] + ' n=' + str((m1 or m2)['n']) if (m1 or m2) else 'unknown'}",
                  flush=True)
        out.append({'a': a, 'b': b, 'separated': all(p['separated'] for p in per), 'relabellings': per})
    json.dump(out, open(data('check', 'sep.json'), 'w'), indent=1)
    sep = [p for p in out if p['separated']]
    print(f'separated {len(sep)} of {len(out)}: {[(p["a"][:8], p["b"][:8]) for p in sep]}')
    return out


if __name__ == '__main__':
    if sys.argv[1:2] == ['run']: run()
    else: print(__doc__)

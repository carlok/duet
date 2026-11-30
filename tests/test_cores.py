"""Cores: minimal proving subsets, their canonical form, and the controls."""
import json
import os

import pytest

from soup import cores as cr
from soup.named import law_index

L_ = lambda s: law_index(s.replace(' ', ''))


@pytest.fixture(scope='module')
def corpus():
    from soup.core import Corpus
    return Corpus()                       # the base probes: the filter is exact with any set of models


def test_absorption_pair_core(corpus):
    a, b = L_('x·(x∘y) = x'), L_('x∘(x·y) = x')
    cores, unk, calls, cert = cr.minimal_cores([a, b], L_('x·x = x'), corpus, {})
    assert [sorted(c) for c in cores] == [sorted([a, b])] and all(cert)


def test_supersets_are_not_reported(corpus):
    a, b = L_('x·(x∘y) = x'), L_('x∘(x·y) = x')
    extra = L_('x·y = y·x')
    cores, unk, calls, cert = cr.minimal_cores([a, b, extra], L_('x·x = x'), corpus, {})
    assert [sorted(c) for c in cores] == [sorted([a, b])]


def test_canonical_form_is_invariant_under_relabelling():
    from soup.relabel import relabellings, relabel_law
    S, L = [L_('x·(x∘y) = x'), L_('x∘(x·y) = x')], L_('x·x = x')
    k = cr.canon(S, L)
    for _, r in relabellings():
        rS = [relabel_law(s, r) for s in S]; rL = relabel_law(L, r)
        if rL is None or None in rS: continue
        assert cr.canon(rS, rL) == k


def test_cache_is_keyed_canonically(corpus):
    cache = {}
    a, b = L_('x·(x∘y) = x'), L_('x∘(x·y) = x')
    cr.minimal_cores([a, b], L_('x·x = x'), corpus, cache)
    _, _, calls, _ = cr.minimal_cores([a, b], L_('x·x = x'), corpus, cache)
    assert calls == 0                     # the second call is answered from the cache
    # the swapped theory and law hit the same cache entry
    _, _, calls, _ = cr.minimal_cores([L_('x∘(x·y) = x'), L_('x·(x∘y) = x')], L_('x∘x = x'), corpus, cache)
    assert calls == 0


DATA = os.environ.get('SOUP_DATA', '/data')


@pytest.mark.skipif(not os.path.exists(os.path.join(DATA, 'check', 'candidates.json')), reason='no candidates file')
def test_1f430506_core(corpus):
    cands = json.load(open(os.path.join(DATA, 'check', 'candidates.json')))
    T = sorted(next(c for c in cands if c['key'].startswith('1f430506'))['T'])
    cores, unk, calls, cert = cr.minimal_cores(T, L_('(x·x)·y = y'), corpus, {})
    assert [sorted(c) for c in cores] == [T]


def test_explained_matches_a_contained_core():
    a, b = L_('x·(x∘y) = x'), L_('x∘(x·y) = x')
    keys = {cr.ckey(cr.canon([a, b], L_('x·x = x')))}
    assert cr.explained([a, b, L_('x·y = y·x')], L_('x·x = x'), keys)
    # the relabelled theory (operations swapped) is explained too, with the relabelled law
    assert cr.explained([L_('x∘(x·y) = x'), L_('x·(x∘y) = x')], L_('x∘x = x'), keys)
    assert not cr.explained([a, L_('x·y = y·x')], L_('x·x = x'), keys)

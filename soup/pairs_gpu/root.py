"""The census's data root: work/pairs (round 1) unless PAIRS_ROOT names another folder under SOUP_DATA (round 2:
pairs/r2a, pairs/r2b). bundle.npz, I.npy, gates_expected.npz and bench.json live there."""
import os

from ..paths import data


def P(name=''):
    d = data(os.environ.get('PAIRS_ROOT', 'pairs'))
    return d / name if name else d

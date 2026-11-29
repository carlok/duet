"""soup.sep: a separating model is found and checked; an implied law gives none."""
from soup.named import law_index
from soup.sep import refute


def test_refute_finds_a_checked_model():
    comm, assoc = law_index('x·y=y·x'), law_index('(x·y)·z=x·(y·z)')
    m, log = refute([comm], [comm, assoc], secs=20)
    assert m is not None and m['law'] == assoc and 2 <= m['n'] <= 6
    assert log[-1]['check']['ok']


def test_refute_gives_none_when_the_source_implies_the_target():
    comm = law_index('x·y=y·x')
    m, log = refute([comm], [comm], secs=5)
    assert m is None and log == []

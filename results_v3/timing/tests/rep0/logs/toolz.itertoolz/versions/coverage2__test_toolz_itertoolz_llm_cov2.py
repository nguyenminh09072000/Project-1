"""Additional regression test targeting the last uncovered arc in toolz.itertoolz.

The uncovered arc is ``join`` line 896: ``elif right_default != no_default:``
evaluating to False, which falls through to the generator's exit.

With ordinary values this arc cannot be reached. The three branch conditions
(``left == nd and right == nd``, ``left != nd and right == nd``,
``right != nd``) are exhaustive for any consistent equality, so one of the
first two is always taken or the third is always true. The arc is only
reachable when the default objects violate the usual equality contract, i.e.
``__eq__`` and ``__ne__`` return values that disagree with each other. The
test below uses such objects to exercise the fall-through and documents the
resulting behaviour: no pairs are produced and the right sequence is never
consumed.
"""

from toolz.itertoolz import join


def _identity(x):
    return x


class _NonReflexiveDefault:
    """Sentinel-like object whose __eq__ and __ne__ deliberately disagree.

    Every comparison against the library's internal ``no_default`` sentinel
    reports "not equal" through both ``==`` and ``!=``. This makes all three
    join-mode conditions false at once, so no join branch is selected.
    """

    def __eq__(self, other):
        return False

    def __ne__(self, other):
        return False

    __hash__ = object.__hash__


def test_join_no_mode_selected_falls_through_and_yields_nothing():
    # Empty inputs: the generator body runs groupby, then no join branch is
    # selected (the elif at line 896 is false), so nothing is produced.
    result = join(
        _identity, [],
        _identity, [],
        left_default=_NonReflexiveDefault(),
        right_default=_NonReflexiveDefault(),
    )
    assert list(result) == []


def test_join_no_mode_selected_does_not_consume_right_sequence():
    # With no join mode selected the right sequence is never iterated, so a
    # consumer tracking iteration sees no items pulled from it.
    pulled = []

    def tracked_right():
        for item in [1, 2]:
            pulled.append(item)
            yield item

    result = join(
        _identity, [1],
        _identity, tracked_right(),
        left_default=_NonReflexiveDefault(),
        right_default=_NonReflexiveDefault(),
    )
    assert list(result) == []
    assert pulled == []

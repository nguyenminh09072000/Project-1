import itertools
from itertools import islice

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    merge_sorted,
    join,
    identity,
    _merge_sorted_binary_key,
)


NO_DEFAULT = toolz.itertoolz.no_default


def identity_fn(x):
    return x


class _DefeatsSentinelComparisons:
    """Compares as neither equal to nor different from the sentinel.

    ``==`` and ``!=`` both return False, so ``join`` treats it as neither
    "no default" nor "a default value" in its guard conditions.
    """

    def __eq__(self, other):
        return False

    def __ne__(self, other):
        return False


# ---------------------------------------------------------------------------
# _merge_sorted_binary_key: recursive left-half branch (line 184)
# ---------------------------------------------------------------------------

def test_private_binary_key_merge_four_sequences_recurses_left_half():
    # With four sequences mid == 2, so the left half holds two sequences and
    # the recursive call on L1 (the 'else' at line 181/184) is exercised.
    seqs = ([1, 5], [2, 6], [3, 7], [4, 8])
    result = list(_merge_sorted_binary_key(seqs, identity_fn))
    assert result == [1, 2, 3, 4, 5, 6, 7, 8]


def test_private_binary_key_merge_four_sequences_recursion_uses_key():
    # Sequences are sorted in descending order under the key -x, so the
    # recursive sub-merges must apply the key rather than plain comparison.
    seqs = ([8, 4], [7, 3], [6, 2], [5, 1])
    result = list(_merge_sorted_binary_key(seqs, lambda x: -x))
    assert result == [8, 7, 6, 5, 4, 3, 2, 1]


def test_merge_sorted_four_sequences_with_key_recurses_left_half():
    seqs = ([1, 5], [2, 6], [3, 7], [4, 8])
    result = list(merge_sorted(*seqs, key=identity))
    assert result == [1, 2, 3, 4, 5, 6, 7, 8]


def test_merge_sorted_four_sequences_with_key_and_uneven_lengths():
    seqs = ([1], [2, 6, 9], [3], [4, 5])
    result = list(merge_sorted(*seqs, key=identity))
    assert result == [1, 2, 3, 4, 5, 6, 9]


# ---------------------------------------------------------------------------
# join: guard at line 896 evaluating false (fall-through to function exit)
# ---------------------------------------------------------------------------

def test_join_right_default_neither_equal_nor_unequal_to_sentinel_yields_nothing():
    # Neither the inner-join branch, the right-join branch, nor the
    # right_default branch's guard (``right_default != no_default``) holds,
    # so the generator falls straight through to its end.
    weird = _DefeatsSentinelComparisons()
    result = list(join(identity, [1], identity, [2], right_default=weird))
    assert result == []


def test_join_right_default_neither_equal_nor_unequal_ignores_matching_keys():
    # Even when keys match, none of the branch bodies run, so nothing is
    # emitted: the join produces an empty result.
    weird = _DefeatsSentinelComparisons()
    result = list(join(identity, [1, 2], identity, [1, 2], right_default=weird))
    assert result == []


def test_join_right_default_neither_equal_nor_unequal_with_left_default_set():
    # left_default is an ordinary value, so the right-join guard at 887 is
    # considered; the right_default check at 896 is still the one that
    # fails and the function exits without emitting anything.
    weird = _DefeatsSentinelComparisons()
    result = list(join(identity, [1], identity, [2],
                       left_default=None, right_default=weird))
    assert result == []

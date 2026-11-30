import itertools

import pytest

from toolz.itertoolz import join, merge_sorted


class NeitherEqualNorUnequal:
    """Sentinel-like object whose == and != both report False.

    Used to drive the default-argument checks in ``join`` down the path where
    none of the three outer-join branches condition is satisfied.
    """

    def __eq__(self, other):
        return False

    def __ne__(self, other):
        return False

    __hash__ = object.__hash__


# ----------------------------------------------- _merge_sorted_binary_key

def test_merge_sorted_key_four_sequences_recurses_on_left_half():
    # With four sequences mid == 2, so the left half holds two sequences and
    # _merge_sorted_binary_key recurses on it (line 184).
    result = merge_sorted([1, 5], [2, 6], [3, 7], [4, 8], key=lambda x: x)
    assert list(result) == [1, 2, 3, 4, 5, 6, 7, 8]


def test_merge_sorted_key_right_half_empty_yields_all_of_left():
    # The right half recursion produces nothing, so the first next(seq2)
    # raises StopIteration and the remaining left items are yielded (line 195).
    result = merge_sorted([1, 2], [], [], key=lambda x: x)
    assert list(result) == [1, 2]


def test_merge_sorted_key_leftover_left_items_after_break_are_yielded():
    # After the inner loop breaks on val1=10 and seq2 is exhausted, the
    # remaining element 11 of seq1 must be yielded by the tail loop (line 221).
    result = merge_sorted([1, 2, 10, 11], [5, 6], key=lambda x: x)
    assert list(result) == [1, 2, 5, 6, 10, 11]


# ------------------------------------------------------------------- join

def test_join_defaults_neither_equal_nor_unequal_to_sentinel_yields_nothing():
    # Neither outer-join condition is satisfied, so the function falls through
    # the final `elif right_default != no_default` test (line 896) without
    # entering either branch and produces no output.
    weird = NeitherEqualNorUnequal()
    result = join(0, [(1, 'a')], 0, [(1, 'X')],
                  left_default=weird, right_default=weird)
    assert list(result) == []

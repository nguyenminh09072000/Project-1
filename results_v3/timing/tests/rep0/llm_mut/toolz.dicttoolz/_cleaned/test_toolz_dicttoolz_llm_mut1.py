# test_toolz_dicttoolz_llm_mut1.py
#
# Targets the three surviving mutants on the `dissoc` branch condition
# (`len(keys) < len(d) * .6`):
#   - mutant 40: `<` -> `<=`            (differs only when len(keys) == 0.6 * len(d))
#   - mutant 41: `len(d) * .6` -> `len(d) / .6`
#   - mutant 42: `len(d) * .6` -> `len(d) * 1.6`
#
# Both branches of dissoc return equal dicts, so plain equality cannot tell
# them apart. The branches differ in key ordering: the copy-and-delete branch
# keeps the input's insertion order, while the set-based branch inserts the
# remaining keys in set iteration order. For small non-negative ints, CPython
# set iteration is ascending, so the two orders differ whenever the input's
# insertion order is not ascending. The helpers below build such inputs.

import pytest

import toolz.dicttoolz

dt = toolz.dicttoolz


def make_five_shuffled():
    # Insertion order 4, 3, 1, 2, 5 is not ascending.
    return {4: 'd', 3: 'c', 1: 'a', 2: 'b', 5: 'e'}


def make_ten_descending():
    # Insertion order 9..0 is not ascending.
    return {9: 'i', 8: 'h', 7: 'g', 6: 'f', 5: 'e',
            4: 'd', 3: 'c', 2: 'b', 1: 'a', 0: 'z'}


def test_dissoc_five_keys_three_removed_is_exact_threshold_set_branch_order():
    # len(d) * 0.6 == 3.0 exactly, and len(keys) == 3, so 3 < 3.0 is False:
    # the set-based branch runs, emitting remaining keys in ascending order.
    result = dt.dissoc(make_five_shuffled(), 1, 2, 5)
    assert result == {3: 'c', 4: 'd'}
    assert list(result) == [3, 4]


def test_dissoc_five_keys_two_removed_keeps_insertion_order():
    # 2 < 3.0 is True: copy-and-delete branch keeps insertion order.
    result = dt.dissoc(make_five_shuffled(), 1)
    assert list(result) == [4, 3, 2, 5]
    assert result == {4: 'd', 3: 'c', 2: 'b', 5: 'e'}


def test_dissoc_five_keys_duplicate_keys_count_toward_threshold():
    # Duplicates count in len(keys): (1, 1, 2) has length 3, so 3 < 3.0 is
    # False and the set-based branch runs.
    result = dt.dissoc(make_five_shuffled(), 1, 1, 2)
    assert result == {3: 'c', 4: 'd', 5: 'e'}
    assert list(result) == [3, 4, 5]


def test_dissoc_six_keys_four_removed_is_above_threshold_set_branch_order():
    # len(d) * 0.6 == 3.6; 4 < 3.6 is False, so the set-based branch runs.
    d = {6: 'f', 4: 'd', 3: 'c', 1: 'a', 2: 'b', 5: 'e'}
    result = dt.dissoc(d, 1, 2, 5, 6)
    assert result == {3: 'c', 4: 'd'}
    assert list(result) == [3, 4]


def test_dissoc_ten_keys_six_removed_at_exact_threshold_set_branch_order():
    # len(d) * 0.6 == 6.0 exactly, and len(keys) == 6, so 6 < 6.0 is False:
    # the set-based branch runs. A `<=` comparison would take the copy branch
    # and preserve the descending insertion order instead.
    result = dt.dissoc(make_ten_descending(), 0, 1, 2, 4, 5, 6)
    assert result == {3: 'c', 7: 'g', 8: 'h', 9: 'i'}
    assert list(result) == [3, 7, 8, 9]


def test_dissoc_ten_keys_five_removed_below_threshold_keeps_insertion_order():
    # 5 < 6.0 is True: copy branch keeps insertion order, which is descending.
    result = dt.dissoc(make_ten_descending(), 0, 1, 2, 4, 5)
    assert result == {3: 'c', 6: 'f', 7: 'g', 8: 'h', 9: 'i'}
    assert list(result) == [9, 8, 7, 6, 3]

import itertools

from toolz.itertoolz import join, merge_sorted, no_default


def _identity(x):
    return x


class _NeitherEqualNorNotEqual:
    """Sentinel-like object: == and != both return False, so none of
    join's default checks match and the function falls through."""

    def __eq__(self, other):
        return False

    def __ne__(self, other):
        return False


# ---------------------------------------------------------------- merge_sorted (key, nested left half)

def test_merge_sorted_key_four_sequences_recurses_into_left_half():
    # With four inputs and a key, the left half (two sequences) is itself
    # merged through _merge_sorted_binary_key, exercising the recursive
    # branch for seq1 (line 184).
    result = merge_sorted([1], [3], [2], [4], key=_identity)
    assert list(result) == [1, 2, 3, 4]


def test_merge_sorted_key_four_sequences_longer_inputs():
    result = merge_sorted([1, 5], [2, 6], [3, 7], [4, 8], key=_identity)
    assert list(result) == [1, 2, 3, 4, 5, 6, 7, 8]


def test_merge_sorted_key_four_sequences_with_key_function_ties():
    # Ties between left-half sequences must still keep left-first order.
    result = merge_sorted(
        [(1, 'a')], [(1, 'b')], [(0, 'c')], [(2, 'd')],
        key=lambda pair: pair[0],
    )
    assert list(result) == [(0, 'c'), (1, 'a'), (1, 'b'), (2, 'd')]


# ---------------------------------------------------------------- join (left join, unmatched right key)

def test_join_left_join_right_item_with_no_left_match_is_skipped():
    # Right item 3 is recorded in seen_keys but has no left match, so the
    # `if key in d` test is false and nothing is yielded for it (line 905
    # falls back to the loop head). Unmatched left key 1 is then emitted.
    result = list(join(_identity, [1, 2], _identity, [2, 3], right_default='R'))
    assert result == [(2, 2), (1, 'R')]


def test_join_left_join_all_right_items_unmatched_yields_only_left_leftovers():
    result = list(join(_identity, [1, 2], _identity, [5, 6], right_default='R'))
    assert result == [(1, 'R'), (2, 'R')]


def test_join_left_join_unmatched_right_items_do_not_consume_left_keys():
    # Key 2 is matched by the second right item only; key 3 never matches.
    result = list(join(_identity, [1, 2], _identity, [3, 2, 4], right_default=None))
    assert result == [(2, 2), (1, None)]


# ---------------------------------------------------------------- join (right_default check falls through)

def test_join_right_default_neither_equal_nor_unequal_yields_nothing():
    # left_default is the module sentinel and right_default compares False
    # to it under both == and !=, so none of the join branches run.
    result = list(join(_identity, [1], _identity, [1],
                       right_default=_NeitherEqualNorNotEqual()))
    assert result == []


def test_join_default_sentinels_explicit_is_inner_join():
    # Explicitly passing the sentinel is the same as the default inner join.
    result = list(join(_identity, [1, 2], _identity, [2],
                       left_default=no_default, right_default=no_default))
    assert result == [(2, 2)]

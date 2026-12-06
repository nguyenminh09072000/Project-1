"""Additional regression tests targeting uncovered branches in toolz.itertoolz.

Notes on coverage that cannot be reached through the public API:

* ``join`` line 896 (``elif right_default != no_default:`` evaluating false,
  i.e. the implicit fall-through to the function exit). The preceding
  conditions cover every combination of ``left_default`` and
  ``right_default``: when both are ``no_default`` the first branch is taken,
  so the third ``elif`` is only ever evaluated when at least one default is
  supplied and is therefore always true. This arc is unreachable and is
  intentionally not tested.
"""

import pytest

from toolz.itertoolz import join, merge_sorted


def _identity(x):
    return x


# ---------------------------------------------------------------------------
# _merge_sorted_binary: remaining items of the first sequence after an
# early break (lines 173-175).
# ---------------------------------------------------------------------------

def test_merge_sorted_binary_yields_remaining_first_sequence_after_break():
    # seq2 is exhausted while val1=4 is pending, so the outer loop breaks,
    # yields 4 and then drains the rest of seq1 (5, 6).
    assert list(merge_sorted([4, 5, 6], [2, 3])) == [2, 3, 4, 5, 6]


# ---------------------------------------------------------------------------
# _merge_sorted_binary_key: inner-loop exhaustion (line 210-211) and the
# trailing first-sequence handling (lines 219-221).
# ---------------------------------------------------------------------------

def test_merge_sorted_key_inner_sequence_exhausted_hits_inner_else_break():
    # Second sequence runs out while the first sequence value 5 is pending.
    assert list(merge_sorted([5], [1, 2], key=_identity)) == [1, 2, 5]


def test_merge_sorted_key_remaining_first_sequence_after_break_yields_tail():
    # Pending val1=5 is yielded, then the remaining first-sequence items 6, 7
    # are drained by the trailing loop.
    assert list(merge_sorted([5, 6, 7], [1, 2], key=_identity)) == [1, 2, 5, 6, 7]


def test_merge_sorted_key_trailing_loop_with_nothing_remaining():
    # After the pending val1 is yielded there are no further first-sequence
    # items, so the trailing loop completes immediately.
    assert list(merge_sorted([5], [1, 2], key=_identity)) == [1, 2, 5]


# ---------------------------------------------------------------------------
# join: left outer join where a right item has no match (line 905 -> 902).
# ---------------------------------------------------------------------------

def test_join_left_outer_skips_right_item_without_left_match():
    # Right item 2 has no left match, so nothing is yielded for it; the
    # unmatched left item 1 is then paired with right_default.
    assert list(join(_identity, [1], _identity, [2], right_default=None)) == [(1, None)]


def test_join_left_outer_mixed_matched_and_unmatched_right_items():
    # Right item 3 is unmatched (no output), right item 2 matches, and the
    # left-only item 1 is emitted at the end.
    result = join(_identity, [1, 2], _identity, [3, 2], right_default=None)
    assert list(result) == [(2, 2), (1, None)]

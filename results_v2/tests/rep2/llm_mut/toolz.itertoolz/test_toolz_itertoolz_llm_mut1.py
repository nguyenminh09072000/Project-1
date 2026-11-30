import pytest

import toolz.itertoolz
from toolz.itertoolz import merge_sorted, partition_all, count, diff


NO_PAD = toolz.itertoolz.no_pad


class _Tagged:
    """Orders by ``v`` only, so equal values are distinguishable by ``tag``."""

    def __init__(self, v, tag):
        self.v = v
        self.tag = tag

    def __lt__(self, other):
        return self.v < other.v

    def __le__(self, other):
        return self.v <= other.v


def _tags(items):
    return [item.tag for item in items]


class _SizedLie:
    """Reports a length that differs from the number of iterated items."""

    def __len__(self):
        return 42

    def __iter__(self):
        return iter([1, 2, 3])


# ---------------------------------------------------------------------------
# _merge_sorted_binary: strict '<' on the outer comparison (mutant 35)
# ---------------------------------------------------------------------------

def test_merge_sorted_equal_head_takes_first_sequence_element_first():
    # Original: B < A is False, so the first-sequence element A is emitted
    # before the equal second-sequence element B stably.
    result = merge_sorted([_Tagged(1, 'a')], [_Tagged(1, 'b')])
    assert _tags(result) == ['a', 'b']


def test_merge_sorted_equal_head_stability_with_longer_first_sequence():
    result = merge_sorted([_Tagged(1, 'a'), _Tagged(3, 'c')],
                          [_Tagged(1, 'b'), _Tagged(3, 'd')])
    assert _tags(result) == ['a', 'b', 'c', 'd']


# ---------------------------------------------------------------------------
# _merge_sorted_binary: strict '<' in the inner loop (mutant 36)
# ---------------------------------------------------------------------------

def test_merge_sorted_inner_loop_equal_element_does_not_jump_ahead():
    # After emitting b (1 < 2), the inner loop meets c with v == 2, which is
    # not strictly less than a, so a must be emitted before c.
    result = merge_sorted([_Tagged(2, 'a')],
                          [_Tagged(1, 'b'), _Tagged(2, 'c')])
    assert _tags(result) == ['b', 'a', 'c']


# ---------------------------------------------------------------------------
# _merge_sorted_binary_key: strict '<' in the inner loop (mutant 59)
# ---------------------------------------------------------------------------

def test_merge_sorted_key_inner_loop_equal_key_does_not_jump_ahead():
    result = list(merge_sorted([(2, 'a')], [(1, 'b'), (2, 'c')],
                               key=lambda t: t[0]))
    assert result == [(1, 'b'), (2, 'a'), (2, 'c')]


# ---------------------------------------------------------------------------
# partition_all: slice length from len(seq) (mutant 139)
# ---------------------------------------------------------------------------

def test_partition_all_sequence_tail_slices_by_length_not_sentinel_position():
    # The real element NO_PAD sits inside the tail group. Slicing by
    # len(seq) % n keeps it; a binary search for the sentinel would stop
    # early at it.
    result = list(partition_all(3, [5, NO_PAD]))
    assert result == [(5, NO_PAD)]


# ---------------------------------------------------------------------------
# partition_all: binary search lower bound (mutant 140)
# ---------------------------------------------------------------------------

def test_partition_all_iterator_tail_with_sentinel_at_index_zero():
    # The whole tail group is pad-like, so the search must be able to reach
    # index 0. Original returns an empty tail; a lower bound of 1 would not.
    result = list(partition_all(4, iter([NO_PAD])))
    assert result == [()]


# ---------------------------------------------------------------------------
# partition_all: binary search midpoint (mutant 145)
# ---------------------------------------------------------------------------

def test_partition_all_iterator_tail_binary_search_midpoint():
    # Tail group is (7, NO_PAD, 9, pad). Original searches mid=2 then mid=3
    # and returns three items; a different midpoint stops at index 1.
    result = list(partition_all(4, iter([7, NO_PAD, 9])))
    assert result == [(7, NO_PAD, 9)]


# ---------------------------------------------------------------------------
# count: __len__ fast path (mutant 152)
# ---------------------------------------------------------------------------

def test_count_uses_len_when_object_defines_it():
    assert count(_SizedLie()) == 42


def test_count_falls_back_to_iteration_without_len():
    # Same items, no __len__: counting by iteration yields 3.
    assert count(iter([1, 2, 3])) == 3


# ---------------------------------------------------------------------------
# diff: exact error message (mutant 198)
# ---------------------------------------------------------------------------

def test_diff_too_few_sequences_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        list(diff((1,)))
    assert str(excinfo.value) == 'Too few sequences given (min 2 required)'


# Note: mutants 207 and 210 (items[0] -> items[1] in diff's counting) are
# equivalent to the original. A row has count(x) == N exactly when every
# element equals x, which also makes count(items[1]) == N, so the emitted
# rows are identical and no test can distinguish them.

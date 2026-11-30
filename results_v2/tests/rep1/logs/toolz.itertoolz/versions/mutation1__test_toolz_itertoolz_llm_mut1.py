import pytest

from toolz.itertoolz import (
    diff,
    merge_sorted,
    no_pad,
    partition_all,
    random_sample,
    topk,
)


class _Tie:
    """Item whose ordering is by value only, but which keeps a tag so that
    tie-breaking (which of two equal values is emitted first) is observable.
    Both < and <= are defined consistently with the value."""

    def __init__(self, value, tag):
        self.value = value
        self.tag = tag

    def __lt__(self, other):
        return self.value < other.value

    def __le__(self, other):
        return self.value <= other.value


class _SizedLie:
    """Reports a length that does not match the number of items yielded."""

    def __len__(self):
        return 4

    def __iter__(self):
        return iter([1, 2, 3])


class _FakeRandom:
    def __init__(self, values):
        self._values = iter(values)

    def random(self):
        return next(self._values)


# ---------------------------------------------------------------- merge_sorted tie-breaking (non-key)

def test_merge_sorted_equal_head_values_emit_left_sequence_first():
    # Equal values: the left sequence's item must come out first.
    result = merge_sorted([_Tie(1, 'L')], [_Tie(1, 'R')])
    assert [t.tag for t in result] == ['L', 'R']


def test_merge_sorted_equal_value_inside_inner_loop_emits_left_first():
    # Second sequence contains a value equal to the pending left value
    # while the inner loop is running; the equal right item must follow it.
    result = merge_sorted(
        [_Tie(2, 'L')],
        [_Tie(1, 'a'), _Tie(2, 'b'), _Tie(3, 'c')],
    )
    assert [t.tag for t in result] == ['a', 'L', 'b', 'c']


# ---------------------------------------------------------------- merge_sorted tie-breaking (key)

def test_merge_sorted_key_equal_key_in_inner_loop_emits_left_first():
    result = merge_sorted(
        [(2, 'L')],
        [(1, 'a'), (2, 'b'), (3, 'c')],
        key=lambda pair: pair[0],
    )
    assert list(result) == [(1, 'a'), (2, 'L'), (2, 'b'), (3, 'c')]


# ---------------------------------------------------------------- partition_all remainder from __len__

def test_partition_all_remainder_uses_len_modulo_not_float_division():
    # len() reports 4 with n=2, so the remainder is 0 and an empty tuple
    # is yielded. Float division would raise TypeError internally and fall
    # back to counting the real padding, which yields (3,) instead.
    assert list(partition_all(2, _SizedLie())) == [(1, 2), ()]


# ---------------------------------------------------------------- partition_all binary search lower bound

def test_partition_all_unsized_remainder_starting_with_sentinel_item():
    # The final group is (no_pad, no_pad): the data itself contains the
    # sentinel object. The binary search must be able to reach index 0.
    items = (x for x in [1, 2, no_pad])
    assert list(partition_all(2, items)) == [(1, 2), ()]


# ---------------------------------------------------------------- diff error message

def test_diff_too_few_sequences_error_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        list(diff((1, 2)))
    assert excinfo.value.args[0] == 'Too few sequences given (min 2 required)'


# ---------------------------------------------------------------- topk non-callable key

def test_topk_integer_key_selects_by_index_not_by_tuple_order():
    # Sorting by whole tuples would pick (3, 0); keying on index 1 picks (1, 9).
    assert topk(1, [(1, 9), (3, 0)], key=1) == ((1, 9),)


def test_topk_integer_key_orders_results_by_index_value():
    assert topk(2, [(1, 9), (3, 0)], key=1) == ((1, 9), (3, 0))


# ---------------------------------------------------------------- random_sample boundary

def test_random_sample_excludes_value_equal_to_probability():
    # random() == prob must not be selected (strict less-than).
    fake = _FakeRandom([0.1, 0.05])
    assert list(random_sample(0.1, 'ab', random_state=fake)) == ['b']

import itertools
import operator
from random import Random

import pytest

import toolz.itertoolz as itz


def _identity(x):
    return x


class _FakeRandom:
    """Object exposing a ``random`` method that returns scripted values."""

    def __init__(self, values):
        self._values = list(values)
        self.calls = 0

    def random(self):
        value = self._values[self.calls]
        self.calls += 1
        return value


class _Sized:
    def __len__(self):
        return 42

    def __iter__(self):
        raise AssertionError("count() should not iterate a sized object")


class _Indexable:
    def __getitem__(self, i):
        raise IndexError(i)


def _append_to(acc, x):
    acc.append(x)
    return acc


# ---------------------------------------------------------------------------
# module-level surface
# ---------------------------------------------------------------------------

def test_module_all_is_exact_tuple():
    assert itz.__all__ == (
        'remove', 'accumulate', 'groupby', 'merge_sorted', 'interleave',
        'unique', 'isiterable', 'isdistinct', 'take', 'drop', 'take_nth',
        'first', 'second', 'nth', 'last', 'get', 'concat', 'concatv',
        'mapcat', 'cons', 'interpose', 'frequencies', 'reduceby', 'iterate',
        'sliding_window', 'partition', 'partition_all', 'count', 'pluck',
        'join', 'tail', 'diff', 'topk', 'peek', 'peekn', 'random_sample',
    )


def test_module_all_names_exist():
    for name in itz.__all__:
        assert hasattr(itz, name)


def test_rest_is_not_exported_in_all():
    assert 'rest' not in itz.__all__


def test_no_pad_constant_value():
    assert itz.no_pad == '__no__pad__'


def test_rest_drops_first_element():
    assert list(itz.rest([1, 2, 3])) == [2, 3]


def test_rest_of_empty_is_empty():
    assert list(itz.rest([])) == []


# ---------------------------------------------------------------------------
# remove
# ---------------------------------------------------------------------------

def test_remove_drops_items_where_predicate_true():
    assert list(itz.remove(lambda x: x % 2 == 0, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_sequence_returns_empty():
    assert list(itz.remove(lambda x: True, [])) == []


def test_remove_all_items_removed():
    assert list(itz.remove(lambda x: True, [1, 2])) == []


def test_remove_keeps_all_when_predicate_always_false():
    assert list(itz.remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_none_predicate_uses_truthiness():
    assert list(itz.remove(None, [0, 1, '', 2])) == [0, '']


def test_remove_is_lazy_over_infinite_input():
    source = itertools.islice(itertools.count(), 6)
    assert list(itz.remove(lambda x: x % 2, source)) == [0, 2, 4]


# ---------------------------------------------------------------------------
# accumulate
# ---------------------------------------------------------------------------

def test_accumulate_add_without_initial():
    assert list(itz.accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_without_initial():
    assert list(itz.accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_positional_initial():
    assert list(itz.accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_with_keyword_initial():
    assert list(itz.accumulate(operator.add, [1, 2], initial=10)) == [10, 11, 13]


def test_accumulate_empty_with_initial_yields_initial_only():
    assert list(itz.accumulate(operator.add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(itz.accumulate(operator.add, [])) == []


def test_accumulate_single_element_without_initial():
    assert list(itz.accumulate(operator.add, [5])) == [5]


def test_accumulate_falsy_initial_is_used():
    assert list(itz.accumulate(operator.add, [1, 2], 0)) == [0, 1, 3]


def test_accumulate_none_initial_is_treated_as_value():
    assert next(itz.accumulate(operator.add, [1], None)) is None


def test_accumulate_accepts_iterator_input():
    assert list(itz.accumulate(operator.add, iter([1, 2, 3]))) == [1, 3, 6]


def test_accumulate_works_on_infinite_input():
    result = itertools.islice(
        itz.accumulate(operator.add, itertools.count(), 0), 4)
    assert list(result) == [0, 0, 1, 3]


def test_accumulate_is_lazy_and_calls_binop_in_order():
    calls = []

    def op(a, b):
        calls.append((a, b))
        return a + b

    gen = itz.accumulate(op, [1, 2, 3])
    assert calls == []
    assert next(gen) == 1
    assert calls == []
    assert next(gen) == 3
    assert calls == [(1, 2)]
    assert list(gen) == [6]
    assert calls == [(1, 2), (3, 3)]


# ---------------------------------------------------------------------------
# groupby
# ---------------------------------------------------------------------------

def test_groupby_empty_sequence_returns_empty_dict():
    result = itz.groupby(len, [])
    assert result == {}
    assert type(result) is dict


def test_groupby_non_callable_key_empty_sequence():
    assert itz.groupby('gender', []) == {}


def test_groupby_key_not_called_for_empty_sequence():
    def boom(x):
        raise AssertionError("key must not be called")

    assert itz.groupby(boom, []) == {}


def test_groupby_nonempty_sequence_raises_type_error():
    with pytest.raises(TypeError):
        itz.groupby(len, ['a'])


def test_groupby_non_callable_key_nonempty_raises_type_error():
    with pytest.raises(TypeError):
        itz.groupby('k', [{'k': 1}])


def test_groupby_key_is_evaluated_before_failure():
    with pytest.raises(ZeroDivisionError):
        itz.groupby(lambda x: 1 // 0, [1])


# ---------------------------------------------------------------------------
# merge_sorted and its private helpers
# ---------------------------------------------------------------------------

def test_merge_sorted_no_arguments_returns_empty_iterator():
    assert list(itz.merge_sorted()) == []


def test_merge_sorted_no_arguments_with_key_returns_empty():
    assert list(itz.merge_sorted(key=len)) == []


def test_merge_sorted_multiple_sequences_returns_only_first_sequence():
    assert list(itz.merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 3, 5]


def test_merge_sorted_three_sequences_returns_only_first():
    assert list(itz.merge_sorted([1], [2], [3])) == [1]


def test_merge_sorted_key_keyword_ignored_for_multiple_sequences():
    result = list(itz.merge_sorted([2, 3], [1, 3], key=lambda x: x // 3))
    assert result == [2, 3]


def test_merge_sorted_empty_first_of_multiple_sequences():
    assert list(itz.merge_sorted([], [1, 2])) == []


def test_merge_sorted_returns_iter_of_first_argument():
    it = iter([1, 2])
    assert itz.merge_sorted(it, [0]) is it


def test_merge_sorted_single_sequence_recurses_unboundedly():
    with pytest.raises(RecursionError):
        list(itz.merge_sorted([1, 3, 5]))


def test_merge_sorted_single_empty_sequence_recurses_unboundedly():
    with pytest.raises(RecursionError):
        list(itz.merge_sorted([]))


def test_merge_sorted_single_sequence_with_key_recurses_unboundedly():
    with pytest.raises(RecursionError):
        list(itz.merge_sorted([1, 3, 5], key=lambda x: x))


@pytest.mark.parametrize(
    "seqs, expected",
    [
        (([1, 3, 5], [2, 4, 6]), [1, 2, 3, 4, 5, 6]),
        (([1, 5], [2]), [1, 2, 5]),
        (([1], [2, 3, 4]), [1, 2, 3, 4]),
        (([1, 2], []), [1, 2]),
        (([], [1, 2]), [1, 2]),
        (([], []), []),
        (([1, 2], [1, 2]), [1, 1, 2, 2]),
        (([1, 4], [2, 5], [3, 6]), [1, 2, 3, 4, 5, 6]),
        (([1, 4], [2, 5], [3, 6], [7]), [1, 2, 3, 4, 5, 6, 7]),
    ],
)
def test_merge_sorted_binary_merges_sorted_inputs(seqs, expected):
    assert list(itz._merge_sorted_binary(seqs)) == expected


@pytest.mark.parametrize(
    "seqs, key, expected",
    [
        ((([2, 3], [1, 3])), lambda x: x // 3, [2, 1, 3, 3]),
        ((([1, 5], [2])), _identity, [1, 2, 5]),
        ((([1, 4], [2, 5], [3, 6])), _identity, [1, 2, 3, 4, 5, 6]),
        ((([], [1, 2])), _identity, [1, 2]),
        ((([1, 2], [])), _identity, [1, 2]),
    ],
)
def test_merge_sorted_binary_key_merges_sorted_inputs(seqs, key, expected):
    assert list(itz._merge_sorted_binary_key(seqs, key)) == expected


def test_merge_sorted_binary_key_is_stable_for_ties():
    a = [('a', 1), ('c', 3)]
    b = [('b', 1), ('d', 3)]
    result = list(itz._merge_sorted_binary_key((a, b), lambda p: p[1]))
    assert result == [('a', 1), ('b', 1), ('c', 3), ('d', 3)]


# ---------------------------------------------------------------------------
# interleave
# ---------------------------------------------------------------------------

def test_interleave_equal_length_sequences():
    assert list(itz.interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings():
    assert ''.join(itz.interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_first_sequence_shorter():
    assert list(itz.interleave([[1], [2, 3, 4]])) == [1, 2, 3, 4]


def test_interleave_second_sequence_shorter():
    assert list(itz.interleave([[1, 2], [3]])) == [1, 3, 2]


def test_interleave_three_sequences_with_different_exhaustion():
    assert list(itz.interleave([[1, 4], [2, 5], [3, 6]])) == [1, 2, 3, 4, 5, 6]


def test_interleave_empty_outer_sequence_yields_nothing():
    assert list(itz.interleave([])) == []


def test_interleave_single_empty_inner_sequence_yields_nothing():
    assert list(itz.interleave([[]])) == []


def test_interleave_leading_empty_sequence():
    assert list(itz.interleave([[], [1, 2]])) == [1, 2]


def test_interleave_infinite_sequences_are_lazy():
    source = itz.interleave([itertools.count(), itertools.count(100)])
    assert list(itertools.islice(source, 6)) == [0, 100, 1, 101, 2, 102]


# ---------------------------------------------------------------------------
# unique
# ---------------------------------------------------------------------------

def test_unique_removes_duplicates_preserving_order():
    assert tuple(itz.unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_no_duplicates_unchanged():
    assert tuple(itz.unique((1, 2, 3))) == (1, 2, 3)


def test_unique_empty_input():
    assert list(itz.unique([])) == []


def test_unique_with_key_keeps_first_occurrence():
    assert tuple(itz.unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_with_case_insensitive_key():
    assert list(itz.unique(['a', 'A', 'b', 'B', 'a'], key=str.lower)) == ['a', 'b']


def test_unique_explicit_none_key_same_as_default():
    assert list(itz.unique([1, 1, 2], key=None)) == [1, 2]


def test_unique_treats_equal_values_as_duplicates():
    assert list(itz.unique([1, True, 1.0, 2])) == [1, 2]


def test_unique_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        list(itz.unique([[1], [1]]))


def test_unique_unhashable_key_values_raise_type_error():
    with pytest.raises(TypeError):
        list(itz.unique([1, 2], key=lambda x: [x]))


def test_unique_is_lazy():
    gen = itz.unique(iter([1, 1, 2]))
    assert next(gen) == 1
    assert list(gen) == [2]


# ---------------------------------------------------------------------------
# isiterable
# ---------------------------------------------------------------------------

def test_isiterable_list_true():
    assert itz.isiterable([1, 2, 3]) is True


def test_isiterable_string_true():
    assert itz.isiterable('abc') is True


def test_isiterable_int_false():
    assert itz.isiterable(5) is False


def test_isiterable_none_false():
    assert itz.isiterable(None) is False


def test_isiterable_float_false():
    assert itz.isiterable(3.5) is False


def test_isiterable_iterator_true():
    assert itz.isiterable(iter([])) is True


def test_isiterable_generator_true():
    assert itz.isiterable(x for x in []) is True


def test_isiterable_dict_true():
    assert itz.isiterable({}) is True


def test_isiterable_getitem_only_object_true():
    assert itz.isiterable(_Indexable()) is True


# ---------------------------------------------------------------------------
# isdistinct
# ---------------------------------------------------------------------------

def test_isdistinct_list_true():
    assert itz.isdistinct([1, 2, 3]) is True


def test_isdistinct_list_false():
    assert itz.isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeat_is_false():
    assert itz.isdistinct("Hello") is False


def test_isdistinct_string_all_unique_is_true():
    assert itz.isdistinct("World") is True


def test_isdistinct_empty_list_is_true():
    assert itz.isdistinct([]) is True


def test_isdistinct_set_uses_length_comparison():
    assert itz.isdistinct({1, 2, 3}) is True


def test_isdistinct_dict_keys():
    assert itz.isdistinct({'a': 1, 'b': 2}) is True


def test_isdistinct_mixed_numeric_equal_values_are_duplicates():
    assert itz.isdistinct((1, 1.0)) is False


def test_isdistinct_iterator_stops_at_first_duplicate_and_consumes_it():
    it = iter([1, 2, 1, 3])
    assert itz.isdistinct(it) is False
    assert list(it) == [3]


def test_isdistinct_iterator_all_distinct():
    assert itz.isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_generator_input_with_duplicate():
    assert itz.isdistinct(x for x in [1, 2, 2]) is False


def test_isdistinct_unhashable_list_raises_type_error():
    with pytest.raises(TypeError):
        itz.isdistinct([[1], [1]])


def test_isdistinct_unhashable_iterator_raises_type_error():
    with pytest.raises(TypeError):
        itz.isdistinct(iter([[1], [1]]))


# ---------------------------------------------------------------------------
# take / drop / take_nth
# ---------------------------------------------------------------------------

def test_take_first_n():
    assert list(itz.take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_yields_nothing():
    assert list(itz.take(0, [1, 2])) == []


def test_take_more_than_length():
    assert list(itz.take(10, [1, 2])) == [1, 2]


def test_take_infinite_source():
    assert list(itz.take(3, itertools.count())) == [0, 1, 2]


def test_take_negative_raises_value_error():
    with pytest.raises(ValueError):
        itz.take(-1, [1, 2])


def test_drop_first_n_removed():
    assert list(itz.drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_returns_all():
    assert list(itz.drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_yields_nothing():
    assert list(itz.drop(10, [1, 2])) == []


def test_drop_infinite_source_is_lazy():
    assert list(itertools.islice(itz.drop(3, itertools.count()), 3)) == [3, 4, 5]


def test_drop_negative_raises_value_error():
    with pytest.raises(ValueError):
        itz.drop(-1, [1])


def test_take_nth_every_second():
    assert list(itz.take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_returns_all():
    assert list(itz.take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_over_range():
    assert list(itz.take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_larger_than_length_returns_first_only():
    assert list(itz.take_nth(10, [1, 2, 3])) == [1]


def test_take_nth_empty_sequence():
    assert list(itz.take_nth(2, [])) == []


def test_take_nth_zero_step_raises_value_error():
    with pytest.raises(ValueError):
        itz.take_nth(0, [1])


def test_take_nth_negative_step_raises_value_error():
    with pytest.raises(ValueError):
        itz.take_nth(-1, [1])


# ---------------------------------------------------------------------------
# first / second / nth / last
# ---------------------------------------------------------------------------

def test_first_string():
    assert itz.first('ABC') == 'A'


def test_first_list_single_element():
    assert itz.first([1]) == 1


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        itz.first([])


def test_first_consumes_only_one_item_from_iterator():
    it = iter([1, 2, 3])
    assert itz.first(it) == 1
    assert list(it) == [2, 3]


def test_second_string():
    assert itz.second('ABC') == 'B'


def test_second_consumes_two_items_from_iterator():
    it = iter([1, 2, 3])
    assert itz.second(it) == 2
    assert list(it) == [3]


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        itz.second([1])


def test_second_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        itz.second([])


def test_nth_string():
    assert itz.nth(1, 'ABC') == 'B'


def test_nth_tuple_zero():
    assert itz.nth(0, (1, 2)) == 1


def test_nth_negative_index_on_list():
    assert itz.nth(-1, [1, 2, 3]) == 3


def test_nth_range_sequence():
    assert itz.nth(3, range(10)) == 3


def test_nth_bytes_returns_int():
    assert itz.nth(1, b'AB') == 66


def test_nth_out_of_range_sequence_raises_index_error():
    with pytest.raises(IndexError):
        itz.nth(5, [1, 2])


def test_nth_iterator_uses_islice():
    assert itz.nth(1, iter([1, 2, 3])) == 2


def test_nth_iterator_out_of_range_raises_stop_iteration():
    with pytest.raises(StopIteration):
        itz.nth(5, iter([1, 2]))


def test_nth_iterator_negative_raises_value_error():
    with pytest.raises(ValueError):
        itz.nth(-1, iter([1]))


def test_nth_non_sequence_dict_uses_iteration_order():
    assert itz.nth(1, {'a': 1, 'b': 2}) == 'b'


def test_last_string():
    assert itz.last('ABC') == 'C'


def test_last_list():
    assert itz.last([1, 2, 3]) == 3


def test_last_iterator():
    assert itz.last(iter([1, 2, 3])) == 3


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        itz.last([])


def test_last_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        itz.last(iter([]))


def test_last_dict_returns_last_key():
    assert itz.last({'a': 1, 'b': 2}) == 'b'


# ---------------------------------------------------------------------------
# tail
# ---------------------------------------------------------------------------

def test_tail_list():
    assert itz.tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_zero_returns_whole_sequence_for_slicable():
    assert itz.tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_larger_than_length_returns_all():
    assert itz.tail(10, [1, 2]) == [1, 2]


def test_tail_string_returns_string_slice():
    assert itz.tail(2, 'abcd') == 'cd'


def test_tail_tuple_returns_tuple_slice():
    assert itz.tail(2, (1, 2, 3)) == (2, 3)


def test_tail_iterator_returns_tuple():
    assert itz.tail(2, iter([1, 2, 3, 4])) == (3, 4)


def test_tail_iterator_zero_returns_empty_tuple():
    assert itz.tail(0, iter([1, 2])) == ()


def test_tail_iterator_larger_than_length():
    assert itz.tail(5, iter([1, 2])) == (1, 2)


def test_tail_negative_on_list_uses_positive_offset():
    assert itz.tail(-1, [1, 2, 3]) == [2, 3]


def test_tail_negative_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        itz.tail(-1, iter([1, 2]))


def test_tail_empty_list():
    assert itz.tail(2, []) == []


# ---------------------------------------------------------------------------
# get and private helpers
# ---------------------------------------------------------------------------

PHONEBOOK = {
    'Alice': '555-1234',
    'Bob': '555-5678',
    'Charlie': '555-9999',
}


def test_get_string_index():
    assert itz.get(1, 'ABC') == 'B'


def test_get_negative_index():
    assert itz.get(-1, 'ABC') == 'C'


def test_get_list_of_indices_on_string():
    assert itz.get([1, 2], 'ABC') == ('B', 'C')


def test_get_dict_key():
    assert itz.get('Alice', PHONEBOOK) == '555-1234'


def test_get_list_of_dict_keys():
    assert itz.get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_list_of_keys_with_default_fills_missing():
    assert itz.get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        itz.get('Dennis', PHONEBOOK)


def test_get_missing_key_with_default_returns_default():
    assert itz.get('Dennis', PHONEBOOK, None) is None


def test_get_present_key_with_default_returns_value():
    assert itz.get('Alice', PHONEBOOK, None) == '555-1234'


def test_get_missing_index_raises_index_error():
    with pytest.raises(IndexError):
        itz.get(5, 'ABC')


def test_get_missing_index_with_default_returns_default():
    assert itz.get(5, 'ABC', 'z') == 'z'


def test_get_empty_list_index_returns_empty_tuple():
    assert itz.get([], 'ABC') == ()


def test_get_empty_list_index_with_default_returns_empty_tuple():
    assert itz.get([], 'ABC', None) == ()


def test_get_single_element_list_returns_one_tuple():
    assert itz.get([0], 'ABC') == ('A',)


def test_get_single_element_list_with_default():
    assert itz.get([0], 'ABC', None) == ('A',)


def test_get_single_key_list_on_dict_returns_one_tuple():
    assert itz.get(['Alice'], PHONEBOOK) == ('555-1234',)


def test_get_list_missing_index_raises_index_error():
    with pytest.raises(IndexError):
        itz.get([0, 5], 'ABC')


def test_get_list_missing_index_with_default():
    assert itz.get([0, 5], 'ABC', None) == ('A', None)


def test_get_list_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        itz.get(['x', 'y'], {'x': 1})


def test_get_single_missing_key_list_without_default_raises_key_error():
    with pytest.raises(KeyError):
        itz.get(['z'], {'x': 1})


def test_get_list_index_on_list_sequence():
    assert itz.get([0, 2], [10, 20, 30]) == (10, 30)


def test_get_list_index_on_tuple_sequence():
    assert itz.get([0, 1], (5, 6)) == (5, 6)


def test_get_tuple_index_on_string_raises_type_error():
    with pytest.raises(TypeError):
        itz.get((0, 1), 'ABC')


def test_get_non_subscriptable_with_default_returns_default():
    assert itz.get(1, 5, 'd') == 'd'


def test_get_non_subscriptable_without_default_raises_type_error():
    with pytest.raises(TypeError):
        itz.get(1, 5)


def test_get_list_index_on_non_subscriptable_with_default_raises_type_error():
    with pytest.raises(TypeError):
        itz.get([0], 5, 'd')


def test_get_list_index_on_none_without_default_raises_type_error():
    with pytest.raises(TypeError):
        itz.get([0], None)


def test_get_non_subscriptable_index_on_none_with_default():
    assert itz.get(0, None, 'd') == 'd'


def test_getter_integer_index():
    assert itz.getter(0)('ABC') == 'A'


def test_getter_dict_key():
    assert itz.getter('k')({'k': 7}) == 7


def test_getter_single_element_list_returns_tuple():
    assert itz.getter([0])('ABC') == ('A',)


def test_getter_multi_element_list_returns_tuple():
    assert itz.getter([0, 2])('ABC') == ('A', 'C')


def test_getter_empty_list_returns_empty_tuple_for_any_input():
    assert itz.getter([])(None) == ()


def test_getter_single_element_list_missing_index_raises():
    with pytest.raises(IndexError):
        itz.getter([5])([1])


def test__get_present_index():
    assert itz._get(0, 'ABC', 'd') == 'A'


def test__get_missing_index_returns_default():
    assert itz._get(9, 'ABC', 'd') == 'd'


def test__get_missing_key_returns_default():
    assert itz._get('x', {}, None) is None


def test__get_type_error_propagates():
    with pytest.raises(TypeError):
        itz._get(0, None, 'd')


# ---------------------------------------------------------------------------
# concat / concatv / mapcat / cons / interpose
# ---------------------------------------------------------------------------

def test_concat_flattens_and_skips_empty():
    assert list(itz.concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_no_iterables():
    assert list(itz.concat([])) == []


def test_concat_accepts_generator_of_iterables():
    assert list(itz.concat(x for x in [[1], [2]])) == [1, 2]


def test_concat_strings_yields_characters():
    assert list(itz.concat(['ab', 'cd'])) == ['a', 'b', 'c', 'd']


def test_concat_infinite_first_blocks_rest():
    assert list(itertools.islice(itz.concat([itertools.count(), [99]]), 3)) == [0, 1, 2]


def test_concatv_variadic():
    assert list(itz.concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments():
    assert list(itz.concatv()) == []


def test_concatv_infinite_first_blocks_rest():
    assert list(itertools.islice(itz.concatv(itertools.count(), [99]), 3)) == [0, 1, 2]


def test_mapcat_uppercases_each_inner_sequence():
    result = list(itz.mapcat(lambda s: [c.upper() for c in s],
                             [["a", "b"], ["c", "d", "e"]]))
    assert result == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_repeats_items():
    assert list(itz.mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_mapcat_empty_outer_sequence():
    assert list(itz.mapcat(lambda x: [x], [])) == []


def test_mapcat_function_returning_empty_lists():
    assert list(itz.mapcat(lambda x: [], [1, 2])) == []


def test_cons_prepends_element():
    assert list(itz.cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty_sequence():
    assert list(itz.cons(0, [])) == [0]


def test_cons_onto_infinite_sequence():
    assert list(itertools.islice(itz.cons(0, itertools.count(1)), 3)) == [0, 1, 2]


def test_interpose_basic():
    assert list(itz.interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_no_separator():
    assert list(itz.interpose(0, [5])) == [5]


def test_interpose_none_as_separator():
    assert list(itz.interpose(None, [1, 2])) == [1, None, 2]


def test_interpose_accepts_iterator():
    assert list(itz.interpose('-', iter(['a', 'b']))) == ['a', '-', 'b']


def test_interpose_empty_sequence_raises_stop_iteration():
    with pytest.raises(StopIteration):
        itz.interpose('a', [])


def test_interpose_infinite_sequence_is_lazy():
    result = itertools.islice(itz.interpose('x', itertools.count()), 5)
    assert list(result) == [0, 'x', 1, 'x', 2]


# ---------------------------------------------------------------------------
# frequencies
# ---------------------------------------------------------------------------

def test_frequencies_counts_values():
    result = itz.frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_returns_empty_dict():
    result = itz.frequencies([])
    assert result == {}
    assert type(result) is dict


def test_frequencies_string_characters():
    assert itz.frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_equal_values_share_a_bucket():
    assert itz.frequencies([1, 1.0, True]) == {1: 3}


def test_frequencies_key_insertion_order():
    assert list(itz.frequencies(['b', 'a', 'b'])) == ['b', 'a']


def test_frequencies_generator_input():
    assert itz.frequencies(x for x in [1, 1, 2]) == {1: 2, 2: 1}


def test_frequencies_unhashable_raises_type_error():
    with pytest.raises(TypeError):
        itz.frequencies([[1]])


# ---------------------------------------------------------------------------
# reduceby
# ---------------------------------------------------------------------------

def _iseven(x):
    return x % 2 == 0


def test_reduceby_sum_by_parity_without_init():
    assert itz.reduceby(_iseven, operator.add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_product_by_parity_without_init():
    assert itz.reduceby(_iseven, operator.mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_with_constant_init_and_dict_records():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = itz.reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_creates_fresh_accumulator_per_group():
    result = itz.reduceby(_iseven, lambda acc, x: acc + [x],
                          [1, 2, 3, 4, 1, 2, 3], list)
    assert result == {False: [1, 3, 1, 3], True: [2, 4, 2]}


def test_reduceby_non_callable_init_is_shared_between_groups():
    result = itz.reduceby(lambda x: x % 2, _append_to, [1, 2, 3], [])
    assert result[1] == [1, 2, 3]
    assert result[0] is result[1]


def test_reduceby_non_callable_zero_init():
    assert itz.reduceby(lambda x: x % 2, operator.add, [1, 3], 0) == {1: 4}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert itz.reduceby(_iseven, operator.add, []) == {}


def test_reduceby_single_item_without_init_uses_item():
    assert itz.reduceby(_iseven, operator.add, [4]) == {True: 4}


def test_reduceby_non_callable_key_uses_indexing():
    result = itz.reduceby(0, lambda acc, x: acc + x[1],
                          [(1, 2), (1, 3), (2, 5)], 0)
    assert result == {1: 5, 2: 5}


def test_reduceby_none_init_is_used_as_value_and_fails():
    with pytest.raises(TypeError):
        itz.reduceby(_iseven, operator.add, [1, 2], None)


# ---------------------------------------------------------------------------
# iterate
# ---------------------------------------------------------------------------

def test_iterate_increment():
    assert list(itertools.islice(itz.iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(itertools.islice(itz.iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_applies_function_only_on_demand():
    calls = []

    def f(x):
        calls.append(x)
        return x + 1

    it = itz.iterate(f, 0)
    assert calls == []
    assert next(it) == 0
    assert calls == []
    assert next(it) == 1
    assert calls == [0]


# ---------------------------------------------------------------------------
# sliding_window
# ---------------------------------------------------------------------------

def test_sliding_window_pairs():
    assert list(itz.sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_size_one():
    assert list(itz.sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_size_equal_to_length():
    assert list(itz.sliding_window(3, [1, 2, 3])) == [(1, 2, 3)]


def test_sliding_window_size_larger_than_length_yields_nothing():
    assert list(itz.sliding_window(3, [1, 2])) == []


def test_sliding_window_empty_sequence():
    assert list(itz.sliding_window(2, [])) == []


def test_sliding_window_single_item_with_size_two():
    assert list(itz.sliding_window(2, [1])) == []


def test_sliding_window_size_zero_yields_nothing():
    assert list(itz.sliding_window(0, [1, 2])) == []


def test_sliding_window_negative_size_raises_value_error():
    with pytest.raises(ValueError):
        itz.sliding_window(-1, [1, 2])


def test_sliding_window_iterator_input():
    assert list(itz.sliding_window(2, iter([1, 2, 3]))) == [(1, 2), (2, 3)]


def test_sliding_window_tuple_input():
    assert list(itz.sliding_window(2, (1, 2, 3))) == [(1, 2), (2, 3)]


def test_sliding_window_infinite_input_is_lazy():
    result = itertools.islice(itz.sliding_window(2, itertools.count()), 3)
    assert list(result) == [(0, 1), (1, 2), (2, 3)]


# ---------------------------------------------------------------------------
# partition / partition_all
# ---------------------------------------------------------------------------

def test_partition_even_division():
    assert list(itz.partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_remainder_without_pad():
    assert list(itz.partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pad_none_fills_remainder():
    assert list(itz.partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_custom_pad_value():
    assert list(itz.partition(3, [1, 2, 3, 4, 5], pad=0)) == [(1, 2, 3), (4, 5, 0)]


def test_partition_falsy_pad_zero_is_used():
    assert list(itz.partition(2, [1, 2, 3], pad=0)) == [(1, 2), (3, 0)]


def test_partition_empty_sequence():
    assert list(itz.partition(2, [])) == []


def test_partition_size_larger_than_sequence_without_pad():
    assert list(itz.partition(5, [1, 2])) == []


def test_partition_size_larger_than_sequence_with_pad():
    assert list(itz.partition(3, [1], pad=None)) == [(1, None, None)]


def test_partition_size_one():
    assert list(itz.partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_size_zero_yields_nothing():
    assert list(itz.partition(0, [1, 2])) == []


def test_partition_infinite_input_is_lazy():
    assert list(itertools.islice(itz.partition(2, itertools.count()), 2)) == [(0, 1), (2, 3)]


def test_partition_iterator_input():
    assert list(itz.partition(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_even_division():
    assert list(itz.partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_short_final_tuple():
    assert list(itz.partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_empty_sequence():
    assert list(itz.partition_all(2, [])) == []


def test_partition_all_sequence_shorter_than_n():
    assert list(itz.partition_all(3, [1])) == [(1,)]


def test_partition_all_size_larger_than_sequence_list():
    assert list(itz.partition_all(5, [1, 2])) == [(1, 2)]


def test_partition_all_list_remainder_of_one():
    assert list(itz.partition_all(2, [1, 2, 3])) == [(1, 2), (3,)]


def test_partition_all_range_input():
    assert list(itz.partition_all(3, range(7))) == [(0, 1, 2), (3, 4, 5), (6,)]


def test_partition_all_iterator_exact_multiple():
    assert list(itz.partition_all(3, iter(range(6)))) == [(0, 1, 2), (3, 4, 5)]


def test_partition_all_iterator_remainder_of_one():
    assert list(itz.partition_all(2, iter([1, 2, 3]))) == [(1, 2), (3,)]


def test_partition_all_iterator_remainder_of_one_with_size_three():
    assert list(itz.partition_all(3, iter(range(7)))) == [(0, 1, 2), (3, 4, 5), (6,)]


def test_partition_all_iterator_remainder_of_two_with_size_four():
    assert list(itz.partition_all(4, iter(range(6)))) == [(0, 1, 2, 3), (4, 5)]


def test_partition_all_zero_size_yields_nothing():
    assert list(itz.partition_all(0, [1, 2])) == []


# ---------------------------------------------------------------------------
# count
# ---------------------------------------------------------------------------

def test_count_list():
    assert itz.count([1, 2, 3]) == 3


def test_count_empty_string():
    assert itz.count('') == 0


def test_count_iterator_uses_iteration():
    assert itz.count(iter([1, 2])) == 2


def test_count_generator():
    assert itz.count(x for x in range(4)) == 4


def test_count_range_uses_len():
    assert itz.count(range(5)) == 5


def test_count_dict():
    assert itz.count({'a': 1, 'b': 2}) == 2


def test_count_empty_set():
    assert itz.count(set()) == 0


def test_count_prefers_len_when_available():
    assert itz.count(_Sized()) == 42


# ---------------------------------------------------------------------------
# pluck
# ---------------------------------------------------------------------------

def test_pluck_single_key_from_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(itz.pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(itz.pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index():
    assert list(itz.pluck(0, [[1, 2], [3]])) == [1, 3]


def test_pluck_single_element_list_returns_one_tuples():
    assert list(itz.pluck([0], [[1, 2], [3, 4]])) == [(1,), (3,)]


def test_pluck_empty_list_index_returns_empty_tuples():
    assert list(itz.pluck([], [[1], [2]])) == [(), ()]


def test_pluck_empty_outer_sequence():
    assert list(itz.pluck(0, [])) == []


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(itz.pluck('x', [{}]))


def test_pluck_default_for_missing_key():
    assert list(itz.pluck('x', [{'x': 1}, {}], default=0)) == [1, 0]


def test_pluck_default_none_for_missing_key():
    assert list(itz.pluck('x', [{}], None)) == [None]


def test_pluck_default_with_list_index():
    result = list(itz.pluck(['a', 'b'], [{'a': 1}, {'b': 2}], default=None))
    assert result == [(1, None), (None, 2)]


def test_pluck_default_with_empty_list_index():
    assert list(itz.pluck([], [[1]], default=0)) == [()]


def test_pluck_default_index_out_of_range():
    assert list(itz.pluck(5, [[1], [1, 2, 3, 4, 5, 6]], 'd')) == ['d', 6]


# ---------------------------------------------------------------------------
# join
# ---------------------------------------------------------------------------

def test_join_nonempty_left_raises_type_error_from_groupby():
    with pytest.raises(TypeError):
        list(itz.join(_identity, [1], _identity, [1]))


def test_join_nonempty_left_with_defaults_raises_type_error():
    with pytest.raises(TypeError):
        list(itz.join(_identity, [1], _identity, [1],
                      left_default=None, right_default=None))


def test_join_empty_left_inner_join_yields_nothing():
    assert list(itz.join(_identity, [], _identity, [1, 2])) == []


def test_join_empty_left_with_left_default_only_yields_nothing():
    assert list(itz.join(_identity, [], _identity, [1, 2], left_default=None)) == []


def test_join_empty_left_with_right_default_only_yields_nothing():
    assert list(itz.join(_identity, [], _identity, [1, 2], right_default=None)) == []


def test_join_empty_left_full_join_pairs_right_with_left_default():
    result = list(itz.join(_identity, [], _identity, [1, 2],
                           left_default='L', right_default='R'))
    assert result == [('L', 1), ('L', 2)]


def test_join_non_callable_keys_are_converted_to_indexers():
    result = list(itz.join(0, [], 1, [(9, 8)],
                           left_default=None, right_default=None))
    assert result == [(None, (9, 8))]


def test_join_empty_both_sides_full_join_yields_nothing():
    result = list(itz.join(_identity, [], _identity, [],
                           left_default=None, right_default=None))
    assert result == []


# ---------------------------------------------------------------------------
# diff
# ---------------------------------------------------------------------------

def test_diff_tuples_reports_differing_positions():
    assert list(itz.diff((1, 2, 3), (1, 2, 10, 100))) == [(3, 10)]


def test_diff_tuples_with_default_pads_shorter_sequence():
    result = list(itz.diff((1, 2, 3), (1, 2, 10, 100), default=None))
    assert result == [(3, 10), (None, 100)]


def test_diff_with_key_function():
    result = list(itz.diff(('apples', 'bananas'), ('Apples', 'Oranges'), key=str.lower))
    assert result == [('bananas', 'Oranges')]


def test_diff_with_key_and_default():
    result = list(itz.diff(('a', 'b'), ('A', 'c', 'd'), default='?', key=str.lower))
    assert result == [('b', 'c'), ('?', 'd')]


def test_diff_identical_sequences_yield_nothing():
    assert list(itz.diff((1, 2), (1, 2))) == []


def test_diff_three_sequences():
    assert list(itz.diff((1, 2), (1, 3), (1, 4))) == [(2, 3, 4)]


def test_diff_three_identical_sequences_yield_nothing():
    assert list(itz.diff((1, 1), (1, 1), (1, 1))) == []


def test_diff_two_lists_fails_because_first_list_is_treated_as_container():
    with pytest.raises(TypeError):
        list(itz.diff([1, 2, 3], [1, 2, 10, 100]))


def test_diff_list_first_argument_with_tuple_second_raises_type_error():
    with pytest.raises(TypeError):
        list(itz.diff([1, 2, 3], (1, 2, 10, 100)))


def test_diff_single_list_argument_is_too_few_sequences():
    with pytest.raises(TypeError):
        list(itz.diff([(1, 2), (1, 3)]))


def test_diff_single_tuple_argument_is_too_few_sequences():
    with pytest.raises(TypeError):
        list(itz.diff((1, 2)))


def test_diff_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        list(itz.diff())


# ---------------------------------------------------------------------------
# topk
# ---------------------------------------------------------------------------

def test_topk_with_len_key():
    assert itz.topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_with_negating_key_returns_smallest_values():
    assert itz.topk(2, [3, 1, 2], key=lambda x: -x) == (1, 2)


def test_topk_k_larger_than_sequence_with_key():
    assert itz.topk(10, [1, 3, 2], key=_identity) == (3, 2, 1)


def test_topk_k_one_with_key():
    assert itz.topk(1, [1, 3, 2], key=_identity) == (3,)


def test_topk_k_zero_with_key_returns_empty_tuple():
    assert itz.topk(0, [1, 2], key=_identity) == ()


def test_topk_empty_with_key_returns_empty_tuple():
    assert itz.topk(2, [], key=len) == ()


def test_topk_without_key_on_ints_raises_type_error():
    with pytest.raises(TypeError):
        itz.topk(2, [1, 100, 10, 1000])


def test_topk_without_key_on_empty_sequence_returns_empty_tuple():
    assert itz.topk(2, []) == ()


def test_topk_returns_tuple_type():
    assert type(itz.topk(1, [1], key=_identity)) is tuple


# ---------------------------------------------------------------------------
# peek / peekn
# ---------------------------------------------------------------------------

def test_peek_returns_first_and_restores_sequence():
    first, rest = itz.peek([0, 1, 2, 3, 4])
    assert first == 0
    assert list(rest) == [0, 1, 2, 3, 4]


def test_peek_iterator_restores_first_element():
    first, rest = itz.peek(iter(['a', 'b']))
    assert first == 'a'
    assert list(rest) == ['a', 'b']


def test_peek_consumes_only_one_element_from_iterator():
    it = iter([1, 2, 3])
    first, rest = itz.peek(it)
    assert first == 1
    assert next(it) == 2


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        itz.peek([])


def test_peekn_returns_first_n_as_tuple():
    peeked, rest = itz.peekn(2, [0, 1, 2, 3, 4])
    assert peeked == (0, 1)
    assert list(rest) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    peeked, rest = itz.peekn(0, [1, 2])
    assert peeked == ()
    assert list(rest) == [1, 2]


def test_peekn_n_larger_than_length():
    peeked, rest = itz.peekn(10, [1, 2])
    assert peeked == (1, 2)
    assert list(rest) == [1, 2]


def test_peekn_empty_sequence():
    peeked, rest = itz.peekn(2, [])
    assert peeked == ()
    assert list(rest) == []


def test_peekn_iterator_input():
    peeked, rest = itz.peekn(1, iter([7, 8]))
    assert peeked == (7,)
    assert list(rest) == [7, 8]


def test_peekn_negative_raises_value_error():
    with pytest.raises(ValueError):
        itz.peekn(-1, [1])


# ---------------------------------------------------------------------------
# random_sample
# ---------------------------------------------------------------------------

def test_random_sample_fake_object_threshold_is_strict():
    fake = _FakeRandom([0.1, 0.5, 0.25])
    result = list(itz.random_sample(0.25, ['a', 'b', 'c'], random_state=fake))
    assert result == ['a']
    assert fake.calls == 3


def test_random_sample_is_lazy_and_consumes_one_value_per_item():
    fake = _FakeRandom([0.0, 0.0])
    result = itz.random_sample(0.5, ['a', 'b'], random_state=fake)
    assert fake.calls == 0
    assert list(result) == ['a', 'b']
    assert fake.calls == 2


def test_random_sample_int_seed_matches_independent_reference():
    seq = list(range(100))
    ref = Random(2016)
    expected = [x for x in seq if ref.random() < 0.1]
    assert list(itz.random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_same_seed_is_repeatable():
    seq = list(range(100))
    first = list(itz.random_sample(0.1, seq, random_state=2016))
    second = list(itz.random_sample(0.1, seq, random_state=2016))
    assert first == second


def test_random_sample_random_object_matches_int_seed():
    seq = list(range(100))
    expected = list(itz.random_sample(0.1, seq, random_state=2016))
    rs = Random(2016)
    assert list(itz.random_sample(0.1, seq, random_state=rs)) == expected


def test_random_sample_prob_zero_selects_nothing():
    assert list(itz.random_sample(0.0, [1, 2, 3], random_state=2016)) == []


def test_random_sample_prob_one_selects_everything():
    assert list(itz.random_sample(1.0, [1, 2, 3], random_state=2016)) == [1, 2, 3]


def test_random_sample_unseeded_prob_one_selects_everything():
    assert list(itz.random_sample(1.0, [1, 2, 3])) == [1, 2, 3]


def test_random_sample_unseeded_prob_zero_selects_nothing():
    assert list(itz.random_sample(0.0, [1, 2, 3])) == []


def test_random_sample_empty_sequence():
    assert list(itz.random_sample(0.5, [], random_state=1)) == []

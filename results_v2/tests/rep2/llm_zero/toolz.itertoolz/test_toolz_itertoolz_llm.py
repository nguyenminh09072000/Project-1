import itertools
from itertools import islice
from operator import add, mul
import operator
from random import Random

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    remove, accumulate, groupby, merge_sorted, interleave, unique, isiterable,
    isdistinct, take, drop, take_nth, first, second, nth, last, get, concat,
    concatv, mapcat, cons, interpose, frequencies, reduceby, iterate,
    sliding_window, partition, partition_all, count, pluck, join, tail, diff,
    topk, peek, peekn, random_sample, rest, getter, _get,
    _merge_sorted_binary, _merge_sorted_binary_key,
)


NO_DEFAULT = toolz.itertoolz.no_default
NO_PAD = toolz.itertoolz.no_pad


def iseven(x):
    return x % 2 == 0


def identity(x):
    return x


class _ScriptedRandom:
    """Object exposing ``random()`` that replays a fixed list of floats."""

    def __init__(self, values):
        self._values = iter(values)
        self.calls = 0

    def random(self):
        self.calls += 1
        return next(self._values)


# ---------------------------------------------------------------------------
# module-level surface
# ---------------------------------------------------------------------------

def test_module_all_lists_exact_public_names():
    expected = {
        'remove', 'accumulate', 'groupby', 'merge_sorted', 'interleave',
        'unique', 'isiterable', 'isdistinct', 'take', 'drop', 'take_nth',
        'first', 'second', 'nth', 'last', 'get', 'concat', 'concatv',
        'mapcat', 'cons', 'interpose', 'frequencies', 'reduceby', 'iterate',
        'sliding_window', 'partition', 'partition_all', 'count', 'pluck',
        'join', 'tail', 'diff', 'topk', 'peek', 'peekn', 'random_sample',
    }
    assert set(toolz.itertoolz.__all__) == expected
    assert len(toolz.itertoolz.__all__) == len(expected)


def test_module_all_names_are_attributes():
    for name in toolz.itertoolz.__all__:
        assert hasattr(toolz.itertoolz, name)


def test_no_pad_sentinel_value():
    assert NO_PAD == '__no__pad__'


def test_rest_is_drop_one():
    assert list(rest([1, 2, 3])) == [2, 3]
    assert list(rest([])) == []


# ---------------------------------------------------------------------------
# remove
# ---------------------------------------------------------------------------

def test_remove_filters_out_matching_items():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_returns_empty():
    assert list(remove(iseven, [])) == []


def test_remove_none_predicate_uses_truthiness():
    assert list(remove(None, [0, 1, '', [], 'x'])) == [0, '', []]


def test_remove_predicate_always_true_removes_everything():
    assert list(remove(lambda x: True, [1, 2])) == []


def test_remove_returns_lazy_iterator():
    result = remove(iseven, [2])
    assert iter(result) is result


# ---------------------------------------------------------------------------
# accumulate
# ---------------------------------------------------------------------------

def test_accumulate_add_without_initial():
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_without_initial():
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_yields_initial_first():
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_initial_with_empty_sequence_yields_initial():
    assert list(accumulate(add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(add, [])) == []


def test_accumulate_single_item_without_initial():
    assert list(accumulate(add, [7])) == [7]


def test_accumulate_initial_none_is_honored():
    result = list(accumulate(lambda a, b: (a, b), [1], None))
    assert result == [None, (None, 1)]


def test_accumulate_works_on_infinite_iterator():
    result = list(islice(accumulate(add, itertools.count(1)), 4))
    assert result == [1, 3, 6, 10]


def test_accumulate_string_concatenation():
    assert list(accumulate(operator.add, ['a', 'b', 'c'])) == ['a', 'ab', 'abc']


def test_accumulate_propagates_binop_error():
    with pytest.raises(ZeroDivisionError):
        list(accumulate(lambda a, b: 1 / 0, [1, 2]))


def test_accumulate_accepts_iterator_with_initial():
    assert list(accumulate(add, iter([1, 2]), 10)) == [10, 11, 13]


# ---------------------------------------------------------------------------
# groupby
# ---------------------------------------------------------------------------

def test_groupby_callable_key_len():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    result = groupby(len, names)
    assert result == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_returns_plain_dict():
    assert type(groupby(iseven, [1, 2])) is dict


def test_groupby_boolean_key():
    result = groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8])
    assert result == {False: [1, 3, 5, 7], True: [2, 4, 6, 8]}


def test_groupby_preserves_order_within_groups():
    assert groupby(iseven, [3, 1, 2]) == {False: [3, 1], True: [2]}


def test_groupby_empty_input_returns_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_non_callable_key_indexes_dicts():
    people = [
        {'name': 'Alice', 'gender': 'F'},
        {'name': 'Bob', 'gender': 'M'},
        {'name': 'Charlie', 'gender': 'M'},
    ]
    result = groupby('gender', people)
    assert result == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'}, {'name': 'Charlie', 'gender': 'M'}],
    }


def test_groupby_integer_index_key_on_tuples():
    data = [('a', 1), ('b', 2), ('a', 3)]
    assert groupby(0, data) == {'a': [('a', 1), ('a', 3)], 'b': [('b', 2)]}


def test_groupby_single_element_list_key_produces_tuple_keys():
    data = [(1, 2), (1, 3), (2, 4)]
    assert groupby([0], data) == {(1,): [(1, 2), (1, 3)], (2,): [(2, 4)]}


def test_groupby_multi_element_list_key_produces_tuple_keys():
    data = [(1, 2, 'a'), (1, 2, 'b'), (1, 3, 'c')]
    assert groupby([0, 1], data) == {
        (1, 2): [(1, 2, 'a'), (1, 2, 'b')],
        (1, 3): [(1, 3, 'c')],
    }


def test_groupby_empty_list_key_gives_single_empty_tuple_group():
    assert groupby([], [1, 2]) == {(): [1, 2]}


def test_groupby_accepts_generator():
    assert groupby(iseven, (x for x in [1, 2])) == {False: [1], True: [2]}


# ---------------------------------------------------------------------------
# merge_sorted and its helpers
# ---------------------------------------------------------------------------

def test_merge_sorted_no_sequences_is_empty_iterator():
    result = merge_sorted()
    assert iter(result) is result
    assert list(result) == []


def test_merge_sorted_single_sequence_returned_unchanged():
    assert list(merge_sorted([3, 1, 2])) == [3, 1, 2]


def test_merge_sorted_single_sequence_ignores_key():
    assert list(merge_sorted([3, 1], key=lambda x: -x)) == [3, 1]


def test_merge_sorted_two_sequences():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_strings_docstring_example():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_four_sequences():
    result = list(merge_sorted([1, 5], [2, 6], [3, 7], [4, 8]))
    assert result == [1, 2, 3, 4, 5, 6, 7, 8]


def test_merge_sorted_with_key_docstring_example():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_with_key_three_sequences():
    result = list(merge_sorted([1, 4], [2, 5], [3, 6], key=lambda x: x))
    assert result == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_with_key_strings_by_length():
    result = list(merge_sorted(['fig', 'apple'], ['kiwi', 'banana'], key=len))
    assert result == ['fig', 'kiwi', 'apple', 'banana']


def test_merge_sorted_with_key_none_uses_plain_comparison():
    assert list(merge_sorted([1, 3], [2], key=None)) == [1, 2, 3]


def test_merge_sorted_unknown_kwargs_are_ignored():
    assert list(merge_sorted([1, 3], [2], reverse=True)) == [1, 2, 3]


def test_merge_sorted_no_sequences_with_key_is_empty():
    assert list(merge_sorted(key=len)) == []


def test_merge_sorted_first_sequence_empty():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_second_sequence_empty():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_both_sequences_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_second_is_smaller_branch():
    assert list(merge_sorted([2, 4], [1, 3])) == [1, 2, 3, 4]


def test_merge_sorted_second_exhausted_keeps_rest_of_first():
    assert list(merge_sorted([1, 5, 6], [2])) == [1, 2, 5, 6]


def test_merge_sorted_first_exhausted_keeps_rest_of_second():
    assert list(merge_sorted([1, 2], [3, 4])) == [1, 2, 3, 4]


def test_merge_sorted_second_exhausted_inside_inner_loop():
    assert list(merge_sorted([1, 5], [2, 3])) == [1, 2, 3, 5]


def test_merge_sorted_tail_of_first_after_break():
    assert list(merge_sorted([1, 5, 6], [2, 3])) == [1, 2, 3, 5, 6]


def test_merge_sorted_key_first_empty():
    assert list(merge_sorted([], [1, 2], key=identity)) == [1, 2]


def test_merge_sorted_key_second_empty():
    assert list(merge_sorted([1, 2], [], key=identity)) == [1, 2]


def test_merge_sorted_key_second_is_smaller_branch():
    assert list(merge_sorted([2, 4], [1, 3], key=identity)) == [1, 2, 3, 4]


def test_merge_sorted_key_tail_of_first_after_break():
    assert list(merge_sorted([1, 5, 6], [2, 3], key=identity)) == [1, 2, 3, 5, 6]


def test_merge_sorted_is_lazy_on_infinite_inputs():
    result = list(islice(merge_sorted(itertools.count(0, 2),
                                      itertools.count(1, 2)), 5))
    assert result == [0, 1, 2, 3, 4]


def test_merge_sorted_returns_iterator_for_two_sequences():
    result = merge_sorted([1], [2])
    assert iter(result) is result


def test_private_binary_merge_direct():
    assert list(_merge_sorted_binary(([1, 3], [2]))) == [1, 2, 3]


def test_private_binary_merge_direct_empty_second():
    assert list(_merge_sorted_binary(([1, 2], []))) == [1, 2]


def test_private_binary_key_merge_direct():
    result = list(_merge_sorted_binary_key(([1, 3], [2]), identity))
    assert result == [1, 2, 3]


def test_private_binary_key_merge_direct_empty_first():
    assert list(_merge_sorted_binary_key(([], [4]), identity)) == [4]


# ---------------------------------------------------------------------------
# interleave
# ---------------------------------------------------------------------------

def test_interleave_two_equal_length_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_docstring_example():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_unequal_lengths_three_sequences():
    assert list(interleave([[1], [2, 3, 4], [5, 6]])) == [1, 2, 5, 3, 6, 4]


def test_interleave_shorter_first_sequence():
    assert list(interleave([[1, 2], [3]])) == [1, 3, 2]


def test_interleave_no_sequences_is_empty():
    assert list(interleave([])) == []


def test_interleave_single_sequence_unchanged():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_infinite_sequences():
    result = list(islice(interleave([itertools.count(0), itertools.count(100)]), 6))
    assert result == [0, 100, 1, 101, 2, 102]


def test_interleave_returns_lazy_iterator():
    result = interleave([[1], [2]])
    assert iter(result) is result


# ---------------------------------------------------------------------------
# unique
# ---------------------------------------------------------------------------

def test_unique_no_duplicates_unchanged():
    assert list(unique((1, 2, 3))) == [1, 2, 3]


def test_unique_removes_duplicates():
    assert list(unique((1, 2, 1, 3))) == [1, 2, 3]


def test_unique_keeps_first_occurrence_order():
    assert list(unique([3, 1, 3, 2, 1])) == [3, 1, 2]


def test_unique_empty_input():
    assert list(unique([])) == []


def test_unique_string_input():
    assert list(unique('aabc')) == ['a', 'b', 'c']


def test_unique_with_key_len_docstring_example():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_key_none_equals_default():
    assert list(unique([1, 1, 2], key=None)) == [1, 2]


def test_unique_equal_values_of_different_types_collapse():
    assert list(unique([1, 1.0, '1'])) == [1, '1']


def test_unique_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_unhashable_key_result_raises_type_error():
    with pytest.raises(TypeError):
        list(unique([1, 2], key=lambda x: [x]))


def test_unique_is_lazy_on_infinite_input():
    assert list(islice(unique(itertools.count()), 3)) == [0, 1, 2]


# ---------------------------------------------------------------------------
# isiterable
# ---------------------------------------------------------------------------

def test_isiterable_list_is_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_true():
    assert isiterable('abc') is True


def test_isiterable_int_is_false():
    assert isiterable(5) is False


def test_isiterable_none_is_false():
    assert isiterable(None) is False


def test_isiterable_iterator_and_dict_are_true():
    assert isiterable(iter([])) is True
    assert isiterable({}) is True


def test_isiterable_generator_is_true():
    assert isiterable(x for x in []) is True


# ---------------------------------------------------------------------------
# isdistinct
# ---------------------------------------------------------------------------

def test_isdistinct_list_all_distinct():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_list_with_duplicate():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_char():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_distinct():
    assert isdistinct("World") is True


def test_isdistinct_empty_list_is_true():
    assert isdistinct([]) is True


def test_isdistinct_iterator_distinct():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_with_duplicate():
    assert isdistinct(iter([1, 2, 2])) is False


def test_isdistinct_empty_iterator_is_true():
    assert isdistinct(iter([])) is True


def test_isdistinct_generator_with_duplicate():
    assert isdistinct(x for x in [1, 1]) is False


def test_isdistinct_set_input_uses_length_path():
    assert isdistinct({1, 2}) is True


def test_isdistinct_numeric_equality_counts_as_duplicate():
    assert isdistinct([1, 1.0]) is False


def test_isdistinct_unhashable_sequence_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct([[1], [2]])


def test_isdistinct_unhashable_iterator_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct(iter([[1], [1]]))


# ---------------------------------------------------------------------------
# take / drop / take_nth
# ---------------------------------------------------------------------------

def test_take_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_gives_empty():
    assert list(take(0, [1, 2, 3])) == []


def test_take_more_than_length_gives_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_none_gives_all():
    assert list(take(None, [1, 2, 3])) == [1, 2, 3]


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_take_negative_raises_value_error():
    with pytest.raises(ValueError):
        take(-1, [1, 2])


def test_drop_skips_first_n():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_gives_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_on_iterator():
    assert list(drop(1, iter([1, 2, 3]))) == [2, 3]


def test_drop_negative_raises_value_error():
    with pytest.raises(ValueError):
        drop(-1, [1, 2])


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_everything():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_over_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_empty_input():
    assert list(take_nth(5, [])) == []


def test_take_nth_zero_step_raises_value_error():
    with pytest.raises(ValueError):
        take_nth(0, [1, 2])


# ---------------------------------------------------------------------------
# first / second / nth / last / tail
# ---------------------------------------------------------------------------

def test_first_string():
    assert first('ABC') == 'A'


def test_first_iterator():
    assert first(iter([5, 6])) == 5


def test_first_single_element():
    assert first([1]) == 1


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_string():
    assert second('ABC') == 'B'


def test_second_list():
    assert second([1, 2]) == 2


def test_second_on_iterator_consumes_two():
    it = iter([1, 2, 3])
    assert second(it) == 2
    assert next(it) == 3


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([])


def test_nth_string_docstring_example():
    assert nth(1, 'ABC') == 'B'


def test_nth_list_zero_index():
    assert nth(0, [5, 6]) == 5


def test_nth_negative_index_on_sequence():
    assert nth(-1, [5, 6]) == 6


def test_nth_out_of_range_on_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_iterator_path():
    assert nth(2, iter([1, 2, 3, 4])) == 3


def test_nth_iterator_out_of_range_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1, 2]))


def test_nth_negative_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        nth(-1, iter([1, 2]))


def test_nth_generator_path():
    assert nth(0, (x for x in 'ab')) == 'a'


def test_nth_dict_uses_iteration_order():
    assert nth(1, {'a': 1, 'b': 2}) == 'b'


def test_tail_list_last_two():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_tuple_returns_tuple_slice():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_string_slice():
    assert tail(2, 'abcd') == 'cd'


def test_tail_zero_returns_whole_sequence():
    assert tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_more_than_length_returns_all():
    assert tail(10, [1, 2]) == [1, 2]


def test_tail_empty_list():
    assert tail(1, []) == []


def test_tail_iterator_uses_deque_path():
    assert tail(2, iter([1, 2, 3, 4])) == (3, 4)


def test_tail_generator_uses_deque_path():
    assert tail(2, (x for x in [1, 2, 3])) == (2, 3)


def test_tail_dict_falls_back_to_deque_on_keys():
    assert tail(1, {'a': 1, 'b': 2}) == ('b',)


def test_tail_negative_on_sequence_slices_from_front():
    assert tail(-1, [1, 2, 3]) == [2, 3]


def test_tail_negative_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        tail(-1, iter([1, 2, 3]))


def test_last_string():
    assert last('ABC') == 'C'


def test_last_list():
    assert last([1, 2, 3]) == 3


def test_last_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_generator():
    assert last(x for x in [4, 5]) == 5


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


# ---------------------------------------------------------------------------
# get and _get
# ---------------------------------------------------------------------------

PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}


def test_get_string_index_docstring_example():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_on_string():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_dict_key():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_list_of_dict_keys():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_list_of_keys_with_default_for_missing():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_single_element_list_returns_one_tuple():
    assert get(['Alice'], PHONEBOOK) == ('555-1234',)


def test_get_empty_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_empty_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', None) == ()


def test_get_list_on_tuple_uses_itemgetter():
    assert get([0, 2], (1, 2, 3)) == (1, 3)


def test_get_list_with_missing_index_and_default():
    assert get([0, 5], [1, 2], None) == (1, None)


def test_get_index_error_without_default_propagates():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_index_error_with_default_returns_default():
    assert get(5, 'ABC', 'x') == 'x'


def test_get_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('missing', {})


def test_get_missing_key_with_falsy_default_returns_default():
    assert get('missing', {}, 0) == 0


def test_get_present_key_with_default_returns_value():
    assert get(1, 'ABC', None) == 'B'


def test_get_non_indexable_index_without_default_raises_type_error():
    with pytest.raises(TypeError):
        get(None, 'ABC')


def test_get_non_indexable_index_with_default_returns_default():
    assert get(None, 'ABC', 'd') == 'd'


def test_get_list_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['x'], {})


def test_get_list_out_of_range_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get([1, 2], [1])


def test_getter_integer_index():
    assert getter(0)([5, 6]) == 5


def test_getter_string_key():
    assert getter('a')({'a': 1, 'b': 2}) == 1


def test_getter_single_element_list_returns_tuple():
    assert getter([0])([5, 6]) == (5,)


def test_getter_multi_element_list_returns_tuple():
    assert getter([0, 1])([5, 6]) == (5, 6)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])([5, 6]) == ()


def test_getter_single_key_list_on_dict():
    assert getter(['a'])({'a': 1, 'b': 2}) == (1,)


def test_getter_missing_index_raises_index_error():
    with pytest.raises(IndexError):
        getter(0)([])


def test_getter_multi_index_missing_raises_index_error():
    with pytest.raises(IndexError):
        getter([0, 1])([5])


def test_private_get_returns_element():
    assert _get(1, 'ABC', None) == 'B'


def test_private_get_index_error_returns_default():
    assert _get(5, 'ABC', 'x') == 'x'


def test_private_get_key_error_returns_default():
    assert _get('k', {}, 0) == 0


def test_private_get_type_error_propagates():
    with pytest.raises(TypeError):
        _get(None, 'ABC', 'x')


# ---------------------------------------------------------------------------
# concat / concatv / mapcat / cons / interpose
# ---------------------------------------------------------------------------

def test_concat_docstring_example():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_sequence():
    assert list(concat([])) == []


def test_concat_generator_of_sequences():
    assert list(concat(([i] for i in range(3)))) == [0, 1, 2]


def test_concat_strings_yields_characters():
    assert list(concat(['ab', 'cd'])) == ['a', 'b', 'c', 'd']


def test_concat_infinite_first_blocks_rest():
    assert list(islice(concat([itertools.count(), [100]]), 3)) == [0, 1, 2]


def test_concatv_docstring_example():
    assert list(concatv([], ["a"], ["b", "c"])) == ['a', 'b', 'c']


def test_concatv_no_arguments_is_empty():
    assert list(concatv()) == []


def test_concatv_infinite_first_argument():
    assert list(islice(concatv(itertools.count(), [1]), 2)) == [0, 1]


def test_mapcat_docstring_example():
    result = list(mapcat(lambda s: [c.upper() for c in s],
                         [["a", "b"], ["c", "d", "e"]]))
    assert result == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_empty_input():
    assert list(mapcat(lambda x: [x], [])) == []


def test_mapcat_identity_flattens():
    assert list(mapcat(lambda x: x, [[1], [2, 3]])) == [1, 2, 3]


def test_mapcat_non_iterable_result_raises_type_error():
    with pytest.raises(TypeError):
        list(mapcat(lambda x: x, [1]))


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty():
    assert list(cons(0, [])) == [0]


def test_cons_element_can_be_any_object():
    assert list(cons([1], [2])) == [[1], 2]


def test_cons_onto_infinite_sequence():
    assert list(islice(cons(0, itertools.count(1)), 3)) == [0, 1, 2]


def test_interpose_docstring_example():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose(0, [5])) == [5]


def test_interpose_string_sequence():
    assert ''.join(interpose(',', 'abc')) == 'a,b,c'


def test_interpose_empty_sequence_raises_stop_iteration_eagerly():
    with pytest.raises(StopIteration):
        interpose(',', [])


def test_interpose_infinite_sequence():
    assert list(islice(interpose(9, itertools.count(1)), 5)) == [1, 9, 2, 9, 3]


# ---------------------------------------------------------------------------
# frequencies
# ---------------------------------------------------------------------------

def test_frequencies_counts_values():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_returns_plain_dict():
    assert type(frequencies('aab')) is dict


def test_frequencies_string_input():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_empty_input():
    assert frequencies([]) == {}


def test_frequencies_numeric_equality_merges_keys():
    result = frequencies([1, 1.0, True])
    assert result == {1: 3}
    assert type(next(iter(result))) is int


def test_frequencies_unhashable_raises_type_error():
    with pytest.raises(TypeError):
        frequencies([[1]])


# ---------------------------------------------------------------------------
# reduceby
# ---------------------------------------------------------------------------

def test_reduceby_without_init_add():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, add, data) == {False: 9, True: 6}


def test_reduceby_without_init_mul():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, mul, data) == {False: 15, True: 8}


def test_reduceby_with_constant_init_applied_per_key():
    assert reduceby(iseven, add, [1, 2, 3], 10) == {False: 14, True: 12}


def test_reduceby_with_zero_init_matches_no_init():
    assert reduceby(iseven, add, [1, 2, 3, 4, 5], 0) == {False: 9, True: 6}


def test_reduceby_complex_projects_example():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_creates_fresh_container_per_key():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert reduceby(iseven, add, [], 0) == {}


def test_reduceby_list_key_produces_tuple_keys():
    data = [(1, 2), (1, 3), (2, 4)]
    result = reduceby([0], lambda a, x: a + x[1], data, 0)
    assert result == {(1,): 5, (2,): 4}


def test_reduceby_integer_index_key():
    data = [('a', 1), ('b', 2), ('a', 5)]
    assert reduceby(0, lambda a, x: a + x[1], data, 0) == {'a': 6, 'b': 2}


# ---------------------------------------------------------------------------
# iterate
# ---------------------------------------------------------------------------

def test_iterate_counts_up_from_start():
    assert list(islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_yields_start_before_calling_func():
    gen = iterate(lambda x: 1 / 0, 5)
    assert next(gen) == 5
    with pytest.raises(ZeroDivisionError):
        next(gen)


def test_iterate_calls_func_once_per_step():
    calls = []

    def f(x):
        calls.append(x)
        return x + 10

    gen = iterate(f, 0)
    values = [next(gen) for _ in range(3)]
    assert values == [0, 10, 20]
    assert calls == [0, 10]


# ---------------------------------------------------------------------------
# sliding_window
# ---------------------------------------------------------------------------

def test_sliding_window_size_two():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_size_three():
    result = list(sliding_window(3, [1, 2, 3, 4, 5]))
    assert result == [(1, 2, 3), (2, 3, 4), (3, 4, 5)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_size_larger_than_sequence_is_empty():
    assert list(sliding_window(3, [1, 2])) == []


def test_sliding_window_size_zero_is_empty():
    assert list(sliding_window(0, [1, 2])) == []


def test_sliding_window_empty_input():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_moving_mean_docstring_example():
    mean = lambda seq: float(sum(seq)) / len(seq)
    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


def test_sliding_window_infinite_input():
    assert list(islice(sliding_window(2, itertools.count()), 3)) == [(0, 1), (1, 2), (2, 3)]


def test_sliding_window_returns_iterator():
    result = sliding_window(2, [1, 2])
    assert iter(result) is result


# ---------------------------------------------------------------------------
# partition / partition_all
# ---------------------------------------------------------------------------

def test_partition_even_division():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_incomplete_tail_with_none():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pads_with_custom_value():
    assert list(partition(2, [1, 2, 3], pad=0)) == [(1, 2), (3, 0)]


def test_partition_exact_division_with_pad_adds_nothing():
    assert list(partition(2, [1, 2], pad=None)) == [(1, 2)]


def test_partition_empty_input():
    assert list(partition(3, [])) == []


def test_partition_three_way_split_drops_tail():
    assert list(partition(3, [1, 2, 3, 4, 5, 6, 7])) == [(1, 2, 3), (4, 5, 6)]


def test_partition_zero_size_yields_nothing():
    assert list(partition(0, [1, 2])) == []


def test_partition_returns_iterator():
    result = partition(2, [1, 2])
    assert iter(result) is result


def test_partition_all_even_division():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_tail():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_short_sequence_shorter_than_n():
    assert list(partition_all(3, [1, 2])) == [(1, 2)]


def test_partition_all_list_tail_length_from_len():
    assert list(partition_all(2, [1, 2, 3])) == [(1, 2), (3,)]


def test_partition_all_empty_input():
    assert list(partition_all(2, [])) == []


def test_partition_all_iterator_uses_binary_search_for_tail():
    assert list(partition_all(2, iter([1, 2, 3]))) == [(1, 2), (3,)]


def test_partition_all_generator_tail_of_one():
    assert list(partition_all(2, (x for x in [1, 2, 3, 4, 5]))) == [(1, 2), (3, 4), (5,)]


def test_partition_all_generator_tail_of_one_with_n_three():
    assert list(partition_all(3, (x for x in [1, 2, 3, 4]))) == [(1, 2, 3), (4,)]


def test_partition_all_iterator_exact_division():
    assert list(partition_all(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_preserves_none_elements_in_full_tuple():
    assert list(partition_all(2, [1, None])) == [(1, None)]


def test_partition_all_none_element_in_short_tail():
    assert list(partition_all(2, iter([1, 2, None]))) == [(1, 2), (None,)]


def test_partition_all_zero_size_yields_nothing():
    assert list(partition_all(0, [1, 2])) == []


# ---------------------------------------------------------------------------
# count
# ---------------------------------------------------------------------------

def test_count_list_uses_len():
    assert count([1, 2, 3]) == 3


def test_count_string():
    assert count('abc') == 3


def test_count_empty_dict():
    assert count({}) == 0


def test_count_range():
    assert count(range(7)) == 7


def test_count_set():
    assert count({1}) == 1


def test_count_iterator_iterates():
    assert count(iter([1, 2])) == 2


def test_count_generator_iterates():
    assert count(x for x in range(4)) == 4


def test_count_empty_iterator():
    assert count(iter([])) == 0


# ---------------------------------------------------------------------------
# pluck
# ---------------------------------------------------------------------------

def test_pluck_string_key_on_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_integer_index():
    assert list(pluck(0, [(9,), (8,)])) == [9, 8]


def test_pluck_single_element_list_returns_one_tuples():
    data = [{'name': 'Cheese'}, {'name': 'Pies'}]
    assert list(pluck(['name'], data)) == [('Cheese',), ('Pies',)]


def test_pluck_empty_list_returns_empty_tuples():
    assert list(pluck([], [[1], [2]])) == [(), ()]


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('k', [{}]))


def test_pluck_default_for_missing_scalar_key():
    assert list(pluck('x', [{'x': 1}, {}], 0)) == [1, 0]


def test_pluck_default_for_list_of_keys():
    assert list(pluck(['a', 'b'], [{'a': 1}], 0)) == [(1, 0)]


def test_pluck_default_for_out_of_range_index():
    assert list(pluck(1, [[1, 2], [3]], None)) == [2, None]


def test_pluck_default_for_list_index_out_of_range():
    assert list(pluck([0, 5], [[1, 2]], 'x')) == [(1, 'x')]


# ---------------------------------------------------------------------------
# join
# ---------------------------------------------------------------------------

FRIENDS = [
    ('Alice', 'Edith'),
    ('Alice', 'Zhao'),
    ('Edith', 'Alice'),
    ('Zhao', 'Alice'),
    ('Zhao', 'Edith'),
]

CITIES = [
    ('Alice', 'NYC'),
    ('Alice', 'Chicago'),
    ('Dan', 'Sydney'),
    ('Edith', 'Paris'),
    ('Edith', 'Berlin'),
    ('Zhao', 'Shanghai'),
]


def test_join_inner_docstring_friends_and_cities():
    result = list(join(second, FRIENDS, first, CITIES))
    assert result == [
        (('Edith', 'Alice'), ('Alice', 'NYC')),
        (('Zhao', 'Alice'), ('Alice', 'NYC')),
        (('Edith', 'Alice'), ('Alice', 'Chicago')),
        (('Zhao', 'Alice'), ('Alice', 'Chicago')),
        (('Alice', 'Edith'), ('Edith', 'Paris')),
        (('Zhao', 'Edith'), ('Edith', 'Paris')),
        (('Alice', 'Edith'), ('Edith', 'Berlin')),
        (('Zhao', 'Edith'), ('Edith', 'Berlin')),
        (('Alice', 'Zhao'), ('Zhao', 'Shanghai')),
    ]


def test_join_inner_identity_keys():
    assert list(join(identity, [1, 2, 3], identity, [2, 3, 4])) == [(2, 2), (3, 3)]


def test_join_right_outer_with_left_default():
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4], left_default=None))
    assert result == [(2, 2), (3, 3), (None, 4)]


def test_join_left_outer_with_right_default():
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4], right_default=None))
    assert result == [(2, 2), (3, 3), (1, None)]


def test_join_full_outer_docstring_example():
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert result == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_empty_right_inner_is_empty():
    assert list(join(identity, [1], identity, [])) == []


def test_join_empty_left_inner_is_empty():
    assert list(join(identity, [], identity, [1, 2])) == []


def test_join_empty_left_right_default_outer():
    result = list(join(identity, [], identity, [1, 2], left_default=None))
    assert result == [(None, 1), (None, 2)]


def test_join_duplicate_left_keys_produce_all_matches():
    assert list(join(identity, [1, 1], identity, [1])) == [(1, 1), (1, 1)]


def test_join_integer_index_keys():
    left = [('a', 1), ('b', 2)]
    right = [('a', 'x'), ('c', 'y')]
    assert list(join(0, left, 0, right)) == [(('a', 1), ('a', 'x'))]


# ---------------------------------------------------------------------------
# diff
# ---------------------------------------------------------------------------

def test_diff_docstring_example_stops_at_shortest():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_with_default_pads_shorter():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_with_key_docstring_example():
    result = list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
    assert result == [('bananas', 'Oranges')]


def test_diff_identical_sequences_yield_nothing():
    assert list(diff([1, 2], [1, 2])) == []


def test_diff_reports_each_differing_position():
    assert list(diff([1, 2], [2, 1])) == [(1, 2), (2, 1)]


def test_diff_single_list_argument_is_unpacked():
    assert list(diff([[1, 2], [1, 3]])) == [(2, 3)]


def test_diff_three_sequences_all_agree_yields_nothing():
    assert list(diff([1, 2], [1, 3], [1, 4])) == [(2, 3, 4)]


def test_diff_three_sequences_with_default_padding():
    result = list(diff([1], [1, 2], [1, 2, 3], default=0))
    assert result == [(0, 2, 2), (0, 0, 3)]


def test_diff_strings_are_sequences_of_characters():
    assert list(diff('ab', 'ac')) == [('b', 'c')]


def test_diff_single_non_list_sequence_raises_type_error():
    with pytest.raises(TypeError, match='Too few sequences'):
        list(diff((1,)))


def test_diff_no_arguments_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


def test_diff_empty_single_list_raises_type_error():
    with pytest.raises(TypeError):
        list(diff([]))


# ---------------------------------------------------------------------------
# topk
# ---------------------------------------------------------------------------

def test_topk_docstring_example():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_len_key_docstring_example():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_with_negating_key_returns_smallest():
    assert topk(2, [1, 100, 10, 1000], key=lambda x: -x) == (1, 10)


def test_topk_integer_index_key():
    assert topk(1, [(1, 'a'), (3, 'b'), (2, 'c')], key=0) == ((3, 'b'),)


def test_topk_list_key_compares_tuples():
    assert topk(2, [(1, 2), (3, 4), (2, 1)], key=[1]) == ((3, 4), (1, 2))


def test_topk_k_one_uses_max():
    assert topk(1, [1, 5, 3]) == (5,)


def test_topk_k_larger_than_length_returns_all_sorted():
    assert topk(10, [3, 1, 2]) == (3, 2, 1)


def test_topk_k_zero_is_empty_tuple():
    assert topk(0, [1, 2, 3, 4]) == ()


def test_topk_empty_input():
    assert topk(3, []) == ()


def test_topk_generator_input():
    assert topk(2, (x for x in [5, 1, 9])) == (9, 5)


def test_topk_key_none_is_plain_comparison():
    assert topk(2, [1, 3, 2], key=None) == (3, 2)


def test_topk_returns_tuple():
    assert type(topk(2, [1, 2, 3])) is tuple


# ---------------------------------------------------------------------------
# peek / peekn
# ---------------------------------------------------------------------------

def test_peek_returns_first_and_replayable_sequence():
    head, tail_it = peek([0, 1, 2, 3, 4])
    assert head == 0
    assert list(tail_it) == [0, 1, 2, 3, 4]


def test_peek_on_iterator_does_not_lose_first_element():
    head, tail_it = peek(iter(['a', 'b']))
    assert head == 'a'
    assert list(tail_it) == ['a', 'b']


def test_peek_on_string():
    head, tail_it = peek('ab')
    assert head == 'a'
    assert list(tail_it) == ['a', 'b']


def test_peek_single_element_generator():
    head, tail_it = peek(x for x in [7])
    assert head == 7
    assert list(tail_it) == [7]


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_docstring_example():
    first_two, seq = peekn(2, [0, 1, 2, 3, 4])
    assert first_two == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    peeked, seq = peekn(0, [1, 2])
    assert peeked == ()
    assert list(seq) == [1, 2]


def test_peekn_more_than_available_returns_all_available():
    peeked, seq = peekn(10, [1, 2])
    assert peeked == (1, 2)
    assert list(seq) == [1, 2]


def test_peekn_empty_iterator_does_not_raise():
    peeked, seq = peekn(2, iter([]))
    assert peeked == ()
    assert list(seq) == []


def test_peekn_returns_tuple_type():
    peeked, _ = peekn(1, iter([9]))
    assert type(peeked) is tuple


# ---------------------------------------------------------------------------
# random_sample
# ---------------------------------------------------------------------------

def test_random_sample_seeded_integer_matches_documented_output():
    seq = list(range(100))
    result = list(random_sample(0.1, seq, random_state=2016))
    assert result == [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]


def test_random_sample_same_seed_repeats_result():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_random_instance_matches_integer_seed():
    seq = list(range(100))
    result = list(random_sample(0.1, seq, random_state=Random(2016)))
    assert result == [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]


def test_random_sample_scripted_random_selects_below_threshold():
    rng = _ScriptedRandom([0.1, 0.9, 0.4, 0.6])
    assert list(random_sample(0.5, [1, 2, 3, 4], random_state=rng)) == [1, 3]


def test_random_sample_calls_random_once_per_item():
    rng = _ScriptedRandom([0.1, 0.9, 0.4, 0.6])
    list(random_sample(0.5, [1, 2, 3, 4], random_state=rng))
    assert rng.calls == 4


def test_random_sample_probability_zero_selects_nothing():
    rng = _ScriptedRandom([0.0, 0.5, 0.99])
    assert list(random_sample(0, [1, 2, 3], random_state=rng)) == []


def test_random_sample_probability_one_selects_everything():
    assert list(random_sample(1, [1, 2, 3], random_state=Random(0))) == [1, 2, 3]


def test_random_sample_default_random_state_probability_one():
    assert list(random_sample(1, [1, 2, 3])) == [1, 2, 3]


def test_random_sample_default_random_state_probability_zero():
    assert list(random_sample(0, [1, 2, 3])) == []


def test_random_sample_empty_sequence():
    assert list(random_sample(0.5, [], random_state=Random(1))) == []


def test_random_sample_returns_filter_iterator():
    result = random_sample(0.5, [1, 2], random_state=Random(1))
    assert iter(result) is result
</br>

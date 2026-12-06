import functools
import itertools
import operator
import random

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    remove, accumulate, groupby, merge_sorted, interleave, unique,
    isiterable, isdistinct, take, drop, take_nth, first, second, nth, last,
    get, concat, concatv, mapcat, cons, interpose, frequencies, reduceby,
    iterate, sliding_window, partition, partition_all, count, pluck, join,
    tail, diff, topk, peek, peekn, random_sample, rest, getter, _get,
)

NO_DEFAULT = toolz.itertoolz.no_default
NO_PAD = toolz.itertoolz.no_pad


def _add(a, b):
    return a + b


def _mul(a, b):
    return a * b


def _identity(x):
    return x


def _iseven(x):
    return x % 2 == 0


PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}


class _FakeRandom:
    """Object exposing only a ``random`` method returning scripted values."""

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
        raise AssertionError('count() should use __len__, not iterate')


# ---------------------------------------------------------------- __all__ / constants

def test_no_pad_sentinel_value():
    assert toolz.itertoolz.no_pad == '__no__pad__'


def test_all_contains_exactly_expected_public_names():
    expected = {
        'remove', 'accumulate', 'groupby', 'merge_sorted', 'interleave',
        'unique', 'isiterable', 'isdistinct', 'take', 'drop', 'take_nth',
        'first', 'second', 'nth', 'last', 'get', 'concat', 'concatv',
        'mapcat', 'cons', 'interpose', 'frequencies', 'reduceby', 'iterate',
        'sliding_window', 'partition', 'partition_all', 'count', 'pluck',
        'join', 'tail', 'diff', 'topk', 'peek', 'peekn', 'random_sample',
    }
    assert set(toolz.itertoolz.__all__) == expected


def test_all_names_resolve_to_callables():
    for name in toolz.itertoolz.__all__:
        assert callable(getattr(toolz.itertoolz, name))


# ---------------------------------------------------------------- remove

def test_remove_drops_items_where_predicate_true():
    assert list(remove(_iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_keeps_everything_when_predicate_never_true():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_drops_everything_when_predicate_always_true():
    assert list(remove(lambda x: True, [1, 2])) == []


def test_remove_empty_input_gives_empty():
    assert list(remove(_iseven, [])) == []


def test_remove_uses_truthiness_of_predicate_result():
    assert list(remove(bool, [0, 1, '', 'a', None])) == [0, '', None]


def test_remove_is_lazy_on_infinite_input():
    result = remove(_iseven, itertools.count())
    assert next(result) == 1
    assert next(result) == 3


# ---------------------------------------------------------------- accumulate

def test_accumulate_add_without_initial():
    assert list(accumulate(_add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_without_initial():
    assert list(accumulate(_mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_is_first_yielded():
    assert list(accumulate(_add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_with_initial_yields_only_initial():
    assert list(accumulate(_add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(_add, [])) == []


def test_accumulate_single_element_without_initial():
    assert list(accumulate(_add, [7])) == [7]


def test_accumulate_falsy_zero_initial_is_used():
    assert list(accumulate(_add, [1, 2], 0)) == [0, 1, 3]


def test_accumulate_none_initial_is_used_not_treated_as_missing():
    result = list(accumulate(lambda a, b: (a, b), [1, 2], None))
    assert result == [None, (None, 1), ((None, 1), 2)]


def test_accumulate_explicit_no_default_sentinel_means_missing():
    assert list(accumulate(_add, [1, 2, 3], NO_DEFAULT)) == [1, 3, 6]


def test_accumulate_string_concatenation():
    assert list(accumulate(_add, ['a', 'b', 'c'])) == ['a', 'ab', 'abc']


def test_accumulate_is_lazy_on_infinite_input():
    result = itertools.islice(accumulate(_add, itertools.count(1)), 4)
    assert list(result) == [1, 3, 6, 10]


def test_accumulate_propagates_binop_exception():
    with pytest.raises(ZeroDivisionError):
        list(accumulate(lambda a, b: a / b, [1, 0]))


# ---------------------------------------------------------------- groupby

def test_groupby_len_key_on_names():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_returns_dict_with_list_values():
    result = groupby(_iseven, [1, 2, 3])
    assert isinstance(result, dict)
    assert type(result[True]) is list
    assert result == {False: [1, 3], True: [2]}


def test_groupby_preserves_input_order_within_group():
    assert groupby(lambda x: 'k', [3, 1, 2]) == {'k': [3, 1, 2]}


def test_groupby_string_key_reads_mapping_member():
    people = [
        {'name': 'Alice', 'gender': 'F'},
        {'name': 'Bob', 'gender': 'M'},
        {'name': 'Charlie', 'gender': 'M'},
    ]
    assert groupby('gender', people) == {
        'F': [people[0]],
        'M': [people[1], people[2]],
    }


def test_groupby_list_key_of_length_one_gives_tuple_keys():
    data = [(1, 'a'), (1, 'b'), (2, 'c')]
    assert groupby([0], data) == {
        (1,): [(1, 'a'), (1, 'b')],
        (2,): [(2, 'c')],
    }


def test_groupby_list_key_of_length_two_gives_tuple_keys():
    data = [(1, 2, 'x'), (1, 2, 'y'), (1, 3, 'z')]
    assert groupby([0, 1], data) == {
        (1, 2): [(1, 2, 'x'), (1, 2, 'y')],
        (1, 3): [(1, 3, 'z')],
    }


def test_groupby_empty_list_key_groups_under_empty_tuple():
    assert groupby([], [1, 2]) == {(): [1, 2]}


def test_groupby_empty_sequence_gives_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_accepts_generator_input():
    assert groupby(_iseven, (x for x in [2, 4, 5])) == {True: [2, 4], False: [5]}


def test_groupby_invalid_index_key_raises_type_error():
    with pytest.raises(TypeError):
        groupby(0, [5])


# ---------------------------------------------------------------- merge_sorted

def test_merge_sorted_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_passed_through_unsorted():
    assert list(merge_sorted([3, 1, 2])) == [3, 1, 2]


def test_merge_sorted_single_sequence_ignores_key():
    assert list(merge_sorted([3, 1], key=lambda x: x)) == [3, 1]


def test_merge_sorted_two_lists():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_identical_strings():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_three_lists():
    assert list(merge_sorted([1, 4], [2, 5], [3, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_four_lists_uneven_lengths():
    assert list(merge_sorted([9], [1, 8], [2, 7], [3])) == [1, 2, 3, 7, 8, 9]


def test_merge_sorted_no_key_ties_take_left_first():
    assert list(merge_sorted([1, 2], [1, 2])) == [1, 1, 2, 2]


def test_merge_sorted_different_lengths_no_key():
    assert list(merge_sorted([1, 5, 7], [2])) == [1, 2, 5, 7]


def test_merge_sorted_first_list_empty():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_second_list_empty():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_both_lists_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_empty_inputs_with_key():
    assert list(merge_sorted([], [1], key=_identity)) == [1]
    assert list(merge_sorted([1], [], key=_identity)) == [1]


def test_merge_sorted_key_function_orders_by_key_value():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_key_keeps_left_sequence_first_on_ties():
    left = [(1, 'a'), (2, 'b')]
    right = [(1, 'c')]
    result = list(merge_sorted(left, right, key=lambda p: p[0]))
    assert result == [(1, 'a'), (1, 'c'), (2, 'b')]


def test_merge_sorted_is_lazy_on_infinite_inputs():
    result = merge_sorted(itertools.count(0, 2), itertools.count(1, 2))
    assert list(itertools.islice(result, 5)) == [0, 1, 2, 3, 4]


def test_merge_sorted_unknown_kwarg_is_ignored():
    assert list(merge_sorted([1, 3], [2], foo=True)) == [1, 2, 3]


# ---------------------------------------------------------------- interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_unequal_lengths():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_empty_sequence_of_sequences():
    assert list(interleave([])) == []


def test_interleave_single_sequence_is_identity():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_single_empty_sequence():
    assert list(interleave([[]])) == []


def test_interleave_first_sequence_empty():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_shorter_middle_sequence():
    assert list(interleave([[1, 2, 3], [4]])) == [1, 4, 2, 3]


def test_interleave_accepts_generator_of_sequences():
    assert list(interleave(x for x in [[1], [2, 3]])) == [1, 2, 3]


def test_interleave_is_lazy_for_infinite_sequences():
    result = interleave((itertools.count(0), itertools.count(100)))
    assert list(itertools.islice(result, 6)) == [0, 100, 1, 101, 2, 102]


# ---------------------------------------------------------------- unique

def test_unique_tuple_without_duplicates():
    assert list(unique((1, 2, 3))) == [1, 2, 3]


def test_unique_removes_repeated_values_keeping_first():
    assert list(unique((1, 2, 1, 3))) == [1, 2, 3]


def test_unique_with_key_function():
    assert list(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ['cat', 'mouse']


def test_unique_key_keeps_first_occurrence_only():
    assert list(unique(['a', 'A', 'b', 'B'], key=str.lower)) == ['a', 'b']


def test_unique_empty_input():
    assert list(unique([])) == []


def test_unique_uses_equality_and_hash():
    assert list(unique([1, 1.0, True])) == [1]


def test_unique_explicit_none_key_same_as_default():
    assert list(unique([1, 2, 1], key=None)) == [1, 2]


def test_unique_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_is_lazy_on_infinite_input():
    assert list(itertools.islice(unique(itertools.count()), 3)) == [0, 1, 2]


# ---------------------------------------------------------------- isiterable

def test_isiterable_list_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_true():
    assert isiterable('abc') is True


def test_isiterable_int_false():
    assert isiterable(5) is False


def test_isiterable_none_false():
    assert isiterable(None) is False


def test_isiterable_iterator_true():
    assert isiterable(iter([])) is True


def test_isiterable_dict_and_bytes_true():
    assert isiterable({'a': 1}) is True
    assert isiterable(b'ab') is True


def test_isiterable_object_with_getitem_only_true():
    class Indexed:
        def __getitem__(self, i):
            raise IndexError(i)

    assert isiterable(Indexed()) is True


def test_isiterable_plain_object_false():
    assert isiterable(object()) is False


# ---------------------------------------------------------------- isdistinct

def test_isdistinct_list_all_distinct():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_list_with_duplicate():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_letter():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_distinct():
    assert isdistinct("World") is True


def test_isdistinct_empty_is_true():
    assert isdistinct([]) is True


def test_isdistinct_single_element_is_true():
    assert isdistinct([1]) is True


def test_isdistinct_iterator_all_distinct():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_with_duplicate():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_generator_with_duplicate():
    assert isdistinct(x for x in [1, 2, 1]) is False


def test_isdistinct_set_uses_length_comparison():
    assert isdistinct({1, 2}) is True


def test_isdistinct_mixed_int_and_float_equal_values():
    assert isdistinct([1, 1.0]) is False


def test_isdistinct_unhashable_sequence_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct([[1], [2]])


def test_isdistinct_unhashable_iterator_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct(iter([[1], [1]]))


# ---------------------------------------------------------------- take / drop / take_nth

def test_take_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_gives_empty():
    assert list(take(0, [1, 2])) == []


def test_take_more_than_length_gives_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_negative_raises_value_error_on_call():
    with pytest.raises(ValueError):
        take(-1, [1, 2])


def test_take_infinite_source():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_take_returns_islice_object():
    assert isinstance(take(1, [1]), itertools.islice)


def test_drop_skips_first_n():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2, 3])) == [1, 2, 3]


def test_drop_more_than_length_gives_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_negative_raises_value_error_on_call():
    with pytest.raises(ValueError):
        drop(-1, [1])


def test_drop_infinite_source():
    assert list(take(2, drop(3, itertools.count()))) == [3, 4]


def test_drop_iterator_source():
    assert list(drop(1, iter([1, 2]))) == [2]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_all():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_on_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_step_larger_than_length_keeps_first():
    assert list(take_nth(10, [1, 2])) == [1]


def test_take_nth_empty_input():
    assert list(take_nth(2, [])) == []


def test_take_nth_on_iterator():
    assert list(take_nth(2, iter(range(5)))) == [0, 2, 4]


def test_take_nth_zero_step_raises_value_error_on_call():
    with pytest.raises(ValueError):
        take_nth(0, [1])


# ---------------------------------------------------------------- first / second / nth / last / rest

def test_first_string():
    assert first('ABC') == 'A'


def test_first_single_element():
    assert first([5]) == 5


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_first_consumes_one_item_from_iterator():
    it = iter([9, 8])
    assert first(it) == 9
    assert list(it) == [8]


def test_second_string():
    assert second('ABC') == 'B'


def test_second_list():
    assert second([1, 2, 3]) == 2


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([])


def test_second_on_iterator():
    assert second(iter('xyz')) == 'y'


def test_nth_string_index():
    assert nth(1, 'ABC') == 'B'


def test_nth_tuple_index():
    assert nth(0, (5, 6)) == 5


def test_nth_list_index():
    assert nth(2, [1, 2, 3]) == 3


def test_nth_range_index():
    assert nth(3, range(5)) == 3


def test_nth_out_of_range_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_negative_index_on_sequence():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_non_sequence_iterator_uses_islice():
    assert nth(1, iter([1, 2, 3])) == 2


def test_nth_dict_iterates_keys_since_not_a_sequence():
    assert nth(1, {'a': 1, 'b': 2}) == 'b'


def test_nth_iterator_past_end_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1, 2]))


def test_nth_negative_index_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        nth(-1, iter([1, 2]))


def test_last_string():
    assert last('ABC') == 'C'


def test_last_list():
    assert last([1, 2, 3]) == 3


def test_last_range():
    assert last(range(10)) == 9


def test_last_iterator_uses_deque_fallback():
    assert last(iter([1, 2, 3])) == 3


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


def test_rest_is_partial_of_drop_one():
    assert isinstance(rest, functools.partial)
    assert rest.func is drop
    assert rest.args == (1,)


def test_rest_drops_first_element():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_rest_of_empty_is_empty():
    assert list(rest([])) == []


# ---------------------------------------------------------------- tail

def test_tail_last_n_of_list():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_of_tuple_returns_tuple():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_of_string_returns_string():
    assert tail(2, 'abc') == 'bc'


def test_tail_zero_on_sliceable_returns_whole_sequence():
    # seq[-0:] is seq[0:], so n == 0 yields everything for sliceable input.
    assert tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_longer_than_sequence_returns_all():
    assert tail(5, [1, 2]) == [1, 2]


def test_tail_negative_n_on_list_slices_from_offset():
    assert tail(-1, [1, 2, 3]) == [2, 3]


def test_tail_iterator_uses_deque_and_returns_tuple():
    assert tail(2, iter([1, 2, 3])) == (2, 3)


def test_tail_generator_zero_returns_empty_tuple():
    assert tail(0, (x for x in [1, 2, 3])) == ()


def test_tail_generator_negative_n_raises_value_error():
    with pytest.raises(ValueError):
        tail(-1, (x for x in [1]))


def test_tail_falls_back_when_getitem_raises_key_error():
    class Mapping:
        def __getitem__(self, key):
            raise KeyError(key)

        def __iter__(self):
            return iter(['x', 'y'])

    assert tail(1, Mapping()) == ('y',)


# ---------------------------------------------------------------- get / _get / getter

def test_get_single_index_on_string():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_single_element_index_list_returns_one_tuple():
    assert get([1], 'ABC') == ('B',)


def test_get_empty_index_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_empty_index_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', None) == ()


def test_get_key_on_dict():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_list_of_keys_on_dict():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_list_of_keys_with_default_for_missing():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_list_of_missing_keys_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['Alice', 'Dennis'], PHONEBOOK)


def test_get_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        get('Dennis', PHONEBOOK)


def test_get_missing_key_returns_default():
    assert get('Dennis', PHONEBOOK, 'none') == 'none'


def test_get_missing_index_raises_index_error():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_missing_index_returns_default():
    assert get(5, 'ABC', 'x') == 'x'


def test_get_list_with_out_of_range_index_raises_index_error():
    with pytest.raises(IndexError):
        get([0, 5], 'ABC')


def test_get_list_with_out_of_range_index_uses_default():
    assert get([0, 5], 'ABC', 'z') == ('A', 'z')


def test_get_falsy_zero_default_is_returned():
    assert get('missing', {}, 0) == 0


def test_get_none_default_is_returned_for_missing_index():
    assert get(3, [1], None) is None


def test_get_none_sequence_without_default_reraises_type_error():
    with pytest.raises(TypeError):
        get(1, None)


def test_get_none_sequence_with_default_returns_default():
    assert get(1, None, 'd') == 'd'


def test_get_none_sequence_list_index_with_default_reraises_type_error():
    # _get only catches KeyError/IndexError, so the TypeError escapes.
    with pytest.raises(TypeError):
        get(['a'], None, 'd')


def test__get_returns_item():
    assert _get(0, [5], None) == 5


def test__get_index_error_returns_default():
    assert _get(5, [5], 'd') == 'd'


def test__get_key_error_returns_default():
    assert _get('x', {}, 'd') == 'd'


def test__get_returns_none_item_not_default():
    assert _get(0, [None], 'd') is None


def test__get_returns_sentinel_default_when_missing():
    assert _get(5, [1], NO_DEFAULT) is NO_DEFAULT


def test__get_type_error_propagates():
    with pytest.raises(TypeError):
        _get(0, None, 'd')


def test_getter_integer_index():
    assert getter(0)([5, 6]) == 5


def test_getter_string_key():
    assert getter('a')({'a': 1}) == 1


def test_getter_single_element_list_wraps_in_tuple():
    assert getter([0])([5, 6]) == (5,)


def test_getter_two_element_list_returns_tuple():
    assert getter([0, 1])([5, 6]) == (5, 6)


def test_getter_reversed_list_order_preserved():
    assert getter([1, 0])([5, 6]) == (6, 5)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])('anything') == ()


def test_getter_single_key_list_on_dict():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        getter(0)([])


# ---------------------------------------------------------------- concat / concatv / mapcat / cons / interpose

def test_concat_skips_empty_inner_lists():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_gives_empty():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_iterables():
    assert list(concat(iter([[1], [2]]))) == [1, 2]


def test_concat_strings_yield_characters():
    assert list(concat(['ab', 'c'])) == ['a', 'b', 'c']


def test_concat_is_lazy_on_infinite_inner():
    assert list(take(3, concat([itertools.count(), [100]]))) == [0, 1, 2]


def test_concatv_variadic_lists():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_gives_empty():
    assert list(concatv()) == []


def test_concatv_mixed_tuple_and_list():
    assert list(concatv((1,), [2])) == [1, 2]


def test_concatv_is_lazy_on_infinite_first_argument():
    assert list(take(2, concatv(itertools.count(), [9]))) == [0, 1]


def test_mapcat_upper_case_chars():
    result = mapcat(lambda s: [c.upper() for c in s], [['a', 'b'], ['c', 'd', 'e']])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_function_returning_empty_gives_empty():
    assert list(mapcat(lambda x: [], [1, 2])) == []


def test_mapcat_duplicates_each_value():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_mapcat_empty_outer_gives_empty():
    assert list(mapcat(_identity, [])) == []


def test_mapcat_generator_of_sequences():
    assert list(mapcat(_identity, (s for s in [[1], [2]]))) == [1, 2]


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty():
    assert list(cons(0, [])) == [0]


def test_cons_none_element():
    assert list(cons(None, [1])) == [None, 1]


def test_cons_onto_infinite_sequence():
    assert list(take(3, cons(0, itertools.count(1)))) == [0, 1, 2]


def test_interpose_inserts_between_elements():
    assert list(interpose('a', [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_on_string_input():
    assert list(interpose(0, 'ab')) == ['a', 0, 'b']


def test_interpose_single_element_has_no_separator():
    assert list(interpose('x', [1])) == [1]


def test_interpose_empty_input_raises_stop_iteration_on_call():
    # interpose calls next() eagerly, so the empty case raises at call time.
    with pytest.raises(StopIteration):
        interpose('a', [])


def test_interpose_is_lazy_on_infinite_input():
    assert list(take(5, interpose('x', itertools.count()))) == [0, 'x', 1, 'x', 2]


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_strings():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_gives_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_equal_values_share_key():
    assert frequencies([1, 1.0, True]) == {1: 3}


def test_frequencies_returns_plain_dict():
    assert type(frequencies([1])) is dict


def test_frequencies_accepts_generator():
    assert frequencies(x for x in [1, 1, 2]) == {1: 2, 2: 1}


def test_frequencies_unhashable_raises_type_error():
    with pytest.raises(TypeError):
        frequencies([[1]])


# ---------------------------------------------------------------- reduceby

def test_reduceby_add_with_no_init_odd_even():
    data = [1, 2, 3, 4, 5]
    assert reduceby(_iseven, _add, data) == {False: 9, True: 6}


def test_reduceby_mul_with_no_init_odd_even():
    data = [1, 2, 3, 4, 5]
    assert reduceby(_iseven, _mul, data) == {False: 15, True: 8}


def test_reduceby_single_item_group_stores_item_itself():
    assert reduceby(len, _add, ['a', 'bb', 'cc']) == {1: 'a', 2: 'bbcc'}


def test_reduceby_with_non_callable_init_value():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_falsy_zero_init_is_used_not_treated_as_missing():
    result = reduceby(lambda x: x[0], lambda acc, x: acc + x[1],
                      [(1, 2), (1, 3), (2, 5)], 0)
    assert result == {1: 5, 2: 5}


def test_reduceby_callable_init_is_called_per_group():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(_iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_callable_init_creates_fresh_list_per_group():
    result = reduceby(lambda x: x % 2, lambda acc, x: acc + [x], [1, 2, 3], list)
    assert result == {1: [1, 3], 0: [2]}


def test_reduceby_empty_sequence_gives_empty_dict():
    assert reduceby(_iseven, _add, []) == {}


def test_reduceby_explicit_no_default_matches_default_behaviour():
    assert reduceby(_iseven, _add, [1, 2], NO_DEFAULT) == {False: 1, True: 2}


def test_reduceby_accepts_iterator_input():
    assert reduceby(_iseven, _add, iter([2, 4, 1])) == {True: 6, False: 1}


# ---------------------------------------------------------------- iterate

def test_iterate_increment():
    assert list(itertools.islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(itertools.islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_constant_function():
    assert list(itertools.islice(iterate(_identity, 'a'), 3)) == ['a', 'a', 'a']


def test_iterate_is_lazy_and_calls_func_only_when_advancing():
    calls = []

    def f(x):
        calls.append(x)
        return x + 1

    gen = iterate(f, 0)
    assert calls == []
    assert next(gen) == 0
    assert calls == []
    assert next(gen) == 1
    assert calls == [0]


# ---------------------------------------------------------------- sliding_window

def test_sliding_window_size_two():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_size_three():
    assert list(sliding_window(3, [1, 2, 3, 4])) == [(1, 2, 3), (2, 3, 4)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2, 3])) == [(1,), (2,), (3,)]


def test_sliding_window_means():
    mean = lambda seq: float(sum(seq)) / len(seq)
    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


def test_sliding_window_size_larger_than_sequence_gives_empty():
    assert list(sliding_window(3, [1, 2])) == []


def test_sliding_window_sequence_of_one_with_size_two_gives_empty():
    assert list(sliding_window(2, [1])) == []


def test_sliding_window_empty_input_gives_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_zero_size_gives_empty():
    assert list(sliding_window(0, [1, 2])) == []


def test_sliding_window_negative_size_raises_value_error_on_call():
    with pytest.raises(ValueError):
        sliding_window(-1, [1])


def test_sliding_window_iterator_input():
    assert list(sliding_window(2, iter([1, 2, 3]))) == [(1, 2), (2, 3)]


def test_sliding_window_is_lazy_on_infinite_input():
    assert list(take(2, sliding_window(2, itertools.count()))) == [(0, 1), (1, 2)]


# ---------------------------------------------------------------- partition / partition_all

def test_partition_even_split():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pad_none_fills_tail():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pad_value_fills_multiple_slots():
    assert list(partition(3, [1, 2, 3, 4, 5, 6, 7], pad=0)) == [(1, 2, 3), (4, 5, 6), (7, 0, 0)]


def test_partition_falsy_zero_pad_is_used():
    assert list(partition(2, [1], pad=0)) == [(1, 0)]


def test_partition_explicit_no_pad_sentinel_drops_tail():
    assert list(partition(2, [1, 2, 3], pad=NO_PAD)) == [(1, 2)]


def test_partition_empty_input():
    assert list(partition(2, [])) == []


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_string_input():
    assert list(partition(2, 'abcd')) == [('a', 'b'), ('c', 'd')]


def test_partition_short_sequence_padded():
    assert list(partition(3, [1, 2], pad='x')) == [(1, 2, 'x')]


def test_partition_zero_size_gives_nothing():
    assert list(partition(0, [1, 2])) == []


def test_partition_is_lazy_on_infinite_input():
    assert list(take(2, partition(2, itertools.count()))) == [(0, 1), (2, 3)]


def test_partition_all_even_split():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_tail():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_short_single_group():
    assert list(partition_all(3, [1, 2])) == [(1, 2)]


def test_partition_all_exact_single_group():
    assert list(partition_all(3, [1, 2, 3])) == [(1, 2, 3)]


def test_partition_all_remainder_of_sized_sequence():
    assert list(partition_all(3, [1, 2, 3, 4])) == [(1, 2, 3), (4,)]


def test_partition_all_empty_input():
    assert list(partition_all(3, [])) == []


def test_partition_all_string_input_uses_len_path():
    assert list(partition_all(2, 'abc')) == [('a', 'b'), ('c',)]


def test_partition_all_generator_full_groups():
    assert list(partition_all(2, (x for x in [1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_generator_exact_group_no_remainder():
    assert list(partition_all(2, (x for x in [1, 2]))) == [(1, 2)]


def test_partition_all_generator_partial_tail_current_binary_search_behaviour():
    # Current behaviour for inputs without __len__: the binary search uses
    # (lo - hi) // 2, which yields an empty trailing tuple instead of (3,).
    assert list(partition_all(2, (x for x in [1, 2, 3]))) == [(1, 2), ()]


def test_partition_all_generator_single_item_current_behaviour():
    assert list(partition_all(2, (x for x in [1]))) == [()]


def test_partition_all_empty_generator():
    assert list(partition_all(2, (x for x in []))) == []


# ---------------------------------------------------------------- count

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_empty_string():
    assert count('') == 0


def test_count_iterator_counts_by_consuming():
    assert count(iter([1, 2])) == 2


def test_count_generator_expression():
    assert count(x for x in range(4)) == 4


def test_count_range_uses_len():
    assert count(range(7)) == 7


def test_count_set_with_duplicates_in_literal():
    assert count({1, 2, 2}) == 2


def test_count_prefers_len_over_iteration():
    assert count(_Sized()) == 42


# ---------------------------------------------------------------- pluck

def test_pluck_single_key_on_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index_on_lists():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_element_list_returns_one_tuples():
    data = [{'name': 'Cheese'}, {'name': 'Pies'}]
    assert list(pluck(['name'], data)) == [('Cheese',), ('Pies',)]


def test_pluck_empty_index_list_returns_empty_tuples():
    assert list(pluck([], [[1], [2]])) == [(), ()]


def test_pluck_missing_key_without_default_raises_when_consumed():
    result = pluck('x', [{}])
    with pytest.raises(KeyError):
        list(result)


def test_pluck_default_for_missing_scalar_key():
    assert list(pluck('x', [{'x': 1}, {}], default=0)) == [1, 0]


def test_pluck_default_for_missing_list_keys():
    assert list(pluck(['x', 'y'], [{'x': 1}, {}], default=None)) == [(1, None), (None, None)]


def test_pluck_default_single_element_list():
    assert list(pluck(['x'], [{'x': 1}, {}], default=0)) == [(1,), (0,)]


def test_pluck_default_on_index_error():
    assert list(pluck(5, [[1, 2]], default='d')) == ['d']


def test_pluck_without_default_returns_map_object():
    assert isinstance(pluck(0, []), map)


def test_pluck_empty_sequence_of_sequences():
    assert list(pluck('x', [])) == []


# ---------------------------------------------------------------- join

def test_join_inner_identity_keys():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4]))
    assert result == [(2, 2), (3, 3)]


def test_join_inner_no_matches_gives_empty():
    assert list(join(_identity, [1], _identity, [2])) == []


def test_join_inner_with_empty_left_gives_empty():
    assert list(join(0, [], 0, [(1, 'x')])) == []


def test_join_inner_multiple_left_matches_for_one_right():
    result = list(join(0, [(1, 'a'), (1, 'b')], 0, [(1, 'x')]))
    assert result == [((1, 'a'), (1, 'x')), ((1, 'b'), (1, 'x'))]


def test_join_inner_with_index_keys():
    result = list(join(1, [('a', 1), ('b', 2)], 1, [(10, 1), (20, 3)]))
    assert result == [(('a', 1), (10, 1))]


def test_join_inner_with_list_keys_of_length_one():
    result = list(join([0], [(1, 'a')], [0], [(1, 'b')]))
    assert result == [((1, 'a'), (1, 'b'))]


def test_join_full_outer_identity_keys():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert result == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_left_outer_with_right_default_only():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4],
                       right_default=None))
    assert result == [(2, 2), (3, 3), (1, None)]


def test_join_right_branch_matched_items_yield_left_default_current_behaviour():
    # Current behaviour: with only left_default set, matched right items
    # produce (left_default, item) rather than the joined pairs.
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3], left_default=None))
    assert result == [(None, 2), (None, 3)]


def test_join_right_branch_unmatched_right_item_raises_key_error_current_behaviour():
    # Current behaviour: an unmatched right key indexes the plain dict and fails.
    with pytest.raises(KeyError):
        list(join(_identity, [1], _identity, [4], left_default=None))


def test_join_full_outer_unmatched_left_uses_right_default():
    result = list(join(_identity, [1], _identity, [2],
                       left_default='L', right_default='R'))
    assert result == [('L', 2), (1, 'R')]


def test_join_full_outer_empty_left_yields_all_right_with_default():
    result = list(join(_identity, [], _identity, [1],
                       left_default=None, right_default=None))
    assert result == [(None, 1)]


def test_join_right_default_with_empty_right_gives_empty():
    assert list(join(_identity, [1], _identity, [], right_default=0)) == [(1, 0)]


def test_join_vacation_example_yields_nine_pairs():
    friends = [('Alice', 'Edith'), ('Alice', 'Zhao'), ('Edith', 'Alice'),
               ('Zhao', 'Alice'), ('Zhao', 'Edith')]
    cities = [('Alice', 'NYC'), ('Alice', 'Chicago'), ('Dan', 'Sydney'),
              ('Edith', 'Paris'), ('Edith', 'Berlin'), ('Zhao', 'Shanghai')]
    result = list(join(second, friends, first, cities))
    assert len(result) == 9
    pairs = {(a, d) for ((a, b), (c, d)) in result}
    assert pairs == {
        ('Alice', 'Berlin'), ('Alice', 'Paris'), ('Alice', 'Shanghai'),
        ('Edith', 'Chicago'), ('Edith', 'NYC'),
        ('Zhao', 'Chicago'), ('Zhao', 'NYC'), ('Zhao', 'Berlin'), ('Zhao', 'Paris'),
    }


# ---------------------------------------------------------------- diff

def test_diff_reports_differing_positions_truncated_to_shortest():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_with_default_pads_shorter_sequence():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_with_default_and_no_extra_items():
    assert list(diff([1, 2], [1, 2, 4], default=0)) == [(0, 4)]


def test_diff_with_key_function():
    result = list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
    assert result == [('bananas', 'Oranges')]


def test_diff_three_sequences_all_must_agree():
    assert list(diff([1, 2], [1, 3], [1, 4])) == [(2, 3, 4)]


def test_diff_identical_sequences_gives_nothing():
    assert list(diff([1, 2, 3], [1, 2, 3])) == []


def test_diff_truncation_hides_extra_items_without_default():
    assert list(diff([1, 2, 3], [1])) == []


def test_diff_two_single_items_that_differ():
    assert list(diff([1], [2])) == [(1, 2)]


def test_diff_single_sequence_argument_raises_index_error():
    # The N == 1 branch indexes seqs[1], which is out of range for one argument.
    with pytest.raises(IndexError):
        list(diff([1, 2, 3]))


def test_diff_no_sequences_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


# ---------------------------------------------------------------- topk

def test_topk_two_largest():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_three_largest_in_order():
    assert topk(3, [5, 1, 4, 2]) == (5, 4, 2)


def test_topk_zero_gives_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_k_larger_than_length_returns_all_sorted_desc():
    assert topk(10, [3, 1]) == (3, 1)


def test_topk_empty_input_gives_empty_tuple():
    assert topk(2, []) == ()


def test_topk_k_one_on_iterator():
    assert topk(1, iter([1, 5, 3])) == (5,)


def test_topk_generator_input():
    assert topk(2, (x for x in [1, 3, 2])) == (3, 2)


def test_topk_key_none_explicit_same_as_default():
    assert topk(2, [1, 100, 10, 1000], key=None) == (1000, 100)


def test_topk_callable_key_is_wrapped_by_getter_and_raises_type_error():
    # Current behaviour: callable keys are wrapped with getter(), so the
    # documented key=len example fails when the key is applied.
    with pytest.raises(TypeError):
        topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len)


def test_topk_non_callable_key_is_passed_through_and_raises_type_error():
    with pytest.raises(TypeError):
        topk(2, [(1, 'a'), (3, 'b'), (2, 'c')], key=0)


def test_topk_callable_key_on_empty_input_gives_empty_tuple():
    assert topk(2, [], key=len) == ()


# ---------------------------------------------------------------- peek / peekn

def test_peek_returns_head_and_equivalent_sequence():
    head, seq = peek([0, 1, 2, 3, 4])
    assert head == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peek_iterator_keeps_peeked_element():
    head, seq = peek(iter([7, 8]))
    assert head == 7
    assert list(seq) == [7, 8]


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_first_two_and_full_sequence():
    head, seq = peekn(2, [0, 1, 2, 3, 4])
    assert head == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_gives_empty_head():
    head, seq = peekn(0, [1, 2])
    assert head == ()
    assert list(seq) == [1, 2]


def test_peekn_more_than_available_returns_all_available():
    head, seq = peekn(10, [1, 2])
    assert head == (1, 2)
    assert list(seq) == [1, 2]


def test_peekn_empty_input():
    head, seq = peekn(2, [])
    assert head == ()
    assert list(seq) == []


def test_peekn_negative_raises_value_error():
    with pytest.raises(ValueError):
        peekn(-1, [1, 2, 3])


# ---------------------------------------------------------------- random_sample

def test_random_sample_int_seed_matches_reference_sequence():
    seq = list(range(100))
    rng = random.Random(2016)
    expected = [x for x in seq if rng.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_same_int_seed_is_repeatable():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_random_instance_matches_int_seed():
    seq = list(range(100))
    expected = list(random_sample(0.1, seq, random_state=2016))
    assert list(random_sample(0.1, seq, random_state=random.Random(2016))) == expected


def test_random_sample_probability_zero_selects_nothing():
    assert list(random_sample(0.0, [1, 2, 3], random_state=1)) == []


def test_random_sample_probability_one_selects_everything():
    assert list(random_sample(1.0, [1, 2, 3], random_state=1)) == [1, 2, 3]


def test_random_sample_unseeded_probability_one_selects_everything():
    assert list(random_sample(1.0, [1, 2, 3])) == [1, 2, 3]


def test_random_sample_empty_sequence():
    assert list(random_sample(0.5, [], random_state=1)) == []


def test_random_sample_uses_strict_less_than_comparison():
    fake = _FakeRandom([0.1, 0.9, 0.2, 0.5])
    result = list(random_sample(0.5, ['a', 'b', 'c', 'd'], random_state=fake))
    assert result == ['a', 'c']
    assert fake.calls == 4


def test_random_sample_is_lazy_and_returns_filter():
    fake = _FakeRandom([0.0, 0.0, 0.0])
    result = random_sample(0.5, [1, 2, 3], random_state=fake)
    assert isinstance(result, filter)
    assert fake.calls == 0
    assert next(result) == 1
    assert fake.calls == 1

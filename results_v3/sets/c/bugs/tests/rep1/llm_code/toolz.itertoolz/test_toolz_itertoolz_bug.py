import itertools
import operator
import random

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    accumulate,
    concat,
    concatv,
    cons,
    count,
    diff,
    drop,
    first,
    frequencies,
    get,
    getter,
    groupby,
    interleave,
    interpose,
    isdistinct,
    isiterable,
    iterate,
    join,
    last,
    mapcat,
    merge_sorted,
    nth,
    partition,
    partition_all,
    peek,
    peekn,
    pluck,
    random_sample,
    reduceby,
    remove,
    second,
    sliding_window,
    take,
    take_nth,
    tail,
    topk,
    unique,
)


class _FakeRandom:
    """Object exposing the ``random`` method used by random_sample."""

    def __init__(self, values):
        self._values = iter(values)
        self.calls = 0

    def random(self):
        self.calls += 1
        return next(self._values)


class _GetItemOnly:
    """Sequence-like object: iterable through __getitem__ only."""

    def __getitem__(self, index):
        raise IndexError(index)


class _SlicingRaisesKeyError:
    """Iterable whose slicing raises KeyError, exercising tail's KeyError branch."""

    def __getitem__(self, index):
        raise KeyError(index)

    def __iter__(self):
        return iter([1, 2, 3])


class _Sized:
    def __len__(self):
        return 7


def _iseven(x):
    return x % 2 == 0


# ---------------------------------------------------------------- __all__


def test_all_exported_names_exist_in_module():
    for name in toolz.itertoolz.__all__:
        assert hasattr(toolz.itertoolz, name), name


def test_no_pad_constant_value():
    assert toolz.itertoolz.no_pad == '__no__pad__'


# ---------------------------------------------------------------- remove


def test_remove_drops_matching_items():
    assert list(remove(_iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_keeps_everything_when_predicate_never_matches():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_empty_sequence():
    assert list(remove(_iseven, [])) == []


def test_remove_returns_iterator():
    result = remove(_iseven, [1])
    assert iter(result) is result


# ---------------------------------------------------------------- accumulate


def test_accumulate_add_running_sum():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_running_product():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_prepends_initial_value():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_sequence_with_initial_yields_initial():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_empty_sequence_without_initial_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_single_element_without_initial():
    assert list(accumulate(operator.add, [5])) == [5]


def test_accumulate_falsy_initial_is_still_used():
    assert list(accumulate(operator.add, [1, 2], 0)) == [0, 1, 3]


def test_accumulate_none_initial_is_used_as_a_value():
    result = list(accumulate(lambda a, b: (a, b), [1, 2], None))
    assert result == [None, (None, 1), ((None, 1), 2)]


def test_accumulate_explicit_no_default_matches_default_behaviour():
    no_default = toolz.itertoolz.no_default
    assert list(accumulate(operator.add, [1, 2], no_default)) == [1, 3]


def test_accumulate_returns_lazy_iterator():
    result = accumulate(operator.add, [1, 2])
    assert iter(result) is result
    assert next(result) == 1


def test_accumulate_non_iterable_fails_on_consumption():
    result = accumulate(operator.add, 5)
    with pytest.raises(TypeError):
        next(result)


# ---------------------------------------------------------------- groupby


def test_groupby_callable_key_len():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_predicate_key_produces_bool_groups():
    assert groupby(_iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7],
        True: [2, 4, 6, 8],
    }


def test_groupby_string_key_indexes_mapping_items():
    data = [
        {'name': 'Alice', 'gender': 'F'},
        {'name': 'Bob', 'gender': 'M'},
        {'name': 'Charlie', 'gender': 'M'},
    ]
    assert groupby('gender', data) == {
        'F': [data[0]],
        'M': [data[1], data[2]],
    }


def test_groupby_returns_plain_dict_with_plain_list_values():
    result = groupby(len, ['a', 'bb'])
    assert type(result) is dict
    assert type(result[1]) is list
    assert result == {1: ['a'], 2: ['bb']}


def test_groupby_empty_sequence_returns_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_preserves_input_order_within_group():
    assert groupby(lambda x: 'k', [3, 1, 2]) == {'k': [3, 1, 2]}


def test_groupby_list_key_with_two_indices_gives_tuple_keys():
    rows = [('a', 1, 'x'), ('a', 1, 'y'), ('b', 2, 'z')]
    assert groupby([0, 1], rows) == {
        ('a', 1): [rows[0], rows[1]],
        ('b', 2): [rows[2]],
    }


def test_groupby_single_index_list_key_gives_one_tuple_keys():
    rows = [('a', 1), ('a', 2), ('b', 3)]
    assert groupby([0], rows) == {
        ('a',): [rows[0], rows[1]],
        ('b',): [rows[2]],
    }


def test_groupby_empty_list_key_groups_everything_under_empty_tuple():
    assert groupby([], [1, 2]) == {(): [1, 2]}


def test_groupby_accepts_generator_input():
    assert groupby(_iseven, (x for x in range(4))) == {True: [0, 2], False: [1, 3]}


def test_groupby_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        groupby(lambda x: [x], [1])


def test_groupby_key_function_exception_propagates():
    def bad_key(x):
        raise KeyError(x)

    with pytest.raises(KeyError):
        groupby(bad_key, [1])


# ---------------------------------------------------------------- merge_sorted


def test_merge_sorted_two_lists():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_strings_is_stable_multiset_merge():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_ties_come_from_first_sequence_first():
    assert list(merge_sorted([1, 2], [1, 2])) == [1, 1, 2, 2]


def test_merge_sorted_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_is_not_sorted():
    assert list(merge_sorted([3, 1, 2])) == [3, 1, 2]


def test_merge_sorted_single_sequence_returns_iterator():
    result = merge_sorted([1, 2])
    assert iter(result) is result


def test_merge_sorted_with_key_keyword():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_key_none_uses_plain_comparison():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6], key=None)) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_with_key_on_descending_input():
    assert list(merge_sorted([5, 3, 1], [4, 2], key=lambda x: -x)) == [5, 4, 3, 2, 1]


def test_merge_sorted_with_key_second_sequence_exhausts_first():
    assert list(merge_sorted([1, 5], [2], key=lambda x: x)) == [1, 2, 5]


def test_merge_sorted_with_key_single_sequence_passthrough():
    assert list(merge_sorted([3, 1], key=abs)) == [3, 1]


def test_merge_sorted_with_key_no_sequences():
    assert list(merge_sorted(key=abs)) == []


def test_merge_sorted_with_key_three_sequences():
    assert list(merge_sorted([1, 4], [2, 5], [3, 6], key=lambda x: x)) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_sequences_without_key():
    assert list(merge_sorted([1, 4], [2, 5], [3, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_unknown_keyword_is_ignored():
    assert list(merge_sorted([1, 3], [2], other=True)) == [1, 2, 3]


def test_merge_sorted_empty_first_sequence():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_empty_second_sequence():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_both_sequences_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_with_key_empty_first_sequence():
    assert list(merge_sorted([], [1], key=abs)) == [1]


def test_merge_sorted_with_key_empty_second_sequence():
    assert list(merge_sorted([1, 2], [], key=abs)) == [1, 2]


# ---------------------------------------------------------------- interleave


def test_interleave_two_equal_length_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_unequal_strings():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_three_unequal_sequences():
    assert list(interleave([[1, 2], [3], [4, 5, 6]])) == [1, 3, 4, 2, 5, 6]


def test_interleave_no_sequences_is_empty():
    assert list(interleave([])) == []


def test_interleave_single_sequence_passthrough():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_first_sequence_empty():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_accepts_generator_of_sequences():
    assert list(interleave(iter([[1], [2, 3]]))) == [1, 2, 3]


def test_interleave_infinite_sources_are_lazy():
    result = itertools.islice(
        interleave([itertools.count(0), itertools.count(100)]), 5)
    assert list(result) == [0, 100, 1, 101, 2]


def test_interleave_returns_iterator():
    result = interleave([[1]])
    assert iter(result) is result


# ---------------------------------------------------------------- unique


def test_unique_tuple_without_duplicates():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_keeps_first_occurrence_order():
    assert list(unique([1, 2, 1, 3])) == [1, 2, 3]


def test_unique_with_key_function():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_explicit_none_key_behaves_like_default():
    assert list(unique([2, 2, 1], key=None)) == [2, 1]


def test_unique_empty_sequence():
    assert list(unique([])) == []


def test_unique_falsy_values_equal_hash_collapse():
    # 0 == False and they hash equally; '' is distinct from 0.
    assert list(unique([0, False, '', 0])) == [0, '']


def test_unique_key_returning_none_collapses_everything_after_first():
    assert list(unique([1, None, 2, None], key=lambda x: None)) == [1]


def test_unique_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_unhashable_key_values_raise_type_error():
    with pytest.raises(TypeError):
        list(unique([1], key=lambda x: [x]))


def test_unique_is_lazy():
    result = unique(iter([1, 1]))
    assert next(result) == 1


# ---------------------------------------------------------------- isiterable


@pytest.mark.parametrize('value', [
    [1, 2, 3], 'abc', (), {}, set(), range(3), b'xy', {'a': 1},
])
def test_isiterable_true_for_iterables(value):
    assert isiterable(value) is True


def test_isiterable_true_for_iterator():
    assert isiterable(iter([])) is True


def test_isiterable_true_for_getitem_only_object():
    assert isiterable(_GetItemOnly()) is True


@pytest.mark.parametrize('value', [5, None, 3.5, object()])
def test_isiterable_false_for_non_iterables(value):
    assert isiterable(value) is False


# ---------------------------------------------------------------- isdistinct


@pytest.mark.parametrize('seq, expected', [
    ([1, 2, 3], True),
    ([1, 2, 1], False),
    ('Hello', False),
    ('World', True),
    ([], True),
    ([1], True),
    ((1, 1), False),
    (range(3), True),
    ({1, 2}, True),
])
def test_isdistinct_sequences(seq, expected):
    assert isdistinct(seq) is expected


def test_isdistinct_iterator_distinct():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_with_duplicate():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_iterator_stops_at_first_duplicate():
    it = iter([1, 1, 2])
    assert isdistinct(it) is False
    assert list(it) == [2]


def test_isdistinct_generator_expression_path():
    assert isdistinct(x for x in [1, 2, 1]) is False


def test_isdistinct_unhashable_items_in_sequence_raise():
    with pytest.raises(TypeError):
        isdistinct([[1], [1]])


def test_isdistinct_unhashable_items_in_iterator_raise():
    with pytest.raises(TypeError):
        isdistinct(iter([[1]]))


def test_isdistinct_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct(5)


# ---------------------------------------------------------------- take / drop / take_nth


def test_take_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_is_empty():
    assert list(take(0, [1, 2, 3])) == []


def test_take_more_than_length_returns_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_none_returns_all():
    assert list(take(None, [1, 2])) == [1, 2]


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_take_negative_raises_value_error_at_call_time():
    with pytest.raises(ValueError):
        take(-1, [1, 2])


def test_take_string_returns_characters():
    assert list(take(2, 'abc')) == ['a', 'b']


def test_drop_skips_first_n_items():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_is_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_negative_raises_value_error_at_call_time():
    with pytest.raises(ValueError):
        drop(-1, [1, 2])


def test_drop_accepts_iterator():
    assert list(drop(1, iter([1, 2, 3]))) == [2, 3]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_everything():
    assert list(take_nth(1, [1, 2])) == [1, 2]


def test_take_nth_three_over_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_larger_than_length_keeps_first_only():
    assert list(take_nth(10, [1, 2, 3])) == [1]


def test_take_nth_empty_sequence():
    assert list(take_nth(2, [])) == []


def test_take_nth_zero_raises_value_error_at_call_time():
    with pytest.raises(ValueError):
        take_nth(0, [1])


# ---------------------------------------------------------------- first / second / nth / last / rest


def test_first_of_string():
    assert first('ABC') == 'A'


def test_first_of_single_element_list():
    assert first([5]) == 5


def test_first_of_iterator():
    assert first(iter([7, 8])) == 7


def test_first_of_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_of_string():
    assert second('ABC') == 'B'


def test_second_of_iterator():
    assert second(iter([1, 2, 3])) == 2


def test_second_of_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_of_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([])


def test_nth_of_string_uses_indexing():
    assert nth(1, 'ABC') == 'B'


def test_nth_of_list_zero():
    assert nth(0, [5]) == 5


def test_nth_negative_index_on_sequence():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_out_of_range_on_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_of_range_uses_indexing():
    assert nth(1, range(5)) == 1


def test_nth_of_iterator_uses_islice():
    assert nth(1, iter([1, 2, 3])) == 2


def test_nth_of_generator_uses_islice():
    assert nth(2, (x for x in range(10))) == 2


def test_nth_of_iterator_past_end_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(3, iter([1, 2, 3]))


def test_nth_of_dict_iterates_keys():
    assert nth(0, {'a': 1}) == 'a'


def test_last_of_string():
    assert last('ABC') == 'C'


def test_last_of_list():
    assert last([1, 2, 3]) == 3


def test_last_of_range():
    assert last(range(4)) == 3


def test_last_of_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_of_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_of_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


def test_rest_drops_first_element():
    assert list(toolz.itertoolz.rest([1, 2, 3])) == [2, 3]


def test_rest_of_empty_is_empty():
    assert list(toolz.itertoolz.rest([])) == []


# ---------------------------------------------------------------- tail


def test_tail_of_list_returns_list_slice():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_of_tuple_returns_tuple_slice():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_of_string_returns_string_slice():
    assert tail(2, 'abcd') == 'cd'


def test_tail_larger_than_length_returns_whole_sequence():
    assert tail(5, [1, 2]) == [1, 2]


def test_tail_zero_on_list_returns_whole_list():
    # Current behaviour: [-0:] is the same as [0:], so the whole list comes back.
    assert tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_zero_on_iterator_returns_empty_tuple():
    assert tail(0, iter([1, 2, 3])) == ()


def test_tail_of_iterator_uses_deque_fallback():
    assert tail(2, iter([1, 2, 3])) == (2, 3)


def test_tail_of_generator_larger_than_length():
    assert tail(5, (x for x in [1, 2])) == (1, 2)


def test_tail_of_dict_falls_back_to_key_iteration():
    # Slicing a dict raises TypeError or KeyError depending on Python version;
    # both are handled and the deque fallback iterates keys.
    assert tail(1, {'a': 1, 'b': 2}) == ('b',)


def test_tail_key_error_from_slicing_is_handled():
    assert tail(2, _SlicingRaisesKeyError()) == (2, 3)


# ---------------------------------------------------------------- get / _get / getter


def test_get_single_index_on_string():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_key_from_dict():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_keys_from_dict():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_list_of_keys_with_default_for_missing():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


def test_get_single_item_list_returns_one_tuple():
    assert get(['x'], {'x': 1}) == (1,)


def test_get_empty_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_empty_list_with_default_returns_empty_tuple():
    assert get([], {}, 'd') == ()


def test_get_negative_index():
    assert get(-1, [1, 2, 3]) == 3


def test_get_missing_index_raises_index_error_without_default():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_missing_index_returns_default():
    assert get(5, 'ABC', 'def') == 'def'


def test_get_missing_key_raises_key_error_without_default():
    with pytest.raises(KeyError):
        get('x', {})


def test_get_missing_key_returns_none_default():
    assert get('x', {}, None) is None


def test_get_list_of_indices_with_defaults_for_missing_positions():
    assert get([0, 9], [1, 2], 0) == (1, 0)


def test_get_list_of_missing_keys_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['a', 'z'], {'a': 1})


def test_get_non_indexable_without_default_raises_type_error():
    with pytest.raises(TypeError):
        get(1, 5)


def test_get_non_indexable_with_default_returns_default():
    assert get(1, 5, 'd') == 'd'


def test_get_list_index_on_non_indexable_with_default_raises_type_error():
    with pytest.raises(TypeError):
        get([1], 5, 'd')


def test_get_tuple_index_on_string_raises_type_error():
    with pytest.raises(TypeError):
        get((0, 1), 'ABC')


def test_private_get_returns_value_or_default():
    _private_get = toolz.itertoolz._get
    assert _private_get(0, 'ab', None) == 'a'
    assert _private_get(5, 'ab', 'x') == 'x'
    assert _private_get('k', {}, 'd') == 'd'
    assert _private_get('k', {'k': 1}, 'd') == 1


def test_private_get_propagates_unrelated_type_error():
    with pytest.raises(TypeError):
        toolz.itertoolz._get('k', [1], 0)


def test_getter_integer_index():
    assert getter(0)('abc') == 'a'


def test_getter_key_index():
    assert getter('k')({'k': 9}) == 9


def test_getter_single_item_list_returns_one_tuple():
    assert getter([0])(('a', 'b')) == ('a',)


def test_getter_multiple_index_list_returns_tuple():
    assert getter([0, 1])('abc') == ('a', 'b')


def test_getter_empty_list_returns_empty_tuple_without_indexing():
    assert getter([])(None) == ()


# ---------------------------------------------------------------- concat / concatv / mapcat / cons


def test_concat_of_lists():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_of_no_sequences():
    assert list(concat([])) == []


def test_concat_accepts_iterator_of_iterables():
    assert list(concat(iter([(1,), 'ab']))) == [1, 'a', 'b']


def test_concat_is_lazy_with_infinite_member():
    assert list(itertools.islice(concat([itertools.count()]), 3)) == [0, 1, 2]


def test_concat_non_iterable_member_raises_type_error():
    with pytest.raises(TypeError):
        list(concat([1]))


def test_concatv_variadic():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments():
    assert list(concatv()) == []


def test_concatv_strings():
    assert list(concatv('ab', 'c')) == ['a', 'b', 'c']


def test_mapcat_upper_case_chars():
    result = mapcat(lambda s: [c.upper() for c in s], [['a', 'b'], ['c', 'd', 'e']])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_duplicates_each_item():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_mapcat_empty_sequences():
    assert list(mapcat(lambda x: x, [])) == []


def test_mapcat_non_iterable_result_raises_type_error():
    with pytest.raises(TypeError):
        list(mapcat(lambda x: 1, [1]))


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty():
    assert list(cons(0, [])) == [0]


def test_cons_none_onto_string():
    assert list(cons(None, 'ab')) == [None, 'a', 'b']


def test_cons_onto_infinite_sequence():
    assert list(itertools.islice(cons(0, itertools.count(1)), 3)) == [0, 1, 2]


# ---------------------------------------------------------------- interpose


def test_interpose_inserts_between_elements():
    assert list(interpose('a', [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose('a', [1])) == [1]


def test_interpose_zero_as_separator_on_string():
    assert list(interpose(0, 'ab')) == ['a', 0, 'b']


def test_interpose_empty_sequence_raises_stop_iteration_eagerly():
    # interpose calls next() on its result eagerly, so empty input fails at call time.
    with pytest.raises(StopIteration):
        interpose('a', [])


# ---------------------------------------------------------------- frequencies


def test_frequencies_counts_occurrences():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2,
    }


def test_frequencies_empty_returns_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_returns_plain_dict():
    assert type(frequencies('aab')) is dict


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_equal_values_merge_across_types():
    result = frequencies([1, True, 1.0])
    assert result == {1: 3}
    assert list(result) == [1]


def test_frequencies_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        frequencies([[1]])


# ---------------------------------------------------------------- reduceby


def test_reduceby_add_by_parity():
    assert reduceby(_iseven, operator.add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_mul_by_parity():
    assert reduceby(_iseven, operator.mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_without_init_stores_first_item_per_key():
    assert reduceby(lambda x: x % 3, operator.add, [1, 2, 3, 4, 5, 6]) == {
        1: 5, 2: 7, 0: 9,
    }


def test_reduceby_single_item_is_stored_as_is():
    assert reduceby(lambda x: x, operator.add, [7]) == {7: 7}


def test_reduceby_getter_key_keeps_max_cost_project():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby(
        'state',
        lambda a, b: a if a['cost'] >= b['cost'] else b,
        projects,
    )
    assert result == {
        'CA': {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        'IL': {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
    }


def test_reduceby_list_key_gives_tuple_keys():
    result = reduceby(
        [0],
        lambda a, b: (a[0], a[1] + b[1]),
        [('a', 1), ('a', 2), ('b', 5)],
    )
    assert result == {('a',): ('a', 3), ('b',): ('b', 5)}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert reduceby(_iseven, operator.add, []) == {}


def test_reduceby_empty_sequence_never_calls_non_callable_init():
    assert reduceby(lambda x: x, operator.add, [], 0) == {}


def test_reduceby_constant_init_raises_type_error():
    # Current behaviour: a non-callable init is still invoked as init(),
    # which fails for ints.
    with pytest.raises(TypeError):
        reduceby(_iseven, operator.add, [1, 2], 0)


def test_reduceby_callable_init_is_used_as_value_not_called():
    # Current behaviour: a callable init is wrapped so that init() returns the
    # callable itself; here that is the ``list`` class.
    result = reduceby(_iseven, lambda acc, x: acc, [1, 2, 3, 4], list)
    assert result == {False: list, True: list}


def test_reduceby_callable_init_breaks_arithmetic_binop():
    with pytest.raises(TypeError):
        reduceby(_iseven, operator.add, [1, 2], lambda: 0)


def test_reduceby_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        reduceby(lambda x: [x], operator.add, [1])


# ---------------------------------------------------------------- iterate


def test_iterate_yields_seed_then_applies_function():
    assert list(itertools.islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(itertools.islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_first_value_does_not_call_function():
    def boom(x):
        raise AssertionError('should not be called')

    assert next(iterate(boom, 5)) == 5


def test_iterate_calls_function_lazily():
    calls = []

    def record_and_increment(x):
        calls.append(x)
        return x + 1

    gen = iterate(record_and_increment, 10)
    assert next(gen) == 10
    assert calls == []
    assert next(gen) == 11
    assert calls == [10]
    assert next(gen) == 12
    assert calls == [10, 11]


# ---------------------------------------------------------------- sliding_window


def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_means():
    mean = lambda seq: float(sum(seq)) / len(seq)
    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


def test_sliding_window_size_three():
    assert list(sliding_window(3, [1, 2, 3, 4])) == [(1, 2, 3), (2, 3, 4)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_larger_than_sequence_is_empty():
    assert list(sliding_window(5, [1, 2])) == []


def test_sliding_window_empty_sequence_is_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_over_string():
    assert list(sliding_window(2, 'abc')) == [('a', 'b'), ('b', 'c')]


def test_sliding_window_zero_size_is_empty():
    assert list(sliding_window(0, [1, 2, 3])) == []


def test_sliding_window_negative_size_raises_value_error():
    with pytest.raises(ValueError):
        sliding_window(-1, [1])


# ---------------------------------------------------------------- partition


def test_partition_even_split():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_by_default():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_incomplete_tail_with_none():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pads_with_custom_value():
    assert list(partition(3, [1, 2, 3, 4, 5], pad=0)) == [(1, 2, 3), (4, 5, 0)]


def test_partition_explicit_no_pad_matches_default():
    assert list(partition(2, [1, 2, 3], pad=toolz.itertoolz.no_pad)) == [(1, 2)]


def test_partition_empty_sequence():
    assert list(partition(2, [])) == []


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_size_zero_yields_nothing():
    assert list(partition(0, [1, 2])) == []


def test_partition_size_zero_with_pad_yields_nothing():
    assert list(partition(0, [1, 2], pad=None)) == []


def test_partition_accepts_iterator():
    assert list(partition(2, iter([1, 2, 3]))) == [(1, 2)]


def test_partition_all_even_split():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_tail():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_list_with_remainder_of_two():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7, 8])) == [
        (1, 2, 3), (4, 5, 6), (7, 8),
    ]


def test_partition_all_single_element_tail_for_string():
    assert list(partition_all(2, 'abcde')) == [('a', 'b'), ('c', 'd'), ('e',)]


def test_partition_all_size_one():
    assert list(partition_all(1, [1, 2])) == [(1,), (2,)]


def test_partition_all_exact_multiple_no_tail():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_three_element_remainder_on_list():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7])) == [(1, 2, 3), (4, 5, 6), (7,)]


def test_partition_all_empty_sequence():
    assert list(partition_all(2, [])) == []


def test_partition_all_single_item_list():
    assert list(partition_all(2, [1])) == [(1,)]


def test_partition_all_size_zero_yields_nothing():
    assert list(partition_all(0, [1, 2])) == []


def test_partition_all_generator_short_tail_uses_binary_search():
    # Generators have no len(), so the tail length is found by the bisect fallback.
    assert list(partition_all(2, iter([1, 2, 3, 4, 5]))) == [(1, 2), (3, 4), (5,)]


def test_partition_all_generator_two_item_tail_with_size_three():
    assert list(partition_all(3, (x for x in range(1, 6)))) == [(1, 2, 3), (4, 5)]


def test_partition_all_generator_single_item_tail_with_size_three():
    assert list(partition_all(3, (x for x in [1]))) == [(1,)]


def test_partition_all_generator_exact_multiple():
    assert list(partition_all(2, (x for x in [1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_generator_remainder_of_two_with_size_three():
    assert list(partition_all(3, (x for x in range(1, 9)))) == [
        (1, 2, 3), (4, 5, 6), (7, 8),
    ]


# ---------------------------------------------------------------- count


def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_string():
    assert count('abc') == 3


def test_count_empty_tuple():
    assert count(()) == 0


def test_count_generator_counts_by_iteration():
    assert count(x for x in range(4)) == 4


def test_count_empty_iterator():
    assert count(iter([])) == 0


def test_count_set():
    assert count({1, 2}) == 2


def test_count_dict_counts_keys():
    assert count({'a': 1}) == 1


def test_count_prefers_len_when_available():
    assert count(_Sized()) == 7


# ---------------------------------------------------------------- pluck


def test_pluck_string_key_over_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_integer_index():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_key_list_returns_one_tuples():
    data = [{'name': 'Cheese'}, {'name': 'Pies'}]
    assert list(pluck(['name'], data)) == [('Cheese',), ('Pies',)]


def test_pluck_empty_index_list_returns_empty_tuples():
    assert list(pluck([], [[1], [2]])) == [(), ()]


def test_pluck_empty_sequence_of_sequences():
    assert list(pluck(0, [])) == []


def test_pluck_default_for_missing_scalar_key():
    assert list(pluck('x', [{'x': 1}, {}], 0)) == [1, 0]


def test_pluck_default_for_list_of_indices():
    assert list(pluck([0, 5], [[1, 2], [3]], default=None)) == [(1, None), (3, None)]


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('name', [{}]))


def test_pluck_with_default_is_lazy():
    result = pluck('x', [], 0)
    assert iter(result) is result


# ---------------------------------------------------------------- join


def test_join_inner_join_on_friends_and_cities():
    friends = [
        ('Alice', 'Edith'),
        ('Alice', 'Zhao'),
        ('Edith', 'Alice'),
        ('Zhao', 'Alice'),
        ('Zhao', 'Edith'),
    ]
    cities = [
        ('Alice', 'NYC'),
        ('Alice', 'Chicago'),
        ('Dan', 'Sydney'),
        ('Edith', 'Paris'),
        ('Edith', 'Berlin'),
        ('Zhao', 'Shanghai'),
    ]
    result = list(join(second, friends, first, cities))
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


def test_join_inner_join_no_match_is_empty():
    assert list(join(lambda x: x, [1], lambda x: x, [2])) == []


def test_join_inner_join_with_identity_keys():
    assert list(join(lambda x: x, [1, 2], lambda x: x, [2, 3])) == [(2, 2)]


def test_join_right_join_pads_unmatched_right_items():
    identity = lambda x: x
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4], left_default=None))
    assert result == [(2, 2), (3, 3), (None, 4)]


def test_join_left_join_pads_unmatched_left_items():
    identity = lambda x: x
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4], right_default=None))
    assert result == [(2, 2), (3, 3), (1, None)]


def test_join_full_outer_join_current_behaviour():
    # Current behaviour: the full-join branch calls seen(None) instead of seen(key),
    # so every left key is treated as unseen and is emitted with right_default.
    identity = lambda x: x
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert result == [(2, 2), (3, 3), (None, 4), (1, None), (2, None), (3, None)]


def test_join_right_join_empty_left_pads_everything():
    identity = lambda x: x
    assert list(join(identity, [], identity, [1], left_default='L')) == [('L', 1)]


def test_join_full_join_empty_left_pads_everything():
    identity = lambda x: x
    result = list(join(identity, [], identity, [1, 2],
                       left_default='L', right_default='R'))
    assert result == [('L', 1), ('L', 2)]


def test_join_left_join_with_empty_right_pads_all_left():
    identity = lambda x: x
    result = list(join(identity, [1, 2], identity, [], right_default='R'))
    assert result == [(1, 'R'), (2, 'R')]


def test_join_integer_key_indexes_tuples():
    result = list(join(0, [('a', 1), ('b', 2)], 0, [('a', 'x'), ('c', 'y')]))
    assert result == [(('a', 1), ('a', 'x'))]


def test_join_list_key_with_two_indices():
    result = list(join([0, 1], [('a', 1, 'p')], [0, 1], [('a', 1, 'q')]))
    assert result == [(('a', 1, 'p'), ('a', 1, 'q'))]


def test_join_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        list(join(lambda x: x, [[1]], lambda x: x, [1]))


# ---------------------------------------------------------------- diff


def test_diff_without_key_raises_type_error_when_items_present():
    # Current behaviour: with key=None the else-branch calls map(None, items).
    with pytest.raises(TypeError):
        list(diff([1, 2, 3], [1, 2, 10, 100]))


def test_diff_without_key_and_default_also_raises_type_error():
    with pytest.raises(TypeError):
        list(diff([1, 2, 3], [1, 2, 10, 100], default=None))


def test_diff_identical_sequences_without_key_raise_type_error():
    with pytest.raises(TypeError):
        list(diff([1, 2], [1, 2]))


def test_diff_empty_sequences_yield_nothing():
    assert list(diff([], [])) == []


def test_diff_with_key_and_default_pads_shorter_sequence():
    result = list(diff([1, 2, 3], [1, 2, 10, 100], default=None, key=lambda x: x))
    assert result == [(3, 10), (None, 100)]


def test_diff_with_key_compares_raw_items_not_key_values_current_behaviour():
    # Current behaviour: the key branch ignores key when comparing, so abs() has no effect.
    assert list(diff([1, -2], [1, 2], key=abs)) == [(-2, 2)]


def test_diff_with_key_yields_nothing_when_all_items_equal():
    assert list(diff([1, 1], [1, 1], key=lambda x: x)) == []


def test_diff_with_key_three_sequences():
    assert list(diff([1, 2], [1, 2], [1, 3], key=lambda x: x)) == [(2, 2, 3)]


def test_diff_single_list_argument_is_unwrapped_into_sequences():
    assert list(diff([[1, 2], [1, 3]], key=lambda x: x)) == [(2, 3)]


def test_diff_single_non_list_argument_raises_type_error():
    with pytest.raises(TypeError):
        list(diff((1, 2)))


def test_diff_no_arguments_raises_type_error_on_iteration():
    gen = diff()
    with pytest.raises(TypeError):
        list(gen)


# ---------------------------------------------------------------- topk


def test_topk_two_largest_descending():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_with_string_key_uses_getter():
    data = [{'v': 1}, {'v': 3}, {'v': 2}]
    assert topk(2, data, key='v') == (data[1], data[2])


def test_topk_with_list_key_uses_getter():
    assert topk(1, [(1, 2), (0, 5)], key=[1]) == ((0, 5),)


def test_topk_k_one_returns_max():
    assert topk(1, [1, 100, 10]) == (100,)


def test_topk_k_zero_returns_empty_tuple():
    assert topk(0, [1, 2, 3]) == ()


def test_topk_k_larger_than_length_returns_all_descending():
    assert topk(5, [3, 1]) == (3, 1)


def test_topk_empty_sequence():
    assert topk(2, []) == ()


def test_topk_k_one_on_empty_sequence():
    assert topk(1, []) == ()


def test_topk_accepts_generator():
    assert topk(2, (x for x in range(5))) == (4, 3)


# ---------------------------------------------------------------- peek / peekn


def test_peek_returns_first_and_restored_sequence():
    seq = [0, 1, 2, 3, 4]
    item, restored = peek(seq)
    assert item == 0
    assert list(restored) == [0, 1, 2, 3, 4]


def test_peek_on_iterator_consumes_only_the_peeked_item_from_source():
    source = iter([5, 6])
    item, restored = peek(source)
    assert item == 5
    assert list(restored) == [5, 6]


def test_peek_empty_sequence_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_returns_first_n_and_restored_sequence():
    seq = [0, 1, 2, 3, 4]
    first_two, restored = peekn(2, seq)
    assert first_two == (0, 1)
    assert list(restored) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    peeked, restored = peekn(0, [1, 2])
    assert peeked == ()
    assert list(restored) == [1, 2]


def test_peekn_more_than_available_returns_all():
    peeked, restored = peekn(5, [1, 2])
    assert peeked == (1, 2)
    assert list(restored) == [1, 2]


def test_peekn_on_iterator():
    peeked, restored = peekn(2, iter([1, 2, 3]))
    assert peeked == (1, 2)
    assert list(restored) == [1, 2, 3]


def test_peekn_empty_sequence():
    peeked, restored = peekn(2, [])
    assert peeked == ()
    assert list(restored) == []


def test_peekn_negative_raises_value_error():
    with pytest.raises(ValueError):
        peekn(-1, [1, 2])


# ---------------------------------------------------------------- random_sample


def test_random_sample_int_seed_matches_seeded_random_sequence():
    seq = list(range(100))
    rng = random.Random(2016)
    expected = [x for x in seq if rng.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_same_seed_is_repeatable():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_random_instance_matches_int_seed():
    seq = list(range(100))
    by_seed = list(random_sample(0.1, seq, random_state=2016))
    by_instance = list(random_sample(0.1, seq, random_state=random.Random(2016)))
    assert by_instance == by_seed


def test_random_sample_zero_probability_returns_nothing():
    assert list(random_sample(0, range(10), random_state=1)) == []


def test_random_sample_probability_one_returns_everything():
    assert list(random_sample(1.0, [1, 2, 3], random_state=0)) == [1, 2, 3]


def test_random_sample_none_seed_with_probability_one_returns_everything():
    assert list(random_sample(1, [1, 2, 3])) == [1, 2, 3]


def test_random_sample_uses_custom_random_object():
    fake = _FakeRandom([0.1, 0.9, 0.4])
    assert list(random_sample(0.5, ['a', 'b', 'c'], random_state=fake)) == ['a', 'c']
    assert fake.calls == 3


def test_random_sample_comparison_is_strict_less_than():
    fake = _FakeRandom([0.5])
    assert list(random_sample(0.5, [1], random_state=fake)) == []


def test_random_sample_is_lazy():
    fake = _FakeRandom([0.1, 0.1])
    result = random_sample(0.5, [1, 2], random_state=fake)
    assert fake.calls == 0
    assert list(result) == [1, 2]
    assert fake.calls == 2


def test_random_sample_accepts_empty_sequence():
    assert list(random_sample(0.5, [], random_state=3)) == []

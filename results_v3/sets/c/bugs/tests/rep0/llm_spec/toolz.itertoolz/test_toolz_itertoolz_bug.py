import itertools
import operator
import random

import pytest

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
    rest,
    second,
    sliding_window,
    tail,
    take,
    take_nth,
    topk,
    unique,
)


def iseven(x):
    return x % 2 == 0


class ScriptedRandom:
    """Stand-in random_state: returns scripted floats in order and counts calls."""

    def __init__(self, values):
        self._values = list(values)
        self.calls = 0

    def random(self):
        value = self._values[self.calls]
        self.calls += 1
        return value


# ---------------------------------------------------------------- remove

def test_remove_filters_matching_items():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_returns_empty():
    assert list(remove(iseven, [])) == []


def test_remove_no_matches_keeps_everything():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_all_matches_returns_empty():
    assert list(remove(lambda x: True, [1, 2])) == []


# ------------------------------------------------------------ accumulate

def test_accumulate_add_gives_running_sum():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_gives_running_product():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value_yields_initial_first():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_initial_zero_is_used_not_treated_as_missing():
    assert list(accumulate(operator.add, [1, 2], 0)) == [0, 1, 3]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_empty_with_initial_yields_only_initial():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_single_element_is_yielded_unchanged():
    assert list(accumulate(operator.add, [5])) == [5]


def test_accumulate_accepts_iterator():
    assert list(accumulate(operator.add, iter([1, 2, 3]))) == [1, 3, 6]


# --------------------------------------------------------------- groupby

def test_groupby_empty_sequence_returns_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_non_callable_key_groups_by_member():
    people = [{'name': 'Alice', 'gender': 'F'},
              {'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}]
    result = groupby('gender', people)
    assert result == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}],
    }


def test_groupby_index_key_groups_by_tuple_position():
    data = [('a', 1), ('a', 2), ('b', 3)]
    assert groupby(0, data) == {'a': [('a', 1), ('a', 2)], 'b': [('b', 3)]}


def test_groupby_callable_key_groups_by_function_result():
    assert groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7],
        True: [2, 4, 6, 8],
    }


def test_groupby_callable_len_key_groups_by_length():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_preserves_order_within_group():
    assert groupby(lambda x: 'k', [3, 1, 2]) == {'k': [3, 1, 2]}


# ----------------------------------------------------------- merge_sorted

def test_merge_sorted_two_sequences():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_strings():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_four_sequences():
    result = list(merge_sorted([1, 5], [2, 6], [3, 7], [4, 8]))
    assert result == [1, 2, 3, 4, 5, 6, 7, 8]


def test_merge_sorted_no_sequences_returns_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_returned_unchanged():
    assert list(merge_sorted([1, 2, 3])) == [1, 2, 3]


def test_merge_sorted_single_sequence_result_is_iterator():
    it = merge_sorted([1])
    assert iter(it) is it


def test_merge_sorted_empty_first_sequence():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_empty_second_sequence():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_all_sequences_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_with_key_docstring_example():
    result = list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3))
    assert result == [2, 1, 3, 3]


def test_merge_sorted_with_key_by_length():
    result = list(merge_sorted(['a', 'ccc'], ['bb', 'dddd'], key=len))
    assert result == ['a', 'bb', 'ccc', 'dddd']


def test_merge_sorted_key_ties_prefer_earlier_sequence():
    result = list(merge_sorted([(1, 'a')], [(1, 'b')], key=operator.itemgetter(0)))
    assert result == [(1, 'a'), (1, 'b')]


def test_merge_sorted_with_key_and_empty_first_sequence():
    assert list(merge_sorted([], [1], key=lambda x: x)) == [1]


def test_merge_sorted_key_none_uses_natural_order():
    assert list(merge_sorted([1, 4], [2, 3], key=None)) == [1, 2, 3, 4]


# -------------------------------------------------------------- interleave

def test_interleave_equal_length_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_uneven_lengths():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_first_sequence_longer():
    assert list(interleave([[1, 2, 3], [4]])) == [1, 4, 2, 3]


def test_interleave_second_sequence_longer():
    assert list(interleave([[1], [2, 3, 4]])) == [1, 2, 3, 4]


def test_interleave_no_sequences_is_empty():
    assert list(interleave([])) == []


def test_interleave_all_inner_sequences_empty():
    assert list(interleave([[], []])) == []


def test_interleave_infinite_and_finite_sequences():
    result = list(itertools.islice(interleave([itertools.count(), [10, 20]]), 7))
    assert result == [0, 10, 1, 20, 2, 3, 4]


def test_interleave_returns_iterator():
    it = interleave([[1], [2]])
    assert iter(it) is it


# ------------------------------------------------------------------ unique

def test_unique_removes_duplicates_keeping_first_order():
    assert list(unique((1, 2, 1, 3))) == [1, 2, 3]


def test_unique_no_duplicates_unchanged():
    assert list(unique((1, 2, 3))) == [1, 2, 3]


def test_unique_empty_input():
    assert list(unique([])) == []


def test_unique_all_same_value_yields_once():
    assert list(unique([7, 7, 7])) == [7]


def test_unique_with_key_function():
    assert list(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ['cat', 'mouse']


def test_unique_key_keeps_first_occurrence():
    assert list(unique(['a', 'B', 'b'], key=str.lower)) == ['a', 'B']


def test_unique_accepts_iterator():
    assert list(unique(iter([1, 1, 2]))) == [1, 2]


# -------------------------------------------------------------- isiterable

def test_isiterable_list_is_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_true():
    assert isiterable('abc') is True


def test_isiterable_generator_is_true():
    assert isiterable(x for x in []) is True


def test_isiterable_dict_is_true():
    assert isiterable({}) is True


def test_isiterable_int_is_false():
    assert isiterable(5) is False


def test_isiterable_none_is_false():
    assert isiterable(None) is False


def test_isiterable_float_is_false():
    assert isiterable(1.5) is False


# -------------------------------------------------------------- isdistinct

def test_isdistinct_unique_list_is_true():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_list_with_duplicate_is_false():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_letter_is_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_distinct_is_true():
    assert isdistinct("World") is True


def test_isdistinct_empty_list_is_true():
    assert isdistinct([]) is True


def test_isdistinct_iterator_with_duplicate_is_false():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_iterator_all_distinct_is_true():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_set_is_true():
    assert isdistinct({1, 2}) is True


# -------------------------------------------------------- take / drop / nth

def test_take_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_returns_empty():
    assert list(take(0, [10, 20])) == []


def test_take_more_than_length_returns_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_drop_skips_first_n_items():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_returns_all():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_returns_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_from_infinite_iterator():
    assert list(take(2, drop(2, itertools.count()))) == [2, 3]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_returns_all():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_every_third_item_of_range():
    assert list(take_nth(3, range(1, 8))) == [1, 4, 7]


def test_take_nth_empty_input():
    assert list(take_nth(2, [])) == []


def test_first_returns_first_item():
    assert first('ABC') == 'A'


def test_first_from_iterator():
    assert first(iter([7, 8])) == 7


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_returns_second_item():
    assert second('ABC') == 'B'


def test_second_from_iterator():
    assert second(iter([1, 2, 3])) == 2


def test_second_single_item_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_nth_indexes_sequence():
    assert nth(1, 'ABC') == 'B'


def test_nth_zero_is_first_item():
    assert nth(0, [5, 6]) == 5


def test_nth_from_iterator_uses_islice():
    assert nth(2, iter('ABCD')) == 'C'


def test_nth_out_of_range_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_out_of_range_iterator_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1, 2]))


# --------------------------------------------------------------- tail/last

def test_tail_last_n_items_of_list():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_n_larger_than_length_returns_all():
    assert tail(10, [1, 2]) == [1, 2]


def test_tail_zero_returns_empty():
    assert list(tail(0, [1, 2, 3])) == []


def test_tail_string_returns_suffix():
    assert tail(2, 'ABCDE') == 'DE'


def test_tail_iterator_returns_tuple_of_last_items():
    assert tail(2, iter([1, 2, 3])) == (2, 3)


def test_tail_generator_shorter_than_n():
    assert tail(5, (x for x in [1, 2])) == (1, 2)


def test_tail_empty_iterator_returns_empty_tuple():
    assert tail(1, iter([])) == ()


def test_tail_range_returns_last_values():
    assert list(tail(2, range(5))) == [3, 4]


def test_last_of_string():
    assert last('ABC') == 'C'


def test_last_of_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_of_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_rest_drops_first_item():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_rest_of_empty_is_empty():
    assert list(rest([])) == []


# --------------------------------------------------------------------- get

def test_get_index_into_string():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_key_from_dict():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_keys_from_dict():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_list_of_keys_with_default_fills_missing():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


def test_get_missing_key_with_default_returns_default():
    assert get('Dennis', {'a': 1}, 'fallback') == 'fallback'


def test_get_missing_key_with_none_default_returns_none():
    assert get('Dennis', {'a': 1}, None) is None


def test_get_missing_index_with_default_returns_default():
    assert get(5, 'ABC', 'z') == 'z'


def test_get_missing_index_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('Dennis', {'a': 1})


def test_get_list_with_missing_key_without_default_raises_key_error():
    phonebook = {'Alice': '555-1234'}
    with pytest.raises(KeyError):
        get(['Alice', 'Dennis'], phonebook)


def test_get_single_key_list_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['Dennis'], {'Alice': 1})


def test_get_empty_index_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_single_index_list_returns_one_tuple():
    assert get([1], 'ABC') == ('B',)


def test_get_list_of_indices_on_list_sequence():
    assert get([0, 1], [5, 6]) == (5, 6)


def test_get_list_with_missing_index_and_default():
    assert get([0, 5], 'AB', '?') == ('A', '?')


def test_get_empty_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', None) == ()


def test_get_non_subscriptable_with_default_returns_default():
    assert get(0, 5, 'x') == 'x'


def test_get_non_subscriptable_without_default_raises_type_error():
    with pytest.raises(TypeError):
        get(0, 5)


# ------------------------------------------------------- concat and friends

def test_concat_flattens_one_level():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_is_empty():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_sequences():
    assert list(concat(iter([[1], [2]]))) == [1, 2]


def test_concat_strings_yields_characters():
    assert list(concat(['ab', 'cd'])) == ['a', 'b', 'c', 'd']


def test_concat_infinite_first_sequence():
    assert list(take(3, concat([itertools.count(), [99]]))) == [0, 1, 2]


def test_concatv_variadic_arguments():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_is_empty():
    assert list(concatv()) == []


def test_concatv_single_argument():
    assert list(concatv([1])) == [1]


def test_mapcat_applies_func_then_concatenates():
    result = list(mapcat(lambda s: [c.upper() for c in s],
                         [['a', 'b'], ['c', 'd', 'e']]))
    assert result == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_duplicates_each_element():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_mapcat_empty_sequences_is_empty():
    assert list(mapcat(lambda x: x, [])) == []


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty_sequence():
    assert list(cons(None, [])) == [None]


def test_cons_onto_infinite_sequence():
    assert list(take(3, cons(-1, itertools.count()))) == [-1, 0, 1]


def test_interpose_inserts_between_elements():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose("a", [1])) == [1]


def test_interpose_string_separator_on_strings():
    assert list(interpose(', ', ['a', 'b', 'c'])) == ['a', ', ', 'b', ', ', 'c']


def test_interpose_accepts_iterator():
    assert list(interpose(0, iter([1, 2]))) == [1, 0, 2]


def test_interpose_empty_sequence_returns_empty():
    assert list(interpose("a", [])) == []


# -------------------------------------------------------------- frequencies

def test_frequencies_counts_each_value():
    data = ['cat', 'cat', 'ox', 'pig', 'pig', 'cat']
    assert frequencies(data) == {'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_returns_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_returns_dict_type():
    assert type(frequencies([1, 1])) is dict


def test_frequencies_single_repeated_value():
    assert frequencies([1, 1, 1]) == {1: 3}


# ---------------------------------------------------------------- reduceby

def test_reduceby_add_with_callable_key_no_init():
    assert reduceby(iseven, operator.add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_mul_with_callable_key_no_init():
    assert reduceby(iseven, operator.mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_single_item_group_is_item_itself():
    assert reduceby(iseven, operator.add, [2]) == {True: 2}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert reduceby(iseven, operator.add, []) == {}


def test_reduceby_member_key_with_constant_init_docstring_example():
    projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},
                {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
                {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
                {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_constant_init_applies_to_each_group():
    assert reduceby(iseven, operator.add, [1, 2, 3, 4, 5], 0) == {False: 9, True: 6}


def test_reduceby_callable_init_creates_fresh_set_per_group():
    def add_to(s, i):
        s.add(i)
        return s

    result = reduceby(iseven, add_to, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_callable_key_with_lambda_init():
    result = reduceby(len, lambda acc, _: acc + 1, ['a', 'bb', 'cc'], lambda: 0)
    assert result == {1: 1, 2: 2}


def test_reduceby_constant_init_with_callable_key():
    result = reduceby(len, lambda acc, _: acc + 1, ['a', 'bb', 'cc'], 0)
    assert result == {1: 1, 2: 2}


# ----------------------------------------------------------------- iterate

def test_iterate_counts_up_from_start():
    assert list(take(3, iterate(lambda x: x + 1, 0))) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(take(4, iterate(lambda x: x * 2, 1))) == [1, 2, 4, 8]


def test_iterate_first_value_is_start_value():
    assert next(iterate(lambda x: 0, 'x')) == 'x'


# ----------------------------------------------------------- sliding_window

def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2, 3])) == [(1,), (2,), (3,)]


def test_sliding_window_size_three():
    assert list(sliding_window(3, [1, 2, 3, 4, 5])) == [(1, 2, 3), (2, 3, 4), (3, 4, 5)]


def test_sliding_window_size_equal_to_length():
    assert list(sliding_window(2, [1, 2])) == [(1, 2)]


def test_sliding_window_window_larger_than_sequence_is_empty():
    assert list(sliding_window(3, [1, 2])) == []


def test_sliding_window_empty_input_is_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_accepts_iterator():
    assert list(sliding_window(2, iter([1, 2, 3]))) == [(1, 2), (2, 3)]


# --------------------------------------------------------------- partition

def test_partition_even_length():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_incomplete_tail_with_none():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pads_with_custom_value():
    assert list(partition(3, [1, 2, 3, 4, 5, 6, 7], pad=0)) == [
        (1, 2, 3), (4, 5, 6), (7, 0, 0)]


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_empty_input_is_empty():
    assert list(partition(2, [])) == []


def test_partition_accepts_iterator():
    assert list(partition(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


# ------------------------------------------------------------ partition_all

def test_partition_all_even_length():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple_sized_input():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_single_short_element():
    assert list(partition_all(2, [1])) == [(1,)]


def test_partition_all_final_full_tuple_not_duplicated():
    assert list(partition_all(2, [1, 2])) == [(1, 2)]


def test_partition_all_exactly_one_full_group():
    assert list(partition_all(5, [1, 2, 3, 4, 5])) == [(1, 2, 3, 4, 5)]


def test_partition_all_group_larger_than_sequence():
    assert list(partition_all(5, [1, 2])) == [(1, 2)]


def test_partition_all_empty_input_is_empty():
    assert list(partition_all(2, [])) == []


def test_partition_all_three_with_remainder_one():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7])) == [
        (1, 2, 3), (4, 5, 6), (7,)]


def test_partition_all_generator_input_uses_binary_search_path():
    assert list(partition_all(2, (x for x in [1, 2, 3]))) == [(1, 2), (3,)]


def test_partition_all_generator_input_with_three_items():
    assert list(partition_all(3, (x for x in [1, 2, 3, 4]))) == [(1, 2, 3), (4,)]


def test_partition_all_generator_input_with_partial_group_of_two():
    assert list(partition_all(4, (x for x in [1, 2, 3, 4, 5, 6]))) == [
        (1, 2, 3, 4), (5, 6)]


def test_partition_all_generator_input_exact_multiple():
    assert list(partition_all(2, (x for x in [1, 2, 3, 4]))) == [(1, 2), (3, 4)]


# -------------------------------------------------------------------- count

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_empty_list():
    assert count([]) == 0


def test_count_empty_string_uses_len():
    assert count('') == 0


def test_count_range_uses_len():
    assert count(range(5)) == 5


def test_count_iterator_counts_items():
    assert count(iter([1, 2])) == 2


def test_count_generator_counts_items():
    assert count(x for x in range(4)) == 4


def test_count_empty_generator_is_zero():
    assert count(x for x in []) == 0


# -------------------------------------------------------------------- pluck

def test_pluck_single_key_from_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_single_index_from_sequences():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_item_list_returns_one_tuples():
    assert list(pluck(['a'], [{'a': 1}])) == [(1,)]


def test_pluck_missing_key_with_default_returns_default():
    assert list(pluck('x', [{'x': 1}, {}], default=0)) == [1, 0]


def test_pluck_list_with_default_fills_missing():
    assert list(pluck(['a', 'z'], [{'a': 1}], default=None)) == [(1, None)]


def test_pluck_index_out_of_range_with_default():
    assert list(pluck(5, ['abc'], default='?')) == ['?']


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('missing', [{}]))


def test_pluck_empty_sequences_is_empty():
    assert list(pluck('a', [])) == []


# ------------------------------------------------------------------- getter

def test_getter_index_returns_item_lookup():
    assert getter(0)([5, 6]) == 5


def test_getter_key_returns_item_lookup():
    assert getter('name')({'name': 'x'}) == 'x'


def test_getter_single_item_list_returns_tuple():
    assert getter(['a'])({'a': 1, 'b': 2}) == (1,)


def test_getter_multi_item_list_returns_tuple():
    assert getter(['a', 'b'])({'a': 1, 'b': 2}) == (1, 2)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])({'a': 1}) == ()


def test_getter_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        getter('missing')({})


def test_getter_single_item_list_missing_key_raises():
    with pytest.raises(KeyError):
        getter(['x'])({})


# --------------------------------------------------------------------- join

def test_join_empty_left_sequence_yields_nothing():
    assert list(join(1, [], 0, [(1, 'x')])) == []


def test_join_inner_on_index_keys():
    left = [('a', 1), ('b', 2)]
    right = [(1, 'x'), (3, 'y')]
    assert list(join(1, left, 0, right)) == [(('a', 1), (1, 'x'))]


def test_join_inner_one_to_many_matches():
    left = [('a', 1), ('b', 1)]
    right = [(1, 'x')]
    assert list(join(1, left, 0, right)) == [
        (('a', 1), (1, 'x')), (('b', 1), (1, 'x'))]


def test_join_callable_keys():
    left = [('a', 1)]
    right = [(1, 'x')]
    result = list(join(lambda p: p[1], left, lambda p: p[0], right))
    assert result == [(('a', 1), (1, 'x'))]


def test_join_right_default_pairs_unmatched_left_with_none():
    left = [('a', 1), ('b', 2)]
    right = [(1, 'x'), (3, 'y')]
    result = list(join(1, left, 0, right, right_default=None))
    assert result == [(('a', 1), (1, 'x')), (('b', 2), None)]


def test_join_left_default_pairs_unmatched_right_with_none():
    left = [('a', 1), ('b', 2)]
    right = [(1, 'x'), (3, 'y')]
    result = list(join(1, left, 0, right, left_default=None))
    assert result == [(('a', 1), (1, 'x')), (None, (3, 'y'))]


def test_join_full_outer_pairs_unmatched_on_both_sides():
    left = [('a', 1), ('b', 2)]
    right = [(1, 'x'), (3, 'y')]
    result = list(join(1, left, 0, right, left_default=None, right_default=None))
    assert result == [
        (('a', 1), (1, 'x')),
        (None, (3, 'y')),
        (('b', 2), None),
    ]


# --------------------------------------------------------------------- diff

def test_diff_equal_sequences_with_key_yields_nothing():
    assert list(diff([1, 2], [1, 2], key=str)) == []


def test_diff_key_reports_only_items_differing_by_key():
    result = list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
    assert result == [('bananas', 'Oranges')]


def test_diff_three_sequences_with_key_identity():
    result = list(diff([1, 2], [1, 2], [1, 3], key=lambda x: x))
    assert result == [(2, 2, 3)]


def test_diff_too_few_sequences_raises_type_error():
    with pytest.raises(TypeError, match='Too few sequences'):
        list(diff((1, 2, 3)))


def test_diff_no_arguments_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


def test_diff_reports_differing_positions_without_key():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_pads_shorter_sequence_with_default():
    result = list(diff([1, 2, 3], [1, 2, 10, 100], default=None))
    assert result == [(3, 10), (None, 100)]


# --------------------------------------------------------------------- topk

def test_topk_two_largest():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_three_largest_in_descending_order():
    assert topk(3, [5, 1, 4]) == (5, 4, 1)


def test_topk_with_key_function():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_with_index_key():
    assert topk(1, [(1, 'b'), (2, 'a')], key=1) == ((1, 'b'),)


def test_topk_with_list_key_uses_getter():
    assert topk(2, [(1, 2, 3), (4, 5, 6)], key=[0]) == ((4, 5, 6), (1, 2, 3))


def test_topk_zero_returns_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_empty_input_returns_empty_tuple():
    assert topk(2, []) == ()


def test_topk_k_larger_than_length_returns_all_sorted():
    assert topk(5, [3, 1]) == (3, 1)


def test_topk_returns_tuple_type():
    assert isinstance(topk(1, [1]), tuple)


# ---------------------------------------------------------------- peek/peekn

def test_peek_returns_first_and_restores_sequence():
    first_item, rest_seq = peek([0, 1, 2, 3, 4])
    assert first_item == 0
    assert list(rest_seq) == [0, 1, 2, 3, 4]


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peek_iterator_restores_all_items():
    first_item, rest_seq = peek(iter([9, 8]))
    assert first_item == 9
    assert list(rest_seq) == [9, 8]


def test_peekn_returns_first_n_and_restores_sequence():
    peeked, rest_seq = peekn(2, [0, 1, 2, 3, 4])
    assert peeked == (0, 1)
    assert list(rest_seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    peeked, rest_seq = peekn(0, [1, 2])
    assert peeked == ()
    assert list(rest_seq) == [1, 2]


def test_peekn_more_than_length_returns_all():
    peeked, rest_seq = peekn(10, [1, 2])
    assert peeked == (1, 2)
    assert list(rest_seq) == [1, 2]


def test_peekn_empty_input():
    peeked, rest_seq = peekn(2, [])
    assert peeked == ()
    assert list(rest_seq) == []


def test_peekn_iterator_restores_all_items():
    it = iter([1, 2, 3])
    peeked, rest_seq = peekn(2, it)
    assert peeked == (1, 2)
    assert list(rest_seq) == [1, 2, 3]


# ------------------------------------------------------------ random_sample

def test_random_sample_probability_one_keeps_everything():
    assert list(random_sample(1.0, [1, 2, 3, 4, 5], random_state=0)) == [1, 2, 3, 4, 5]


def test_random_sample_probability_zero_keeps_nothing():
    assert list(random_sample(0.0, [1, 2, 3], random_state=0)) == []


def test_random_sample_seeded_matches_random_module_sequence():
    seq = list(range(100))
    rng = random.Random(2016)
    expected = [x for x in seq if rng.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_same_seed_is_repeatable():
    seq = list(range(50))
    first_run = list(random_sample(0.3, seq, random_state=2016))
    second_run = list(random_sample(0.3, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_accepts_random_instance():
    seq = list(range(100))
    rng = random.Random(2016)
    expected = [x for x in seq if random.Random(2016).random() < 0.1][:0]
    ref = random.Random(2016)
    expected = [x for x in seq if ref.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=rng)) == expected


def test_random_sample_custom_object_with_random_method():
    rnd = ScriptedRandom([0.1, 0.9, 0.2])
    assert list(random_sample(0.5, ['a', 'b', 'c'], random_state=rnd)) == ['a', 'c']


def test_random_sample_threshold_is_strict_less_than():
    rnd = ScriptedRandom([0.5])
    assert list(random_sample(0.5, ['a'], random_state=rnd)) == []


def test_random_sample_is_lazy_until_consumed():
    rnd = ScriptedRandom([0.1, 0.1, 0.1])
    result = random_sample(0.5, [1, 2, 3], random_state=rnd)
    assert rnd.calls == 0
    assert list(result) == [1, 2, 3]
    assert rnd.calls == 3


def test_random_sample_empty_sequence_is_empty():
    assert list(random_sample(0.5, [], random_state=1)) == []

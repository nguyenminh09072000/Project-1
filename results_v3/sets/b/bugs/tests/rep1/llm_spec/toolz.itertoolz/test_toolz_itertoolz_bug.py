import itertools
import operator
from random import Random

import pytest

import toolz.itertoolz as mod
from toolz.itertoolz import (
    remove, accumulate, groupby, merge_sorted, interleave, unique, isiterable,
    isdistinct, take, drop, take_nth, first, second, nth, last, get, concat,
    concatv, mapcat, cons, interpose, frequencies, reduceby, iterate,
    sliding_window, partition, partition_all, count, pluck, join, tail, diff,
    topk, peek, peekn, random_sample, rest, getter, no_pad,
)


def iseven(x):
    return x % 2 == 0


def identity(x):
    return x


def inc(x):
    return x + 1


def double(x):
    return x * 2


class FakeRandom(object):
    """Object with a .random() method returning scripted values."""

    def __init__(self, values):
        self._values = iter(values)

    def random(self):
        return next(self._values)


# ---------------------------------------------------------------- remove

def test_remove_filters_out_items_matching_predicate():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_predicate_never_true_keeps_everything():
    assert list(remove(lambda x: False, [1, 2, 3])) == [1, 2, 3]


def test_remove_predicate_always_true_yields_nothing():
    assert list(remove(lambda x: True, [1, 2, 3])) == []


def test_remove_empty_input_returns_empty():
    assert list(remove(iseven, [])) == []


def test_remove_is_lazy_on_infinite_input():
    assert list(take(3, remove(iseven, itertools.count()))) == [1, 3, 5]


# ---------------------------------------------------------------- accumulate

def test_accumulate_add_gives_running_sum():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_gives_running_product():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value_is_first_output():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_initial_zero_is_not_treated_as_missing():
    assert list(accumulate(operator.add, [1, 2], 0)) == [0, 1, 3]


def test_accumulate_empty_with_initial_yields_only_initial():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_single_element_without_initial():
    assert list(accumulate(operator.add, [7])) == [7]


def test_accumulate_is_lazy_on_infinite_input():
    assert list(take(3, accumulate(operator.add, itertools.count(1)))) == [1, 3, 6]


# ---------------------------------------------------------------- groupby

def test_groupby_callable_key_by_length():
    assert groupby(len, ['a', 'bb', 'c']) == {1: ['a', 'c'], 2: ['bb']}


def test_groupby_predicate_key_preserves_order_within_groups():
    assert groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7], True: [2, 4, 6, 8]}


def test_groupby_non_callable_key_indexes_into_members():
    people = [{'name': 'Alice', 'gender': 'F'},
              {'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}]
    assert groupby('gender', people) == {
        'F': [people[0]], 'M': [people[1], people[2]]}


def test_groupby_empty_input_returns_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_returns_plain_dict_of_lists():
    result = groupby(iseven, [1, 2])
    assert type(result) is dict
    assert type(result[True]) is list


# ---------------------------------------------------------------- merge_sorted

def test_merge_sorted_two_lists():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_lists():
    assert list(merge_sorted([1, 4, 7], [2, 5, 8], [3, 6, 9])) == list(range(1, 10))


def test_merge_sorted_strings_with_duplicates():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_with_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_returned_as_iterator():
    result = merge_sorted([1, 2])
    assert iter(result) is result
    assert list(result) == [1, 2]


def test_merge_sorted_first_empty():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_second_empty():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_all_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_empty_in_middle_of_three():
    assert list(merge_sorted([1, 3], [], [2])) == [1, 2, 3]


def test_merge_sorted_unequal_lengths():
    assert list(merge_sorted([1], [2, 3, 4])) == [1, 2, 3, 4]
    assert list(merge_sorted([1, 2, 3], [0])) == [0, 1, 2, 3]


def test_merge_sorted_duplicates_across_sequences():
    assert list(merge_sorted([1, 1], [1])) == [1, 1, 1]


def test_merge_sorted_with_key_doc_example():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_with_key_descending_sources():
    assert list(merge_sorted([4, 1], [3, 2], key=lambda x: -x)) == [4, 3, 2, 1]


def test_merge_sorted_with_key_three_sequences():
    result = list(merge_sorted([1, 4], [2, 5], [3, 6], key=lambda x: x))
    assert result == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_is_lazy_on_infinite_inputs():
    result = merge_sorted(itertools.count(0, 2), itertools.count(1, 2))
    assert list(itertools.islice(result, 5)) == [0, 1, 2, 3, 4]


# ---------------------------------------------------------------- interleave

def test_interleave_two_equal_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_of_different_length():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_uneven_lengths_continue_with_longer_sequence():
    assert list(interleave([[1, 2, 3], [4]])) == [1, 4, 2, 3]


def test_interleave_three_sequences():
    assert list(interleave([[1, 4], [2, 5], [3, 6]])) == [1, 2, 3, 4, 5, 6]


def test_interleave_no_sequences_is_empty():
    assert list(interleave([])) == []


def test_interleave_single_sequence_unchanged():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_empty_first_sequence_skipped():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_infinite_sequence_with_finite_one():
    result = interleave([itertools.count(0), ['a', 'b']])
    assert list(itertools.islice(result, 5)) == [0, 'a', 1, 'b', 2]


# ---------------------------------------------------------------- unique

def test_unique_without_repeats_keeps_all():
    assert list(unique((1, 2, 3))) == [1, 2, 3]


def test_unique_removes_repeats_keeping_first_occurrence():
    assert list(unique((1, 2, 1, 3))) == [1, 2, 3]


def test_unique_with_key_function():
    assert list(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ['cat', 'mouse']


def test_unique_empty_input():
    assert list(unique([])) == []


def test_unique_unhashable_item_raises_type_error():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


# ---------------------------------------------------------------- isiterable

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


# ---------------------------------------------------------------- isdistinct

def test_isdistinct_all_different_is_true():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_with_repeat_is_false():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeat_is_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_unique_is_true():
    assert isdistinct("World") is True


def test_isdistinct_empty_is_true():
    assert isdistinct([]) is True


def test_isdistinct_iterator_with_repeat_is_false():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_iterator_all_unique_is_true():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_generator_with_repeat_is_false():
    assert isdistinct(x for x in [1, 2, 1]) is False


def test_isdistinct_set_is_true():
    assert isdistinct({1, 2, 3}) is True


# ---------------------------------------------------------------- take / drop / take_nth

def test_take_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_is_empty():
    assert list(take(0, [10, 20])) == []


def test_take_more_than_available_returns_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_take_empty_input():
    assert list(take(2, [])) == []


def test_drop_skips_first_n_items():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2, 3])) == [1, 2, 3]


def test_drop_more_than_length_is_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_from_infinite_iterator():
    assert list(take(2, drop(2, itertools.count()))) == [2, 3]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_returns_all():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_every_third_of_range():
    assert list(take_nth(3, range(7))) == [0, 3, 6]


def test_take_nth_larger_than_length_returns_first_only():
    assert list(take_nth(10, [1, 2])) == [1]


# ---------------------------------------------------------------- tail

def test_tail_returns_last_n_items_of_list():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_zero_returns_empty():
    assert list(tail(0, [1, 2, 3])) == []


def test_tail_n_larger_than_length_returns_all():
    assert list(tail(10, [1, 2])) == [1, 2]


def test_tail_of_iterator_returns_last_n():
    assert list(tail(2, iter(range(5)))) == [3, 4]


def test_tail_zero_of_iterator_is_empty():
    assert list(tail(0, iter([1, 2, 3]))) == []


def test_tail_of_tuple_returns_slice():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_of_string_returns_suffix():
    assert tail(2, 'abcd') == 'cd'


def test_tail_of_dict_returns_last_keys():
    assert list(tail(2, {'a': 1, 'b': 2, 'c': 3})) == ['b', 'c']


def test_tail_empty_inputs():
    assert list(tail(1, [])) == []
    assert list(tail(1, iter([]))) == []


# ---------------------------------------------------------------- first / second / nth / last / rest

def test_first_returns_first_element_of_string():
    assert first('ABC') == 'A'


def test_first_of_iterator():
    assert first(iter([1, 2])) == 1


def test_first_of_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_returns_second_element():
    assert second('ABC') == 'B'


def test_second_of_iterator():
    assert second(iter([1, 2, 3])) == 2


def test_second_of_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_nth_index_into_string():
    assert nth(1, 'ABC') == 'B'


def test_nth_zero_on_list():
    assert nth(0, [1, 2]) == 1


def test_nth_on_iterator_uses_islice():
    assert nth(2, iter(range(5))) == 2


def test_nth_on_generator():
    assert nth(2, (x for x in 'abcd')) == 'c'


def test_nth_out_of_range_on_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(4, (1, 2, 3))


def test_nth_out_of_range_on_iterator_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(1, iter([1]))


def test_last_of_string():
    assert last('ABC') == 'C'


def test_last_of_list():
    assert last([1, 2, 3]) == 3


def test_last_of_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_of_single_element_tuple():
    assert last((7,)) == 7


def test_rest_drops_first_element():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_rest_of_single_element_is_empty():
    assert list(rest([1])) == []


# ---------------------------------------------------------------- get

phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}


def test_get_index_into_string():
    assert get(1, 'ABC') == 'B'


def test_get_negative_index():
    assert get(-1, 'ABC') == 'C'


def test_get_key_from_dict():
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_keys_returns_tuple():
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_list_of_indexes_returns_tuple_of_chars():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_list_with_default_fills_missing():
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


def test_get_missing_key_with_default_returns_default():
    assert get('Dennis', phonebook, 'n/a') == 'n/a'


def test_get_index_out_of_range_with_default():
    assert get(5, 'ABC', 'x') == 'x'


def test_get_index_out_of_range_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('Dennis', phonebook)


def test_get_empty_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_single_element_list_returns_one_tuple():
    assert get([0], 'ABC') == ('A',)


def test_get_single_element_list_with_default_returns_tuple():
    assert get([0], 'ABC', None) == ('A',)


def test_get_list_with_missing_index_and_default():
    assert get([9], 'ABC', 'd') == ('d',)


def test_get_single_missing_key_in_list_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['x'], {})


def test_get_list_result_is_tuple_type():
    assert isinstance(get([0, 1], 'ABC'), tuple)


def test_get_none_index_without_default_raises_type_error():
    with pytest.raises(TypeError):
        get(None, 'ABC')


def test_get_none_index_with_default_returns_default():
    assert get(None, 'ABC', 'd') == 'd'


# ---------------------------------------------------------------- concat / concatv / mapcat / cons

def test_concat_joins_lists_in_order():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_is_empty():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_iterables():
    assert list(concat(x for x in [[1], [2]])) == [1, 2]


def test_concat_infinite_first_blocks_rest():
    assert list(take(3, concat([itertools.count(), [1]]))) == [0, 1, 2]


def test_concatv_variadic_arguments():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_is_empty():
    assert list(concatv()) == []


def test_concatv_tuples():
    assert list(concatv((1,), (2,))) == [1, 2]


def test_mapcat_applies_func_and_concatenates():
    assert list(mapcat(lambda s: [c.upper() for c in s],
                       [["a", "b"], ["c", "d", "e"]])) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_split_strings():
    assert list(mapcat(str.split, ['a b', 'c'])) == ['a', 'b', 'c']


def test_mapcat_empty_input():
    assert list(mapcat(str.split, [])) == []


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_to_empty_sequence():
    assert list(cons(0, [])) == [0]


def test_cons_on_infinite_sequence():
    assert list(take(3, cons(0, itertools.count(1)))) == [0, 1, 2]


# ---------------------------------------------------------------- interpose

def test_interpose_inserts_between_elements():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose(0, [5])) == [5]


def test_interpose_generator_input():
    assert list(interpose('-', iter('abc'))) == ['a', '-', 'b', '-', 'c']


def test_interpose_empty_sequence_returns_empty():
    assert list(interpose('a', [])) == []


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_each_value():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_input():
    assert frequencies([]) == {}


def test_frequencies_characters_of_string():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_returns_plain_dict():
    assert type(frequencies([1])) is dict


# ---------------------------------------------------------------- reduceby

def test_reduceby_without_init_uses_first_item_as_seed():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, operator.add, data) == {False: 9, True: 6}


def test_reduceby_mul_without_init():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, operator.mul, data) == {False: 15, True: 8}


def test_reduceby_with_constant_init():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, operator.add, data, 0) == {False: 9, True: 6}


def test_reduceby_string_key_with_constant_init():
    projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},
                {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
                {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
                {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_is_called_per_group():
    def set_add(s, i):
        return s | {i}

    result = reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_list_constant_init_not_mutated_between_groups():
    result = reduceby(lambda x: x % 2, lambda acc, x: acc + [x], [1, 2, 3], [])
    assert result == {1: [1, 3], 0: [2]}


def test_reduceby_empty_input_returns_empty_dict():
    assert reduceby(iseven, operator.add, [], 0) == {}


# ---------------------------------------------------------------- iterate

def test_iterate_yields_start_then_applies_func():
    assert list(take(4, iterate(double, 1))) == [1, 2, 4, 8]


def test_iterate_first_value_is_input():
    assert next(iterate(inc, 0)) == 0


def test_iterate_increment_sequence():
    assert list(take(3, iterate(inc, 0))) == [0, 1, 2]


# ---------------------------------------------------------------- sliding_window

def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_size_one_gives_singletons():
    assert list(sliding_window(1, [1, 2, 3])) == [(1,), (2,), (3,)]


def test_sliding_window_size_three_over_range():
    assert list(sliding_window(3, range(5))) == [(0, 1, 2), (1, 2, 3), (2, 3, 4)]


def test_sliding_window_size_equal_to_length_gives_one_window():
    assert list(sliding_window(3, [1, 2, 3])) == [(1, 2, 3)]


def test_sliding_window_size_larger_than_length_is_empty():
    assert list(sliding_window(5, [1, 2])) == []


def test_sliding_window_empty_input_is_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_means_doc_example():
    mean = lambda seq: float(sum(seq)) / len(seq)
    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


# ---------------------------------------------------------------- partition

def test_partition_even_split():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_remainder_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pad_none_fills_remainder():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [
        (1, 2), (3, 4), (5, None)]


def test_partition_pad_string_fills_to_length_n():
    assert list(partition(3, [1, 2, 3, 4], pad='x')) == [
        (1, 2, 3), (4, 'x', 'x')]


def test_partition_pad_with_exact_multiple_adds_nothing():
    assert list(partition(2, [1, 2, 3, 4], pad=0)) == [(1, 2), (3, 4)]


def test_partition_length_shorter_than_n_drops_everything_without_pad():
    assert list(partition(3, [1, 2])) == []


def test_partition_empty_input():
    assert list(partition(2, [])) == []


def test_partition_generator_input():
    assert list(partition(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


# ---------------------------------------------------------------- partition_all

def test_partition_all_exact_multiple():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_size_three_list_remainder_one():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7])) == [
        (1, 2, 3), (4, 5, 6), (7,)]


def test_partition_all_size_larger_than_input():
    assert list(partition_all(5, [1, 2])) == [(1, 2)]


def test_partition_all_empty_input_yields_nothing():
    assert list(partition_all(2, [])) == []


def test_partition_all_generator_exact_multiple():
    assert list(partition_all(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_generator_short_final_tuple():
    assert list(partition_all(2, (x for x in [1, 2, 3, 4, 5]))) == [
        (1, 2), (3, 4), (5,)]


def test_partition_all_generator_remainder_size_three():
    assert list(partition_all(3, (x for x in [1, 2, 3, 4]))) == [
        (1, 2, 3), (4,)]


def test_no_pad_sentinel_is_string():
    assert no_pad == '__no__pad__'


# ---------------------------------------------------------------- count

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_empty_string():
    assert count('') == 0


def test_count_generator_consumes_and_counts():
    assert count(x for x in range(5)) == 5


def test_count_iterator_without_len():
    assert count(iter(range(4))) == 4


def test_count_dict_uses_len():
    assert count({'a': 1}) == 1


# ---------------------------------------------------------------- pluck

def test_pluck_string_key_on_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indexes_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index_on_tuples():
    assert list(pluck(0, [(9, 8)])) == [9]


def test_pluck_single_element_list_returns_one_tuples():
    assert list(pluck(['a'], [{'a': 1}])) == [(1,)]


def test_pluck_string_index_on_strings():
    assert list(pluck(1, ['ab', 'cd'])) == ['b', 'd']


def test_pluck_default_for_missing_key():
    assert list(pluck('x', [{'x': 1}, {}], 0)) == [1, 0]


def test_pluck_list_with_default_for_missing_key():
    assert list(pluck(['a', 'b'], [{'a': 1}], 0)) == [(1, 0)]


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('x', [{}]))


def test_pluck_empty_sequence_of_items():
    assert list(pluck('x', [])) == []


# ---------------------------------------------------------------- getter (private helper with logic)

def test_getter_string_key():
    assert getter('a')({'a': 1}) == 1


def test_getter_single_item_list_returns_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_multi_item_list_returns_tuple():
    assert getter(['a', 'b'])({'a': 1, 'b': 2}) == (1, 2)


def test_getter_empty_list_returns_empty_tuple_regardless_of_input():
    assert getter([])({'a': 1}) == ()


def test_getter_integer_index():
    assert getter(0)('xyz') == 'x'


def test_private_get_returns_value_or_default():
    assert mod._get(0, [5], None) == 5
    assert mod._get('x', {}, 'd') == 'd'
    assert mod._get(9, [1], 'd') == 'd'


def test_private_get_does_not_catch_type_error():
    with pytest.raises(TypeError):
        mod._get(None, 'abc', 'd')


# ---------------------------------------------------------------- join

friends = [('Alice', 'Edith'),
           ('Alice', 'Zhao'),
           ('Edith', 'Alice'),
           ('Zhao', 'Alice'),
           ('Zhao', 'Edith')]

cities = [('Alice', 'NYC'),
          ('Alice', 'Chicago'),
          ('Dan', 'Sydney'),
          ('Edith', 'Paris'),
          ('Edith', 'Berlin'),
          ('Zhao', 'Shanghai')]


def test_join_inner_doc_example_pairs():
    result = join(second, friends, first, cities)
    pairs = sorted((a, d) for ((a, b), (c, d)) in result)
    assert pairs == [
        ('Alice', 'Berlin'), ('Alice', 'Paris'), ('Alice', 'Shanghai'),
        ('Edith', 'Chicago'), ('Edith', 'NYC'),
        ('Zhao', 'Berlin'), ('Zhao', 'Chicago'), ('Zhao', 'NYC'),
        ('Zhao', 'Paris'),
    ]


def test_join_inner_only_matching_items():
    assert list(join(identity, [1, 2, 3], identity, [2, 3, 4])) == [(2, 2), (3, 3)]


def test_join_inner_duplicate_left_matches_each_produce_pair():
    assert list(join(identity, [1, 1, 2], identity, [1])) == [(1, 1), (1, 1)]


def test_join_inner_empty_right_is_empty():
    assert list(join(identity, [1, 2], identity, [])) == []


def test_join_inner_empty_left_is_empty():
    assert list(join(identity, [], identity, [1, 2])) == []


def test_join_full_outer_doc_example():
    assert list(join(identity, [1, 2, 3], identity, [2, 3, 4],
                     left_default=None, right_default=None)) == [
        (2, 2), (3, 3), (None, 4), (1, None)]


def test_join_left_outer_keeps_unmatched_left_items():
    assert list(join(identity, [1, 2], identity, [2, 3],
                     right_default=None)) == [(2, 2), (1, None)]


def test_join_left_outer_with_empty_right_pads_all_left():
    assert list(join(identity, [1, 2], identity, [], right_default=0)) == [
        (1, 0), (2, 0)]


def test_join_right_outer_pads_unmatched_right_items():
    assert list(join(identity, [1, 2], identity, [2, 3],
                     left_default=None)) == [(2, 2), (None, 3)]


def test_join_with_index_keys_on_tuples():
    assert list(join(1, [('x', 'y')], 0, [('y', 'z')])) == [
        (('x', 'y'), ('y', 'z'))]


def test_join_with_callable_keys_on_dicts():
    left = [{'id': 1, 'v': 'a'}]
    right = [{'id': 1, 'w': 'b'}, {'id': 2, 'w': 'c'}]
    result = list(join(lambda d: d['id'], left, lambda d: d['id'], right))
    assert result == [(left[0], right[0])]


# ---------------------------------------------------------------- diff

def test_diff_two_sequences_stops_at_shortest_without_default():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_with_default_pads_shorter():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [
        (3, 10), (None, 100)]


def test_diff_with_key_function_ignores_key_equal_items():
    assert list(diff(['apples', 'bananas'], ['Apples', 'Oranges'],
                     key=str.lower)) == [('bananas', 'Oranges')]


def test_diff_identical_sequences_yield_nothing():
    assert list(diff([1, 2], [1, 2])) == []


def test_diff_three_sequences_yields_only_non_uniform_positions():
    assert list(diff([1, 2], [1, 3], [1, 4])) == [(2, 3, 4)]


def test_diff_three_identical_positions_are_skipped():
    assert list(diff([1, 1], [1, 1], [1, 1])) == []


def test_diff_no_sequences_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


def test_diff_single_non_list_sequence_raises_type_error():
    with pytest.raises(TypeError):
        list(diff((1, 2, 3)))


def test_diff_single_list_of_sequences_is_unpacked():
    assert list(diff([[1, 2, 3], [1, 2, 10]])) == [(3, 10)]


# ---------------------------------------------------------------- topk

def test_topk_largest_two_without_key():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_zero_is_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_k_larger_than_length_returns_all_sorted_desc():
    assert topk(5, [3, 1]) == (3, 1)


def test_topk_returns_tuple():
    assert isinstance(topk(1, [1, 2]), tuple)


def test_topk_callable_key_doc_example():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == (
        'Charlie', 'Alice')


def test_topk_non_callable_key_is_treated_as_index():
    assert topk(1, [(1, 'a'), (3, 'b')], key=0) == ((3, 'b'),)


# ---------------------------------------------------------------- peek / peekn

def test_peek_returns_first_and_restored_sequence():
    first_item, seq = peek([0, 1, 2, 3, 4])
    assert first_item == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peek_on_iterator_does_not_lose_element():
    first_item, seq = peek(iter(['a', 'b']))
    assert first_item == 'a'
    assert list(seq) == ['a', 'b']


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_returns_first_n_tuple_and_restored_sequence():
    first_two, seq = peekn(2, [0, 1, 2, 3, 4])
    assert first_two == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    peeked, seq = peekn(0, [1, 2])
    assert peeked == ()
    assert list(seq) == [1, 2]


def test_peekn_more_than_available_returns_all():
    peeked, seq = peekn(10, [1, 2])
    assert peeked == (1, 2)
    assert list(seq) == [1, 2]


def test_peekn_on_iterator_consumes_only_n_then_restores():
    source = iter(range(5))
    peeked, seq = peekn(2, source)
    assert peeked == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


# ---------------------------------------------------------------- random_sample

def test_random_sample_matches_seeded_random_reference():
    seq = list(range(100))
    reference = Random(2016)
    expected = [x for x in seq if reference.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_same_seed_gives_same_sample():
    seq = list(range(100))
    assert (list(random_sample(0.1, seq, random_state=2016))
            == list(random_sample(0.1, seq, random_state=2016)))


def test_random_sample_accepts_random_instance():
    seq = list(range(100))
    reference = Random(2016)
    expected = [x for x in seq if reference.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=Random(2016))) == expected


def test_random_sample_with_scripted_object_uses_strict_less_than():
    result = random_sample(0.3, ['a', 'b', 'c'],
                           random_state=FakeRandom([0.1, 0.5, 0.2]))
    assert list(result) == ['a', 'c']


def test_random_sample_boundary_value_equal_to_prob_is_excluded():
    result = random_sample(0.3, ['x'], random_state=FakeRandom([0.3]))
    assert list(result) == []


def test_random_sample_prob_zero_selects_nothing():
    assert list(random_sample(0.0, [1, 2, 3], random_state=1)) == []


def test_random_sample_prob_one_selects_everything():
    assert list(random_sample(1.0, [1, 2, 3], random_state=1)) == [1, 2, 3]


def test_random_sample_empty_sequence():
    assert list(random_sample(0.5, [], random_state=1)) == []


def test_random_sample_without_random_state_prob_one_returns_all():
    assert list(random_sample(1.0, [1, 2])) == [1, 2]


def test_random_sample_returns_lazy_iterator():
    result = random_sample(0.5, [1, 2], random_state=1)
    assert iter(result) is result

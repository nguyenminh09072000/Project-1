import itertools
import operator
import random

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    remove, accumulate, groupby, merge_sorted, interleave, unique, isiterable,
    isdistinct, take, drop, take_nth, first, second, nth, last, get, concat,
    concatv, mapcat, cons, interpose, frequencies, reduceby, iterate,
    sliding_window, partition, partition_all, count, pluck, join, tail, diff,
    topk, peek, peekn, random_sample, rest, getter,
)
from toolz.itertoolz import (
    _get, _merge_sorted_binary, _merge_sorted_binary_key,
)


def _identity(x):
    return x


class _FakeRandom:
    """Object with a .random() method returning scripted values."""

    def __init__(self, values):
        self._values = list(values)
        self._index = 0

    def random(self):
        value = self._values[self._index]
        self._index += 1
        return value


# ---------------------------------------------------------------- module

def test_all_exports_resolve():
    for name in toolz.itertoolz.__all__:
        assert hasattr(toolz.itertoolz, name), name


# ---------------------------------------------------------------- remove

def test_remove_filters_items_matching_predicate():
    assert list(remove(lambda x: x % 2 == 0, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_returns_empty():
    assert list(remove(bool, [])) == []


def test_remove_predicate_never_true_keeps_everything():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_predicate_always_true_drops_everything():
    assert list(remove(lambda x: True, [1, 2])) == []


# ---------------------------------------------------------------- accumulate

def test_accumulate_add_gives_running_sum():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_gives_running_product():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_initial_is_yielded_first():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_initial_zero_is_treated_as_a_value():
    assert list(accumulate(operator.add, [1, 2], 0)) == [0, 1, 3]


def test_accumulate_empty_with_initial_yields_only_initial():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_single_element_yields_that_element():
    assert list(accumulate(operator.add, [7])) == [7]


def test_accumulate_accepts_iterator():
    assert list(accumulate(operator.add, iter([1, 2, 3]))) == [1, 3, 6]


# ---------------------------------------------------------------- groupby

def test_groupby_callable_key_groups_names_by_length():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_predicate_key_splits_even_and_odd():
    result = groupby(lambda x: x % 2 == 0, [1, 2, 3, 4, 5, 6, 7, 8])
    assert result == {False: [1, 3, 5, 7], True: [2, 4, 6, 8]}


def test_groupby_non_callable_key_indexes_into_items():
    people = [{'name': 'Alice', 'gender': 'F'},
              {'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}]
    assert groupby('gender', people) == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}],
    }


def test_groupby_preserves_input_order_within_group():
    assert groupby(lambda x: 0, [3, 1, 2]) == {0: [3, 1, 2]}


def test_groupby_empty_input_returns_empty_dict():
    assert groupby(len, []) == {}


# ---------------------------------------------------------------- merge_sorted

def test_merge_sorted_no_sequences_returns_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_two_lists_merges_all_items_in_order():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_strings_documented_example():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_single_sequence_is_returned_sorted():
    assert list(merge_sorted([1, 2, 3])) == [1, 2, 3]


def test_merge_sorted_key_keyword_orders_by_key():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_binary_two_sequences():
    assert list(_merge_sorted_binary(([1, 3, 5], [2, 4, 6]))) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_binary_three_strings():
    assert ''.join(_merge_sorted_binary(('abc', 'abc', 'abc'))) == 'aaabbbccc'


def test_merge_sorted_binary_yields_leftover_from_first_sequence():
    assert list(_merge_sorted_binary(([1, 5], [2, 3]))) == [1, 2, 3, 5]


def test_merge_sorted_binary_empty_second_yields_first():
    assert list(_merge_sorted_binary(([1, 2, 3], []))) == [1, 2, 3]


def test_merge_sorted_binary_empty_first_yields_second():
    assert list(_merge_sorted_binary(([], [1, 2]))) == [1, 2]


def test_merge_sorted_binary_key_documented_example():
    result = _merge_sorted_binary_key(([2, 3], [1, 3]), lambda x: x // 3)
    assert list(result) == [2, 1, 3, 3]


def test_merge_sorted_binary_key_descending_keys():
    result = _merge_sorted_binary_key(([5, 3, 1], [6, 4, 2]), lambda x: -x)
    assert list(result) == [6, 5, 4, 3, 2, 1]


# ---------------------------------------------------------------- interleave

def test_interleave_two_lists_round_robin():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_string_tuple_documented_example():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_uneven_three_sequences():
    assert list(interleave([[1, 2, 3], [4], [5, 6]])) == [1, 4, 5, 2, 6, 3]


def test_interleave_first_sequence_empty():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_no_sequences_returns_empty():
    assert list(interleave([])) == []


def test_interleave_supports_infinite_sequences():
    result = take(5, interleave([itertools.count(), itertools.count(100)]))
    assert list(result) == [0, 100, 1, 101, 2]


# ---------------------------------------------------------------- unique

def test_unique_keeps_first_occurrence_order():
    assert tuple(unique([1, 2, 1, 3])) == (1, 2, 3)


def test_unique_with_key_uses_key_for_identity():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_empty_input_yields_nothing():
    assert list(unique([])) == []


def test_unique_generator_input():
    assert list(unique(x for x in [3, 3, 2])) == [3, 2]


# ---------------------------------------------------------------- isiterable

def test_isiterable_list_is_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_true():
    assert isiterable('abc') is True


def test_isiterable_integer_is_false():
    assert isiterable(5) is False


def test_isiterable_none_is_false():
    assert isiterable(None) is False


def test_isiterable_generator_is_true():
    assert isiterable(x for x in []) is True


# ---------------------------------------------------------------- isdistinct

def test_isdistinct_all_unique_list_is_true():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_repeated_list_is_false():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeat_is_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_without_repeat_is_true():
    assert isdistinct("World") is True


def test_isdistinct_empty_is_true():
    assert isdistinct([]) is True


def test_isdistinct_iterator_with_repeat_is_false():
    assert isdistinct(iter([1, 1])) is False


def test_isdistinct_iterator_without_repeat_is_true():
    assert isdistinct(iter([1, 2])) is True


def test_isdistinct_set_is_true():
    assert isdistinct({1, 2}) is True


# ---------------------------------------------------------------- take / drop / take_nth

def test_take_returns_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_returns_empty():
    assert list(take(0, [1, 2])) == []


def test_take_more_than_length_returns_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_works_on_iterator():
    assert list(take(2, iter([1, 2, 3]))) == [1, 2]


def test_drop_skips_first_n_items():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_returns_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_returns_empty():
    assert list(drop(10, [1, 2])) == []


def test_rest_drops_exactly_one_item():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_returns_all_items():
    assert list(take_nth(1, [1, 2])) == [1, 2]


def test_take_nth_three_on_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_zero_step_raises_value_error():
    with pytest.raises(ValueError):
        take_nth(0, [1, 2])


# ---------------------------------------------------------------- first / second / nth / last

def test_first_returns_first_element_of_string():
    assert first('ABC') == 'A'


def test_first_returns_first_element_of_iterator():
    assert first(iter([5, 6])) == 5


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_returns_second_element():
    assert second('ABC') == 'B'


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_nth_indexes_into_string():
    assert nth(1, 'ABC') == 'B'


def test_nth_indexes_into_list_with_negative_index():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_on_iterator_consumes_up_to_index():
    assert nth(2, iter([1, 2, 3])) == 3


def test_nth_out_of_range_on_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_out_of_range_on_iterator_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1, 2]))


def test_last_of_string():
    assert last('ABC') == 'C'


def test_last_of_list():
    assert last([1, 2, 3]) == 3


def test_last_of_iterator():
    assert last(iter([1, 2, 3])) == 3


# ---------------------------------------------------------------- get / _get

def test_get_index_on_string():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_key_on_dict():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_keys_on_dict():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_list_with_default_fills_missing_with_default():
    phonebook = {'Alice': '555-1234'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


def test_get_single_element_list_returns_one_tuple():
    assert get(['Alice'], {'Alice': 1}) == (1,)


def test_get_empty_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_list_of_all_indices_on_tuple():
    assert get([0, 1, 2], 'ABC') == ('A', 'B', 'C')


def test_get_missing_index_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('missing', {'a': 1})


def test_get_missing_key_with_default_returns_default():
    assert get('missing', {'a': 1}, 0) == 0


def test_get_missing_index_with_default_returns_default():
    assert get(5, 'ABC', None) is None


def test_get_present_key_ignores_default():
    assert get('a', {'a': 1}, 99) == 1


def test_get_list_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['A', 'Z'], {'A': 1})


def test_get_non_list_type_error_without_default_is_raised():
    with pytest.raises(TypeError):
        get(None, 'ABC')


def test_get_non_list_type_error_with_default_returns_default():
    assert get(None, 'ABC', 'd') == 'd'


def test_get_list_with_default_returns_default_for_bad_index():
    assert get([1, 5], 'ABC', None) == ('B', None)


def test_private_get_returns_value_when_present():
    assert _get(1, 'AB', 'd') == 'B'


def test_private_get_returns_default_on_index_error():
    assert _get(5, 'AB', 'd') == 'd'


def test_private_get_returns_default_on_key_error():
    assert _get('k', {}, None) is None


# ---------------------------------------------------------------- concat / concatv / mapcat / cons

def test_concat_flattens_one_level():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_returns_empty():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_iterables():
    assert list(concat(iter([iter([1]), iter([2])]))) == [1, 2]


def test_concatv_documented_example():
    assert list(concatv([], ["a"], ["b", "c"])) == ['a', 'b', 'c']


def test_concatv_no_arguments_returns_empty():
    assert list(concatv()) == []


def test_mapcat_applies_func_then_flattens():
    result = mapcat(lambda s: [c.upper() for c in s], [["a", "b"], ["c", "d", "e"]])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty_sequence():
    assert list(cons(None, [])) == [None]


def test_cons_works_on_infinite_sequence():
    assert list(take(3, cons('a', itertools.count()))) == ['a', 0, 1]


# ---------------------------------------------------------------- interpose

def test_interpose_inserts_between_elements():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose(0, [7])) == [7]


def test_interpose_none_separator():
    assert list(interpose(None, ['a', 'b'])) == ['a', None, 'b']


def test_interpose_empty_sequence_returns_empty():
    assert list(interpose('a', [])) == []


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_each_value():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_returns_plain_dict():
    assert type(frequencies('ab')) is dict


def test_frequencies_empty_returns_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_counts_characters_of_string():
    assert frequencies('aab') == {'a': 2, 'b': 1}


# ---------------------------------------------------------------- reduceby

def test_reduceby_add_with_predicate_key_no_init():
    data = [1, 2, 3, 4, 5]
    assert reduceby(lambda x: x % 2 == 0, operator.add, data) == {False: 9, True: 6}


def test_reduceby_mul_with_predicate_key_no_init():
    data = [1, 2, 3, 4, 5]
    assert reduceby(lambda x: x % 2 == 0, operator.mul, data) == {False: 15, True: 8}


def test_reduceby_constant_init_value():
    data = [1, 2, 3, 4, 5]
    assert reduceby(lambda x: x % 2 == 0, operator.add, data, 0) == {False: 9, True: 6}


def test_reduceby_dict_records_by_field_name():
    projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},
                {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
                {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
                {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_creates_fresh_accumulator():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(lambda x: x % 2 == 0, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_list_init_callable_accumulates_lists():
    result = reduceby(lambda x: x % 2 == 0, lambda acc, x: acc + [x],
                      [1, 2, 3], list)
    assert result == {False: [1, 3], True: [2]}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert reduceby(lambda x: x, operator.add, [], 0) == {}


# ---------------------------------------------------------------- iterate

def test_iterate_yields_seed_then_applications():
    counter = iterate(lambda x: x + 1, 0)
    assert [next(counter) for _ in range(3)] == [0, 1, 2]


def test_iterate_doubling_sequence():
    assert list(take(4, iterate(lambda x: x * 2, 1))) == [1, 2, 4, 8]


# ---------------------------------------------------------------- sliding_window

def test_sliding_window_pairs_documented_example():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_triples():
    assert list(sliding_window(3, [1, 2, 3, 4])) == [(1, 2, 3), (2, 3, 4)]


def test_sliding_window_width_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_longer_than_sequence_is_empty():
    assert list(sliding_window(4, [1, 2, 3])) == []


def test_sliding_window_empty_sequence_is_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_on_string():
    assert list(sliding_window(2, 'abc')) == [('a', 'b'), ('b', 'c')]


def test_sliding_window_on_iterator():
    assert list(sliding_window(2, iter([1, 2, 3]))) == [(1, 2), (2, 3)]


# ---------------------------------------------------------------- partition / partition_all

def test_partition_drops_incomplete_tail_by_default():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_even_length():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_pad_none_fills_tail():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_custom_pad_value():
    assert list(partition(3, [1, 2, 3, 4], pad=0)) == [(1, 2, 3), (4, 0, 0)]


def test_partition_too_short_for_one_tuple_is_empty():
    assert list(partition(3, [1, 2])) == []


def test_partition_empty_sequence_is_empty():
    assert list(partition(2, [])) == []


def test_partition_works_on_iterator():
    assert list(partition(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_even_length():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple_from_list():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_short_final_tuple_length_six_by_four():
    assert list(partition_all(4, [1, 2, 3, 4, 5, 6])) == [(1, 2, 3, 4), (5, 6)]


def test_partition_all_iterator_uses_binary_search_path():
    assert list(partition_all(2, iter([1, 2, 3]))) == [(1, 2), (3,)]


def test_partition_all_iterator_width_three_remainder_one():
    assert list(partition_all(3, iter([1, 2, 3, 4]))) == [(1, 2, 3), (4,)]


def test_partition_all_iterator_exact_multiple():
    assert list(partition_all(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_width_one():
    assert list(partition_all(1, [1, 2])) == [(1,), (2,)]


def test_partition_all_empty_sequence_is_empty():
    assert list(partition_all(2, [])) == []


# ---------------------------------------------------------------- count

def test_count_list_uses_len():
    assert count([1, 2, 3]) == 3


def test_count_iterator_counts_items():
    assert count(iter([1, 2])) == 2


def test_count_empty_string_is_zero():
    assert count('') == 0


def test_count_generator_is_zero_when_empty():
    assert count(x for x in []) == 0


def test_count_generator_counts_items():
    assert count(x for x in range(4)) == 4


# ---------------------------------------------------------------- pluck / getter

def test_pluck_single_key_over_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index_returns_values():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_element_list_returns_one_tuples():
    assert list(pluck([0], [[1], [2]])) == [(1,), (2,)]


def test_pluck_with_default_fills_missing_key():
    assert list(pluck('x', [{'y': 1}], 0)) == [0]


def test_pluck_with_default_present_key_returns_value():
    assert list(pluck('a', [{'a': 5}], 0)) == [5]


def test_pluck_with_default_list_of_keys_returns_tuples():
    assert list(pluck(['a', 'b'], [{'a': 1}], None)) == [(1, None)]


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('zzz', [{'a': 1}]))


def test_getter_single_key():
    assert getter('a')({'a': 1}) == 1


def test_getter_single_element_list_returns_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_multiple_indices_returns_tuple():
    assert getter([0, 1])('ab') == ('a', 'b')


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])('abc') == ()


def test_getter_integer_index():
    assert getter(0)('xyz') == 'x'


# ---------------------------------------------------------------- join

def test_join_inner_returns_only_matching_pairs():
    result = join(_identity, [1, 2, 3], _identity, [2, 3, 4])
    assert list(result) == [(2, 2), (3, 3)]


def test_join_full_outer_pairs_unmatched_with_none():
    result = join(_identity, [1, 2, 3], _identity, [2, 3, 4],
                  left_default=None, right_default=None)
    assert list(result) == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_left_outer_keeps_unmatched_left_items():
    result = join(_identity, [1, 2, 3], _identity, [2, 3, 4],
                  right_default=None)
    assert list(result) == [(2, 2), (3, 3), (1, None)]


def test_join_right_outer_keeps_unmatched_right_items():
    result = join(_identity, [2, 3], _identity, [1, 2, 3, 4],
                  left_default=None)
    assert list(result) == [(None, 1), (2, 2), (3, 3), (None, 4)]


def test_join_with_index_keys():
    left = [('a', 1), ('b', 2)]
    right = [('a', 'x')]
    assert list(join(0, left, 0, right)) == [(('a', 1), ('a', 'x'))]


# ---------------------------------------------------------------- tail

def test_tail_list_returns_last_n():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_zero_returns_empty():
    assert list(tail(0, [1, 2, 3])) == []


def test_tail_n_larger_than_length_returns_all():
    assert list(tail(10, [1, 2])) == [1, 2]


def test_tail_full_length_returns_all():
    assert list(tail(5, [1, 2, 3, 4, 5])) == [1, 2, 3, 4, 5]


def test_tail_iterator_returns_last_n():
    assert list(tail(2, iter([10, 20, 30, 40, 50]))) == [40, 50]


def test_tail_string_returns_suffix():
    assert tail(2, 'abc') == 'bc'


# ---------------------------------------------------------------- diff

def test_diff_tuples_reports_differing_items():
    assert list(diff((1, 2, 3), (1, 2, 10, 100))) == [(3, 10)]


def test_diff_default_pads_shorter_sequence():
    assert list(diff((1, 2, 3), (1, 2, 10, 100), default=None)) == [(3, 10), (None, 100)]


def test_diff_key_function_compares_transformed_values():
    result = diff(('apples', 'bananas'), ('Apples', 'Oranges'), key=str.lower)
    assert list(result) == [('bananas', 'Oranges')]


def test_diff_three_sequences():
    assert list(diff((1, 2), (1, 3), (1, 4))) == [(2, 3, 4)]


def test_diff_identical_sequences_yield_nothing():
    assert list(diff((1, 2), (1, 2))) == []


def test_diff_single_sequence_raises_type_error():
    with pytest.raises(TypeError):
        list(diff((1, 2)))


def test_diff_no_sequences_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


def test_diff_two_lists_as_positional_arguments():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_single_list_of_sequences_is_unpacked():
    assert list(diff([[1, 2, 3], [1, 2, 10, 100]])) == [(3, 10)]


# ---------------------------------------------------------------- topk

def test_topk_returns_largest_in_descending_order():
    assert topk(2, [1, 100, 10, 1000], key=lambda x: x) == (1000, 100)


def test_topk_without_key_returns_largest():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_len_key_documented_example():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_k_zero_returns_empty_tuple():
    assert topk(0, [1, 2], key=lambda x: x) == ()


def test_topk_k_larger_than_sequence_returns_all_sorted():
    assert topk(5, [3, 1, 2], key=lambda x: x) == (3, 2, 1)


def test_topk_returns_tuple():
    assert isinstance(topk(1, [4, 9], key=lambda x: x), tuple)


# ---------------------------------------------------------------- peek / peekn

def test_peek_returns_first_and_restores_sequence():
    first_item, rest_seq = peek([0, 1, 2, 3, 4])
    assert first_item == 0
    assert list(rest_seq) == [0, 1, 2, 3, 4]


def test_peek_on_iterator_does_not_lose_items():
    first_item, rest_seq = peek(iter([7, 8]))
    assert first_item == 7
    assert list(rest_seq) == [7, 8]


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_returns_first_n_and_restores_sequence():
    peeked, rest_seq = peekn(2, [0, 1, 2, 3, 4])
    assert peeked == (0, 1)
    assert list(rest_seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    peeked, rest_seq = peekn(0, [1, 2])
    assert peeked == ()
    assert list(rest_seq) == [1, 2]


def test_peekn_more_than_length_returns_all_items():
    peeked, rest_seq = peekn(10, [1, 2])
    assert peeked == (1, 2)
    assert list(rest_seq) == [1, 2]


def test_peekn_empty_iterator():
    peeked, rest_seq = peekn(2, iter([]))
    assert peeked == ()
    assert list(rest_seq) == []


def test_peekn_returns_tuple_for_peeked_items():
    peeked, _ = peekn(1, iter([5, 6]))
    assert isinstance(peeked, tuple)


# ---------------------------------------------------------------- random_sample

def test_random_sample_keeps_items_whose_draw_is_below_prob():
    fake = _FakeRandom([0.1, 0.6, 0.4, 0.9])
    assert list(random_sample(0.5, [1, 2, 3, 4], random_state=fake)) == [1, 3]


def test_random_sample_strict_inequality_at_boundary():
    fake = _FakeRandom([0.5])
    assert list(random_sample(0.5, [1], random_state=fake)) == []


def test_random_sample_just_below_boundary_is_kept():
    fake = _FakeRandom([0.49999])
    assert list(random_sample(0.5, [1], random_state=fake)) == [1]


def test_random_sample_prob_zero_returns_nothing():
    fake = _FakeRandom([0.0, 0.5])
    assert list(random_sample(0.0, [1, 2], random_state=fake)) == []


def test_random_sample_prob_one_returns_everything():
    assert list(random_sample(1.0, [1, 2, 3])) == [1, 2, 3]


def test_random_sample_integer_seed_matches_reference_draws():
    seq = list(range(100))
    reference = random.Random(2016)
    expected = [x for x in seq if reference.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_random_object_matches_reference_draws():
    seq = list(range(100))
    reference = random.Random(2016)
    expected = [x for x in seq if reference.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=random.Random(2016))) == expected


def test_random_sample_same_seed_is_repeatable():
    seq = list(range(50))
    first_run = list(random_sample(0.3, seq, random_state=7))
    second_run = list(random_sample(0.3, seq, random_state=7))
    assert first_run == second_run


def test_random_sample_empty_sequence_returns_empty():
    assert list(random_sample(0.5, [], random_state=_FakeRandom([]))) == []

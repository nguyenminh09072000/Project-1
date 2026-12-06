import random
from functools import reduce
from operator import add, mul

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


def iseven(x):
    return x % 2 == 0


# ---------------------------------------------------------------- remove

def test_remove_filters_items_where_predicate_is_true():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_returns_empty_when_all_items_match():
    assert list(remove(iseven, [2, 4])) == []


def test_remove_keeps_all_items_when_none_match():
    assert list(remove(iseven, [1, 3, 5])) == [1, 3, 5]


# ---------------------------------------------------------------- accumulate

def test_accumulate_cumulative_sum():
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_cumulative_product():
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value_prepends_it():
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_sequence_with_initial_yields_initial():
    assert list(accumulate(add, [], 1)) == [1]


# ---------------------------------------------------------------- groupby

def test_groupby_callable_key_by_length():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_callable_key_even_odd():
    result = groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8])
    assert result == {False: [1, 3, 5, 7], True: [2, 4, 6, 8]}


def test_groupby_non_callable_key_groups_by_member():
    data = [
        {'name': 'Alice', 'gender': 'F'},
        {'name': 'Bob', 'gender': 'M'},
        {'name': 'Charlie', 'gender': 'M'},
    ]
    result = groupby('gender', data)
    assert result == {
        'F': [{'gender': 'F', 'name': 'Alice'}],
        'M': [
            {'gender': 'M', 'name': 'Bob'},
            {'gender': 'M', 'name': 'Charlie'},
        ],
    }


# ---------------------------------------------------------------- merge_sorted

def test_merge_sorted_two_sorted_lists():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_multiple_strings():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_with_key_keyword():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


# ---------------------------------------------------------------- interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_uneven_strings():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_returns_lazy_iterator():
    result = interleave([[1, 2], [3, 4]])
    assert next(result) == 1
    assert next(result) == 3


# ---------------------------------------------------------------- unique

def test_unique_distinct_input_unchanged():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_removes_duplicates_keeping_first_occurrence():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_with_key_function():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


# ---------------------------------------------------------------- isiterable

def test_isiterable_list_is_iterable():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_iterable():
    assert isiterable('abc') is True


def test_isiterable_int_is_not_iterable():
    assert isiterable(5) is False


# ---------------------------------------------------------------- isdistinct

def test_isdistinct_all_distinct_values():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_repeated_value():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_char():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_distinct_chars():
    assert isdistinct("World") is True


# ---------------------------------------------------------------- take / tail / drop / take_nth

def test_take_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_tail_last_n_elements():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_drop_skips_first_n_elements():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


# ---------------------------------------------------------------- first / second / nth / last

def test_first_returns_first_element():
    assert first('ABC') == 'A'


def test_second_returns_second_element():
    assert second('ABC') == 'B'


def test_nth_returns_element_at_index():
    assert nth(1, 'ABC') == 'B'


def test_last_returns_last_element():
    assert last('ABC') == 'C'


# ---------------------------------------------------------------- get

def test_get_single_index():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_dictionary_key():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_dictionary_keys_returns_tuple():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_missing_key_uses_default_in_list():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


# ---------------------------------------------------------------- concat / concatv / mapcat / cons / interpose

def test_concat_skips_empty_iterables():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concatv_variadic_arguments():
    assert list(concatv([], ["a"], ["b", "c"])) == ['a', 'b', 'c']


def test_mapcat_applies_func_and_concatenates():
    result = mapcat(lambda s: [c.upper() for c in s], [["a", "b"], ["c", "d", "e"]])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_interpose_places_element_between_items():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_occurrences():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


# ---------------------------------------------------------------- reduceby

def test_reduceby_sum_by_predicate_key():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, add, data) == {False: 9, True: 6}


def test_reduceby_product_by_predicate_key():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, mul, data) == {False: 15, True: 8}


def test_reduceby_with_numeric_init():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_is_used_as_factory():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, add, data, lambda: 0) == {False: 9, True: 6}


# ---------------------------------------------------------------- iterate

def test_iterate_yields_x_then_repeated_applications():
    counter = iterate(lambda x: x + 1, 0)
    assert [next(counter) for _ in range(3)] == [0, 1, 2]


def test_iterate_doubling_sequence():
    powers_of_two = iterate(lambda x: x * 2, 1)
    assert [next(powers_of_two) for _ in range(4)] == [1, 2, 4, 8]


# ---------------------------------------------------------------- sliding_window

def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_mean_smoothing():
    mean = lambda seq: float(sum(seq)) / len(seq)
    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


# ---------------------------------------------------------------- partition / partition_all

def test_partition_evenly_divisible():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_final_tuple_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_final_tuple_with_pad_value():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_all_evenly_divisible():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


# ---------------------------------------------------------------- count

def test_count_list_length():
    assert count([1, 2, 3]) == 3


def test_count_empty_sequence():
    assert count([]) == 0


def test_count_lazy_iterator():
    assert count(iter(range(5))) == 5


# ---------------------------------------------------------------- pluck

def test_pluck_single_key_from_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


# ---------------------------------------------------------------- join

def test_join_full_outer_with_defaults():
    identity = lambda x: x
    result = join(identity, [1, 2, 3], identity, [2, 3, 4],
                  left_default=None, right_default=None)
    result_list = list(result)
    assert len(result_list) == 4
    assert set(result_list) == {(2, 2), (3, 3), (None, 4), (1, None)}


def test_join_inner_join_matches_only():
    identity = lambda x: x
    result = join(identity, [1, 2, 3], identity, [2, 3, 4])
    assert set(result) == {(2, 2), (3, 3)}


# ---------------------------------------------------------------- diff

def test_diff_differing_items_as_pairs():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_pads_shorter_sequence_with_default():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_with_key_function():
    result = diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower)
    assert list(result) == [('bananas', 'Oranges')]


# ---------------------------------------------------------------- topk

def test_topk_two_largest():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


# ---------------------------------------------------------------- peek / peekn

def test_peek_returns_first_element_and_equivalent_sequence():
    seq = [0, 1, 2, 3, 4]
    head, seq = peek(seq)
    assert head == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_returns_first_n_as_tuple_and_equivalent_sequence():
    seq = [0, 1, 2, 3, 4]
    first_two, seq = peekn(2, seq)
    assert first_two == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


# ---------------------------------------------------------------- random_sample

def test_random_sample_seeded_is_deterministic_and_matches_doc():
    seq = list(range(100))
    expected = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_random_object_matches_integer_seed():
    seq = list(range(100))
    expected = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
    randobj = random.Random(2016)
    assert list(random_sample(0.1, seq, random_state=randobj)) == expected


def test_random_sample_returns_only_items_from_sequence():
    seq = list(range(100))
    sample = list(random_sample(0.1, seq, random_state=2016))
    assert set(sample) <= set(seq)

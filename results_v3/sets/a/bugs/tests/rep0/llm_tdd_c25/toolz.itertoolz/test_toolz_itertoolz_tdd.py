import itertools
from functools import reduce
from operator import add, mul
from random import Random

import pytest

from toolz.itertoolz import (
    accumulate,
    concat,
    concatv,
    cons,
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


# ---------------------------------------------------------------- remove

def iseven(x):
    return x % 2 == 0


def test_remove_filters_items_where_predicate_is_true():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_keeps_all_items_when_predicate_always_false():
    assert list(remove(lambda x: False, [1, 2, 3])) == [1, 2, 3]


def test_remove_drops_all_items_when_predicate_always_true():
    assert list(remove(lambda x: True, [1, 2, 3])) == []


# ---------------------------------------------------------- accumulate

def test_accumulate_add_running_sum():
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_running_product():
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value():
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_sequence_with_initial_yields_initial():
    assert list(accumulate(add, [], 1)) == [1]


# ------------------------------------------------------------- groupby

def test_groupby_by_len_function():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_by_predicate_function():
    assert groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7],
        True: [2, 4, 6, 8],
    }


def test_groupby_non_callable_key_indexes_members():
    people = [
        {'name': 'Alice', 'gender': 'F'},
        {'name': 'Bob', 'gender': 'M'},
        {'name': 'Charlie', 'gender': 'M'},
    ]
    assert groupby('gender', people) == {
        'F': [{'gender': 'F', 'name': 'Alice'}],
        'M': [{'gender': 'M', 'name': 'Bob'},
              {'gender': 'M', 'name': 'Charlie'}],
    }


# -------------------------------------------------------- merge_sorted

def test_merge_sorted_merges_two_sorted_lists():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_merges_three_strings():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_with_key_keyword():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


# ----------------------------------------------------------- interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_of_unequal_length():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_is_lazy_with_infinite_sequences():
    result = interleave([itertools.count(), itertools.count(100)])
    assert list(itertools.islice(result, 4)) == [0, 100, 1, 101]


# ----------------------------------------------------------------- unique

def test_unique_tuple_without_duplicates():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_removes_repeated_values_keeping_first_occurrence():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_with_key_function():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


# ------------------------------------------------------- sliding_window

def test_sliding_window_size_two():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


# ------------------------------------------------------ isiterable

def test_isiterable_list_is_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_true():
    assert isiterable('abc') is True


def test_isiterable_int_is_false():
    assert isiterable(5) is False


# ------------------------------------------------------ isdistinct

def test_isdistinct_all_distinct_is_true():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_repeated_value_is_false():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_letter_is_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_distinct_is_true():
    assert isdistinct("World") is True


# ----------------------------------------------------- take / tail / drop

def test_take_first_two_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_tail_last_two_elements():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_drop_after_first_two_elements():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


# ----------------------------------------------------------- take_nth

def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


# ----------------------------------------------- first / second / nth / last

def test_first_returns_first_element():
    assert first('ABC') == 'A'


def test_second_returns_second_element():
    assert second('ABC') == 'B'


def test_nth_returns_element_at_index():
    assert nth(1, 'ABC') == 'B'


def test_last_returns_final_element():
    assert last('ABC') == 'C'


# --------------------------------------------------------------- get

def test_get_single_index():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_single_key_from_dict():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_keys_from_dict():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_missing_key_uses_default():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


# ------------------------------------------------------ concat / concatv

def test_concat_skips_empty_and_joins_in_order():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_infinite_first_sequence_blocks_later_ones():
    result = concat([itertools.count(), [1]])
    assert list(itertools.islice(result, 3)) == [0, 1, 2]


def test_concatv_variadic_lists():
    assert list(concatv([], ["a"], ["b", "c"])) == ['a', 'b', 'c']


# ----------------------------------------------------------- mapcat

def test_mapcat_applies_func_and_concatenates():
    result = mapcat(lambda s: [c.upper() for c in s], [["a", "b"], ["c", "d", "e"]])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


# ------------------------------------------------------ cons / interpose

def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_interpose_places_element_between_items():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


# -------------------------------------------------------- frequencies

def test_frequencies_counts_each_value():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


# ---------------------------------------------------------- reduceby

def test_reduceby_sum_grouped_by_parity():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, add, data) == {False: 9, True: 6}


def test_reduceby_product_grouped_by_parity():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, mul, data) == {False: 15, True: 8}


def test_reduceby_with_constant_init_and_dict_records():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_builds_fresh_container_per_group():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


# ----------------------------------------------------------- iterate

def test_iterate_increment_sequence():
    def inc(x):
        return x + 1

    counter = iterate(inc, 0)
    assert [next(counter) for _ in range(3)] == [0, 1, 2]


def test_iterate_doubling_sequence():
    powers_of_two = iterate(lambda x: x * 2, 1)
    assert [next(powers_of_two) for _ in range(4)] == [1, 2, 4, 8]


# --------------------------------------------------------- partition

def test_partition_drops_incomplete_final_tuple_by_default():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_remainder_when_not_divisible():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_final_tuple_with_pad_value():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


# ----------------------------------------------------- partition_all

def test_partition_all_even_length():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


# ------------------------------------------------------------- pluck

def test_pluck_single_key_from_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


# -------------------------------------------------------------- join

def test_join_full_outer_with_defaults():
    identity = lambda x: x
    result = join(identity, [1, 2, 3], identity, [2, 3, 4],
                  left_default=None, right_default=None)
    assert sorted(result, key=repr) == sorted(
        [(2, 2), (3, 3), (None, 4), (1, None)], key=repr)


def test_join_on_indexed_pairs_gives_expected_city_pairs():
    friends = [('Alice', 'Edith'), ('Alice', 'Zhao'), ('Edith', 'Alice'),
               ('Zhao', 'Alice'), ('Zhao', 'Edith')]
    cities = [('Alice', 'NYC'), ('Alice', 'Chicago'), ('Dan', 'Sydney'),
              ('Edith', 'Paris'), ('Edith', 'Berlin'), ('Zhao', 'Shanghai')]
    result = join(second, friends, first, cities)
    pairs = {(a, d) for ((a, b), (c, d)) in result}
    assert pairs == {
        ('Alice', 'Berlin'), ('Alice', 'Paris'), ('Alice', 'Shanghai'),
        ('Edith', 'Chicago'), ('Edith', 'NYC'),
        ('Zhao', 'Chicago'), ('Zhao', 'NYC'),
        ('Zhao', 'Berlin'), ('Zhao', 'Paris'),
    }


# -------------------------------------------------------------- diff

def test_diff_reports_differing_positions():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_pads_shorter_sequence_with_default():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_with_key_function_compares_keys():
    result = diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower)
    assert list(result) == [('bananas', 'Oranges')]


# -------------------------------------------------------- peek / peekn

def test_peek_returns_first_and_restores_sequence():
    seq = [0, 1, 2, 3, 4]
    head, seq = peek(seq)
    assert head == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_returns_first_n_as_tuple_and_restores_sequence():
    seq = [0, 1, 2, 3, 4]
    head, seq = peekn(2, seq)
    assert head == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


# ------------------------------------------------------ random_sample

SEQ_100 = list(range(100))
SEEDED_SAMPLE = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]


def test_random_sample_integer_seed_is_deterministic():
    assert list(random_sample(0.1, SEQ_100, random_state=2016)) == SEEDED_SAMPLE


def test_random_sample_same_seed_repeats_result():
    first_run = list(random_sample(0.1, SEQ_100, random_state=2016))
    second_run = list(random_sample(0.1, SEQ_100, random_state=2016))
    assert first_run == second_run


def test_random_sample_random_object_matches_integer_seed():
    randobj = Random(2016)
    assert list(random_sample(0.1, SEQ_100, random_state=randobj)) == SEEDED_SAMPLE


# --------------------------------------------------------------- topk

def test_topk_two_largest_values():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')

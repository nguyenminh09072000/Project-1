import itertools
from operator import add, mul
from random import Random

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

def test_remove_removes_items_where_predicate_is_true():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_keeps_all_items_when_predicate_never_true():
    assert list(remove(lambda x: False, [1, 2, 3])) == [1, 2, 3]


def test_remove_removes_all_items_when_predicate_always_true():
    assert list(remove(lambda x: True, [1, 2, 3])) == []


# ---------------------------------------------------------- accumulate

def test_accumulate_add_gives_cumulative_sum():
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_gives_cumulative_product():
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value_prepends_it():
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_sequence_with_initial_yields_initial():
    assert list(accumulate(add, [], 1)) == [1]


# ------------------------------------------------------------- groupby

def test_groupby_callable_key_by_length():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_callable_key_predicate():
    assert groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7],
        True: [2, 4, 6, 8],
    }


def test_groupby_non_callable_key_groups_by_member():
    data = [
        {'name': 'Alice', 'gender': 'F'},
        {'name': 'Bob', 'gender': 'M'},
        {'name': 'Charlie', 'gender': 'M'},
    ]
    assert groupby('gender', data) == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}],
    }


# -------------------------------------------------------- merge_sorted

def test_merge_sorted_two_sorted_lists():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_strings_joined():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_with_key_keyword():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


# ------------------------------------------------------------ interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_of_unequal_length():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_infinite_inner_sequences():
    result = list(take(4, interleave([itertools.count(), itertools.count(10)])))
    assert result == [0, 10, 1, 11]


def test_interleave_returns_iterator():
    result = interleave([[1], [2]])
    assert iter(result) is result or hasattr(result, '__next__')
    assert next(iter(result)) == 1


# ---------------------------------------------------------------- unique

def test_unique_without_duplicates_preserves_items():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_removes_duplicates_keeping_first():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_with_key_function():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


# ----------------------------------------------------- isiterable / isdistinct

def test_isiterable_list_is_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_true():
    assert isiterable('abc') is True


def test_isiterable_int_is_false():
    assert isiterable(5) is False


def test_isdistinct_all_distinct_is_true():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_with_repeat_is_false():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeat_is_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_distinct_is_true():
    assert isdistinct("World") is True


# ------------------------------------------------- take / tail / drop / take_nth

def test_take_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_on_infinite_sequence():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_tail_last_n_elements():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_drop_after_first_n_elements():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


# ------------------------------------------------- first / second / nth / last

def test_first_returns_first_element():
    assert first('ABC') == 'A'


def test_second_returns_second_element():
    assert second('ABC') == 'B'


def test_nth_returns_element_at_zero_based_index():
    assert nth(1, 'ABC') == 'B'
    assert nth(0, 'ABC') == 'A'


def test_last_returns_last_element():
    assert last('ABC') == 'C'


# ---------------------------------------------------------------- get

def test_get_single_index():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_dict_key():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_dict_keys_returns_tuple():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_missing_key_with_default_list():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


def test_get_missing_key_with_default_scalar():
    phonebook = {'Alice': '555-1234'}
    assert get('Dennis', phonebook, 'unknown') == 'unknown'


# ------------------------------------------------- concat / concatv / mapcat

def test_concat_skips_empty_and_joins():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_infinite_sequence_blocks_rest():
    assert list(take(3, concat([itertools.count(), [100]]))) == [0, 1, 2]


def test_concatv_variadic():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_is_empty():
    assert list(concatv()) == []


def test_mapcat_applies_func_and_concatenates():
    result = list(mapcat(lambda s: [c.upper() for c in s],
                         [['a', 'b'], ['c', 'd', 'e']]))
    assert result == ['A', 'B', 'C', 'D', 'E']


# ------------------------------------------------------- cons / interpose

def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_on_infinite_sequence():
    assert list(take(3, cons(0, itertools.count(1)))) == [0, 1, 2]


def test_interpose_between_elements():
    assert list(interpose('a', [1, 2, 3])) == [1, 'a', 2, 'a', 3]


# ---------------------------------------------------------- frequencies

def test_frequencies_counts_each_value():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


# ---------------------------------------------------------- reduceby

def test_reduceby_sum_by_predicate_key():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, add, data) == {False: 9, True: 6}


def test_reduceby_product_by_predicate_key():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, mul, data) == {False: 15, True: 8}


def test_reduceby_with_constant_init_and_member_key():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby('state',
                      lambda acc, x: acc + x['cost'],
                      projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_with_callable_init():
    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, add, data, lambda: 0) == {False: 9, True: 6}


def test_reduceby_with_set_init_and_mutating_binop():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


# ---------------------------------------------------------- iterate

def test_iterate_increment_from_zero():
    def inc(x):
        return x + 1

    assert list(take(3, iterate(inc, 0))) == [0, 1, 2]


def test_iterate_doubling_from_one():
    assert list(take(4, iterate(lambda x: x * 2, 1))) == [1, 2, 4, 8]


def test_iterate_next_yields_x_first():
    counter = iterate(lambda x: x + 1, 5)
    assert next(counter) == 5
    assert next(counter) == 6


# ------------------------------------------------- sliding_window / partition

def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_means():
    mean = lambda seq: float(sum(seq)) / len(seq)
    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


def test_partition_even_division():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_trailing_partial_tuple_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_trailing_partial_tuple():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


# ---------------------------------------------------------- count

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_lazy_iterator():
    assert count(x for x in [1, 2]) == 2


def test_count_empty_sequence_is_zero():
    assert count([]) == 0


# ---------------------------------------------------------- pluck

def test_pluck_single_key_from_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


# ---------------------------------------------------------- join

def test_join_full_outer_with_defaults():
    def identity(x):
        return x

    result = list(join(identity, [1, 2, 3],
                       identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert set(result) == {(2, 2), (3, 3), (None, 4), (1, None)}
    assert len(result) == 4


def test_join_friends_to_cities_pairs():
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
    result = join(second, friends, first, cities)
    pairs = {(a, d) for ((a, b), (c, d)) in result}
    assert pairs == {
        ('Alice', 'Berlin'),
        ('Alice', 'Paris'),
        ('Alice', 'Shanghai'),
        ('Edith', 'Chicago'),
        ('Edith', 'NYC'),
        ('Zhao', 'Chicago'),
        ('Zhao', 'NYC'),
        ('Zhao', 'Berlin'),
        ('Zhao', 'Paris'),
    }


def test_join_by_integer_indices():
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
    result = join(1, friends, 0, cities)
    pairs = {(a, d) for ((a, b), (c, d)) in result}
    assert ('Alice', 'Paris') in pairs
    assert ('Zhao', 'NYC') in pairs
    assert len(pairs) == 9


# ---------------------------------------------------------- diff

def test_diff_differing_items_as_tuples():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_pads_shorter_sequence_with_default():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_with_key_function():
    result = list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
    assert result == [('bananas', 'Oranges')]


# ---------------------------------------------------------- topk

def test_topk_two_largest():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


# ---------------------------------------------------------- peek / peekn

def test_peek_returns_first_and_equivalent_sequence():
    seq = [0, 1, 2, 3, 4]
    head, seq = peek(seq)
    assert head == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_returns_tuple_of_first_n_and_equivalent_sequence():
    seq = [0, 1, 2, 3, 4]
    first_two, seq = peekn(2, seq)
    assert first_two == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


# ---------------------------------------------------------- random_sample

SEEDED_SAMPLE = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]


def test_random_sample_with_integer_seed_is_deterministic():
    seq = list(range(100))
    assert list(random_sample(0.1, seq, random_state=2016)) == SEEDED_SAMPLE


def test_random_sample_same_seed_repeats_result():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_with_random_object_matches_seed():
    seq = list(range(100))
    result = list(random_sample(0.1, seq, random_state=Random(2016)))
    assert result == SEEDED_SAMPLE


def test_random_sample_items_come_from_sequence_without_replacement():
    seq = list(range(100))
    result = list(random_sample(0.5, seq, random_state=2016))
    assert set(result) <= set(seq)
    assert len(result) == len(set(result))

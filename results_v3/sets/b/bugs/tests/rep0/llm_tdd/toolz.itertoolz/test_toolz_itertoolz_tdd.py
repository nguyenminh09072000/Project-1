"""Documentation-driven tests for toolz.itertoolz.

Expected values are taken from the public docstring examples. The
documentation does not state any exception behaviour, so no error cases
are asserted.
"""
from functools import reduce
from itertools import count, islice
from operator import add, mul
from random import Random

from toolz.itertoolz import (
    accumulate,
    cons,
    concat,
    concatv,
    count as count_items,
    diff,
    drop,
    first,
    frequencies,
    get,
    groupby,
    interleave,
    interpose,
    interpose as _interpose_alias,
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

def test_remove_drops_items_matching_predicate():
    def iseven(x):
        return x % 2 == 0

    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_sequence_gives_empty():
    assert list(remove(lambda x: True, [])) == []


def test_remove_predicate_never_true_keeps_all():
    assert list(remove(lambda x: False, [5, 6, 7])) == [5, 6, 7]


# ------------------------------------------------------------- accumulate

def test_accumulate_add_running_sum():
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_running_product():
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value_first_element_is_initial():
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_sequence_with_initial_yields_initial():
    assert list(accumulate(add, [], 1)) == [1]


def test_accumulate_empty_sequence_without_initial_yields_nothing():
    assert list(accumulate(add, [])) == []


# ---------------------------------------------------------------- groupby

def test_groupby_callable_key_length():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_callable_key_boolean_predicate():
    def iseven(x):
        return x % 2 == 0

    assert groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7],
        True: [2, 4, 6, 8],
    }


def test_groupby_non_callable_key_groups_by_member():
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


# ------------------------------------------------------------ merge_sorted

def test_merge_sorted_two_sorted_lists():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_strings_joined():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_with_key_keyword():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_single_sequence_unchanged():
    assert list(merge_sorted([1, 2, 3])) == [1, 2, 3]


# -------------------------------------------------------------- interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_uneven_strings():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_infinite_inner_sequences():
    result = list(islice(interleave([count(0), count(10)]), 4))
    assert result == [0, 10, 1, 11]


def test_interleave_returns_iterator():
    it = interleave([[1], [2]])
    assert next(it) == 1
    assert next(it) == 2


# ------------------------------------------------------------------ unique

def test_unique_without_duplicates_keeps_order():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_removes_duplicates_keeping_first_occurrence():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_with_key_function():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


# -------------------------------------------------------------- isiterable

def test_isiterable_list_is_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_true():
    assert isiterable('abc') is True


def test_isiterable_int_is_false():
    assert isiterable(5) is False


# -------------------------------------------------------------- isdistinct

def test_isdistinct_all_distinct_true():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_repeated_value_false():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeat_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_distinct_true():
    assert isdistinct("World") is True


# ------------------------------------------------------- take / tail / drop

def test_take_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_tail_last_n_elements():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_drop_skips_first_n_elements():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


# ------------------------------------------------------ first/second/nth/last

def test_first_returns_first_element():
    assert first('ABC') == 'A'


def test_second_returns_second_element():
    assert second('ABC') == 'B'


def test_nth_returns_element_at_index():
    assert nth(1, 'ABC') == 'B'


def test_last_returns_last_element():
    assert last('ABC') == 'C'


# --------------------------------------------------------------------- get

def test_get_single_index_on_string():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_key_on_dict():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_keys_on_dict_returns_tuple():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_list_with_missing_key_uses_default():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


# ------------------------------------------------------------ concat/concatv

def test_concat_skips_empty_and_joins_in_order():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_infinite_sequence_blocks_following_ones():
    result = list(islice(concat([count(0), [99]]), 3))
    assert result == [0, 1, 2]


def test_concatv_variadic_arguments():
    assert list(concatv([], ["a"], ["b", "c"])) == ['a', 'b', 'c']


# ---------------------------------------------------------------- mapcat

def test_mapcat_applies_func_and_concatenates():
    result = list(mapcat(lambda s: [c.upper() for c in s],
                         [["a", "b"], ["c", "d", "e"]]))
    assert result == ['A', 'B', 'C', 'D', 'E']


# ------------------------------------------------------------- cons/interpose

def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_on_infinite_sequence():
    assert list(islice(cons(0, count(1)), 3)) == [0, 1, 2]


def test_interpose_inserts_between_elements():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_no_insertion():
    assert list(interpose("a", [1])) == [1]


# ------------------------------------------------------------- frequencies

def test_frequencies_counts_each_value():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


# --------------------------------------------------------------- reduceby

def test_reduceby_sum_by_parity():
    def iseven(x):
        return x % 2 == 0

    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, add, data) == {False: 9, True: 6}


def test_reduceby_product_by_parity():
    def iseven(x):
        return x % 2 == 0

    data = [1, 2, 3, 4, 5]
    assert reduceby(iseven, mul, data) == {False: 15, True: 8}


def test_reduceby_with_constant_init_on_dicts():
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


def test_reduceby_with_callable_init_builds_sets():
    def iseven(x):
        return x % 2 == 0

    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_callable_init_lambda_counts_items():
    def iseven(x):
        return x % 2 == 0

    result = reduceby(iseven, lambda acc, x: acc + 1, [1, 2, 3, 4, 5], lambda: 0)
    assert result == {False: 3, True: 2}


# ---------------------------------------------------------------- iterate

def test_iterate_increments_from_zero():
    def inc(x):
        return x + 1

    assert list(islice(iterate(inc, 0), 3)) == [0, 1, 2]


def test_iterate_doubles_from_one():
    def double(x):
        return x * 2

    assert list(islice(iterate(double, 1), 4)) == [1, 2, 4, 8]


# ---------------------------------------------------------- sliding_window

def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_moving_mean():
    def mean(seq):
        return float(sum(seq)) / len(seq)

    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


# --------------------------------------------------------------- partition

def test_partition_even_length():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_final_tuple_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_final_tuple_with_pad_value():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


# ----------------------------------------------------------- partition_all

def test_partition_all_even_length():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


# ------------------------------------------------------------------- count

def test_count_empty_is_zero():
    assert count_items([]) == 0


def test_count_string_counts_characters():
    assert count_items('abc') == 3


def test_count_iterator_counts_lazily_consumed_items():
    assert count_items(iter([1, 2])) == 2


# ------------------------------------------------------------------- pluck

def test_pluck_single_key_from_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


# -------------------------------------------------------------------- join

def test_join_inner_join_cities_of_friends():
    friends = [('Alice', 'Edith'), ('Alice', 'Zhao'), ('Edith', 'Alice'),
               ('Zhao', 'Alice'), ('Zhao', 'Edith')]
    cities = [('Alice', 'NYC'), ('Alice', 'Chicago'), ('Dan', 'Sydney'),
              ('Edith', 'Paris'), ('Edith', 'Berlin'), ('Zhao', 'Shanghai')]

    result = join(second, friends, first, cities)
    pairs = {(person[0], city[1]) for person, city in result}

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


def test_join_with_integer_indices_matches_callable_keys():
    friends = [('Alice', 'Edith'), ('Alice', 'Zhao'), ('Edith', 'Alice'),
               ('Zhao', 'Alice'), ('Zhao', 'Edith')]
    cities = [('Alice', 'NYC'), ('Alice', 'Chicago'), ('Dan', 'Sydney'),
              ('Edith', 'Paris'), ('Edith', 'Berlin'), ('Zhao', 'Shanghai')]

    by_callable = join(second, friends, first, cities)
    by_index = join(1, friends, 0, cities)

    assert set(by_index) == set(by_callable)


def test_join_full_outer_with_defaults():
    def identity(x):
        return x

    result = list(join(identity, [1, 2, 3],
                       identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert set(result) == {(2, 2), (3, 3), (None, 4), (1, None)}
    assert len(result) == 4


# -------------------------------------------------------------------- diff

def test_diff_reports_differing_positions():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_pads_shorter_sequence_with_default():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_with_key_function_ignores_case():
    result = list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
    assert result == [('bananas', 'Oranges')]


# -------------------------------------------------------------------- topk

def test_topk_two_largest_in_descending_order():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


# -------------------------------------------------------------------- peek

def test_peek_returns_first_and_restores_sequence():
    seq = [0, 1, 2, 3, 4]
    head, rest = peek(seq)
    assert head == 0
    assert list(rest) == [0, 1, 2, 3, 4]


def test_peekn_returns_first_n_and_restores_sequence():
    seq = [0, 1, 2, 3, 4]
    first_two, rest = peekn(2, seq)
    assert first_two == (0, 1)
    assert list(rest) == [0, 1, 2, 3, 4]


# ----------------------------------------------------------- random_sample

def test_random_sample_seeded_is_deterministic():
    seq = list(range(100))
    expected = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_accepts_random_object():
    seq = list(range(100))
    expected = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
    assert list(random_sample(0.1, seq, random_state=Random(2016))) == expected


def test_random_sample_result_is_subset_of_input():
    seq = list(range(100))
    result = list(random_sample(0.1, seq, random_state=2016))
    assert set(result) <= set(seq)

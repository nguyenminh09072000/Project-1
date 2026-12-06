import itertools
from operator import add, mul

import pytest

from toolz.itertoolz import (
    accumulate,
    diff,
    drop,
    frequencies,
    interpose,
    isdistinct,
    isiterable,
    iterate,
    partition,
    partition_all,
    peek,
    peekn,
    remove,
    second,
    take,
    take_nth,
    concatv,
)


# remove

def test_remove_filters_items_where_predicate_is_true():
    def iseven(x):
        return x % 2 == 0

    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_predicate_never_true_returns_all_items():
    assert list(remove(lambda x: False, [1, 2, 3])) == [1, 2, 3]


def test_remove_predicate_always_true_returns_nothing():
    assert list(remove(lambda x: True, [1, 2, 3])) == []


# accumulate

def test_accumulate_add_produces_running_sum():
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_produces_running_product():
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_prepends_initial_value():
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_sequence_with_initial_yields_initial():
    assert list(accumulate(add, [], 1)) == [1]


# isiterable

def test_isiterable_list_is_iterable():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_iterable():
    assert isiterable('abc') is True


def test_isiterable_int_is_not_iterable():
    assert isiterable(5) is False


# isdistinct

def test_isdistinct_all_distinct_values_returns_true():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_repeated_value_returns_false():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_letter_returns_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_with_all_distinct_letters_returns_true():
    assert isdistinct("World") is True


# take

def test_take_returns_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


# drop

def test_drop_returns_sequence_after_first_n_elements():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


# take_nth

def test_take_nth_returns_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


# second

def test_second_returns_second_element():
    assert second('ABC') == 'B'


# interpose

def test_interpose_inserts_element_between_items():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


# concatv

def test_concatv_concatenates_variadic_sequences():
    assert list(concatv([], ["a"], ["b", "c"])) == ['a', 'b', 'c']


# frequencies

def test_frequencies_counts_occurrences_of_each_value():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


# iterate

def test_iterate_yields_x_then_repeated_applications():
    def inc(x):
        return x + 1

    counter = iterate(inc, 0)
    assert next(counter) == 0
    assert next(counter) == 1
    assert next(counter) == 2


def test_iterate_doubling_yields_powers_of_two():
    def double(x):
        return x * 2

    powers = iterate(double, 1)
    assert [next(powers) for _ in range(4)] == [1, 2, 4, 8]


# partition

def test_partition_drops_incomplete_final_tuple_without_pad():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_final_tuple_when_pad_given():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [
        (1, 2),
        (3, 4),
        (5, None),
    ]


# partition_all

def test_partition_all_even_length_gives_full_tuples():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_shorter_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


# diff

def test_diff_returns_items_that_differ():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_pads_shorter_sequence_with_default():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [
        (3, 10),
        (None, 100),
    ]


def test_diff_key_function_is_used_for_comparison():
    assert list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower)) == [
        ('bananas', 'Oranges')
    ]


# peek

def test_peek_returns_first_element_and_equivalent_iterable():
    seq = [0, 1, 2, 3, 4]
    first, seq = peek(seq)
    assert first == 0
    assert list(seq) == [0, 1, 2, 3, 4]


# peekn

def test_peekn_returns_first_n_elements_as_tuple():
    seq = [0, 1, 2, 3, 4]
    first_two, seq = peekn(2, seq)
    assert first_two == (0, 1)


def test_peekn_returned_iterable_still_contains_all_elements():
    seq = [0, 1, 2, 3, 4]
    _, seq = peekn(2, seq)
    assert list(seq) == [0, 1, 2, 3, 4]

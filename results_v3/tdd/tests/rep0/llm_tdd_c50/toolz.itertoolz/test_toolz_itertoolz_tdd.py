"""Tests for toolz.itertoolz, derived from the public API documentation.

Only functions whose docstring clearly describes the function they are attached to
are tested. Several docstrings in the supplied documentation appear shifted relative
to their function names (for example, the docstring under ``groupby`` describes
``concat``), so those functions are skipped rather than guessed at.
"""
import pytest

from toolz.itertoolz import (
    accumulate,
    concatv,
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
    reduceby,
    remove,
    second,
    take,
    take_nth,
)


def iseven(x):
    return x % 2 == 0


# ---------------------------------------------------------------- remove

def test_remove_filters_items_where_predicate_is_true():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_sequence_gives_empty_result():
    assert list(remove(iseven, [])) == []


def test_remove_predicate_never_true_keeps_all_items():
    assert list(remove(lambda x: False, [1, 2, 3])) == [1, 2, 3]


def test_remove_predicate_always_true_gives_empty_result():
    assert list(remove(lambda x: True, [1, 2, 3])) == []


# ---------------------------------------------------------------- accumulate

def test_accumulate_with_add_gives_running_sum():
    from operator import add
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_with_mul_gives_running_product():
    from operator import mul
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value_prepends_it():
    from operator import add
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_sequence_with_initial_yields_initial():
    from operator import add
    assert list(accumulate(add, [], 1)) == [1]


# ---------------------------------------------------------------- take / drop / take_nth / second

def test_take_returns_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_drop_returns_sequence_after_first_n_elements():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_take_nth_returns_every_nth_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_second_returns_second_element():
    assert second("ABC") == "B"


# ---------------------------------------------------------------- concatv / interpose

def test_concatv_joins_sequences_in_order():
    assert list(concatv([], ["a"], ["b", "c"])) == ["a", "b", "c"]


def test_interpose_places_element_between_items():
    assert list(interpose("a", [1, 2, 3])) == [1, "a", 2, "a", 3]


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_occurrences_of_each_value():
    result = frequencies(["cat", "cat", "ox", "pig", "pig", "cat"])
    assert result == {"cat": 3, "ox": 1, "pig": 2}


# ---------------------------------------------------------------- reduceby

def test_reduceby_add_sums_per_key():
    from operator import add
    data = [1, 2, 3, 4, 5]
    assert reduceby(lambda x: x % 2 == 0, add, data) == {False: 9, True: 6}


def test_reduceby_mul_multiplies_per_key():
    from operator import mul
    data = [1, 2, 3, 4, 5]
    assert reduceby(lambda x: x % 2 == 0, mul, data) == {False: 15, True: 8}


def test_reduceby_init_callable_creates_fresh_accumulator_per_group():
    def set_add(s, i):
        s.add(i)
        return s

    data = [1, 2, 3, 4, 1, 2, 3]
    result = reduceby(lambda x: x % 2 == 0, set_add, data, set)
    assert result == {True: {2, 4}, False: {1, 3}}


# ---------------------------------------------------------------- iterate

def test_iterate_yields_repeated_applications_of_function():
    def inc(x):
        return x + 1

    counter = iterate(inc, 0)
    assert [next(counter) for _ in range(3)] == [0, 1, 2]


def test_iterate_doubling_yields_powers_of_two():
    powers = iterate(lambda x: x * 2, 1)
    assert [next(powers) for _ in range(4)] == [1, 2, 4, 8]


# ---------------------------------------------------------------- partition / partition_all

def test_partition_drops_incomplete_final_tuple_by_default():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_final_tuple_when_pad_given():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [
        (1, 2),
        (3, 4),
        (5, None),
    ]


def test_partition_all_even_length_gives_full_tuples():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_shorter_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


# ---------------------------------------------------------------- diff

def test_diff_returns_differing_pairs():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_pads_shorter_sequence_with_default():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [
        (3, 10),
        (None, 100),
    ]


def test_diff_uses_key_for_comparison():
    result = list(diff(["apples", "bananas"], ["Apples", "Oranges"], key=str.lower))
    assert result == [("bananas", "Oranges")]


# ---------------------------------------------------------------- peek / peekn

def test_peek_returns_first_element_and_equivalent_sequence():
    seq = [0, 1, 2, 3, 4]
    first, seq = peek(seq)
    assert first == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_returns_first_n_elements_as_tuple_and_equivalent_sequence():
    seq = [0, 1, 2, 3, 4]
    first_two, seq = peekn(2, seq)
    assert first_two == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


# ---------------------------------------------------------------- isiterable / isdistinct

def test_isiterable_true_for_list():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_true_for_string():
    assert isiterable("abc") is True


def test_isiterable_false_for_integer():
    assert isiterable(5) is False


def test_isdistinct_true_when_all_values_unique():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_false_when_value_repeats():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_character_is_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_with_no_repeats_is_true():
    assert isdistinct("World") is True

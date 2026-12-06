import itertools
import operator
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
    no_pad,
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
    take,
    take_nth,
    tail,
    topk,
    unique,
)


class ScriptedRandom:
    """Deterministic stand-in for a random-state object."""

    def __init__(self, values):
        self.values = list(values)
        self.calls = 0

    def random(self):
        self.calls += 1
        return self.values.pop(0)


class HasLen:
    def __len__(self):
        return 7


class IterOnly:
    def __iter__(self):
        return iter([1, 2])


class OldStyleSeq:
    def __getitem__(self, i):
        if i < 2:
            return i
        raise IndexError(i)


def identity(x):
    return x


# ---------------------------------------------------------------- remove

def test_remove_filters_out_matching_items():
    assert list(remove(lambda x: x % 2 == 0, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_returns_empty():
    assert list(remove(lambda x: True, [])) == []


def test_remove_keeps_everything_when_predicate_always_false():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


# ------------------------------------------------------------- accumulate

def test_accumulate_running_sum():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_running_product():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_positional_initial_yields_initial_first():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_with_keyword_initial():
    assert list(accumulate(operator.add, [1, 2], initial=10)) == [10, 11, 13]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_empty_with_initial_yields_only_initial():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_single_element_yields_that_element():
    assert list(accumulate(operator.add, [7])) == [7]


def test_accumulate_none_initial_is_treated_as_a_value():
    result = list(accumulate(lambda a, b: (a, b), [1, 2], None))
    assert result == [None, (None, 1), ((None, 1), 2)]


def test_accumulate_passes_(accumulated, element)_order():
    assert list(accumulate(lambda a, b: (a, b), [1, 2, 3])) == [
        1, (1, 2), ((1, 2), 3)]


def test_accumulate_works_on_infinite_input_lazily():
    assert list(itertools.islice(accumulate(operator.add, itertools.count(1)), 4)) == [1, 3, 6, 10]


def test_accumulate_propagates_binop_exception():
    with pytest.raises(ZeroDivisionError):
        list(accumulate(operator.floordiv, [8, 0]))


# ---------------------------------------------------------------- groupby

def test_groupby_by_callable_len():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_by_predicate_keys_are_bools():
    result = groupby(lambda x: x % 2 == 0, [1, 2, 3, 4, 5, 6, 7, 8])
    assert result == {False: [1, 3, 5, 7], True: [2, 4, 6, 8]}


def test_groupby_non_callable_key_indexes_members():
    people = [{'name': 'Alice', 'gender': 'F'},
              {'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}]
    assert groupby('gender', people) == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}],
    }


def test_groupby_single_item_list_key_yields_tuple_keys():
    result = groupby([0], [(1, 'a'), (1, 'b'), (2, 'c')])
    assert result == {(1,): [(1, 'a'), (1, 'b')], (2,): [(2, 'c')]}


def test_groupby_multi_item_list_key_yields_tuple_keys():
    rows = [{'x': 1, 'y': 2}, {'x': 1, 'y': 2}, {'x': 0, 'y': 9}]
    result = groupby(['x', 'y'], rows)
    assert result == {(1, 2): [rows[0], rows[1]], (0, 9): [rows[2]]}


def test_groupby_empty_list_key_groups_everything_under_empty_tuple():
    assert groupby([], [1, 2]) == {(): [1, 2]}


def test_groupby_empty_sequence_returns_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_returns_plain_dict_with_list_values():
    result = groupby(len, ['a', 'bb'])
    assert type(result) is dict
    assert type(result[1]) is list


def test_groupby_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        groupby(lambda x: [x], [1])


# ------------------------------------------------------------ merge_sorted

def test_merge_sorted_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_is_passed_through_unsorted():
    assert list(merge_sorted([3, 1, 2])) == [3, 1, 2]


def test_merge_sorted_single_sequence_ignores_key():
    assert list(merge_sorted([3, 1, 2], key=lambda x: x)) == [3, 1, 2]


def test_merge_sorted_single_iterator_returns_same_iterator():
    it = iter([1, 2])
    assert merge_sorted(it) is it


def test_merge_sorted_two_sequences():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_strings_doctest_case():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_three_sequences_use_recursive_split():
    assert list(merge_sorted([1, 4, 7], [2, 5, 8], [3, 6, 9])) == list(range(1, 10))


def test_merge_sorted_four_sequences_use_recursive_split_on_left():
    assert list(merge_sorted([1, 5], [2, 6], [3, 7], [4, 8])) == list(range(1, 9))


def test_merge_sorted_first_sequence_empty():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_second_sequence_empty():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_both_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_uneven_lengths_tail_is_kept():
    assert list(merge_sorted([1, 2, 3, 10], [4])) == [1, 2, 3, 4, 10]


def test_merge_sorted_first_sequence_larger_head_first():
    assert list(merge_sorted([4, 5], [1, 2, 3])) == [1, 2, 3, 4, 5]


def test_merge_sorted_with_key_doctest_case_keeps_tie_order():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_with_key_two_sequences_descending_key():
    assert list(merge_sorted([4, 1], [3, 2], key=lambda x: -x)) == [4, 3, 2, 1]


def test_merge_sorted_with_key_three_sequences_descending_key():
    result = list(merge_sorted([9, 3], [8, 2], [7, 1], key=lambda x: -x))
    assert result == [9, 8, 7, 3, 2, 1]


def test_merge_sorted_with_key_empty_first_sequence():
    assert list(merge_sorted([], [1], key=abs)) == [1]


def test_merge_sorted_with_key_both_empty():
    assert list(merge_sorted([], [], key=abs)) == []


def test_merge_sorted_is_lazy_over_infinite_inputs():
    result = itertools.islice(
        merge_sorted(itertools.count(0, 2), itertools.count(1, 2)), 5)
    assert list(result) == [0, 1, 2, 3, 4]


def test_merge_sorted_key_none_explicit_uses_plain_comparison():
    assert list(merge_sorted([1, 4], [2, 3], key=None)) == [1, 2, 3, 4]


# --------------------------------------------------------------- interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_uneven_strings_doctest_case():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_three_uneven_lists():
    assert list(interleave([[1, 2], [3], [5, 6, 7]])) == [1, 3, 5, 2, 6, 7]


def test_interleave_empty_outer_sequence_is_empty():
    assert list(interleave([])) == []


def test_interleave_single_sequence_is_returned_in_order():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_skips_empty_inner_sequence():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_accepts_iterators():
    assert list(interleave([iter('ab'), iter('cd')])) == ['a', 'c', 'b', 'd']


def test_interleave_infinite_sequences_are_lazy():
    result = itertools.islice(
        interleave([itertools.count(0), itertools.count(100)]), 4)
    assert list(result) == [0, 100, 1, 101]


# ------------------------------------------------------------------- unique

def test_unique_without_repeats_keeps_all():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_removes_repeats_keeping_first_occurrence():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_with_key_doctest_case():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_empty_input():
    assert list(unique([])) == []


def test_unique_explicit_none_key_same_as_default():
    assert list(unique([1, 1, 2], key=None)) == [1, 2]


def test_unique_key_returning_none_for_all_yields_first_only():
    assert list(unique([1, 2, 3], key=lambda x: None)) == [1]


def test_unique_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_is_lazy_over_infinite_input():
    assert list(itertools.islice(unique(itertools.cycle([1, 2])), 2)) == [1, 2]


# -------------------------------------------------------------- isiterable

@pytest.mark.parametrize('value', [[1, 2, 3], 'abc', (1,), {'a': 1}, range(3),
                                   iter([]), (x for x in []), OldStyleSeq()])
def test_isiterable_true_for_iterables(value):
    assert isiterable(value) is True


@pytest.mark.parametrize('value', [5, None, object(), 3.5])
def test_isiterable_false_for_non_iterables(value):
    assert isiterable(value) is False


# -------------------------------------------------------------- isdistinct

def test_isdistinct_all_distinct_list():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_list_with_repeat():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeat_letter():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_unique():
    assert isdistinct("World") is True


def test_isdistinct_empty_list_is_distinct():
    assert isdistinct([]) is True


def test_isdistinct_iterator_all_distinct():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_with_repeat():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_generator_with_repeat():
    assert isdistinct(x for x in [1, 1]) is False


def test_isdistinct_set_uses_length_path():
    assert isdistinct({1, 2}) is True


def test_isdistinct_range_uses_length_path():
    assert isdistinct(range(3)) is True


def test_isdistinct_unhashable_sequence_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct([[1], [2]])


def test_isdistinct_unhashable_iterator_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct(iter([[1]]))


def test_isdistinct_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct(5)


# ----------------------------------------------------- take / drop / take_nth

def test_take_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_is_empty():
    assert list(take(0, [1, 2])) == []


def test_take_more_than_length_returns_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_negative_raises_value_error_immediately():
    with pytest.raises(ValueError):
        take(-1, [1])


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_drop_skips_first_n_items():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_is_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_negative_raises_value_error_immediately():
    with pytest.raises(ValueError):
        drop(-1, [1])


def test_rest_is_drop_one():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_take_nth_every_second_item_doctest_case():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_everything():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_over_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_zero_step_raises_value_error():
    with pytest.raises(ValueError):
        take_nth(0, [1, 2])


def test_take_nth_negative_step_raises_value_error():
    with pytest.raises(ValueError):
        take_nth(-1, [1, 2])


# -------------------------------------------------------------- tail

def test_tail_list_doctest_case():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_tuple_returns_tuple_slice():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_string_returns_string_slice():
    assert tail(2, 'abcd') == 'cd'


def test_tail_iterator_uses_deque_fallback():
    assert tail(2, iter([1, 2, 3, 4])) == (3, 4)


def test_tail_generator_uses_deque_fallback():
    assert tail(2, (x for x in range(5))) == (3, 4)


def test_tail_zero_on_list_returns_whole_list_quirk():
    assert tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_zero_on_iterator_returns_empty_tuple():
    assert tail(0, iter([1, 2, 3])) == ()


def test_tail_n_larger_than_length_returns_all():
    assert tail(10, [1, 2]) == [1, 2]


def test_tail_negative_n_on_list_quirk():
    assert tail(-1, [1, 2, 3]) == [2, 3]


def test_tail_dict_uses_fallback_keys():
    assert tail(1, {'a': 1, 'b': 2}) == ('b',)


# -------------------------------------------------------- first / second

def test_first_string():
    assert first('ABC') == 'A'


def test_first_single_element_list():
    assert first([5]) == 5


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_first_on_dict_returns_first_key():
    assert first({'a': 1, 'b': 2}) == 'a'


def test_second_string_doctest_case():
    assert second('ABC') == 'B'


def test_second_iterator():
    assert second(iter([1, 2, 3])) == 2


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([])


# ------------------------------------------------------------------ nth

def test_nth_string_doctest_case():
    assert nth(1, 'ABC') == 'B'


def test_nth_zero_on_list():
    assert nth(0, [1, 2]) == 1


def test_nth_negative_index_on_tuple():
    assert nth(-1, (1, 2, 3)) == 3


def test_nth_out_of_range_on_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_range_uses_sequence_indexing():
    assert nth(3, range(10)) == 3


def test_nth_iterator_uses_islice():
    assert nth(2, iter([1, 2, 3, 4])) == 3


def test_nth_iterator_zero_index():
    assert nth(0, iter([9])) == 9


def test_nth_iterator_out_of_range_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(3, iter([1, 2]))


def test_nth_negative_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        nth(-1, iter([1, 2]))


def test_nth_dict_uses_insertion_order_of_keys():
    assert nth(1, {'a': 1, 'b': 2}) == 'b'


def test_nth_set_single_element():
    assert nth(0, {42}) == 42


# ------------------------------------------------------------------ last

def test_last_string_doctest_case():
    assert last('ABC') == 'C'


def test_last_list():
    assert last([1, 2, 3]) == 3


def test_last_iterator_uses_tail_fallback():
    assert last(iter([1, 2, 3])) == 3


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


def test_last_dict_returns_last_key():
    assert last({'a': 1, 'b': 2}) == 'b'


# ------------------------------------------------------------------- get

def test_get_integer_index_on_string():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_dict_key():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_dict_keys_returns_tuple():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_list_with_missing_key_and_default():
    phonebook = {'Alice': '555-1234'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


def test_get_missing_dict_key_raises_key_error():
    with pytest.raises(KeyError):
        get('Dennis', {'Alice': 1})


def test_get_missing_dict_key_with_default_returns_default():
    assert get('Dennis', {'Alice': 1}, None) is None


def test_get_index_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        get(5, [1, 2])


def test_get_index_out_of_range_with_default_returns_default():
    assert get(5, [1, 2], 0) == 0


def test_get_empty_index_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_single_index_list_returns_one_tuple():
    assert get([0], 'ABC') == ('A',)


def test_get_single_index_list_with_default():
    assert get([0], 'ABC', None) == ('A',)


def test_get_empty_index_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', None) == ()


def test_get_list_with_default_fills_missing_positions():
    assert get([0, 5], [1, 2], 'x') == (1, 'x')


def test_get_list_without_default_missing_index_raises_index_error():
    with pytest.raises(IndexError):
        get([0, 5], [1, 2])


def test_get_single_missing_key_list_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['Dennis'], {'Alice': 1})


def test_get_single_present_key_list_without_default():
    assert get(['Alice'], {'Alice': 1}) == (1,)


def test_get_string_index_on_list_raises_type_error():
    with pytest.raises(TypeError):
        get('a', [1])


def test_get_string_index_on_list_with_default_returns_default():
    assert get('a', [1], 'd') == 'd'


def test_get_tuple_index_raises_type_error_without_default():
    with pytest.raises(TypeError):
        get((0,), 'ABC')


def test_get_none_index_raises_type_error_without_default():
    with pytest.raises(TypeError):
        get(None, [1, 2])


def test_get_empty_list_index_on_list_with_default():
    assert get([], [1, 2], 'z') == ()


# ---------------------------------------------------------- concat family

def test_concat_skips_empty_inner_sequences():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_no_sequences_is_empty():
    assert list(concat([])) == []


def test_concat_mixed_container_types():
    assert list(concat(([1], (2,), 'ab'))) == [1, 2, 'a', 'b']


def test_concat_infinite_first_blocks_rest():
    result = itertools.islice(concat([[1], itertools.count(5)]), 4)
    assert list(result) == [1, 5, 6, 7]


def test_concatv_doctest_case():
    assert list(concatv([], ["a"], ["b", "c"])) == ['a', 'b', 'c']


def test_concatv_no_arguments_is_empty():
    assert list(concatv()) == []


def test_mapcat_doctest_case():
    result = mapcat(lambda s: [c.upper() for c in s],
                    [["a", "b"], ["c", "d", "e"]])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_empty_outer_sequence():
    assert list(mapcat(lambda x: [x], [])) == []


def test_mapcat_identity_flattens_one_level():
    assert list(mapcat(lambda x: x, [[1], [2]])) == [1, 2]


# -------------------------------------------------------- cons / interpose

def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty():
    assert list(cons(0, [])) == [0]


def test_cons_onto_infinite_sequence_is_lazy():
    assert list(itertools.islice(cons(None, itertools.count(1)), 3)) == [None, 1, 2]


def test_interpose_doctest_case():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose('a', [1])) == [1]


def test_interpose_empty_sequence_raises_stop_iteration_eagerly():
    with pytest.raises(StopIteration):
        interpose('x', [])


def test_interpose_infinite_sequence_is_lazy():
    result = itertools.islice(interpose(0, itertools.count(1)), 5)
    assert list(result) == [1, 0, 2, 0, 3]


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_values():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_is_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_returns_plain_dict():
    assert type(frequencies('aab')) is dict


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_accepts_generator():
    assert frequencies(x for x in [1, 1, 2]) == {1: 2, 2: 1}


def test_frequencies_unhashable_raises_type_error():
    with pytest.raises(TypeError):
        frequencies([[1]])


# ------------------------------------------------------------------- reduceby

def test_reduceby_without_init_sums_groups_doctest_case():
    iseven = lambda x: x % 2 == 0
    assert reduceby(iseven, operator.add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_without_init_product_groups():
    iseven = lambda x: x % 2 == 0
    assert reduceby(iseven, operator.mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_without_init_first_item_is_not_passed_to_binop():
    result = reduceby(lambda x: 0, lambda a, b: (a, b), [1, 2, 3])
    assert result == {0: ((1, 2), 3)}


def test_reduceby_with_constant_init_and_string_key():
    projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},
                {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
                {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
                {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_creates_fresh_container_per_group():
    def set_add(s, i):
        s.add(i)
        return s

    iseven = lambda x: x % 2 == 0
    result = reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_constant_list_init_with_non_mutating_binop():
    result = reduceby(lambda x: x % 2, lambda acc, x: acc + [x], [1, 2, 3], [])
    assert result == {1: [1, 3], 0: [2]}


def test_reduceby_list_key_produces_tuple_keys():
    result = reduceby([0], lambda acc, x: acc + x[1],
                      [(1, 2), (1, 3), (2, 5)], 0)
    assert result == {(1,): 5, (2,): 5}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert reduceby(lambda x: x, operator.add, []) == {}


def test_reduceby_empty_sequence_with_init_returns_empty_dict():
    assert reduceby(lambda x: x, operator.add, [], 0) == {}


def test_reduceby_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        reduceby(lambda x: [x], operator.add, [1], 0)


# ------------------------------------------------------------------- iterate

def test_iterate_yields_repeated_increments():
    def inc(x):
        return x + 1
    assert list(itertools.islice(iterate(inc, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    double = lambda x: x * 2
    assert list(itertools.islice(iterate(double, 1), 4)) == [1, 2, 4, 8]


def test_iterate_does_not_call_func_before_first_yield():
    calls = []

    def f(x):
        calls.append(x)
        return x + 1

    it = iterate(f, 0)
    assert next(it) == 0
    assert calls == []
    assert next(it) == 1
    assert calls == [0]


# -------------------------------------------------------------- sliding_window

def test_sliding_window_pairs_doctest_case():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_triples_over_range():
    assert list(sliding_window(3, range(5))) == [(0, 1, 2), (1, 2, 3), (2, 3, 4)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_size_zero_is_empty():
    assert list(sliding_window(0, [1, 2, 3])) == []


def test_sliding_window_negative_size_raises_value_error():
    with pytest.raises(ValueError):
        sliding_window(-1, [1])


def test_sliding_window_sequence_shorter_than_window_is_empty():
    assert list(sliding_window(3, [1, 2])) == []


def test_sliding_window_empty_input_is_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_accepts_tuple_input():
    assert list(sliding_window(2, (1, 2, 3))) == [(1, 2), (2, 3)]


def test_sliding_window_infinite_input_is_lazy():
    result = itertools.islice(sliding_window(2, itertools.count()), 3)
    assert list(result) == [(0, 1), (1, 2), (2, 3)]


# ------------------------------------------------------------------- partition

def test_partition_pairs_doctest_case():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_final_tuple_by_default():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_explicit_none_pad_fills_final_tuple():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_explicit_no_pad_sentinel_drops_remainder():
    assert list(partition(2, [1, 2, 3], pad=no_pad)) == [(1, 2)]


def test_partition_numeric_pad_value():
    assert list(partition(2, [1, 2, 3], pad=0)) == [(1, 2), (3, 0)]


def test_partition_size_three_with_pad():
    assert list(partition(3, [1, 2, 3, 4, 5, 6, 7], pad=0)) == [
        (1, 2, 3), (4, 5, 6), (7, 0, 0)]


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_empty_input():
    assert list(partition(3, [])) == []


def test_partition_empty_input_with_pad():
    assert list(partition(2, [], pad=0)) == []


def test_partition_size_zero_is_empty():
    assert list(partition(0, [1, 2])) == []


def test_partition_negative_size_is_empty():
    assert list(partition(-1, [1, 2])) == []


def test_partition_accepts_iterator():
    assert list(partition(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


# ----------------------------------------------------------------- partition_all

def test_partition_all_exact_multiple():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple_doctest_case():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_short_tail_with_len_fast_path():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7])) == [
        (1, 2, 3), (4, 5, 6), (7,)]


def test_partition_all_size_one():
    assert list(partition_all(1, [1, 2])) == [(1,), (2,)]


def test_partition_all_single_element_with_size_three_list():
    assert list(partition_all(3, [1])) == [(1,)]


def test_partition_all_empty_input():
    assert list(partition_all(2, [])) == []


def test_partition_all_size_zero_is_empty():
    assert list(partition_all(0, [1, 2])) == []


def test_partition_all_iterator_exact_multiple():
    assert list(partition_all(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_iterator_short_tail_uses_binary_search():
    assert list(partition_all(2, iter([1, 2, 3, 4, 5]))) == [(1, 2), (3, 4), (5,)]


def test_partition_all_iterator_single_item_in_size_three_chunk():
    assert list(partition_all(3, iter([1]))) == [(1,)]


def test_partition_all_iterator_two_items_in_size_three_chunk():
    assert list(partition_all(3, iter([1, 2]))) == [(1, 2)]


def test_partition_all_iterator_one_item_after_full_chunk():
    assert list(partition_all(3, iter([1, 2, 3, 4]))) == [(1, 2, 3), (4,)]


def test_partition_all_list_length_equal_to_chunk_is_single_tuple():
    assert list(partition_all(3, [1, 2, 3])) == [(1, 2, 3)]


# ------------------------------------------------------------------ count

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_empty_string():
    assert count('') == 0


def test_count_iterator_consumes_and_counts():
    assert count(iter([1, 2])) == 2


def test_count_generator():
    assert count(x for x in range(4)) == 4


def test_count_uses_dunder_len_when_present():
    assert count(HasLen()) == 7


def test_count_set_uses_len():
    assert count({1, 2, 2}) == 2


# ------------------------------------------------------------------ getter

def test_getter_string_key_on_dict():
    assert getter('a')({'a': 1}) == 1


def test_getter_integer_index():
    assert getter(1)('ab') == 'b'


def test_getter_single_item_list_returns_tuple():
    assert getter([0])([5, 6]) == (5,)


def test_getter_multi_item_list_returns_tuple():
    assert getter([0, 1])([5, 6]) == (5, 6)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])('anything') == ()


def test_getter_single_string_key_list_returns_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


# -------------------------------------------------------------------- pluck

def test_pluck_string_key_doctest_case():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_doctest_case():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_integer_index():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_with_default_fills_missing_keys():
    assert list(pluck('x', [{'x': 1}, {}], default=0)) == [1, 0]


def test_pluck_list_with_default_returns_tuples_with_default():
    assert list(pluck([0, 5], [[1, 2]], default='d')) == [(1, 'd')]


def test_pluck_index_error_falls_back_to_default():
    assert list(pluck(1, ['ab', 'c'], default='-')) == ['b', '-']


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('x', [{'x': 1}, {}]))


def test_pluck_empty_outer_sequence():
    assert list(pluck('a', [])) == []


def test_pluck_empty_list_index_with_default_gives_empty_tuples():
    assert list(pluck([], [[1]], default=None)) == [()]


def test_pluck_empty_list_index_without_default_gives_empty_tuples():
    assert list(pluck([], [[1], [2]])) == [(), ()]


def test_pluck_single_item_list_with_default():
    assert list(pluck([0], [[5]], default=None)) == [(5,)]


def test_pluck_accepts_iterator_of_dicts():
    assert list(pluck('a', iter([{'a': 1}]))) == [1]


# --------------------------------------------------------------------- join

def test_join_inner_join_on_first_element():
    left = [(1, 'a'), (2, 'b'), (1, 'c')]
    right = [(1, 'X'), (3, 'Y')]
    assert list(join(0, left, 0, right)) == [
        ((1, 'a'), (1, 'X')), ((1, 'c'), (1, 'X'))]


def test_join_inner_join_empty_right_is_empty():
    assert list(join(0, [(1, 'a')], 0, [])) == []


def test_join_inner_join_empty_left_is_empty():
    assert list(join(0, [], 0, [(1, 'X')])) == []


def test_join_right_join_pads_unmatched_right_items():
    left = [(1, 'a')]
    right = [(1, 'X'), (2, 'Y')]
    assert list(join(0, left, 0, right, left_default=None)) == [
        ((1, 'a'), (1, 'X')), (None, (2, 'Y'))]


def test_join_left_join_pads_unmatched_left_items():
    left = [(1, 'a'), (2, 'b')]
    right = [(1, 'X'), (3, 'Y')]
    assert list(join(0, left, 0, right, right_default=None)) == [
        ((1, 'a'), (1, 'X')), ((2, 'b'), None)]


def test_join_full_outer_join_doctest_case():
    result = join(identity, [1, 2, 3], identity, [2, 3, 4],
                  left_default=None, right_default=None)
    assert list(result) == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_full_join_with_empty_left_pads_right():
    result = join(0, [], 0, [(1, 'X')], left_default=None, right_default=None)
    assert list(result) == [(None, (1, 'X'))]


def test_join_left_join_with_empty_left_yields_nothing():
    assert list(join(0, [], 0, [(1, 'X')], right_default=None)) == []


def test_join_list_keys_match_on_multiple_fields():
    left = [{'a': 1, 'b': 2, 'v': 'L'}]
    right = [{'a': 1, 'b': 2, 'v': 'R'}]
    assert list(join(['a', 'b'], left, ['a', 'b'], right)) == [(left[0], right[0])]


def test_join_callable_keys():
    left = [1, 2, 3]
    right = [2, 3, 4]
    assert list(join(identity, left, identity, right)) == [(2, 2), (3, 3)]


# --------------------------------------------------------------------- diff

def test_diff_two_sequences_doctest_case():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_with_default_pads_shorter_sequence():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [
        (3, 10), (None, 100)]


def test_diff_with_key_doctest_case():
    result = diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower)
    assert list(result) == [('bananas', 'Oranges')]


def test_diff_single_list_argument_is_treated_as_sequences():
    assert list(diff([[1, 2], [1, 3]])) == [(2, 3)]


def test_diff_three_sequences():
    assert list(diff([1, 2], [1, 3], [1, 4])) == [(2, 3, 4)]


def test_diff_identical_sequences_yield_nothing():
    assert list(diff([1, 1], [1, 1])) == []


def test_diff_without_default_truncates_to_shortest():
    assert list(diff([1], [1, 2, 3])) == []


def test_diff_default_with_numbers():
    assert list(diff([1], [1, 2], default=0)) == [(0, 2)]


def test_diff_default_and_key_together():
    result = diff(['a'], ['A', 'b'], key=str.lower, default='')
    assert list(result) == [('', 'b')]


def test_diff_explicit_none_key_same_as_default():
    assert list(diff([1, 2], [1, 3], key=None)) == [(2, 3)]


def test_diff_single_non_list_argument_raises_type_error():
    with pytest.raises(TypeError):
        list(diff((1, 2)))


def test_diff_no_arguments_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


def test_diff_single_flat_list_raises_type_error():
    with pytest.raises(TypeError):
        list(diff([1, 2, 3]))


# --------------------------------------------------------------------- topk

def test_topk_largest_two_doctest_case():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_doctest_case():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_with_non_callable_key_indexes_members():
    assert topk(2, [(1, 'b'), (3, 'a'), (2, 'c')], key=0) == ((3, 'a'), (2, 'c'))


def test_topk_k_zero_is_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_k_larger_than_length_returns_all_sorted():
    assert topk(5, [3, 1]) == (3, 1)


def test_topk_empty_input():
    assert topk(2, []) == ()


def test_topk_k_one_uses_max():
    assert topk(1, [3, 9, 2]) == (9,)


def test_topk_k_one_empty_input():
    assert topk(1, []) == ()


def test_topk_returns_tuple():
    assert isinstance(topk(2, [1, 2, 3]), tuple)


def test_topk_explicit_none_key():
    assert topk(2, [5, 7, 6], key=None) == (7, 6)


# --------------------------------------------------------------- peek / peekn

def test_peek_list_returns_first_and_full_sequence():
    first_item, seq = peek([0, 1, 2, 3, 4])
    assert first_item == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peek_iterator_keeps_element_available():
    first_item, seq = peek(iter([5, 6]))
    assert first_item == 5
    assert list(seq) == [5, 6]


def test_peek_empty_sequence_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_returns_first_n_as_tuple_doctest_case():
    seq = [0, 1, 2, 3, 4]
    first_two, rest_seq = peekn(2, seq)
    assert first_two == (0, 1)
    assert list(rest_seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple_and_full_sequence():
    first_none, rest_seq = peekn(0, [1, 2])
    assert first_none == ()
    assert list(rest_seq) == [1, 2]


def test_peekn_more_than_length_returns_all_items():
    first_all, rest_seq = peekn(10, [1, 2])
    assert first_all == (1, 2)
    assert list(rest_seq) == [1, 2]


def test_peekn_empty_sequence():
    first_none, rest_seq = peekn(2, [])
    assert first_none == ()
    assert list(rest_seq) == []


def test_peekn_negative_raises_value_error():
    with pytest.raises(ValueError):
        peekn(-1, [1, 2])


# ------------------------------------------------------------ random_sample

def test_random_sample_seeded_doctest_case():
    seq = list(range(100))
    expected = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_seed_and_random_object_agree():
    seq = list(range(100))
    by_int = list(random_sample(0.1, seq, random_state=2016))
    by_obj = list(random_sample(0.1, seq, random_state=Random(2016)))
    assert by_int == by_obj


def test_random_sample_scripted_random_selects_below_probability():
    rs = ScriptedRandom([0.1, 0.9, 0.4, 0.6])
    assert list(random_sample(0.5, ['a', 'b', 'c', 'd'], random_state=rs)) == ['a', 'c']
    assert rs.calls == 4


def test_random_sample_boundary_value_equal_to_prob_is_excluded():
    rs = ScriptedRandom([0.5])
    assert list(random_sample(0.5, ['x'], random_state=rs)) == []


def test_random_sample_probability_zero_selects_nothing():
    rs = ScriptedRandom([0.0, 0.0])
    assert list(random_sample(0, [1, 2], random_state=rs)) == []


def test_random_sample_probability_one_selects_everything():
    rs = ScriptedRandom([0.99, 0.0, 0.5])
    assert list(random_sample(1, [1, 2, 3], random_state=rs)) == [1, 2, 3]


def test_random_sample_is_lazy_and_does_not_call_random_on_creation():
    rs = ScriptedRandom([0.1])
    result = random_sample(0.5, ['a'], random_state=rs)
    assert rs.calls == 0
    assert list(result) == ['a']
    assert rs.calls == 1


def test_random_sample_default_state_with_prob_one_keeps_all():
    assert list(random_sample(1, [1, 2])) == [1, 2]


def test_random_sample_default_state_with_prob_zero_keeps_none():
    assert list(random_sample(0, [1, 2])) == []


def test_random_sample_empty_sequence():
    assert list(random_sample(0.5, [], random_state=ScriptedRandom([]))) == []

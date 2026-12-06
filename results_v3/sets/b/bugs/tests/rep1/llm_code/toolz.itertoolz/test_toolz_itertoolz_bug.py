import itertools
import operator
from random import Random

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    remove, accumulate, groupby, merge_sorted, interleave, unique,
    isiterable, isdistinct, take, drop, take_nth, first, second, nth, last,
    get, concat, concatv, mapcat, cons, interpose, frequencies, reduceby,
    iterate, sliding_window, partition, partition_all, count, pluck, join,
    tail, diff, topk, peek, peekn, random_sample, getter, rest, _get, no_pad,
)


def iseven(x):
    return x % 2 == 0


def identity(x):
    return x


class _Scripted:
    """Random-like object returning a scripted sequence of floats."""

    def __init__(self, values):
        self._values = iter(values)

    def random(self):
        return next(self._values)


class _Const:
    """Random-like object always returning the same float."""

    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
NAMES = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
RANDOM_2016_EXPECTED = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]


# ---------------------------------------------------------------- module


def test_module_all_names_exist():
    assert len(toolz.itertoolz.__all__) == 36
    for name in toolz.itertoolz.__all__:
        assert hasattr(toolz.itertoolz, name)


def test_module_no_pad_sentinel_value():
    assert no_pad == '__no__pad__'


def test_rest_drops_first_element():
    assert list(rest([1, 2, 3])) == [2, 3]
    assert list(rest([])) == []


# ---------------------------------------------------------------- remove


def test_remove_drops_items_where_predicate_true():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_gives_empty():
    assert list(remove(iseven, [])) == []


def test_remove_predicate_never_true_keeps_all():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_predicate_always_true_drops_all():
    assert list(remove(lambda x: True, [1, 2])) == []


# ---------------------------------------------------------------- accumulate


def test_accumulate_add_without_initial():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_without_initial():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_prepends_initial():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_empty_with_initial_yields_initial():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_single_element_without_initial():
    assert list(accumulate(operator.add, [7])) == [7]


def test_accumulate_initial_zero_is_used_as_seed():
    assert list(accumulate(operator.add, [1, 2], 0)) == [0, 1, 3]


def test_accumulate_strings_concatenate():
    assert list(accumulate(operator.add, ['a', 'b', 'c'])) == ['a', 'ab', 'abc']


def test_accumulate_initial_none_is_seed_then_binop_fails():
    it = accumulate(operator.add, [1, 2], None)
    assert next(it) is None
    with pytest.raises(TypeError):
        next(it)


# ---------------------------------------------------------------- groupby


def test_groupby_callable_key_len():
    assert groupby(len, NAMES) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_bool_key_preserves_item_order():
    result = groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8])
    assert result == {False: [1, 3, 5, 7], True: [2, 4, 6, 8]}


def test_groupby_returns_plain_dict():
    assert type(groupby(len, ['a'])) is dict


def test_groupby_non_callable_key_indexes_dict_items():
    people = [{'name': 'Alice', 'gender': 'F'},
              {'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}]
    assert groupby('gender', people) == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}],
    }


def test_groupby_empty_sequence_gives_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_single_element_list_key_gives_tuple_keys():
    rows = [{'k': 1}, {'k': 1}, {'k': 2}]
    assert groupby(['k'], rows) == {(1,): [{'k': 1}, {'k': 1}], (2,): [{'k': 2}]}


def test_groupby_multi_element_list_key_gives_tuple_keys():
    assert groupby(['a', 'b'], [{'a': 1, 'b': 2}]) == {(1, 2): [{'a': 1, 'b': 2}]}


def test_groupby_empty_list_key_groups_everything_under_empty_tuple():
    assert groupby([], [1, 2]) == {(): [1, 2]}


def test_groupby_missing_dict_key_raises_keyerror():
    with pytest.raises(KeyError):
        groupby('k', [{}])


def test_groupby_unhashable_key_raises_typeerror():
    with pytest.raises(TypeError):
        groupby(lambda x: [x], [1])


# ---------------------------------------------------------------- merge_sorted


def test_merge_sorted_no_arguments_gives_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_is_not_sorted():
    assert list(merge_sorted([3, 1, 2])) == [3, 1, 2]


def test_merge_sorted_single_sequence_ignores_key():
    assert list(merge_sorted([3, 1, 2], key=lambda x: x)) == [3, 1, 2]


def test_merge_sorted_two_sequences():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_strings_three_copies():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_three_sequences():
    result = list(merge_sorted([1, 4, 7], [2, 5, 8], [3, 6, 9]))
    assert result == [1, 2, 3, 4, 5, 6, 7, 8, 9]


def test_merge_sorted_five_sequences():
    assert list(merge_sorted([5], [1], [4], [2], [3])) == [1, 2, 3, 4, 5]


def test_merge_sorted_unequal_lengths_first_longer():
    assert list(merge_sorted([1, 5, 6], [2])) == [1, 2, 5, 6]


def test_merge_sorted_unequal_lengths_second_longer():
    assert list(merge_sorted([1, 2], [0, 3, 4])) == [0, 1, 2, 3, 4]


def test_merge_sorted_interleaved_with_multiple_small_runs():
    assert list(merge_sorted([1, 4, 7], [2, 3, 8, 9])) == [1, 2, 3, 4, 7, 8, 9]


def test_merge_sorted_first_empty():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_second_empty():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_both_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_accepts_iterators():
    assert list(merge_sorted(iter([1, 3]), iter([2]))) == [1, 2, 3]


def test_merge_sorted_key_doc_example():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_key_descending_via_negation():
    assert list(merge_sorted([5, 3, 1], [4, 2], key=lambda x: -x)) == [5, 4, 3, 2, 1]


def test_merge_sorted_key_ties_keep_earlier_sequence_first():
    assert list(merge_sorted(['b', 'd'], ['a', 'c'], key=len)) == ['b', 'd', 'a', 'c']


def test_merge_sorted_key_none_uses_plain_comparison():
    assert list(merge_sorted([1, 3], [2], key=None)) == [1, 2, 3]


def test_merge_sorted_key_second_empty():
    assert list(merge_sorted([1, 2], [], key=identity)) == [1, 2]


def test_merge_sorted_key_first_empty():
    assert list(merge_sorted([], [1, 2], key=identity)) == [1, 2]


def test_merge_sorted_key_three_sequences():
    result = list(merge_sorted([1, 4], [2, 5], [3, 6], key=identity))
    assert result == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_mixed_types_raise_typeerror_when_consumed():
    with pytest.raises(TypeError):
        list(merge_sorted([1], ['a']))


def test_merge_sorted_is_lazy_iterator():
    it = merge_sorted([1, 3], [2])
    assert next(it) == 1
    assert list(it) == [2, 3]


# ---------------------------------------------------------------- interleave


def test_interleave_equal_length_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_tuple_of_strings():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_no_sequences_gives_empty():
    assert list(interleave([])) == []


def test_interleave_all_empty_sequences_gives_empty():
    assert list(interleave([[], []])) == []


def test_interleave_first_sequence_empty():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_single_sequence_passes_through():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_shorter_first_sequence_exhausts_first():
    assert list(interleave([[1], [2, 3, 4]])) == [1, 2, 3, 4]


def test_interleave_longer_first_sequence_continues_alone():
    assert list(interleave([[1, 2, 3], [4]])) == [1, 4, 2, 3]


def test_interleave_infinite_sequences_are_lazy():
    result = list(itertools.islice(
        interleave([itertools.count(), itertools.count(10)]), 6))
    assert result == [0, 10, 1, 11, 2, 12]


# ---------------------------------------------------------------- unique


def test_unique_no_duplicates_unchanged():
    assert list(unique((1, 2, 3))) == [1, 2, 3]


def test_unique_removes_duplicates_keeping_first():
    assert list(unique((1, 2, 1, 3))) == [1, 2, 3]
    assert list(unique([3, 1, 3, 2, 1])) == [3, 1, 2]


def test_unique_with_key_len():
    assert list(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ['cat', 'mouse']


def test_unique_explicit_key_none_matches_default():
    assert list(unique([1, 1], key=None)) == [1]


def test_unique_empty_gives_empty():
    assert list(unique([])) == []


def test_unique_accepts_generator():
    assert list(unique(x for x in 'abca')) == ['a', 'b', 'c']


def test_unique_unhashable_item_raises_typeerror():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_unhashable_key_raises_typeerror():
    with pytest.raises(TypeError):
        list(unique([1], key=lambda x: [x]))


# ---------------------------------------------------------------- isiterable


def test_isiterable_list_string_and_dict_true():
    assert isiterable([1, 2, 3]) is True
    assert isiterable('abc') is True
    assert isiterable({}) is True


def test_isiterable_iterator_true():
    assert isiterable(iter([])) is True


def test_isiterable_numbers_and_none_false():
    assert isiterable(5) is False
    assert isiterable(1.5) is False
    assert isiterable(None) is False


def test_isiterable_plain_object_false():
    assert isiterable(object()) is False


# ---------------------------------------------------------------- isdistinct


def test_isdistinct_list_true_and_false():
    assert isdistinct([1, 2, 3]) is True
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_examples():
    assert isdistinct("Hello") is False
    assert isdistinct("World") is True


def test_isdistinct_empty_containers_true():
    assert isdistinct([]) is True
    assert isdistinct(()) is True
    assert isdistinct(set()) is True


def test_isdistinct_set_is_distinct():
    assert isdistinct({1, 2}) is True


def test_isdistinct_iterator_with_duplicate_false():
    assert isdistinct(iter([1, 2, 2])) is False


def test_isdistinct_iterator_distinct_true():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_empty_iterator_true():
    assert isdistinct(iter([])) is True


def test_isdistinct_iterator_consumed_entirely_when_distinct():
    it = iter([1, 2])
    assert isdistinct(it) is True
    assert list(it) == []


def test_isdistinct_iterator_stops_early_on_duplicate():
    it = iter([1, 1, 2])
    assert isdistinct(it) is False
    assert list(it) == [2]


def test_isdistinct_unhashable_list_raises_typeerror():
    with pytest.raises(TypeError):
        isdistinct([[1], [2]])


def test_isdistinct_unhashable_iterator_raises_typeerror():
    with pytest.raises(TypeError):
        isdistinct(iter([[1]]))


# ---------------------------------------------------------------- take / drop / take_nth


def test_take_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_gives_empty():
    assert list(take(0, [1, 2])) == []


def test_take_more_than_available_gives_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_take_negative_raises_valueerror():
    with pytest.raises(ValueError):
        take(-1, [1])


def test_drop_skips_first_n_elements():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_all():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_gives_empty():
    assert list(drop(5, [1, 2])) == []


def test_drop_negative_raises_valueerror():
    with pytest.raises(ValueError):
        drop(-1, [1])


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_all():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_over_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_empty_input():
    assert list(take_nth(5, [])) == []


def test_take_nth_zero_step_raises_valueerror():
    with pytest.raises(ValueError):
        take_nth(0, [1])


# ---------------------------------------------------------------- first / second / nth / last


def test_first_string_and_list():
    assert first('ABC') == 'A'
    assert first([7, 8]) == 7


def test_first_iterator_and_dict():
    assert first(iter(['x'])) == 'x'
    assert first({'a': 1}) == 'a'


def test_first_empty_raises_stopiteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_string_and_list():
    assert second('ABC') == 'B'
    assert second([1, 2]) == 2


def test_second_iterator():
    assert second(iter([1, 2, 3])) == 2


def test_second_single_element_raises_stopiteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_empty_raises_stopiteration():
    with pytest.raises(StopIteration):
        second([])


def test_nth_string_index_one():
    assert nth(1, 'ABC') == 'B'


def test_nth_tuple_and_list_indexing():
    assert nth(0, (5, 6)) == 5
    assert nth(2, [1, 2, 3]) == 3


def test_nth_negative_index_on_sequence():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_range_sequence():
    assert nth(1, range(5)) == 1


def test_nth_iterator_uses_islice():
    assert nth(2, iter([1, 2, 3, 4])) == 3


def test_nth_dict_iterates_keys():
    assert nth(1, {'a': 1, 'b': 2}) == 'b'


def test_nth_out_of_range_on_sequence_raises_indexerror():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_out_of_range_on_iterator_raises_stopiteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1]))


def test_nth_negative_on_iterator_raises_valueerror():
    with pytest.raises(ValueError):
        nth(-1, iter([1, 2]))


def test_last_string_and_list():
    assert last('ABC') == 'C'
    assert last([1, 2, 3]) == 3


def test_last_iterator_uses_deque_fallback():
    assert last(iter([1, 2, 3])) == 3


def test_last_single_element_tuple():
    assert last((4,)) == 4


def test_last_empty_list_raises_indexerror():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_indexerror():
    with pytest.raises(IndexError):
        last(iter([]))


# ---------------------------------------------------------------- _get


def test_private_get_returns_element():
    assert _get(0, [9], None) == 9


def test_private_get_returns_default_on_index_error():
    assert _get(3, [9], 'd') == 'd'


def test_private_get_returns_default_on_key_error():
    assert _get('k', {}, None) is None


def test_private_get_returns_value_when_key_present():
    assert _get('k', {'k': 0}, None) == 0


def test_private_get_unhandled_type_error_propagates():
    with pytest.raises(TypeError):
        _get(None, [1], 'd')


# ---------------------------------------------------------------- get


def test_get_string_index():
    assert get(1, 'ABC') == 'B'


def test_get_negative_index():
    assert get(-1, 'ABC') == 'C'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_single_element_list_returns_one_tuple():
    assert get([1], 'ABC') == ('B',)


def test_get_empty_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_dict_key():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_dict_list_of_keys():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_dict_single_key_list():
    assert get(['Alice'], PHONEBOOK) == ('555-1234',)


def test_get_dict_list_with_default_fills_missing():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_dict_list_missing_key_without_default_raises_keyerror():
    with pytest.raises(KeyError):
        get(['Alice', 'Dennis'], PHONEBOOK)


def test_get_dict_single_list_missing_key_raises_keyerror():
    with pytest.raises(KeyError):
        get(['Dennis'], PHONEBOOK)


def test_get_index_error_without_default_raises():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_index_error_with_default_returns_default():
    assert get(5, 'ABC', 'x') == 'x'


def test_get_missing_dict_key_without_default_raises_keyerror():
    with pytest.raises(KeyError):
        get('Dennis', PHONEBOOK)


def test_get_missing_dict_key_with_default_returns_default():
    assert get('Dennis', PHONEBOOK, None) is None


def test_get_none_index_without_default_raises_typeerror():
    with pytest.raises(TypeError):
        get(None, [1, 2])


def test_get_none_index_with_default_returns_default():
    assert get(None, [1, 2], 'd') == 'd'


def test_get_tuple_index_on_list_raises_typeerror():
    with pytest.raises(TypeError):
        get((0, 1), [1, 2])


def test_get_list_index_with_default_mixed_hits_and_misses():
    assert get([1, 5], 'ABC', 'x') == ('B', 'x')


def test_get_list_index_on_nested_lists():
    assert get([0, 1], [[1, 2], [3, 4]]) == ([1, 2], [3, 4])


def test_get_empty_list_index_with_default_gives_empty_tuple():
    assert get([], 'ABC', 'x') == ()


def test_get_single_list_index_with_default_hit():
    assert get([0], [9], 'x') == (9,)


def test_get_single_key_list_on_dict():
    assert get(['a'], {'a': 1}) == (1,)


# ---------------------------------------------------------------- concat / concatv / mapcat / cons


def test_concat_list_of_lists():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_gives_empty():
    assert list(concat([])) == []


def test_concat_iterator_of_iterators():
    assert list(concat(iter([iter([1]), iter([2])]))) == [1, 2]


def test_concat_generator_of_lists():
    assert list(concat(x for x in [[1], [2]])) == [1, 2]


def test_concat_strings_join():
    assert ''.join(concat(['ab', 'cd'])) == 'abcd'


def test_concat_allows_infinite_first_sequence():
    assert list(take(3, concat([itertools.count()]))) == [0, 1, 2]


def test_concatv_doc_example():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_gives_empty():
    assert list(concatv()) == []


def test_concatv_single_argument():
    assert list(concatv([1])) == [1]


def test_concatv_strings():
    assert list(concatv('ab', 'c')) == ['a', 'b', 'c']


def test_mapcat_doc_example():
    result = list(mapcat(lambda s: [c.upper() for c in s],
                         [['a', 'b'], ['c', 'd', 'e']]))
    assert result == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_duplicates_each_item():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_mapcat_empty_input_gives_empty():
    assert list(mapcat(lambda s: s, [])) == []


def test_mapcat_skips_empty_results():
    assert list(mapcat(lambda s: s, [[1], [], [2]])) == [1, 2]


def test_cons_doc_example():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty():
    assert list(cons(0, [])) == [0]


def test_cons_string_tail():
    assert list(cons('a', 'bc')) == ['a', 'b', 'c']


def test_cons_onto_infinite_sequence():
    assert list(take(3, cons(0, itertools.count(1)))) == [0, 1, 2]


# ---------------------------------------------------------------- interpose


def test_interpose_doc_example():
    assert list(interpose('a', [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_no_separator():
    assert list(interpose('a', [1])) == [1]


def test_interpose_two_elements():
    assert list(interpose('a', [1, 2])) == [1, 'a', 2]


def test_interpose_range_input():
    assert list(interpose(0, range(3))) == [0, 0, 1, 0, 2]


def test_interpose_iterator_input():
    assert list(interpose('-', iter('ab'))) == ['a', '-', 'b']


def test_interpose_empty_sequence_raises_stopiteration():
    with pytest.raises(StopIteration):
        interpose('a', [])


# ---------------------------------------------------------------- frequencies


def test_frequencies_counts_values():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_gives_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_returns_plain_dict():
    assert type(frequencies([1])) is dict


def test_frequencies_equal_numeric_values_share_key():
    assert frequencies([1, 1.0, True]) == {1: 3}


# ---------------------------------------------------------------- reduceby


DATA_1_TO_5 = [1, 2, 3, 4, 5]


def test_reduceby_sum_by_parity():
    assert reduceby(iseven, operator.add, DATA_1_TO_5) == {False: 9, True: 6}


def test_reduceby_product_by_parity():
    assert reduceby(iseven, operator.mul, DATA_1_TO_5) == {False: 15, True: 8}


def test_reduceby_string_key_with_init_value():
    projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},
                {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
                {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
                {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_is_called_per_new_key():
    assert reduceby(iseven, operator.add, [1, 2], init=lambda: 10) == {
        False: 11, True: 12}


def test_reduceby_set_init_doc_example():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_without_init_uses_first_item_as_seed():
    assert reduceby(lambda x: x % 2, operator.add, [1, 2, 3]) == {1: 4, 0: 2}


def test_reduceby_without_init_single_items_per_key():
    assert reduceby(identity, operator.add, [1, 2]) == {1: 1, 2: 2}


def test_reduceby_non_callable_init_used_as_constant():
    assert reduceby(lambda x: 'x', lambda acc, x: acc + x, [1, 2, 3], 10) == {
        'x': 16}


def test_reduceby_dict_key_with_zero_init():
    rows = [{'k': 'a', 'v': 1}, {'k': 'a', 'v': 2}]
    assert reduceby('k', lambda acc, x: acc + x['v'], rows, 0) == {'a': 3}


def test_reduceby_empty_sequence_without_init():
    assert reduceby(iseven, operator.add, []) == {}


def test_reduceby_empty_sequence_with_init():
    assert reduceby(iseven, operator.add, [], 0) == {}


def test_reduceby_missing_dict_key_raises_keyerror():
    with pytest.raises(KeyError):
        reduceby('k', operator.add, [{}], 0)


# ---------------------------------------------------------------- iterate


def test_iterate_increment_doc_example():
    assert list(itertools.islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(itertools.islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_identity_repeats_value():
    assert list(itertools.islice(iterate(identity, 'a'), 3)) == ['a', 'a', 'a']


def test_iterate_is_lazy_and_applies_func_after_yield():
    calls = []

    def f(x):
        calls.append(x)
        return x + 1

    it = iterate(f, 0)
    assert next(it) == 0
    assert calls == []
    assert next(it) == 1
    assert calls == [0]


# ---------------------------------------------------------------- sliding_window


def test_sliding_window_pairs_doc_example():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2, 3])) == [(1,), (2,), (3,)]


def test_sliding_window_size_three():
    assert list(sliding_window(3, [1, 2, 3, 4])) == [(1, 2, 3), (2, 3, 4)]


def test_sliding_window_window_larger_than_input_gives_empty():
    assert list(sliding_window(4, [1, 2, 3])) == []


def test_sliding_window_empty_input_gives_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_zero_size_gives_empty():
    assert list(sliding_window(0, [1, 2])) == []


def test_sliding_window_negative_size_raises_valueerror():
    with pytest.raises(ValueError):
        list(sliding_window(-1, [1]))


def test_sliding_window_iterator_input():
    assert list(sliding_window(2, iter([1, 2, 3]))) == [(1, 2), (2, 3)]


def test_sliding_window_mean_doc_example():
    result = list(map(lambda s: sum(s) / len(s), sliding_window(2, [1, 2, 3, 4])))
    assert result == [1.5, 2.5, 3.5]


# ---------------------------------------------------------------- partition


def test_partition_even_split():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_by_default():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_tail_with_none():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [
        (1, 2), (3, 4), (5, None)]


def test_partition_pads_with_custom_value():
    assert list(partition(3, [1, 2, 3, 4], pad=0)) == [(1, 2, 3), (4, 0, 0)]


def test_partition_explicit_no_pad_sentinel_drops_tail():
    assert list(partition(2, [1, 2, 3], pad=no_pad)) == [(1, 2)]


def test_partition_pad_none_with_short_input():
    assert list(partition(2, [1, 2, 3], pad=None)) == [(1, 2), (3, None)]


def test_partition_empty_input():
    assert list(partition(3, [])) == []
    assert list(partition(3, [], pad=None)) == []


def test_partition_zero_size_gives_empty():
    assert list(partition(0, [1, 2])) == []


def test_partition_iterator_input_drops_tail():
    assert list(partition(2, iter([1, 2, 3]))) == [(1, 2)]


def test_partition_string_input():
    assert list(partition(2, 'abc')) == [('a', 'b')]


# ---------------------------------------------------------------- partition_all


def test_partition_all_even_split():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_tail():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_short_input_single_partial_tuple():
    assert list(partition_all(3, [1, 2])) == [(1, 2)]


def test_partition_all_exact_multiple_of_size():
    assert list(partition_all(3, [1, 2, 3])) == [(1, 2, 3)]


def test_partition_all_seven_items_size_three():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7])) == [
        (1, 2, 3), (4, 5, 6), (7,)]


def test_partition_all_size_one():
    assert list(partition_all(1, [1, 2])) == [(1,), (2,)]


def test_partition_all_empty_input():
    assert list(partition_all(2, [])) == []


def test_partition_all_string_input_keeps_tail():
    assert list(partition_all(2, 'abc')) == [('a', 'b'), ('c',)]


def test_partition_all_tuple_input_keeps_tail():
    assert list(partition_all(2, (1, 2, 3))) == [(1, 2), (3,)]


def test_partition_all_generator_even_length():
    # No len(): falls back to the identity binary search path only when
    # the final tuple is padded; an even-length input never hits it.
    assert list(partition_all(2, (x for x in [1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_generator_odd_length_pinned_behaviour():
    # Pinned current behaviour: the length-less fallback computes the
    # partial tuple as prev[:0], so the tail is an empty tuple here.
    # This looks like a defect (expected (3,)); it is recorded as-is.
    # The binary-search "else" branch is not exercised because some
    # inputs make it loop forever.
    assert list(partition_all(2, (x for x in [1, 2, 3]))) == [(1, 2), ()]


# ---------------------------------------------------------------- count


def test_count_list_uses_len():
    assert count([1, 2, 3]) == 3


def test_count_string():
    assert count('abc') == 3


def test_count_empty_containers():
    assert count([]) == 0
    assert count(set()) == 0


def test_count_range():
    assert count(range(5)) == 5


def test_count_dict_counts_keys():
    assert count({'a': 1, 'b': 2}) == 2


def test_count_iterator_without_len_iterates():
    assert count(iter([1, 2])) == 2


def test_count_generator_iterates():
    assert count(x for x in range(4)) == 4


# ---------------------------------------------------------------- pluck


def test_pluck_dict_key_doc_example():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_doc_example():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index_returns_scalars():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_element_list_returns_tuples():
    assert list(pluck([0], [[1, 2]])) == [(1,)]


def test_pluck_empty_index_list_returns_empty_tuples():
    assert list(pluck([], [[1]])) == [()]


def test_pluck_empty_input():
    assert list(pluck('name', [])) == []


def test_pluck_default_fills_missing_key():
    assert list(pluck('x', [{'x': 1}, {}], default=0)) == [1, 0]


def test_pluck_default_with_list_index_fills_missing():
    assert list(pluck(['a', 'z'], [{'a': 1}], default=None)) == [(1, None)]


def test_pluck_default_with_out_of_range_index():
    assert list(pluck(1, [[1]], default=None)) == [None]


def test_pluck_default_with_scalar_index_out_of_range_uses_default():
    assert list(pluck(5, [[1]], default='d')) == ['d']


def test_pluck_missing_key_without_default_raises_keyerror():
    with pytest.raises(KeyError):
        list(pluck('x', [{}]))


# ---------------------------------------------------------------- getter


def test_getter_string_key():
    assert getter('a')({'a': 1}) == 1


def test_getter_integer_index():
    assert getter(0)([9, 8]) == 9


def test_getter_single_element_list_returns_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_single_integer_in_list_returns_tuple():
    assert getter([0])([5]) == (5,)


def test_getter_multi_element_list_returns_tuple():
    assert getter(['a', 'b'])({'a': 1, 'b': 2}) == (1, 2)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])([1]) == ()


def test_getter_missing_key_raises_keyerror():
    with pytest.raises(KeyError):
        getter('a')({})


def test_getter_missing_key_in_single_list_raises_keyerror():
    with pytest.raises(KeyError):
        getter(['a'])({})


def test_getter_missing_key_in_multi_list_raises_keyerror():
    with pytest.raises(KeyError):
        getter(['a', 'b'])({'a': 1})


# ---------------------------------------------------------------- join


def test_join_inner_basic():
    assert list(join(identity, [1, 2, 3], identity, [2, 3, 4])) == [(2, 2), (3, 3)]


def test_join_inner_duplicate_left_keys():
    assert list(join(identity, [1, 1], identity, [1])) == [(1, 1), (1, 1)]


def test_join_inner_no_matches():
    assert list(join(identity, [1], identity, [2])) == []


def test_join_inner_with_index_keys():
    result = list(join(0, [(1, 'a'), (2, 'b')], 1, [('x', 1)]))
    assert result == [((1, 'a'), ('x', 1))]


def test_join_full_outer_doc_example():
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert result == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_left_outer_with_right_default():
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4],
                       right_default=0))
    assert result == [(2, 2), (3, 3), (1, 0)]


def test_join_right_branch_matching_keys_pinned():
    # Pinned current behaviour of the left_default-only branch: matched
    # right items are paired with left_default.
    result = list(join(identity, [1, 2], identity, [1, 2], left_default=None))
    assert result == [(None, 1), (None, 2)]


def test_join_right_branch_missing_key_raises_keyerror_pinned():
    # Pinned: the left_default-only branch indexes the groupby dict
    # directly for keys absent from the left side, raising KeyError.
    it = join(identity, [1, 2], identity, [2, 3], left_default=None)
    assert next(it) == (None, 2)
    with pytest.raises(KeyError):
        next(it)


def test_join_accepts_generator_right_side():
    result = list(join(identity, [1, 2], identity, (x for x in [2])))
    assert result == [(2, 2)]


# ---------------------------------------------------------------- diff


def test_diff_doc_example():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_default_pads_shorter_sequence():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [
        (3, 10), (None, 100)]


def test_diff_key_function_doc_example():
    assert list(diff(['apples', 'bananas'], ['Apples', 'Oranges'],
                     key=str.lower)) == [('bananas', 'Oranges')]


def test_diff_three_sequences():
    assert list(diff([1, 2], [1, 3], [1, 4])) == [(2, 3, 4)]


def test_diff_identical_sequences_gives_nothing():
    assert list(diff([1, 2], [1, 2])) == []


def test_diff_zip_truncates_to_shortest_by_default():
    assert list(diff([1, 2, 3], [1, 2])) == []


def test_diff_default_and_key_together():
    assert list(diff(['a'], ['a', 'b'], default='', key=str.upper)) == [('', 'b')]


def test_diff_key_equal_after_transform_gives_nothing():
    assert list(diff(['A'], ['a'], key=str.lower)) == []


def test_diff_yields_tuples_of_original_items():
    result = list(diff(['apples'], ['Apples', 'x'], default='', key=str.lower))
    assert all(isinstance(t, tuple) for t in result)


def test_diff_no_sequences_raises_typeerror_when_consumed():
    with pytest.raises(TypeError):
        list(diff())


def test_diff_single_list_argument_raises_indexerror_pinned():
    # Pinned: with one argument the code checks seqs[1] (not seqs[0]),
    # which raises IndexError before the intended unpacking.
    with pytest.raises(IndexError):
        list(diff([[1, 2], [1, 3]]))


# ---------------------------------------------------------------- topk


def test_topk_doc_numeric_example():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_heap_path_preserves_descending_order():
    assert topk(3, [5, 1, 4, 2, 3]) == (5, 4, 3)


def test_topk_one_uses_max_path():
    assert topk(1, [3, 1, 2]) == (3,)


def test_topk_k_larger_than_length_sorts_descending():
    assert topk(5, [3, 1, 2]) == (3, 2, 1)


def test_topk_zero_gives_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_empty_input_gives_empty_tuple():
    assert topk(2, []) == ()


def test_topk_generator_input():
    assert topk(2, (x for x in [1, 5, 3])) == (5, 3)


def test_topk_duplicates_are_kept():
    assert topk(2, [1, 5, 5, 2]) == (5, 5)


def test_topk_explicit_key_none_matches_default():
    assert topk(2, [1, 100, 10], key=None) == (100, 10)


def test_topk_callable_key_is_wrapped_in_getter_pinned():
    # Pinned: callable keys are passed through getter(), so len is used as
    # an index into each string and raises TypeError (docstring claims a
    # result, but the code does not produce it).
    with pytest.raises(TypeError):
        topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len)


def test_topk_callable_key_single_result_path_raises_typeerror_pinned():
    with pytest.raises(TypeError):
        topk(1, ['Alice', 'Bob'], key=len)


def test_topk_non_callable_key_raises_typeerror():
    with pytest.raises(TypeError):
        topk(1, [{'a': 1}], key='a')


def test_topk_callable_key_on_empty_input_returns_empty():
    assert topk(2, [], key=len) == ()


# ---------------------------------------------------------------- peek / peekn


def test_peek_returns_first_and_restores_sequence():
    head, rest_seq = peek([0, 1, 2, 3, 4])
    assert head == 0
    assert list(rest_seq) == [0, 1, 2, 3, 4]


def test_peek_iterator_input():
    head, rest_seq = peek(iter([1, 2]))
    assert head == 1
    assert list(rest_seq) == [1, 2]


def test_peek_string_input():
    head, rest_seq = peek('ab')
    assert head == 'a'
    assert list(rest_seq) == ['a', 'b']


def test_peek_empty_raises_stopiteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_two_items_doc_example():
    first_two, rest_seq = peekn(2, [0, 1, 2, 3, 4])
    assert first_two == (0, 1)
    assert list(rest_seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    peeked, rest_seq = peekn(0, [1, 2])
    assert peeked == ()
    assert list(rest_seq) == [1, 2]


def test_peekn_more_than_available():
    peeked, rest_seq = peekn(5, [1, 2])
    assert peeked == (1, 2)
    assert list(rest_seq) == [1, 2]


def test_peekn_empty_iterator():
    peeked, rest_seq = peekn(2, iter([]))
    assert peeked == ()
    assert list(rest_seq) == []


def test_peekn_iterator_consumes_only_peeked_items_then_restores():
    peeked, rest_seq = peekn(2, iter([1, 2, 3]))
    assert peeked == (1, 2)
    assert list(rest_seq) == [1, 2, 3]


def test_peekn_negative_raises_valueerror():
    with pytest.raises(ValueError):
        peekn(-1, [1])


# ---------------------------------------------------------------- random_sample


def test_random_sample_int_seed_doc_example():
    seq = list(range(100))
    assert list(random_sample(0.1, seq, random_state=2016)) == RANDOM_2016_EXPECTED


def test_random_sample_int_seed_is_repeatable():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run == RANDOM_2016_EXPECTED


def test_random_sample_random_instance_matches_int_seed():
    seq = list(range(100))
    result = list(random_sample(0.1, seq, random_state=Random(2016)))
    assert result == RANDOM_2016_EXPECTED


def test_random_sample_probability_zero_gives_empty():
    assert list(random_sample(0.0, range(10), random_state=1)) == []


def test_random_sample_probability_one_keeps_everything():
    seq = [1, 2, 3]
    assert list(random_sample(1.0, seq, random_state=1)) == [1, 2, 3]


def test_random_sample_probability_one_without_seed():
    assert list(random_sample(1.0, [4, 5])) == [4, 5]


def test_random_sample_probability_zero_without_seed():
    assert list(random_sample(0.0, [4, 5])) == []


def test_random_sample_constant_random_below_prob_keeps_all():
    assert list(random_sample(0.5, [1, 2, 3], random_state=_Const(0.2))) == [1, 2, 3]


def test_random_sample_constant_random_above_prob_drops_all():
    assert list(random_sample(0.1, [1, 2, 3], random_state=_Const(0.2))) == []


def test_random_sample_boundary_random_equal_to_prob_is_excluded():
    # Condition is strict: random() < prob.
    assert list(random_sample(0.1, [1, 2], random_state=_Const(0.1))) == []


def test_random_sample_scripted_random_values_in_order():
    result = list(random_sample(0.1, ['a', 'b', 'c'],
                                random_state=_Scripted([0.05, 0.5, 0.01])))
    assert result == ['a', 'c']


def test_random_sample_returns_lazy_filter_iterator():
    result = random_sample(0.5, [1, 2], random_state=_Const(0.2))
    assert iter(result) is result


def test_random_sample_default_random_state_runs_with_extremes():
    assert list(random_sample(0.0, [1, 2, 3])) == []
    assert list(random_sample(1.0, [1, 2, 3])) == [1, 2, 3]


# ---------------------------------------------------------------- tail


def test_tail_list_doc_example():
    assert toolz.itertoolz.tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_single_element():
    assert toolz.itertoolz.tail(1, [1, 2, 3]) == [3]


def test_tail_zero_returns_whole_list_pinned():
    # Pinned: seq[-0:] is seq[0:], so n=0 returns everything.
    assert tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_n_larger_than_length_returns_all():
    assert tail(5, [1, 2]) == [1, 2]


def test_tail_string_slices():
    assert tail(2, 'ABC') == 'BC'


def test_tail_tuple_slices_to_tuple():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_range_slices_lazily_to_range():
    assert list(tail(2, range(5))) == [3, 4]


def test_tail_iterator_uses_deque_and_returns_tuple():
    assert tail(2, iter([1, 2, 3])) == (2, 3)


def test_tail_zero_on_iterator_returns_empty_tuple_and_exhausts():
    it = iter([1, 2, 3])
    assert tail(0, it) == ()
    assert list(it) == []


def test_tail_iterator_shorter_than_n():
    assert tail(10, iter([1, 2])) == (1, 2)


def test_tail_empty_iterator():
    assert tail(2, iter([])) == ()


def test_tail_dict_uses_keyerror_or_typeerror_fallback():
    assert tail(1, {'a': 1, 'b': 2}) == ('b',)


def test_tail_negative_n_on_list_pinned_quirk():
    # Pinned: seq[--1:] is seq[1:].
    assert tail(-1, [1, 2, 3]) == [2, 3]


def test_tail_negative_n_on_iterator_raises_valueerror():
    with pytest.raises(ValueError):
        tail(-1, iter([1, 2]))

import pytest
from itertools import count, islice
from operator import add, mul
from random import Random

from toolz.itertoolz import (
    remove, accumulate, groupby, merge_sorted, interleave, unique, isiterable,
    isdistinct, take, drop, take_nth, first, second, nth, last, get, concat,
    concatv, mapcat, cons, interpose, frequencies, reduceby, iterate,
    sliding_window, partition, partition_all, count as count_items, pluck,
    join, tail, diff, topk, peek, peekn, random_sample, rest, getter, no_pad,
    _get, _merge_sorted_binary, _merge_sorted_binary_key,
)


def iseven(x):
    return x % 2 == 0


def identity(x):
    return x


class _Stub:
    """Object exposing the ``random`` method used by random_sample."""

    def __init__(self, values):
        self._values = list(values)
        self.calls = 0

    def random(self):
        self.calls += 1
        return self._values.pop(0)


# ---------------------------------------------------------------- remove

def test_remove_drops_items_matching_predicate():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_gives_empty():
    assert list(remove(iseven, [])) == []


def test_remove_never_matching_predicate_keeps_all():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_always_matching_predicate_drops_all():
    assert list(remove(lambda x: True, [1, 2])) == []


def test_remove_returns_lazy_iterator():
    it = remove(iseven, [1, 2])
    assert iter(it) is it


# ---------------------------------------------------------------- accumulate

def test_accumulate_add_running_sum():
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_running_product():
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value():
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_initial_on_empty_sequence_yields_initial():
    assert list(accumulate(add, [], 1)) == [1]


def test_accumulate_initial_zero_on_empty_sequence():
    assert list(accumulate(add, [], 0)) == [0]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(add, [])) == []


def test_accumulate_single_element_without_initial():
    assert list(accumulate(add, [7])) == [7]


def test_accumulate_single_element_with_initial():
    assert list(accumulate(add, [5], 10)) == [10, 15]


# ---------------------------------------------------------------- groupby

def test_groupby_callable_key_length():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_predicate_key():
    assert groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7],
        True: [2, 4, 6, 8],
    }


def test_groupby_string_key_indexes_dicts():
    people = [{'name': 'Alice', 'gender': 'F'},
              {'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}]
    assert groupby('gender', people) == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}],
    }


def test_groupby_list_key_builds_tuple_keys():
    assert groupby([0], [('a', 1), ('a', 2), ('b', 3)]) == {
        ('a',): [('a', 1), ('a', 2)],
        ('b',): [('b', 3)],
    }


def test_groupby_empty_sequence_gives_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_values_are_plain_lists():
    result = groupby(iseven, [1, 2])
    assert type(result[True]) is list
    assert type(result[False]) is list


# ---------------------------------------------------------------- merge_sorted

def test_merge_sorted_no_sequences_gives_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_is_passed_through():
    assert list(merge_sorted([1, 2, 3])) == [1, 2, 3]


def test_merge_sorted_single_iterator_passed_through():
    assert list(merge_sorted(iter([1, 2]))) == [1, 2]


def test_merge_sorted_two_sequences_doc_example():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_strings_keeps_all_duplicates():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_three_sequences():
    assert list(merge_sorted([1, 4, 7], [2, 5, 8], [3, 6, 9])) == list(range(1, 10))


def test_merge_sorted_second_empty():
    assert list(merge_sorted([1, 2, 3], [])) == [1, 2, 3]


def test_merge_sorted_first_empty():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_second_exhausted_mid_merge():
    assert list(merge_sorted([1, 10, 11], [5, 6])) == [1, 5, 6, 10, 11]


def test_merge_sorted_remaining_first_sequence_tail():
    assert list(merge_sorted([1, 5], [2, 3])) == [1, 2, 3, 5]


def test_merge_sorted_returns_lazy_iterator():
    it = merge_sorted([1], [2])
    assert iter(it) is it


def test_merge_sorted_key_doc_example():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_key_two_sequences():
    assert list(merge_sorted([1, 4], [2, 3], key=lambda x: x)) == [1, 2, 3, 4]


def test_merge_sorted_key_three_sequences():
    assert list(merge_sorted([1, 4], [2, 5], [3, 6], key=lambda x: x)) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_key_first_empty():
    assert list(merge_sorted([], [1, 2], key=lambda x: x)) == [1, 2]


def test_merge_sorted_key_second_empty():
    assert list(merge_sorted([1, 2], [], key=lambda x: x)) == [1, 2]


def test_merge_sorted_key_ties_prefer_earlier_sequence():
    result = list(merge_sorted([(1, 'a')], [(1, 'b')], key=lambda p: p[0]))
    assert result == [(1, 'a'), (1, 'b')]


def test_private_merge_sorted_binary_two_sequences():
    assert list(_merge_sorted_binary(([1, 3], [2]))) == [1, 2, 3]


def test_private_merge_sorted_binary_four_sequences():
    assert list(_merge_sorted_binary(([1], [2], [3], [4]))) == [1, 2, 3, 4]


def test_private_merge_sorted_binary_key_two_sequences():
    assert list(_merge_sorted_binary_key(([1, 3], [2]), lambda x: x)) == [1, 2, 3]


# ---------------------------------------------------------------- interleave

def test_interleave_two_lists_doc_example():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_stops_at_shortest_tail():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_no_sequences_gives_empty():
    assert list(interleave([])) == []


def test_interleave_all_empty_sequences_gives_empty():
    assert list(interleave([[], []])) == []


def test_interleave_first_empty_skips_it():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_uneven_lengths():
    assert list(interleave([[1, 2, 3], [4, 5], [6]])) == [1, 4, 6, 2, 5, 3]


def test_interleave_infinite_sequences():
    result = list(islice(interleave([count(0), count(100)]), 6))
    assert result == [0, 100, 1, 101, 2, 102]


def test_interleave_returns_lazy_iterator():
    it = interleave([[1], [2]])
    assert iter(it) is it


# ---------------------------------------------------------------- unique

def test_unique_without_duplicates_is_identity():
    assert list(unique((1, 2, 3))) == [1, 2, 3]


def test_unique_removes_duplicates_keeping_first_occurrence():
    assert list(unique([3, 1, 3, 2, 1])) == [3, 1, 2]


def test_unique_doc_example():
    assert list(unique((1, 2, 1, 3))) == [1, 2, 3]


def test_unique_empty_gives_empty():
    assert list(unique([])) == []


def test_unique_all_same_gives_single_item():
    assert list(unique([1, 1, 1])) == [1]


def test_unique_with_key_doc_example():
    assert list(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ['cat', 'mouse']


def test_unique_with_key_uses_key_for_comparison_not_value():
    assert list(unique([1, 3, 2, 4], key=iseven)) == [1, 2]


# ---------------------------------------------------------------- isiterable

def test_isiterable_list_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_true():
    assert isiterable('abc') is True


def test_isiterable_iterator_true():
    assert isiterable(iter([])) is True


def test_isiterable_dict_true():
    assert isiterable({'a': 1}) is True


def test_isiterable_int_false():
    assert isiterable(5) is False


def test_isiterable_none_false():
    assert isiterable(None) is False


def test_isiterable_float_false():
    assert isiterable(3.5) is False


# ---------------------------------------------------------------- isdistinct

def test_isdistinct_distinct_list_true():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_duplicate_list_false():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeat_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_unique_true():
    assert isdistinct("World") is True


def test_isdistinct_empty_true():
    assert isdistinct([]) is True


def test_isdistinct_iterator_distinct_true():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_duplicate_false():
    assert isdistinct(iter([1, 1])) is False


def test_isdistinct_generator_duplicate_false():
    assert isdistinct(x for x in [1, 2, 1]) is False


def test_isdistinct_set_true():
    assert isdistinct({1, 2}) is True


# ---------------------------------------------------------------- take / drop / take_nth

def test_take_doc_example():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_gives_empty():
    assert list(take(0, [1, 2, 3])) == []


def test_take_more_than_length_gives_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_from_iterator():
    assert list(take(2, iter([4, 5, 6]))) == [4, 5]


def test_take_from_infinite_sequence():
    assert list(take(3, count(7))) == [7, 8, 9]


def test_drop_doc_example():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_gives_all():
    assert list(drop(0, [1, 2, 3])) == [1, 2, 3]


def test_drop_more_than_length_gives_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_from_infinite_sequence():
    assert list(islice(drop(3, count(0)), 2)) == [3, 4]


def test_take_nth_doc_example():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_all():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_on_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_empty_gives_empty():
    assert list(take_nth(2, [])) == []


# ---------------------------------------------------------------- first / second / nth / last

def test_first_string():
    assert first('ABC') == 'A'


def test_first_list():
    assert first([7, 8]) == 7


def test_first_iterator():
    assert first(iter([9, 10])) == 9


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_string():
    assert second('ABC') == 'B'


def test_second_list():
    assert second([1, 2, 3]) == 2


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_nth_doc_example():
    assert nth(1, 'ABC') == 'B'


def test_nth_zero_on_list():
    assert nth(0, [5]) == 5


def test_nth_on_tuple():
    assert nth(2, (1, 2, 3)) == 3


def test_nth_on_iterator():
    assert nth(2, iter([1, 2, 3])) == 3


def test_nth_on_generator():
    assert nth(1, (x for x in 'xy')) == 'y'


def test_nth_out_of_range_on_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_out_of_range_on_iterator_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1, 2]))


def test_last_string_doc_example():
    assert last('ABC') == 'C'


def test_last_list():
    assert last([1, 2, 3]) == 3


def test_last_single_element_list():
    assert last([9]) == 9


def test_last_iterator():
    assert last(iter(range(5))) == 4


def test_rest_list_drops_first():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_rest_single_element_gives_empty():
    assert list(rest([1])) == []


# ---------------------------------------------------------------- tail

def test_tail_list_doc_example():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_n_greater_than_length_gives_whole_list():
    assert tail(10, [1, 2]) == [1, 2]


def test_tail_empty_list_gives_empty():
    assert tail(2, []) == []


def test_tail_zero_on_iterator_gives_empty_tuple():
    assert tail(0, iter([1, 2, 3])) == ()


def test_tail_zero_on_list_gives_empty():
    # BUG CHECK: seq[-0:] is seq[0:], which returns the whole list.
    assert list(tail(0, [1, 2, 3])) == []


def test_tail_iterator_returns_tuple_of_last_items():
    assert tail(2, iter(range(5))) == (3, 4)


def test_tail_iterator_n_greater_than_length():
    assert tail(5, iter(range(2))) == (0, 1)


def test_tail_string_returns_suffix():
    assert tail(2, 'ABC') == 'BC'


# ---------------------------------------------------------------- get / _get / getter

def test_get_index_on_string_doc_example():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_on_string():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_single_index_list_returns_tuple():
    assert get([0], 'ABC') == ('A',)


def test_get_empty_index_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_dict_key():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_list_of_dict_keys():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_single_key_list_returns_tuple():
    phonebook = {'Alice': '555-1234'}
    assert get(['Alice'], phonebook) == ('555-1234',)


def test_get_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        get('Dennis', {'Alice': 1})


def test_get_missing_key_returns_default():
    assert get('Dennis', {'Alice': 1}, None) is None


def test_get_list_with_missing_key_and_default():
    phonebook = {'Alice': '555-1234'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


def test_get_list_with_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['Alice', 'Dennis'], {'Alice': 1})


def test_get_single_missing_key_list_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['Dennis'], {'Alice': 1})


def test_get_index_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        get(5, [1, 2])


def test_get_index_out_of_range_returns_default():
    assert get(5, [1, 2], 'x') == 'x'


def test_get_list_index_with_default_fills_missing_positions():
    assert get([0, 5], [1, 2], 'x') == (1, 'x')


def test_get_empty_list_with_default_gives_empty_tuple():
    assert get([], 'ABC', 'x') == ()


def test_get_non_list_type_error_with_default_returns_default():
    assert get(1.5, [1, 2, 3], 'd') == 'd'


def test_get_non_list_type_error_without_default_reraises():
    with pytest.raises(TypeError):
        get(1.5, [1, 2, 3])


def test_private_get_returns_value():
    assert _get(0, [9], 'd') == 9


def test_private_get_missing_key_returns_default():
    assert _get('k', {}, 'd') == 'd'


def test_private_get_index_error_returns_default():
    assert _get(3, [1], 'd') == 'd'


def test_getter_scalar_index():
    assert getter(0)([5, 6]) == 5


def test_getter_scalar_key():
    assert getter('k')({'k': 1}) == 1


def test_getter_single_item_list_returns_tuple():
    assert getter([1])([5, 6]) == (6,)


def test_getter_multi_item_list_returns_tuple():
    assert getter([0, 2])([5, 6, 7]) == (5, 7)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])([5, 6]) == ()


def test_no_pad_sentinel_is_string():
    assert isinstance(no_pad, str)


# ---------------------------------------------------------------- concat / concatv / mapcat / cons / interpose

def test_concat_doc_example():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_gives_empty():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_iterables():
    assert list(concat(x for x in [[1], [2]])) == [1, 2]


def test_concat_infinite_first_sequence():
    assert list(islice(concat([count(0)]), 3)) == [0, 1, 2]


def test_concatv_no_arguments_gives_empty():
    assert list(concatv()) == []


def test_concatv_lists():
    assert list(concatv([1], [2, 3])) == [1, 2, 3]


def test_concatv_strings():
    assert list(concatv('ab', 'c')) == ['a', 'b', 'c']


def test_mapcat_doc_example():
    result = list(mapcat(lambda s: [c.upper() for c in s],
                         [["a", "b"], ["c", "d", "e"]]))
    assert result == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_duplicates_each_item():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_mapcat_empty_gives_empty():
    assert list(mapcat(lambda x: x, [])) == []


def test_cons_doc_example():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_into_empty_gives_single_element():
    assert list(cons(0, [])) == [0]


def test_cons_string_tail():
    assert list(cons('a', 'bc')) == ['a', 'b', 'c']


def test_cons_infinite_tail():
    assert list(islice(cons(0, count(1)), 3)) == [0, 1, 2]


def test_interpose_doc_example():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_gives_element_alone():
    assert list(interpose('x', [1])) == [1]


def test_interpose_two_elements():
    assert list(interpose('x', [1, 2])) == [1, 'x', 2]


def test_interpose_string_sequence_with_comma():
    assert list(interpose(',', 'abc')) == ['a', ',', 'b', ',', 'c']


def test_interpose_empty_sequence_gives_empty():
    # BUG CHECK: next() on the empty chain raises StopIteration eagerly.
    assert list(interpose("a", [])) == []


# ---------------------------------------------------------------- frequencies

def test_frequencies_doc_example():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_gives_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_returns_plain_dict():
    assert type(frequencies([1, 1])) is dict


# ---------------------------------------------------------------- reduceby

def test_reduceby_add_with_predicate_key_doc_example():
    assert reduceby_result(iseven, add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def reduceby_result(key, binop, seq, *init):
    from toolz.itertoolz import reduceby
    return reduceby(key, binop, seq, *init)


def test_reduceby_mul_doc_example():
    assert reduceby_result(iseven, mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_string_key_with_dict_items():
    projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},
                {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
                {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
                {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]
    result = reduceby_result('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_factory_doc_example():
    def set_add(s, i):
        s.add(i)
        return s
    result = reduceby_result(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_constant_init_value():
    assert reduceby_result(iseven, add, [1, 2, 3, 4, 5], 10) == {False: 19, True: 16}


def test_reduceby_list_factory_init():
    result = reduceby_result(lambda x: x % 2, lambda acc, x: acc + [x], [1, 2, 3], list)
    assert result == {1: [1, 3], 0: [2]}


def test_reduceby_without_init_uses_first_item_of_group():
    assert reduceby_result(iseven, add, [1, 3, 2]) == {False: 4, True: 2}


def test_reduceby_empty_sequence_without_init():
    assert reduceby_result(iseven, add, []) == {}


def test_reduceby_empty_sequence_with_init():
    assert reduceby_result(iseven, add, [], 0) == {}


# ---------------------------------------------------------------- iterate

def test_iterate_doubling_powers_of_two():
    assert list(islice(iterate(lambda x: x * 2, 1), 5)) == [1, 2, 4, 8, 16]


def test_iterate_increment_from_zero():
    assert list(islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_applies_function_lazily():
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

def test_sliding_window_doc_example():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_size_three_on_range():
    assert list(sliding_window(3, range(5))) == [(0, 1, 2), (1, 2, 3), (2, 3, 4)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_sequence_shorter_than_window_gives_empty():
    assert list(sliding_window(2, [1])) == []


def test_sliding_window_empty_gives_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_string():
    assert list(sliding_window(2, 'abc')) == [('a', 'b'), ('b', 'c')]


# ---------------------------------------------------------------- partition / partition_all

def test_partition_doc_example():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_by_default():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_with_none_pad_fills_tail():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_with_custom_pad_fills_tail():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=0)) == [(1, 2), (3, 4), (5, 0)]


def test_partition_explicit_no_pad_drops_tail():
    assert list(partition(2, [1, 2, 3], pad=no_pad)) == [(1, 2)]


def test_partition_length_three_drops_remainder():
    assert list(partition(3, [1, 2, 3, 4, 5])) == [(1, 2, 3)]


def test_partition_n_larger_than_sequence_gives_empty():
    assert list(partition(5, [1, 2])) == []


def test_partition_empty_gives_empty():
    assert list(partition(2, [])) == []


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_iterator_input():
    assert list(partition(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_doc_example():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_longer_final_remainder():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7])) == [(1, 2, 3), (4, 5, 6), (7,)]


def test_partition_all_sequence_shorter_than_n():
    assert list(partition_all(3, [1, 2])) == [(1, 2)]


def test_partition_all_size_one():
    assert list(partition_all(1, [1, 2])) == [(1,), (2,)]


def test_partition_all_empty_gives_empty():
    assert list(partition_all(2, [])) == []


def test_partition_all_single_element():
    assert list(partition_all(2, [1])) == [(1,)]


def test_partition_all_generator_exact_multiple():
    assert list(partition_all(2, (x for x in [1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_generator_short_final_tuple():
    # BUG CHECK: binary search uses (lo - hi) // 2 instead of (lo + hi) // 2,
    # so the final tuple is truncated to () instead of (5,).
    assert list(partition_all(2, (x for x in [1, 2, 3, 4, 5]))) == [(1, 2), (3, 4), (5,)]


# ---------------------------------------------------------------- count

def test_count_list():
    assert count_items([1, 2, 3]) == 3


def test_count_empty_list():
    assert count_items([]) == 0


def test_count_iterator_consumes_and_counts():
    assert count_items(iter([1, 2])) == 2


def test_count_generator():
    assert count_items(x for x in range(5)) == 5


def test_count_string():
    assert count_items('abc') == 3


def test_count_dict_uses_len():
    assert count_items({'a': 1, 'b': 2}) == 2


def test_count_empty_iterator():
    assert count_items(iter([])) == 0


# ---------------------------------------------------------------- pluck

def test_pluck_doc_string_key():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_doc_list_of_indices():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_scalar_index():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_item_list_returns_tuples():
    assert list(pluck(['a'], [{'a': 1}])) == [(1,)]


def test_pluck_default_for_missing_key():
    assert list(pluck('x', [{'x': 1}, {}], default=0)) == [1, 0]


def test_pluck_default_for_out_of_range_index():
    assert list(pluck(1, [[1, 2], []], 'd')) == [2, 'd']


def test_pluck_list_of_keys_with_default():
    assert list(pluck(['a', 'b'], [{'a': 1}], default=None)) == [(1, None)]


def test_pluck_missing_key_without_default_raises():
    with pytest.raises(KeyError):
        list(pluck('x', [{}]))


# ---------------------------------------------------------------- join

def test_join_inner_identity_keys():
    assert list(join(identity, [1, 2, 3], identity, [2, 3, 4])) == [(2, 2), (3, 3)]


def test_join_inner_multiple_left_matches():
    assert list(join(identity, [1, 1, 2], identity, [1, 3])) == [(1, 1), (1, 1)]


def test_join_inner_no_matches_gives_empty():
    assert list(join(identity, [1], identity, [2])) == []


def test_join_inner_empty_left_gives_empty():
    assert list(join(identity, [], identity, [1, 2])) == []


def test_join_inner_index_keys():
    result = list(join(0, [('a', 1), ('b', 2)], 0, [('a', 'x'), ('c', 'y')]))
    assert result == [(('a', 1), ('a', 'x'))]


def test_join_inner_mixed_callable_and_identity_keys():
    result = list(join(lambda p: p[0], [('a', 1)], lambda q: q, ['a']))
    assert result == [(('a', 1), 'a')]


def test_join_full_outer_doc_example():
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert result == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_full_outer_empty_left():
    result = list(join(identity, [], identity, [1, 2],
                       left_default=None, right_default=None))
    assert result == [(None, 1), (None, 2)]


def test_join_left_outer_keeps_unmatched_left_items():
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4], right_default=None))
    assert result == [(2, 2), (3, 3), (1, None)]


def test_join_right_outer_keeps_unmatched_right_items():
    # BUG CHECK: right-join branch has inverted condition and indexes a plain dict.
    result = list(join(identity, [2, 3], identity, [1, 2, 3], left_default=None))
    assert result == [(None, 1), (2, 2), (3, 3)]


def test_join_right_outer_all_matched_pairs_with_left():
    # BUG CHECK: matched keys are emitted with left_default instead of the match.
    assert list(join(identity, [2], identity, [2], left_default=None)) == [(2, 2)]


# ---------------------------------------------------------------- diff

def test_diff_doc_example():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_with_default_pads_shorter():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_with_key_doc_example():
    result = list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
    assert result == [('bananas', 'Oranges')]


def test_diff_identical_sequences_gives_empty():
    assert list(diff([1, 2], [1, 2])) == []


def test_diff_three_sequences():
    assert list(diff([1, 2], [1, 3], [1, 4])) == [(2, 3, 4)]


def test_diff_default_pads_when_first_is_shorter():
    assert list(diff([1], [1, 2], default=0)) == [(0, 2)]


def test_diff_no_sequences_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


def test_diff_single_list_of_sequences_is_unpacked():
    # BUG CHECK: the single-argument branch indexes seqs[1] instead of seqs[0].
    assert list(diff([[1, 2, 3], [1, 2, 10]])) == [(3, 10)]


def test_diff_single_non_list_sequence_raises_type_error():
    with pytest.raises(TypeError):
        list(diff((1, 2, 3)))


# ---------------------------------------------------------------- topk

def test_topk_doc_example():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_returns_tuple():
    assert isinstance(topk(2, [1, 2, 3]), tuple)


def test_topk_k_larger_than_sequence_returns_all_sorted_desc():
    assert topk(5, [2, 1]) == (2, 1)


def test_topk_zero_gives_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_empty_sequence_gives_empty_tuple():
    assert topk(3, []) == ()


def test_topk_keeps_duplicates():
    assert topk(3, [2, 2, 1]) == (2, 2, 1)


def test_topk_callable_key_doc_example():
    # BUG CHECK: callable keys are wrapped in getter() instead of being used directly.
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_index_key_selects_by_item_index():
    # BUG CHECK: non-callable keys (indices) are never wrapped in getter().
    assert topk(1, [[1, 9], [2, 3]], key=0) == ([2, 3],)


# ---------------------------------------------------------------- peek / peekn

def test_peek_doc_example():
    seq = [0, 1, 2, 3, 4]
    item, rest_seq = peek(seq)
    assert item == 0
    assert list(rest_seq) == [0, 1, 2, 3, 4]


def test_peek_single_element():
    item, rest_seq = peek([9])
    assert item == 9
    assert list(rest_seq) == [9]


def test_peek_iterator_keeps_all_elements():
    item, rest_seq = peek(iter([1, 2]))
    assert item == 1
    assert list(rest_seq) == [1, 2]


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_doc_example():
    first_two, seq = peekn(2, [0, 1, 2, 3, 4])
    assert first_two == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_n_larger_than_sequence():
    peeked, seq = peekn(5, [1, 2])
    assert peeked == (1, 2)
    assert list(seq) == [1, 2]


def test_peekn_zero_gives_empty_tuple():
    peeked, seq = peekn(0, [1, 2])
    assert peeked == ()
    assert list(seq) == [1, 2]


def test_peekn_iterator_input():
    peeked, seq = peekn(1, iter([7, 8]))
    assert peeked == (7,)
    assert list(seq) == [7, 8]


# ---------------------------------------------------------------- random_sample

def test_random_sample_probability_one_keeps_everything():
    assert list(random_sample(1.0, range(10), random_state=1)) == list(range(10))


def test_random_sample_probability_zero_keeps_nothing():
    assert list(random_sample(0.0, range(10), random_state=1)) == []


def test_random_sample_same_seed_is_deterministic():
    a = list(random_sample(0.3, range(100), random_state=2016))
    b = list(random_sample(0.3, range(100), random_state=2016))
    assert a == b


def test_random_sample_int_seed_matches_random_instance():
    by_seed = list(random_sample(0.3, range(100), random_state=2016))
    by_object = list(random_sample(0.3, range(100), random_state=Random(2016)))
    assert by_seed == by_object


def test_random_sample_uses_random_method_of_object():
    stub = _Stub([0.1, 0.6, 0.4])
    assert list(random_sample(0.5, ['a', 'b', 'c'], random_state=stub)) == ['a', 'c']


def test_random_sample_threshold_is_strict():
    stub = _Stub([0.5])
    assert list(random_sample(0.5, ['a'], random_state=stub)) == []


def test_random_sample_returns_lazy_iterator():
    stub = _Stub([0.1, 0.1])
    result = random_sample(0.5, ['a', 'b'], random_state=stub)
    assert iter(result) is result
    assert stub.calls == 0


def test_random_sample_draws_once_per_item():
    stub = _Stub([0.1, 0.9, 0.2])
    assert list(random_sample(0.5, ['a', 'b', 'c'], random_state=stub)) == ['a', 'c']
    assert stub.calls == 3


def test_random_sample_unseeded_probability_one_keeps_all():
    assert list(random_sample(1.0, [1, 2])) == [1, 2]

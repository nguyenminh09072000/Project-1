import itertools
import operator
import random

import pytest

import toolz.itertoolz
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


def _iseven(x):
    return x % 2 == 0


def _identity(x):
    return x


PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}


class _FakeRandom(object):
    """Deterministic stand-in for a random_state object."""

    def __init__(self, values):
        self._values = list(values)
        self.calls = 0

    def random(self):
        value = self._values[self.calls]
        self.calls += 1
        return value


# ---------------------------------------------------------------- remove

def test_remove_drops_items_matching_predicate():
    assert list(remove(_iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_returns_empty():
    assert list(remove(_iseven, [])) == []


def test_remove_never_matching_predicate_keeps_all():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_always_matching_predicate_drops_all():
    assert list(remove(lambda x: True, [1, 2])) == []


# ---------------------------------------------------------------- accumulate

def test_accumulate_add_running_sum():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_running_product():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_yields_initial_first():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_with_initial_yields_only_initial():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_single_item_without_initial():
    assert list(accumulate(operator.add, [7])) == [7]


def test_accumulate_initial_none_is_used_as_value():
    def binop(a, b):
        return b if a is None else a + b
    assert list(accumulate(binop, [1, 2], None)) == [None, 1, 3]


def test_accumulate_is_lazy_and_accepts_iterator():
    calls = []

    def binop(a, b):
        calls.append((a, b))
        return a + b

    gen = accumulate(binop, iter([1, 2, 3]))
    assert calls == []
    assert next(gen) == 1
    assert calls == []
    assert next(gen) == 3
    assert calls == [(1, 2)]


# ---------------------------------------------------------------- groupby

def test_groupby_callable_key_groups_items_into_lists():
    assert groupby(len, ['Bob', 'Dan', 'Alice']) == {3: ['Bob', 'Dan'], 5: ['Alice']}


def test_groupby_preserves_input_order_within_groups():
    assert groupby(_iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7], True: [2, 4, 6, 8]}


def test_groupby_empty_input_returns_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_non_callable_key_indexes_members():
    people = [{'name': 'Alice', 'gender': 'F'},
              {'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}]
    assert groupby('gender', people) == {'F': [people[0]],
                                         'M': [people[1], people[2]]}


def test_groupby_integer_key_indexes_tuples():
    data = [(1, 'a'), (1, 'b'), (2, 'c')]
    assert groupby(0, data) == {1: [(1, 'a'), (1, 'b')], 2: [(2, 'c')]}


def test_groupby_single_group_values_are_lists():
    result = groupby(lambda x: 'k', [1, 2])
    assert result == {'k': [1, 2]}
    assert type(result['k']) is list


# ---------------------------------------------------------------- merge_sorted

def test_merge_sorted_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_returned_unchanged():
    assert list(merge_sorted([1, 2, 3])) == [1, 2, 3]


def test_merge_sorted_two_sequences_interleave_in_order():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_sequences():
    assert list(merge_sorted([1, 4], [2, 5], [3, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_strings_keep_duplicates_in_order():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_first_sequence_empty():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_second_sequence_empty():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_all_sequences_empty():
    assert list(merge_sorted([], [], [])) == []


def test_merge_sorted_first_sequence_entirely_smaller():
    assert list(merge_sorted([1, 2], [5, 6])) == [1, 2, 5, 6]


def test_merge_sorted_accepts_iterators():
    assert list(merge_sorted(iter([1, 3]), iter([2]))) == [1, 2, 3]


def test_merge_sorted_is_lazy_over_infinite_inputs():
    result = itertools.islice(
        merge_sorted(itertools.count(0, 2), itertools.count(1, 2)), 5)
    assert list(result) == [0, 1, 2, 3, 4]


def test_merge_sorted_with_key_doc_example():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_with_key_three_sequences():
    assert list(merge_sorted([1, 4], [2, 5], [3, 6], key=_identity)) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_with_key_single_sequence_unchanged():
    assert list(merge_sorted([1, 2, 3], key=_identity)) == [1, 2, 3]


def test_merge_sorted_with_key_second_sequence_empty():
    assert list(merge_sorted([1, 2], [], key=_identity)) == [1, 2]


def test_merge_sorted_with_key_first_sequence_empty():
    assert list(merge_sorted([], [1, 2], key=_identity)) == [1, 2]


def test_merge_sorted_binary_helper_merges_two_sequences():
    assert list(toolz.itertoolz._merge_sorted_binary(([1, 3], [2]))) == [1, 2, 3]


def test_merge_sorted_binary_helper_handles_duplicates():
    assert ''.join(toolz.itertoolz._merge_sorted_binary(('abc', 'abc'))) == 'aabbcc'


def test_merge_sorted_binary_helper_three_sequences():
    result = toolz.itertoolz._merge_sorted_binary(([1, 4], [2, 5], [3, 6]))
    assert list(result) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_binary_key_helper_doc_example():
    result = toolz.itertoolz._merge_sorted_binary_key(([2, 3], [1, 3]),
                                                      lambda x: x // 3)
    assert list(result) == [2, 1, 3, 3]


# ---------------------------------------------------------------- interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_with_unequal_lengths():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_shorter_first_sequence():
    assert list(interleave([[1], [2, 3, 4]])) == [1, 2, 3, 4]


def test_interleave_longer_first_sequence_skips_exhausted():
    assert list(interleave([[1, 2, 3], [4]])) == [1, 4, 2, 3]


def test_interleave_empty_outer_sequence():
    assert list(interleave([])) == []


def test_interleave_empty_inner_sequence():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_three_sequences():
    assert list(interleave([[1, 4], [2, 5], [3, 6]])) == [1, 2, 3, 4, 5, 6]


def test_interleave_infinite_sequences_are_lazy():
    result = itertools.islice(interleave([itertools.count(), itertools.count(10)]), 6)
    assert list(result) == [0, 10, 1, 11, 2, 12]


# ---------------------------------------------------------------- unique

def test_unique_removes_duplicates_keeping_first_occurrence():
    assert list(unique([3, 1, 3, 2, 1])) == [3, 1, 2]


def test_unique_tuple_input():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_with_key_function():
    assert list(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ['cat', 'mouse']


def test_unique_with_key_treats_case_insensitively():
    assert list(unique(['a', 'A', 'b'], key=str.lower)) == ['a', 'b']


def test_unique_empty_input():
    assert list(unique([])) == []


def test_unique_is_lazy_on_infinite_input():
    assert list(itertools.islice(unique(itertools.cycle([1, 2])), 2)) == [1, 2]


# ---------------------------------------------------------------- isiterable

def test_isiterable_true_for_builtin_iterables():
    assert isiterable([1, 2, 3]) is True
    assert isiterable('abc') is True
    assert isiterable((1,)) is True
    assert isiterable({'a': 1}) is True
    assert isiterable(x for x in []) is True


def test_isiterable_false_for_non_iterables():
    assert isiterable(5) is False
    assert isiterable(5.0) is False
    assert isiterable(None) is False
    assert isiterable(object()) is False


# ---------------------------------------------------------------- isdistinct

def test_isdistinct_list_all_unique():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_list_with_duplicate():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_character():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_unique():
    assert isdistinct("World") is True


def test_isdistinct_empty_list_is_true():
    assert isdistinct([]) is True


def test_isdistinct_tuple_with_duplicate():
    assert isdistinct((1, 1)) is False


def test_isdistinct_iterator_all_unique():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_with_duplicate():
    assert isdistinct(iter([1, 2, 1])) is False


# ---------------------------------------------------------------- take / drop / take_nth

def test_take_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_returns_empty():
    assert list(take(0, [1, 2])) == []


def test_take_more_than_available_returns_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_from_infinite_iterator():
    assert list(take(2, itertools.count())) == [0, 1]


def test_take_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        take(-1, [1])


def test_drop_skips_first_n_items():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_returns_all():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_returns_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_from_infinite_iterator():
    assert list(itertools.islice(drop(1, itertools.count()), 3)) == [1, 2, 3]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_returns_all():
    assert list(take_nth(1, [1, 2])) == [1, 2]


def test_take_nth_three_over_range():
    assert list(take_nth(3, range(7))) == [0, 3, 6]


def test_take_nth_larger_than_length_returns_first_only():
    assert list(take_nth(10, [1, 2])) == [1]


def test_take_nth_zero_step_raises_value_error():
    with pytest.raises(ValueError):
        take_nth(0, [1])


# ---------------------------------------------------------------- first / second / nth / last

def test_first_string():
    assert first('ABC') == 'A'


def test_first_single_item_list():
    assert first([5]) == 5


def test_first_iterator():
    assert first(iter([1, 2])) == 1


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_string():
    assert second('ABC') == 'B'


def test_second_list():
    assert second([1, 2]) == 2


def test_second_single_item_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_nth_string_index():
    assert nth(1, 'ABC') == 'B'


def test_nth_list_index_zero():
    assert nth(0, [7, 8]) == 7


def test_nth_tuple_index():
    assert nth(2, (1, 2, 3)) == 3


def test_nth_range_sequence():
    assert nth(1, range(5)) == 1


def test_nth_iterator_uses_islice():
    assert nth(1, iter('ABC')) == 'B'


def test_nth_iterator_first_element():
    assert nth(0, iter([9])) == 9


def test_nth_sequence_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, 'ABC')


def test_nth_iterator_out_of_range_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(5, iter('ABC'))


def test_last_string():
    assert last('ABC') == 'C'


def test_last_single_item():
    assert last([1]) == 1


def test_last_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_range():
    assert last(range(3)) == 2


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


# ---------------------------------------------------------------- tail / rest

def test_tail_last_n_items_of_list():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_zero_on_list_returns_empty_list():
    assert tail(0, [1, 2, 3]) == []


def test_tail_n_larger_than_list_returns_all():
    assert tail(5, [1, 2]) == [1, 2]


def test_tail_tuple_returns_tuple():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_string_returns_string():
    assert tail(2, 'abcd') == 'cd'


def test_tail_iterator_returns_tuple_of_last_items():
    assert tail(2, iter([1, 2, 3, 4, 5])) == (4, 5)


def test_tail_zero_on_iterator_returns_empty_tuple():
    assert tail(0, iter([1, 2])) == ()


def test_tail_n_larger_than_iterator_returns_all_as_tuple():
    assert tail(5, iter([1, 2])) == (1, 2)


def test_rest_drops_first_item():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_rest_of_empty_string_is_empty():
    assert list(rest('')) == []


# ---------------------------------------------------------------- _get / get

def test_private_get_returns_existing_item():
    assert toolz.itertoolz._get(0, [9], None) == 9


def test_private_get_index_error_returns_default():
    assert toolz.itertoolz._get(3, [9], 'd') == 'd'


def test_private_get_key_error_returns_default():
    assert toolz.itertoolz._get('k', {}, 0) == 0


def test_private_get_dict_hit():
    assert toolz.itertoolz._get('k', {'k': 1}, 0) == 1


def test_private_get_type_error_propagates():
    with pytest.raises(TypeError):
        toolz.itertoolz._get(None, 'abc', 'd')


def test_get_index_into_string():
    assert get(1, 'ABC') == 'B'


def test_get_key_into_dict():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_list_of_keys_returns_tuple():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_list_with_default_fills_missing_keys():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_missing_key_with_default_returns_default():
    assert get('Dennis', PHONEBOOK, None) is None


def test_get_out_of_range_index_with_default():
    assert get(5, 'ABC', 'x') == 'x'


def test_get_single_element_list_returns_tuple():
    assert get([1], 'ABC') == ('B',)


def test_get_empty_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_empty_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', None) == ()


def test_get_list_with_default_all_present():
    assert get([0, 1], 'ABC', None) == ('A', 'B')


def test_get_list_with_default_out_of_range_element():
    assert get([5], 'ABC', None) == (None,)


def test_get_single_element_list_of_key_returns_tuple():
    assert get(['Alice'], PHONEBOOK) == ('555-1234',)


def test_get_out_of_range_index_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('missing', {})


def test_get_none_index_without_default_raises_type_error():
    with pytest.raises(TypeError):
        get(None, 'ABC')


def test_get_none_index_with_default_returns_default():
    assert get(None, 'ABC', 'd') == 'd'


def test_get_list_index_out_of_range_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get([1, 5], 'ABC')


# ---------------------------------------------------------------- concat / concatv / mapcat / cons

def test_concat_skips_empty_and_joins():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_returns_empty():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_iterables():
    assert list(concat(iter([(1,), 'ab']))) == [1, 'a', 'b']


def test_concat_infinite_first_blocks_rest():
    result = itertools.islice(concat([itertools.count(), [1]]), 3)
    assert list(result) == [0, 1, 2]


def test_concatv_joins_variadic_arguments():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_returns_empty():
    assert list(concatv()) == []


def test_concatv_mixed_container_types():
    assert list(concatv((1,), [2])) == [1, 2]


def test_mapcat_upper_cases_each_inner_sequence():
    result = mapcat(lambda s: [c.upper() for c in s], [['a', 'b'], ['c', 'd', 'e']])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_empty_input():
    assert list(mapcat(_identity, [])) == []


def test_mapcat_duplicates_each_element():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty_sequence():
    assert list(cons(0, [])) == [0]


def test_cons_onto_string():
    assert list(cons('a', 'bc')) == ['a', 'b', 'c']


def test_cons_onto_infinite_sequence():
    assert list(itertools.islice(cons(0, itertools.count(1)), 3)) == [0, 1, 2]


# ---------------------------------------------------------------- interpose

def test_interpose_inserts_between_elements():
    assert list(interpose('a', [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose('x', [1])) == [1]


def test_interpose_none_separator():
    assert list(interpose(None, [1, 2])) == [1, None, 2]


def test_interpose_string_characters():
    assert ''.join(interpose(',', 'abc')) == 'a,b,c'


def test_interpose_infinite_sequence_is_lazy():
    assert list(itertools.islice(interpose(0, itertools.count(1)), 5)) == [1, 0, 2, 0, 3]


def test_interpose_empty_sequence_returns_empty():
    assert list(interpose('a', [])) == []


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_each_value():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_returns_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_returns_plain_dict():
    assert type(frequencies('aab')) is dict


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


# ---------------------------------------------------------------- reduceby

def test_reduceby_add_without_init_uses_first_item_as_seed():
    data = [1, 2, 3, 4, 5]
    assert reduceby(_iseven, operator.add, data) == {False: 9, True: 6}


def test_reduceby_mul_without_init():
    data = [1, 2, 3, 4, 5]
    assert reduceby(_iseven, operator.mul, data) == {False: 15, True: 8}


def test_reduceby_single_item_group_does_not_call_binop():
    calls = []

    def binop(a, b):
        calls.append((a, b))
        return a + b

    assert reduceby(_iseven, binop, [5]) == {False: 5}
    assert calls == []


def test_reduceby_constant_init_on_projects():
    projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},
                {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
                {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
                {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_constant_init_applies_to_every_group():
    assert reduceby(_iseven, operator.add, [1, 2, 3], 10) == {False: 14, True: 12}


def test_reduceby_callable_init_factory_per_group():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(_iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_list_factory_accumulates_in_order():
    result = reduceby(_identity, lambda acc, x: acc + [x], ['a', 'b', 'a'], list)
    assert result == {'a': ['a', 'a'], 'b': ['b']}


def test_reduceby_non_callable_key_indexes_tuples():
    data = [(1, 10), (2, 20), (1, 30)]
    assert reduceby(0, lambda acc, x: acc + x[1], data, 0) == {1: 40, 2: 20}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert reduceby(_iseven, operator.add, [], 0) == {}


# ---------------------------------------------------------------- iterate

def test_iterate_counts_up_from_start():
    assert list(itertools.islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(itertools.islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_does_not_call_func_before_first_yield():
    calls = []

    def f(x):
        calls.append(x)
        return x + 1

    gen = iterate(f, 0)
    assert next(gen) == 0
    assert calls == []
    assert next(gen) == 1
    assert calls == [0]


# ---------------------------------------------------------------- sliding_window

def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_triples():
    assert list(sliding_window(3, [1, 2, 3, 4])) == [(1, 2, 3), (2, 3, 4)]


def test_sliding_window_width_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_sequence_shorter_than_window():
    assert list(sliding_window(2, [1])) == []


def test_sliding_window_window_larger_than_sequence():
    assert list(sliding_window(4, [1, 2, 3])) == []


def test_sliding_window_empty_sequence():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_string_input():
    assert list(sliding_window(2, 'abc')) == [('a', 'b'), ('b', 'c')]


def test_sliding_window_iterator_input():
    assert list(sliding_window(2, iter([1, 2, 3]))) == [(1, 2), (2, 3)]


# ---------------------------------------------------------------- partition / partition_all

def test_partition_drops_incomplete_tail():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_exact_division():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_pad_none_fills_tail():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pad_value_fills_tail():
    assert list(partition(3, [1, 2, 3, 4, 5, 6, 7], pad=0)) == [
        (1, 2, 3), (4, 5, 6), (7, 0, 0)]


def test_partition_empty_sequence():
    assert list(partition(2, [])) == []


def test_partition_width_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_iterator_input_drops_tail():
    assert list(partition(2, iter([1, 2, 3]))) == [(1, 2)]


def test_partition_all_exact_division():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_three_with_remainder():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7])) == [(1, 2, 3), (4, 5, 6), (7,)]


def test_partition_all_shorter_than_width():
    assert list(partition_all(5, [1, 2])) == [(1, 2)]


def test_partition_all_empty_sequence():
    assert list(partition_all(2, [])) == []


def test_partition_all_width_one():
    assert list(partition_all(1, [1, 2])) == [(1,), (2,)]


def test_partition_all_iterator_without_len_keeps_short_tail():
    assert list(partition_all(2, iter([1, 2, 3, 4, 5]))) == [(1, 2), (3, 4), (5,)]


def test_partition_all_iterator_three_with_remainder():
    assert list(partition_all(3, iter(range(7)))) == [(0, 1, 2), (3, 4, 5), (6,)]


def test_partition_all_iterator_exact_division():
    assert list(partition_all(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_iterator_single_short_group():
    assert list(partition_all(4, iter([9]))) == [(9,)]


# ---------------------------------------------------------------- count

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_empty_list():
    assert count([]) == 0


def test_count_string():
    assert count('abcd') == 4


def test_count_iterator():
    assert count(iter([1, 2])) == 2


def test_count_generator_expression():
    assert count(x for x in range(5)) == 5


def test_count_dict_counts_keys():
    assert count({'a': 1}) == 1


# ---------------------------------------------------------------- pluck / getter

def test_pluck_by_key_from_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index():
    assert list(pluck(0, [[9], [8]])) == [9, 8]


def test_pluck_single_element_list_returns_tuples():
    data = [{'name': 'Cheese'}, {'name': 'Pies'}]
    assert list(pluck(['name'], data)) == [('Cheese',), ('Pies',)]


def test_pluck_empty_list_of_indices_returns_empty_tuples():
    assert list(pluck([], [[1]])) == [()]


def test_pluck_with_default_for_missing_key():
    assert list(pluck('x', [{'x': 1}, {'y': 2}], default=0)) == [1, 0]


def test_pluck_list_of_keys_with_default():
    assert list(pluck(['a', 'z'], [{'a': 1}], default=None)) == [(1, None)]


def test_pluck_index_with_default_on_short_sequence():
    assert list(pluck(0, [[1], []], default=None)) == [1, None]


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('missing', [{}]))


def test_pluck_index_into_tuples():
    assert list(pluck(1, [(1, 'a')])) == ['a']


def test_getter_string_key():
    assert getter('a')({'a': 1}) == 1


def test_getter_integer_index():
    assert getter(0)([5, 6]) == 5


def test_getter_single_element_list_returns_tuple():
    assert getter(['a'])({'a': 1, 'b': 2}) == (1,)


def test_getter_multiple_keys_returns_tuple():
    assert getter(['a', 'b'])({'a': 1, 'b': 2}) == (1, 2)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])({'a': 1}) == ()


def test_getter_single_element_list_missing_key_raises():
    with pytest.raises(KeyError):
        getter(['a'])({})


def test_getter_integer_index_into_string():
    assert getter(1)('ab') == 'b'


# ---------------------------------------------------------------- join

def test_join_inner_returns_matching_pairs_only():
    assert list(join(_identity, [1, 2, 3], _identity, [2, 3, 4])) == [(2, 2), (3, 3)]


def test_join_inner_with_empty_right_returns_empty():
    assert list(join(_identity, [1, 2], _identity, [])) == []


def test_join_full_outer_doc_example():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert result == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_right_outer_pairs_unmatched_right_with_left_default():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4], left_default=None))
    assert result == [(2, 2), (3, 3), (None, 4)]


def test_join_left_outer_pairs_unmatched_left_with_right_default():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4], right_default=None))
    assert result == [(2, 2), (3, 3), (1, None)]


def test_join_full_outer_with_empty_left_pairs_all_right_with_none():
    result = list(join(_identity, [], _identity, [1, 2],
                       left_default=None, right_default=None))
    assert result == [(None, 1), (None, 2)]


def test_join_non_callable_keys_index_tuples():
    friends = [('Alice', 'Edith'), ('Alice', 'Zhao'), ('Edith', 'Alice'),
               ('Zhao', 'Alice'), ('Zhao', 'Edith')]
    cities = [('Alice', 'NYC'), ('Alice', 'Chicago'), ('Dan', 'Sydney'),
              ('Edith', 'Paris'), ('Edith', 'Berlin'), ('Zhao', 'Shanghai')]
    result = list(join(1, friends, 0, cities))
    assert result == [
        (('Edith', 'Alice'), ('Alice', 'NYC')),
        (('Zhao', 'Alice'), ('Alice', 'NYC')),
        (('Edith', 'Alice'), ('Alice', 'Chicago')),
        (('Zhao', 'Alice'), ('Alice', 'Chicago')),
        (('Alice', 'Edith'), ('Edith', 'Paris')),
        (('Zhao', 'Edith'), ('Edith', 'Paris')),
        (('Alice', 'Edith'), ('Edith', 'Berlin')),
        (('Zhao', 'Edith'), ('Edith', 'Berlin')),
        (('Alice', 'Zhao'), ('Zhao', 'Shanghai')),
    ]


# ---------------------------------------------------------------- diff

def test_diff_reports_differing_positions_from_varargs():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_default_pads_shorter_sequence():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_key_compares_transformed_values():
    result = list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
    assert result == [('bananas', 'Oranges')]


def test_diff_single_list_argument_of_sequences():
    assert list(diff([[1, 2, 3], [1, 2, 10, 100]])) == [(3, 10)]


def test_diff_identical_sequences_yield_nothing():
    assert list(diff([1, 2], [1, 2])) == []


def test_diff_truncates_to_shortest_without_default():
    assert list(diff([1, 2], [1, 3, 5])) == [(2, 3)]


def test_diff_tuples_as_varargs():
    assert list(diff((1, 2), (1, 3))) == [(2, 3)]


def test_diff_three_sequences():
    assert list(diff([1, 2], [1, 2], [1, 3])) == [(2, 2, 3)]


def test_diff_single_non_list_argument_raises_type_error():
    with pytest.raises(TypeError, match='Too few sequences'):
        list(diff((1, 2, 3)))


def test_diff_no_arguments_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


# ---------------------------------------------------------------- topk

def test_topk_largest_numbers_without_key():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_zero_returns_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_k_larger_than_length_returns_all_sorted_desc():
    assert topk(5, [3, 1]) == (3, 1)


def test_topk_generator_input_with_key():
    assert topk(2, (x for x in [5, 1, 9]), key=lambda x: -x) == (1, 5)


def test_topk_non_callable_key_indexes_tuples():
    assert topk(1, [(1, 'a'), (3, 'b'), (2, 'c')], key=0) == ((3, 'b'),)


# ---------------------------------------------------------------- peek / peekn

def test_peek_returns_first_and_restores_sequence():
    seq = [0, 1, 2, 3, 4]
    item, restored = peek(seq)
    assert item == 0
    assert list(restored) == [0, 1, 2, 3, 4]


def test_peek_single_item_iterator():
    item, restored = peek(iter([7]))
    assert item == 7
    assert list(restored) == [7]


def test_peek_consumes_only_one_item_from_iterator():
    it = iter([1, 2, 3])
    item, _ = peek(it)
    assert item == 1
    assert next(it) == 2


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_returns_first_n_and_restores_sequence():
    head, restored = peekn(2, [0, 1, 2, 3, 4])
    assert head == (0, 1)
    assert list(restored) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    head, restored = peekn(0, [1, 2])
    assert head == ()
    assert list(restored) == [1, 2]


def test_peekn_more_than_available():
    head, restored = peekn(10, [1, 2])
    assert head == (1, 2)
    assert list(restored) == [1, 2]


def test_peekn_empty_iterator():
    head, restored = peekn(2, iter([]))
    assert head == ()
    assert list(restored) == []


def test_peekn_consumes_only_n_items_from_iterator():
    it = iter([1, 2, 3, 4])
    head, _ = peekn(2, it)
    assert head == (1, 2)
    assert next(it) == 3


# ---------------------------------------------------------------- random_sample

def test_random_sample_zero_probability_selects_nothing():
    assert list(random_sample(0.0, range(50), random_state=1)) == []


def test_random_sample_probability_one_selects_everything():
    assert list(random_sample(1.0, range(10), random_state=1)) == list(range(10))


def test_random_sample_uses_strict_less_than_comparison():
    fake = _FakeRandom([0.5])
    assert list(random_sample(0.5, ['a'], random_state=fake)) == []


def test_random_sample_selects_items_with_draw_below_probability():
    fake = _FakeRandom([0.1, 0.9, 0.5])
    assert list(random_sample(0.5, ['a', 'b', 'c'], random_state=fake)) == ['a']


def test_random_sample_draws_lazily():
    fake = _FakeRandom([0.1, 0.2])
    result = random_sample(0.5, ['a', 'b'], random_state=fake)
    assert fake.calls == 0
    assert list(result) == ['a', 'b']
    assert fake.calls == 2


def test_random_sample_empty_sequence():
    assert list(random_sample(0.5, [], random_state=1)) == []


def test_random_sample_integer_seed_matches_manual_draws():
    seq = list(range(100))
    rng = random.Random(2016)
    expected = [x for x in seq if rng.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_same_seed_is_repeatable():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_random_instance_is_used_directly():
    seq = list(range(100))
    rng = random.Random(2016)
    expected = [x for x in seq if rng.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=random.Random(2016))) == expected


# ---------------------------------------------------------------- module surface

def test_all_exported_names_are_defined_and_callable():
    for name in toolz.itertoolz.__all__:
        assert callable(getattr(toolz.itertoolz, name)), name

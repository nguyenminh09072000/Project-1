import itertools
import random

import pytest

import toolz.itertoolz as itertoolz_module
from toolz.itertoolz import (
    remove,
    accumulate,
    groupby,
    merge_sorted,
    interleave,
    unique,
    isiterable,
    isdistinct,
    take,
    drop,
    take_nth,
    first,
    second,
    nth,
    last,
    get,
    concat,
    concatv,
    mapcat,
    cons,
    interpose,
    frequencies,
    reduceby,
    iterate,
    sliding_window,
    partition,
    partition_all,
    count,
    pluck,
    join,
    tail,
    diff,
    topk,
    peek,
    peekn,
    random_sample,
    rest,
    getter,
)


def iseven(x):
    return x % 2 == 0


def identity(x):
    return x


class _ScriptedRandom:
    """Object exposing ``random`` that replays a fixed list of floats."""

    def __init__(self, values):
        self._values = iter(values)

    def random(self):
        return next(self._values)


def _expected_sample(prob, seq, seed):
    rng = random.Random(seed)
    return [x for x in seq if rng.random() < prob]


# ---------------------------------------------------------------- module

def test_all_exports_are_callable():
    for name in itertoolz_module.__all__:
        assert callable(getattr(itertoolz_module, name)), name


# ---------------------------------------------------------------- remove

def test_remove_filters_out_matching_items():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_gives_empty_output():
    assert list(remove(iseven, [])) == []


def test_remove_predicate_never_true_keeps_everything():
    assert list(remove(lambda x: False, [1, 2, 3])) == [1, 2, 3]


def test_remove_predicate_always_true_removes_everything():
    assert list(remove(lambda x: True, [1, 2, 3])) == []


# ---------------------------------------------------------------- accumulate

def test_accumulate_running_sum():
    from operator import add
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_running_product():
    from operator import mul
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value_yields_initial_first():
    from operator import add
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_initial_on_empty_sequence_yields_only_initial():
    from operator import add
    assert list(accumulate(add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    from operator import add
    assert list(accumulate(add, [])) == []


def test_accumulate_single_element_without_initial():
    from operator import add
    assert list(accumulate(add, [7])) == [7]


def test_accumulate_single_element_with_initial():
    from operator import add
    assert list(accumulate(add, [5], 0)) == [0, 5]


def test_accumulate_calls_binop_with_accumulated_value_first():
    assert list(accumulate(lambda a, b: a - b, [10, 1, 2])) == [10, 9, 7]


def test_accumulate_is_lazy_and_works_on_infinite_input():
    from operator import add
    assert list(itertools.islice(accumulate(add, itertools.count(1)), 3)) == [1, 3, 6]


# ---------------------------------------------------------------- groupby

def test_groupby_callable_key_groups_by_length():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_predicate_key_splits_even_and_odd():
    assert groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7],
        True: [2, 4, 6, 8],
    }


def test_groupby_string_key_groups_by_member():
    people = [
        {'name': 'Alice', 'gender': 'F'},
        {'name': 'Bob', 'gender': 'M'},
        {'name': 'Charlie', 'gender': 'M'},
    ]
    assert groupby('gender', people) == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}],
    }


def test_groupby_list_key_of_length_one_produces_tuple_keys():
    assert groupby([0], ['ab', 'ac', 'b']) == {
        ('a',): ['ab', 'ac'],
        ('b',): ['b'],
    }


def test_groupby_empty_input_returns_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_returns_dict_type():
    assert isinstance(groupby(iseven, [1, 2]), dict)


# ---------------------------------------------------------------- merge_sorted

def test_merge_sorted_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_is_returned_unchanged():
    assert list(merge_sorted([3, 1, 2])) == [3, 1, 2]


def test_merge_sorted_two_sorted_lists():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_sorted_lists():
    assert list(merge_sorted([1, 4], [2, 5], [3, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_strings_keeps_duplicates():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_first_empty():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_second_empty():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_both_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_second_sequence_entirely_smaller():
    assert list(merge_sorted([5, 6], [1, 2])) == [1, 2, 5, 6]


def test_merge_sorted_second_sequence_longer_interleaves_correctly():
    assert list(merge_sorted([1, 5], [2, 3, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_with_key_matches_documented_example():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_with_key_three_sequences_sorts_by_key():
    result = list(merge_sorted([4, 1], [5, 2], [6, 3], key=lambda x: -x))
    assert result == [6, 5, 4, 3, 2, 1]


def test_merge_sorted_single_sequence_ignores_key():
    assert list(merge_sorted([3, 1], key=lambda x: x)) == [3, 1]


def test_merge_sorted_no_sequences_with_key_is_empty():
    assert list(merge_sorted(key=lambda x: x)) == []


def test_merge_sorted_is_lazy_and_works_on_infinite_inputs():
    result = merge_sorted(itertools.count(0, 2), itertools.count(1, 2))
    assert list(itertools.islice(result, 5)) == [0, 1, 2, 3, 4]


# ---------------------------------------------------------------- interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_of_different_length():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_no_sequences_is_empty():
    assert list(interleave([])) == []


def test_interleave_single_sequence_is_unchanged():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_leading_empty_sequence_is_skipped():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_unequal_lengths_continue_with_longer_sequence():
    assert list(interleave([[1, 2, 3], [4]])) == [1, 4, 2, 3]


def test_interleave_three_unequal_sequences():
    assert list(interleave([[1, 2], [3, 4], [5]])) == [1, 3, 5, 2, 4]


def test_interleave_is_lazy_with_infinite_sequences():
    result = interleave([itertools.count(), itertools.count(10)])
    assert list(take(6, result)) == [0, 10, 1, 11, 2, 12]


# ---------------------------------------------------------------- unique

def test_unique_without_duplicates_is_identity():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_removes_repeats_keeping_first_occurrence():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)
    assert list(unique([2, 1, 2, 1])) == [2, 1]


def test_unique_with_key_function():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_key_treats_case_variants_as_same():
    assert list(unique(['a', 'A'], key=str.lower)) == ['a']


def test_unique_empty_input_gives_empty_output():
    assert tuple(unique([])) == ()


# ---------------------------------------------------------------- isiterable

@pytest.mark.parametrize('value', [[1, 2, 3], 'abc', '', (1,), {'a': 1}, iter([]), (x for x in [])])
def test_isiterable_true_for_iterables(value):
    assert isiterable(value) is True


@pytest.mark.parametrize('value', [5, 3.2, None, object()])
def test_isiterable_false_for_non_iterables(value):
    assert isiterable(value) is False


# ---------------------------------------------------------------- isdistinct

def test_isdistinct_list_all_unique():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_list_with_duplicate():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_letter():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_unique():
    assert isdistinct("World") is True


def test_isdistinct_empty_is_true():
    assert isdistinct([]) is True


def test_isdistinct_single_element_is_true():
    assert isdistinct([42]) is True


def test_isdistinct_iterator_with_duplicate_is_false():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_iterator_all_unique_is_true():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_set_is_always_distinct():
    assert isdistinct({1, 2, 3}) is True


# ---------------------------------------------------------------- take

def test_take_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_gives_empty():
    assert list(take(0, [10, 20])) == []


def test_take_more_than_available_gives_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


# ---------------------------------------------------------------- drop

def test_drop_skips_first_n_elements():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2, 3])) == [1, 2, 3]


def test_drop_beyond_length_gives_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_from_infinite_iterator():
    assert next(drop(3, itertools.count())) == 3


# ---------------------------------------------------------------- take_nth

def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_everything():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_on_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_empty_input():
    assert list(take_nth(5, [])) == []


# ---------------------------------------------------------------- first / second

def test_first_returns_first_element_of_string():
    assert first('ABC') == 'A'


def test_first_single_element_sequence():
    assert first([7]) == 7


def test_first_of_iterator():
    assert first(iter([1, 2])) == 1


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_returns_second_element_of_string():
    assert second('ABC') == 'B'


def test_second_of_list():
    assert second([1, 2]) == 2


def test_second_of_iterator_consumes_two_items():
    it = iter([1, 2, 3])
    assert second(it) == 2
    assert next(it) == 3


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


# ---------------------------------------------------------------- nth

def test_nth_string_index():
    assert nth(1, 'ABC') == 'B'


def test_nth_zero_on_list():
    assert nth(0, [5, 6]) == 5


def test_nth_on_range():
    assert nth(2, range(5)) == 2


def test_nth_negative_index_on_list():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_on_iterator():
    assert nth(1, iter('ABC')) == 'B'


def test_nth_iterator_past_end_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(3, iter('ABC'))


def test_nth_list_past_end_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_empty_tuple_raises_index_error():
    with pytest.raises(IndexError):
        nth(0, ())


# ---------------------------------------------------------------- last

def test_last_string():
    assert last('ABC') == 'C'


def test_last_list():
    assert last([1, 2, 3]) == 3


def test_last_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_range():
    assert last(range(10)) == 9


def test_last_single_item_generator():
    assert last(x for x in [5]) == 5


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


# ---------------------------------------------------------------- tail

def test_tail_last_n_of_list():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_n_larger_than_list_returns_whole_list():
    assert tail(5, [1, 2]) == [1, 2]


def test_tail_of_iterator():
    assert list(tail(2, iter([1, 2, 3]))) == [2, 3]


def test_tail_of_generator():
    assert list(tail(2, (x for x in range(5)))) == [3, 4]


def test_tail_of_empty_list_is_empty():
    assert list(tail(1, [])) == []


def test_tail_n_larger_than_iterator_returns_all_items():
    assert list(tail(3, iter([1]))) == [1]


def test_tail_zero_returns_empty():
    assert list(tail(0, [1, 2, 3])) == []


# ---------------------------------------------------------------- rest

def test_rest_drops_first_element():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_rest_of_empty_is_empty():
    assert list(rest(iter([]))) == []


# ---------------------------------------------------------------- get

PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}


def test_get_index_into_string():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_key_from_dict():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_list_of_keys_from_dict():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_list_of_keys_with_default_for_missing():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_missing_key_with_default_returns_default():
    assert get('Dennis', PHONEBOOK, None) is None


def test_get_present_key_with_default_returns_value():
    assert get('Alice', PHONEBOOK, None) == '555-1234'


def test_get_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('Dennis', PHONEBOOK)


def test_get_single_element_list_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        get(['Dennis'], PHONEBOOK)


def test_get_single_element_list_returns_one_tuple():
    assert get([0], 'ABC') == ('A',)


def test_get_empty_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_empty_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', None) == ()


def test_get_list_with_default_fills_missing_positions():
    assert get([5], 'ABC', None) == (None,)


def test_get_list_of_indices_on_list():
    assert get([1, 2], [10, 20, 30]) == (20, 30)


def test_get_list_of_keys_as_tuple_without_default():
    assert get(['a', 'b'], {'a': 1, 'b': 2}) == (1, 2)


def test_get_index_out_of_range_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_index_out_of_range_with_default_returns_default():
    assert get(5, 'ABC', 'z') == 'z'


def test_get_non_subscriptable_with_default_returns_default():
    assert get(1, 5, 'x') == 'x'


def test_get_non_subscriptable_without_default_raises_type_error():
    with pytest.raises(TypeError):
        get(1, 5)


# ---------------------------------------------------------------- getter

def test_getter_scalar_index_on_dict():
    assert getter('a')({'a': 1}) == 1


def test_getter_scalar_index_on_list():
    assert getter(0)([9]) == 9


def test_getter_single_element_list_returns_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_multiple_element_list_returns_tuple():
    assert getter(['a', 'b'])({'a': 1, 'b': 2}) == (1, 2)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])({'a': 1}) == ()


def test_getter_list_of_indices():
    assert getter([0, 1])([5, 6, 7]) == (5, 6)


def test_getter_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        getter(['a'])({})


# ---------------------------------------------------------------- concat / concatv

def test_concat_flattens_one_level():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_gives_empty():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_iterables():
    assert list(concat(iter([[1], [2]]))) == [1, 2]


def test_concat_infinite_first_blocks_rest():
    assert list(take(4, concat([itertools.count(), [100]]))) == [0, 1, 2, 3]


def test_concatv_variadic():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_gives_empty():
    assert list(concatv()) == []


def test_concatv_strings():
    assert list(concatv('ab', 'c')) == ['a', 'b', 'c']


# ---------------------------------------------------------------- mapcat

def test_mapcat_documented_example():
    result = mapcat(lambda s: [c.upper() for c in s], [["a", "b"], ["c", "d", "e"]])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_duplicates_each_item():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_mapcat_empty_input():
    assert list(mapcat(lambda x: x, [])) == []


# ---------------------------------------------------------------- cons

def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty():
    assert list(cons(0, [])) == [0]


def test_cons_onto_infinite_sequence():
    assert list(take(3, cons('x', itertools.count()))) == ['x', 0, 1]


def test_cons_allows_none_element():
    assert list(cons(None, iter([1]))) == [None, 1]


# ---------------------------------------------------------------- interpose

def test_interpose_inserts_between_elements():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose(0, [5])) == [5]


def test_interpose_string_separator_joins_characters():
    assert ''.join(interpose(',', 'abc')) == 'a,b,c'


def test_interpose_works_on_iterator():
    assert list(interpose(',', iter(['a', 'b']))) == ['a', ',', 'b']


def test_interpose_empty_sequence_returns_empty():
    assert list(interpose('x', [])) == []


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_each_value():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2,
    }


def test_frequencies_empty_input():
    assert frequencies([]) == {}


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_iterator_input():
    assert frequencies(iter([1, 1])) == {1: 2}


def test_frequencies_returns_plain_dict():
    assert isinstance(frequencies([1]), dict)


# ---------------------------------------------------------------- reduceby

def test_reduceby_without_init_sums_by_parity():
    from operator import add
    assert reduceby(iseven, add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_without_init_multiplies_by_parity():
    from operator import mul
    assert reduceby(iseven, mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_without_init_uses_first_item_as_start():
    assert reduceby(lambda x: 'k', lambda a, b: a + b, ['x', 'y']) == {'k': 'xy'}


def test_reduceby_single_item_group_is_item_itself():
    from operator import add
    assert reduceby(identity, add, [7]) == {7: 7}


def test_reduceby_empty_sequence_without_init_is_empty():
    from operator import add
    assert reduceby(iseven, add, []) == {}


def test_reduceby_constant_init_value():
    from operator import add
    assert reduceby(iseven, add, [1, 2, 3], 10) == {False: 14, True: 12}


def test_reduceby_callable_init_factory_with_string_key():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, lambda: 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_creates_fresh_value_per_key():
    result = reduceby(lambda x: x % 2, lambda acc, x: acc + [x], [1, 2, 3], list)
    assert result == {1: [1, 3], 0: [2]}


# ---------------------------------------------------------------- iterate

def test_iterate_yields_x_then_repeated_applications():
    assert list(take(4, iterate(lambda x: x * 2, 1))) == [1, 2, 4, 8]


def test_iterate_increment_starts_at_initial_value():
    assert list(take(3, iterate(lambda x: x + 1, 0))) == [0, 1, 2]


def test_iterate_does_not_call_func_before_next_item_is_requested():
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

def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_triples():
    assert list(sliding_window(3, [1, 2, 3, 4, 5])) == [(1, 2, 3), (2, 3, 4), (3, 4, 5)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_size_equal_to_length():
    assert list(sliding_window(3, [1, 2, 3])) == [(1, 2, 3)]


def test_sliding_window_size_larger_than_length_is_empty():
    assert list(sliding_window(3, [1, 2])) == []


def test_sliding_window_empty_input():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_on_iterator():
    assert list(sliding_window(2, iter([1, 2, 3]))) == [(1, 2), (2, 3)]


def test_sliding_window_moving_mean_documented_example():
    mean = lambda seq: float(sum(seq)) / len(seq)
    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


# ---------------------------------------------------------------- partition

def test_partition_even_length():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_incomplete_tail_with_none():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pads_with_custom_value():
    assert list(partition(2, [1, 2, 3], pad='x')) == [(1, 2), (3, 'x')]


def test_partition_size_larger_than_input_without_pad_is_empty():
    assert list(partition(3, [1, 2])) == []


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_empty_input():
    assert list(partition(2, [])) == []


def test_partition_empty_input_with_pad_is_empty():
    assert list(partition(2, [], pad=None)) == []


def test_partition_on_iterator():
    assert list(partition(2, iter(range(4)))) == [(0, 1), (2, 3)]


# ---------------------------------------------------------------- partition_all

def test_partition_all_even_length():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_tail():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_longer_tail_with_sized_input():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7])) == [(1, 2, 3), (4, 5, 6), (7,)]


def test_partition_all_single_short_group():
    assert list(partition_all(3, [1])) == [(1,)]


def test_partition_all_empty_input():
    assert list(partition_all(2, [])) == []


def test_partition_all_generator_exact_multiple():
    assert list(partition_all(2, (x for x in range(4)))) == [(0, 1), (2, 3)]


def test_partition_all_generator_short_tail():
    assert list(partition_all(2, (x for x in range(5)))) == [(0, 1), (2, 3), (4,)]


def test_partition_all_generator_tail_longer_than_one():
    assert list(partition_all(3, (x for x in range(7)))) == [(0, 1, 2), (3, 4, 5), (6,)]


def test_partition_all_is_lazy_on_infinite_input():
    assert list(take(2, partition_all(2, itertools.count()))) == [(0, 1), (2, 3)]


# ---------------------------------------------------------------- count

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_string():
    assert count('abc') == 3


def test_count_empty_list():
    assert count([]) == 0


def test_count_iterator_without_len():
    assert count(iter([1, 2])) == 2


def test_count_generator_without_len():
    assert count(x for x in range(5)) == 5


def test_count_range_uses_len():
    assert count(range(4)) == 4


def test_count_dict_and_set():
    assert count({'a': 1}) == 1
    assert count(set()) == 0


# ---------------------------------------------------------------- pluck

def test_pluck_dict_key_from_each_item():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_multiple_indices_return_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index():
    assert list(pluck(0, [[9], [8]])) == [9, 8]


def test_pluck_single_element_list_returns_one_tuples():
    data = [{'name': 'Cheese'}, {'name': 'Pies'}]
    assert list(pluck(['name'], data)) == [('Cheese',), ('Pies',)]


def test_pluck_empty_list_of_indices_returns_empty_tuples():
    assert list(pluck([], [[1]])) == [()]


def test_pluck_missing_key_with_default():
    assert list(pluck('x', [{'x': 1}, {}], default=0)) == [1, 0]


def test_pluck_list_of_indices_with_default_for_out_of_range():
    assert list(pluck([0, 5], [[1, 2]], default=None)) == [(1, None)]


def test_pluck_missing_key_with_none_default():
    assert list(pluck('x', [{}], default=None)) == [None]


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('x', [{}]))


# ---------------------------------------------------------------- join

def test_join_inner_join_on_identity_keys():
    assert list(join(identity, [1, 2, 3], identity, [2, 3, 4])) == [(2, 2), (3, 3)]


def test_join_inner_join_with_no_matches_is_empty():
    assert list(join(identity, [1], identity, [2])) == []


def test_join_inner_join_with_duplicate_left_keys_yields_all_matches():
    assert list(join(identity, [1, 1], identity, [1])) == [(1, 1), (1, 1)]


def test_join_inner_join_with_index_keys():
    left = [('a', 1), ('b', 2)]
    right = [('a', 9), ('c', 3)]
    assert list(join(0, left, 0, right)) == [(('a', 1), ('a', 9))]


def test_join_empty_left_inner_join_is_empty():
    assert list(join(identity, [], identity, [1, 2])) == []


def test_join_right_join_pairs_unmatched_right_with_left_default():
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4], left_default=None))
    assert result == [(2, 2), (3, 3), (None, 4)]


def test_join_right_join_with_empty_left():
    result = list(join(identity, [], identity, [1, 2], left_default=None))
    assert result == [(None, 1), (None, 2)]


def test_join_left_join_pairs_unmatched_left_with_right_default():
    result = list(join(identity, [1, 2], identity, [2, 3], right_default=None))
    assert result == [(2, 2), (1, None)]


def test_join_full_outer_join_documented_example():
    result = list(join(identity, [1, 2, 3], identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert result == [(2, 2), (3, 3), (None, 4), (1, None)]


# ---------------------------------------------------------------- diff

def test_diff_reports_differing_positions():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_default_pads_shorter_sequence():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_key_function_is_applied_before_comparison():
    result = list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
    assert result == [('bananas', 'Oranges')]


def test_diff_key_identity_on_numbers():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], key=lambda x: x)) == [(3, 10)]


def test_diff_identical_sequences_with_key_yield_nothing():
    assert list(diff([1, 2], [1, 2], key=lambda x: x)) == []


def test_diff_identical_sequences_without_key_yield_nothing():
    assert list(diff([1, 2], [1, 2])) == []


def test_diff_three_sequences_with_key():
    result = list(diff([1, 2], [1, 3], [1, 2], key=lambda x: x))
    assert result == [(2, 3, 2)]


def test_diff_single_list_of_sequences_argument():
    result = list(diff([[1, 2, 3], [1, 2, 10, 100]], key=lambda x: x))
    assert result == [(3, 10)]


def test_diff_one_non_list_sequence_raises_type_error():
    with pytest.raises(TypeError):
        list(diff(5))


def test_diff_no_sequences_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


# ---------------------------------------------------------------- topk

def test_topk_largest_two():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_with_key_index_on_dicts():
    data = [{'a': 1}, {'a': 3}, {'a': 2}]
    assert topk(2, data, key='a') == ({'a': 3}, {'a': 2})


def test_topk_k_zero_is_empty():
    assert topk(0, [1, 2]) == ()


def test_topk_k_larger_than_length_returns_all_sorted_descending():
    assert topk(5, [3, 1, 2]) == (3, 2, 1)


def test_topk_empty_input():
    assert topk(1, []) == ()


def test_topk_key_reverses_order():
    assert topk(1, [1, 5, 3], key=lambda x: -x) == (1,)


def test_topk_returns_tuple():
    assert isinstance(topk(1, [1]), tuple)


# ---------------------------------------------------------------- peek

def test_peek_returns_first_and_restores_sequence():
    first_item, seq = peek([0, 1, 2, 3, 4])
    assert first_item == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peek_on_iterator_restores_consumed_item():
    first_item, seq = peek(iter([9, 8]))
    assert first_item == 9
    assert list(seq) == [9, 8]


def test_peek_on_string():
    first_item, seq = peek('ab')
    assert first_item == 'a'
    assert ''.join(seq) == 'ab'


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


# ---------------------------------------------------------------- peekn

def test_peekn_returns_first_n_and_restores_sequence():
    first_two, seq = peekn(2, [0, 1, 2, 3, 4])
    assert first_two == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    peeked, seq = peekn(0, [1, 2])
    assert peeked == ()
    assert list(seq) == [1, 2]


def test_peekn_more_than_available():
    peeked, seq = peekn(10, [1, 2])
    assert peeked == (1, 2)
    assert list(seq) == [1, 2]


def test_peekn_empty_input():
    peeked, seq = peekn(2, [])
    assert peeked == ()
    assert list(seq) == []


def test_peekn_on_iterator_does_not_duplicate_items():
    peeked, seq = peekn(1, iter([5, 6, 7]))
    assert peeked == (5,)
    assert list(seq) == [5, 6, 7]


# ---------------------------------------------------------------- random_sample

def test_random_sample_seeded_matches_reference_draws():
    seq = list(range(100))
    result = list(random_sample(0.1, seq, random_state=2016))
    assert result == _expected_sample(0.1, seq, 2016)


def test_random_sample_same_seed_gives_same_sample():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_random_instance_matches_integer_seed():
    seq = list(range(100))
    by_seed = list(random_sample(0.1, seq, random_state=2016))
    by_instance = list(random_sample(0.1, seq, random_state=random.Random(2016)))
    assert by_instance == by_seed


def test_random_sample_probability_zero_yields_nothing():
    assert list(random_sample(0.0, range(20), random_state=1)) == []


def test_random_sample_probability_one_yields_everything():
    seq = list(range(20))
    assert list(random_sample(1.0, seq, random_state=1)) == seq


def test_random_sample_uses_custom_random_object():
    rng = _ScriptedRandom([0.1, 0.9, 0.2, 0.7])
    result = list(random_sample(0.5, ['a', 'b', 'c', 'd'], random_state=rng))
    assert result == ['a', 'c']


def test_random_sample_empty_sequence():
    assert list(random_sample(0.5, [], random_state=3)) == []


def test_random_sample_returns_lazy_iterator():
    result = random_sample(0.5, range(10), random_state=3)
    assert iter(result) is result

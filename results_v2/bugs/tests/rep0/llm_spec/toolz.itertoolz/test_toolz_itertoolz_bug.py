import itertools
import operator
import random

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    _get,
    accumulate,
    concat,
    concatv,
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
    tail,
    take,
    take_nth,
    topk,
    unique,
    cons,
    second,
)
from toolz.itertoolz import count as count_items
from toolz.itertoolz import take as take_items


# ---------------------------------------------------------------------------
# Helpers and shared fixtures
# ---------------------------------------------------------------------------

def _is_even(x):
    return x % 2 == 0


def _identity(x):
    return x


def _add(a, b):
    return a + b


def _mul(a, b):
    return a * b


def _set_add(s, i):
    s.add(i)
    return s


class _FixedRandom:
    """Object exposing the ``random`` method protocol with scripted values."""

    def __init__(self, values):
        self._values = list(values)

    def random(self):
        return self._values.pop(0)


def _reference_sample(prob, seq, seed):
    rng = random.Random(seed)
    return [x for x in seq if rng.random() < prob]


DOC_SEED_SAMPLE = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]

PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}

PROJECTS = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},
            {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
            {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
            {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]

FRIENDS = [('Alice', 'Edith'),
           ('Alice', 'Zhao'),
           ('Edith', 'Alice'),
           ('Zhao', 'Alice'),
           ('Zhao', 'Edith')]

CITIES = [('Alice', 'NYC'),
          ('Alice', 'Chicago'),
          ('Dan', 'Sydney'),
          ('Edith', 'Paris'),
          ('Edith', 'Berlin'),
          ('Zhao', 'Shanghai')]


# ---------------------------------------------------------------------------
# remove
# ---------------------------------------------------------------------------

def test_remove_drops_items_where_predicate_is_true():
    assert list(remove(_is_even, [1, 2, 3, 4])) == [1, 3]


def test_remove_keeps_everything_when_predicate_always_false():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_drops_everything_when_predicate_always_true():
    assert list(remove(lambda x: True, [1, 2])) == []


def test_remove_empty_input_gives_empty_output():
    assert list(remove(_is_even, [])) == []


def test_remove_is_lazy_on_infinite_input():
    assert list(itertools.islice(remove(_is_even, itertools.count(1)), 3)) == [1, 3, 5]


# ---------------------------------------------------------------------------
# accumulate
# ---------------------------------------------------------------------------

def test_accumulate_add_gives_running_sum():
    assert list(accumulate(_add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_gives_running_product():
    assert list(accumulate(_mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_applies_binop_with_accumulated_value_first():
    assert list(accumulate(lambda a, b: a - b, [10, 1, 2])) == [10, 9, 7]


def test_accumulate_initial_value_is_yielded_first():
    assert list(accumulate(_add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_sequence_with_initial_yields_only_initial():
    assert list(accumulate(_add, [], 1)) == [1]


def test_accumulate_empty_sequence_without_initial_yields_nothing():
    assert list(accumulate(_add, [])) == []


def test_accumulate_single_element_without_initial_yields_it():
    assert list(accumulate(_add, [7])) == [7]


def test_accumulate_falsy_initial_zero_is_used():
    assert list(accumulate(_add, [5], 0)) == [0, 5]


def test_accumulate_is_lazy_on_infinite_input():
    assert list(itertools.islice(accumulate(_add, itertools.count(1)), 4)) == [1, 3, 6, 10]


# ---------------------------------------------------------------------------
# groupby
# ---------------------------------------------------------------------------

def test_groupby_callable_key_builds_lists_per_key():
    assert groupby(len, ['Bob', 'Dan', 'Alice']) == {3: ['Bob', 'Dan'], 5: ['Alice']}


def test_groupby_predicate_key_splits_even_and_odd():
    assert groupby(_is_even, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7], True: [2, 4, 6, 8]}


def test_groupby_non_callable_key_groups_on_member():
    data = [{'name': 'Alice', 'gender': 'F'},
            {'name': 'Bob', 'gender': 'M'},
            {'name': 'Charlie', 'gender': 'M'}]
    assert groupby('gender', data) == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'}, {'name': 'Charlie', 'gender': 'M'}],
    }


def test_groupby_integer_index_key_groups_tuples():
    assert groupby(0, [(1, 'a'), (1, 'b'), (2, 'c')]) == {
        1: [(1, 'a'), (1, 'b')], 2: [(2, 'c')]}


def test_groupby_preserves_order_within_groups():
    assert groupby(len, ['aa', 'b', 'cc', 'd'])[1] == ['b', 'd']


def test_groupby_empty_input_returns_empty_dict():
    result = groupby(len, [])
    assert result == {}
    assert type(result) is dict


# ---------------------------------------------------------------------------
# merge_sorted
# ---------------------------------------------------------------------------

def test_merge_sorted_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_two_sequences_are_interleaved_in_order():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_strings_merge_all_characters():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_four_sequences_merge_all_values():
    assert list(merge_sorted([1, 5], [2, 6], [3, 7], [4, 8])) == [1, 2, 3, 4, 5, 6, 7, 8]


def test_merge_sorted_empty_first_sequence_yields_second():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_empty_second_sequence_yields_first():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_longer_first_sequence_tail_is_kept():
    assert list(merge_sorted([1, 2, 3, 7], [4, 5])) == [1, 2, 3, 4, 5, 7]


def test_merge_sorted_single_sequence_is_returned_sorted():
    assert list(merge_sorted([1, 2, 3])) == [1, 2, 3]


def test_merge_sorted_key_orders_by_key_function():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_key_ties_prefer_earlier_sequence():
    result = list(merge_sorted([(1, 'a'), (2, 'a')], [(1, 'b'), (2, 'b')],
                               key=operator.itemgetter(0)))
    assert result == [(1, 'a'), (1, 'b'), (2, 'a'), (2, 'b')]


def test_merge_sorted_key_none_uses_natural_order():
    assert list(merge_sorted([1, 4], [2, 3], key=None)) == [1, 2, 3, 4]


def test_merge_sorted_is_lazy_on_infinite_inputs():
    result = itertools.islice(
        merge_sorted(itertools.count(0, 2), itertools.count(1, 2)), 5)
    assert list(result) == [0, 1, 2, 3, 4]


# ---------------------------------------------------------------------------
# interleave
# ---------------------------------------------------------------------------

def test_interleave_two_equal_length_sequences():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_uneven_strings_stops_after_longest_tail():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_three_uneven_sequences_round_robin_with_drop_out():
    assert list(interleave([[1, 2, 3], [4], [5, 6]])) == [1, 4, 5, 2, 6, 3]


def test_interleave_first_sequence_empty():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_single_sequence_is_returned_unchanged():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_no_sequences_is_empty():
    assert list(interleave([])) == []


def test_interleave_all_sequences_empty_is_empty():
    assert list(interleave([[], []])) == []


def test_interleave_infinite_and_finite_sequences():
    result = itertools.islice(interleave([itertools.count(), [100, 200]]), 7)
    assert list(result) == [0, 100, 1, 200, 2, 3, 4]


def test_interleave_two_infinite_sequences_alternate():
    result = itertools.islice(
        interleave([itertools.count(), itertools.count(100)]), 4)
    assert list(result) == [0, 100, 1, 101]


# ---------------------------------------------------------------------------
# unique
# ---------------------------------------------------------------------------

def test_unique_keeps_first_occurrence_in_order():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_key_keeps_first_item_per_key():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_key_yields_original_items_not_keys():
    assert list(unique(['a', 'A', 'b'], key=str.lower)) == ['a', 'b']


def test_unique_empty_input_yields_nothing():
    assert tuple(unique([])) == ()


def test_unique_is_lazy_on_infinite_input():
    assert list(itertools.islice(unique(itertools.cycle([1, 2])), 2)) == [1, 2]


# ---------------------------------------------------------------------------
# isiterable / isdistinct
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [[1, 2, 3], 'abc', {'a': 1}, (), iter([]), range(3)])
def test_isiterable_true_for_iterables(value):
    assert isiterable(value) is True


@pytest.mark.parametrize('value', [5, 1.5, None, object()])
def test_isiterable_false_for_non_iterables(value):
    assert isiterable(value) is False


def test_isdistinct_true_for_distinct_list():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_false_for_repeated_list_items():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeat_is_false():
    assert isdistinct("Hello") is False


def test_isdistinct_string_without_repeat_is_true():
    assert isdistinct("World") is True


def test_isdistinct_empty_sequence_is_true():
    assert isdistinct([]) is True


def test_isdistinct_iterator_distinct_is_true():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_with_repeat_is_false():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_generator_with_repeat_is_false():
    assert isdistinct(x for x in [1, 1]) is False


def test_isdistinct_set_is_always_true():
    assert isdistinct({1, 2}) is True


# ---------------------------------------------------------------------------
# take / drop / take_nth / rest
# ---------------------------------------------------------------------------

def test_take_returns_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_returns_nothing():
    assert list(take(0, [10, 20])) == []


def test_take_more_than_length_returns_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_drop_skips_first_n_elements():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_gives_empty():
    assert list(drop(10, [1, 2])) == []


def test_rest_is_drop_of_one():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_returns_all_items():
    assert list(take_nth(1, [1, 2])) == [1, 2]


def test_take_nth_every_third_of_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_on_empty_input_is_empty():
    assert list(take_nth(5, [])) == []


# ---------------------------------------------------------------------------
# tail / first / second / nth / last
# ---------------------------------------------------------------------------

def test_tail_returns_last_n_of_list():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_n_larger_than_length_returns_whole_sequence():
    assert tail(10, [1, 2]) == [1, 2]


def test_tail_one_returns_single_last_item_in_list():
    assert tail(1, [1, 2, 3]) == [3]


def test_tail_zero_returns_empty_sequence():
    assert tail(0, [1, 2, 3]) == []


def test_tail_of_iterator_returns_tuple():
    assert tail(2, iter([1, 2, 3])) == (2, 3)


def test_tail_zero_of_iterator_returns_empty_tuple():
    assert tail(0, iter([1, 2])) == ()


def test_tail_of_string_returns_string_suffix():
    assert tail(2, 'abcd') == 'cd'


def test_tail_of_tuple_returns_tuple_suffix():
    assert tail(3, (1, 2, 3, 4)) == (2, 3, 4)


def test_tail_of_empty_list_is_empty():
    assert tail(2, []) == []


def test_first_returns_first_element_of_string():
    assert first('ABC') == 'A'


def test_first_returns_first_element_of_iterator():
    assert first(iter([5, 6])) == 5


def test_first_returns_falsy_first_element():
    assert first([0, 1]) == 0


def test_first_empty_sequence_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_returns_second_element_of_string():
    assert second('ABC') == 'B'


def test_second_consumes_iterator_positionally():
    assert second(iter([1, 2, 3])) == 2


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_nth_indexes_a_string():
    assert nth(1, 'ABC') == 'B'


def test_nth_zero_indexes_list():
    assert nth(0, [9, 8]) == 9


def test_nth_on_tuple_uses_indexing():
    assert nth(1, (4, 5)) == 5


def test_nth_on_range_uses_indexing():
    assert nth(0, range(5, 8)) == 5


def test_nth_on_iterator_skips_elements():
    assert nth(2, iter('ABCD')) == 'C'


def test_nth_out_of_range_on_list_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        nth(0, [])


def test_nth_out_of_range_on_iterator_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(3, iter('AB'))


def test_last_returns_final_character_of_string():
    assert last('ABC') == 'C'


def test_last_of_iterator_returns_final_item():
    assert last(iter([1, 2, 3])) == 3


def test_last_single_item_list():
    assert last([7]) == 7


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


# ---------------------------------------------------------------------------
# get / _get
# ---------------------------------------------------------------------------

def test_get_integer_index_on_string():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_single_element_list_returns_one_tuple():
    assert get([1], 'ABC') == ('B',)


def test_get_empty_index_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_key_on_dict():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_list_of_keys_on_dict_returns_tuple():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_list_of_keys_with_default_fills_missing():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_missing_key_with_default_returns_default():
    assert get('Dennis', PHONEBOOK, None) is None


def test_get_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('Dennis', PHONEBOOK)


def test_get_list_with_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['Alice', 'Dennis'], PHONEBOOK)


def test_get_out_of_range_index_with_default_returns_default():
    assert get(5, 'ABC', 'x') == 'x'


def test_get_out_of_range_index_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_non_indexable_with_default_returns_default():
    assert get(1, 5, 'd') == 'd'


def test_get_non_indexable_without_default_reraises_type_error():
    with pytest.raises(TypeError):
        get(1, 5)


def test_get_list_of_indices_with_default_fills_out_of_range():
    assert get([0, 5], 'ABC', None) == ('A', None)


def test_get_empty_index_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', None) == ()


def test_get_list_index_on_list_with_default_for_out_of_range():
    assert get(0, [], 'd') == 'd'


def test_private_get_returns_value_or_default():
    assert _get(0, 'ABC', 'd') == 'A'
    assert _get(5, 'ABC', 'd') == 'd'
    assert _get('k', {}, None) is None


# ---------------------------------------------------------------------------
# concat / concatv / mapcat / cons / interpose
# ---------------------------------------------------------------------------

def test_concat_joins_list_of_lists():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_is_empty():
    assert list(concat([])) == []


def test_concat_accepts_iterator_of_iterators():
    assert list(concat(iter([iter([1]), iter([2])]))) == [1, 2]


def test_concat_of_strings_yields_characters():
    assert list(concat(['ab', 'c'])) == ['a', 'b', 'c']


def test_concatv_joins_variadic_arguments():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_is_empty():
    assert list(concatv()) == []


def test_concatv_single_argument():
    assert list(concatv([1])) == [1]


def test_mapcat_applies_func_then_concatenates():
    result = list(mapcat(lambda s: [c.upper() for c in s],
                         [['a', 'b'], ['c', 'd', 'e']]))
    assert result == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_empty_outer_is_empty():
    assert list(mapcat(lambda x: x, [])) == []


def test_mapcat_duplicates_each_element():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty_sequence():
    assert list(cons(0, [])) == [0]


def test_cons_none_element_is_kept():
    assert list(cons(None, iter([1]))) == [None, 1]


def test_cons_onto_infinite_sequence_is_lazy():
    assert list(itertools.islice(cons(0, itertools.count(1)), 3)) == [0, 1, 2]


def test_interpose_inserts_between_elements():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose("a", [1])) == [1]


def test_interpose_falsy_separator_is_inserted():
    assert list(interpose(0, range(3))) == [0, 0, 1, 0, 2]


def test_interpose_empty_sequence_gives_empty_output():
    assert list(interpose('a', [])) == []


def test_interpose_is_lazy_on_infinite_input():
    assert list(itertools.islice(interpose('x', itertools.count()), 5)) == [0, 'x', 1, 'x', 2]


# ---------------------------------------------------------------------------
# frequencies
# ---------------------------------------------------------------------------

def test_frequencies_counts_each_value():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_of_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_empty_returns_empty_plain_dict():
    result = frequencies([])
    assert result == {}
    assert type(result) is dict


# ---------------------------------------------------------------------------
# reduceby
# ---------------------------------------------------------------------------

def test_reduceby_add_sums_per_group():
    assert reduceby(_is_even, _add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_mul_multiplies_per_group():
    assert reduceby(_is_even, _mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_string_key_with_numeric_init():
    result = reduceby('state', lambda acc, x: acc + x['cost'], PROJECTS, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_is_used_as_factory():
    result = reduceby(_is_even, _set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_list_factory_gives_fresh_list_per_group():
    result = reduceby(_is_even, lambda acc, x: acc + [x], [1, 2, 3], list)
    assert result == {False: [1, 3], True: [2]}


def test_reduceby_without_init_uses_first_item_as_seed():
    assert reduceby(lambda x: x % 3, _add, [1, 2, 3, 4, 5, 6]) == {1: 5, 2: 7, 0: 9}


def test_reduceby_without_init_applies_binop_accumulator_first():
    assert reduceby(lambda x: 0, lambda a, b: a - b, [10, 1, 2]) == {0: 7}


def test_reduceby_with_init_applies_binop_accumulator_first():
    assert reduceby(lambda x: 0, lambda acc, x: acc - x, [1, 2, 3], 0) == {0: -6}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert reduceby(_is_even, _add, [], 0) == {}


# ---------------------------------------------------------------------------
# iterate
# ---------------------------------------------------------------------------

def test_iterate_increment_yields_successive_values():
    assert list(itertools.islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_doubling_yields_powers_of_two():
    assert list(itertools.islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_calls_func_lazily_between_yields():
    calls = []

    def func(x):
        calls.append(x)
        return x + 1

    gen = iterate(func, 0)
    assert next(gen) == 0
    assert calls == []
    assert next(gen) == 1
    assert calls == [0]
    assert next(gen) == 2
    assert calls == [0, 1]


# ---------------------------------------------------------------------------
# sliding_window
# ---------------------------------------------------------------------------

def test_sliding_window_size_two():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_size_three():
    assert list(sliding_window(3, [1, 2, 3, 4])) == [(1, 2, 3), (2, 3, 4)]


def test_sliding_window_size_one_wraps_each_item():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_longer_than_sequence_is_empty():
    assert list(sliding_window(2, [1])) == []


def test_sliding_window_empty_input_is_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_on_iterator():
    assert list(sliding_window(2, iter(range(4)))) == [(0, 1), (1, 2), (2, 3)]


def test_sliding_window_mean_smoothing():
    result = list(map(lambda s: sum(s) / len(s), sliding_window(2, [1, 2, 3, 4])))
    assert result == [1.5, 2.5, 3.5]


# ---------------------------------------------------------------------------
# partition / partition_all
# ---------------------------------------------------------------------------

def test_partition_exact_division():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_incomplete_tail_with_none():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pads_with_custom_value():
    assert list(partition(3, [1, 2], pad='x')) == [(1, 2, 'x')]


def test_partition_falsy_pad_is_used():
    assert list(partition(2, [1], pad=0)) == [(1, 0)]


def test_partition_shorter_than_n_without_pad_is_empty():
    assert list(partition(3, [1, 2])) == []


def test_partition_empty_input_is_empty():
    assert list(partition(2, [], pad=0)) == []


def test_partition_iterator_input():
    assert list(partition(2, iter(range(4)))) == [(0, 1), (2, 3)]


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_all_exact_division():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_three_keeps_partial_last_tuple():
    assert list(partition_all(3, [1, 2, 3, 4, 5])) == [(1, 2, 3), (4, 5)]


def test_partition_all_single_full_group_list():
    assert list(partition_all(3, [1, 2, 3])) == [(1, 2, 3)]


def test_partition_all_single_item_gives_one_short_tuple():
    assert list(partition_all(2, [1])) == [(1,)]


def test_partition_all_empty_list_is_empty():
    assert list(partition_all(2, [])) == []


def test_partition_all_iterator_with_partial_tail():
    assert list(partition_all(2, iter(range(5)))) == [(0, 1), (2, 3), (4,)]


def test_partition_all_iterator_with_exact_division():
    assert list(partition_all(3, iter([1, 2, 3, 4, 5, 6]))) == [(1, 2, 3), (4, 5, 6)]


def test_partition_all_iterator_with_single_leftover():
    assert list(partition_all(3, iter([1, 2, 3, 4]))) == [(1, 2, 3), (4,)]


def test_partition_all_iterator_with_two_leftover():
    assert list(partition_all(3, iter([1, 2, 3, 4, 5]))) == [(1, 2, 3), (4, 5)]


def test_partition_all_iterator_empty():
    assert list(partition_all(2, iter([]))) == []


def test_partition_all_size_one_iterator():
    assert list(partition_all(1, iter([1, 2]))) == [(1,), (2,)]


# ---------------------------------------------------------------------------
# count
# ---------------------------------------------------------------------------

def test_count_of_list():
    assert count_items([1, 2, 3]) == 3


def test_count_of_empty_list_is_zero():
    assert count_items([]) == 0


def test_count_of_iterator_consumes_and_counts():
    assert count_items(iter([1, 2])) == 2


def test_count_of_string():
    assert count_items('abcd') == 4


def test_count_of_generator_expression():
    assert count_items(x for x in range(5)) == 5


def test_count_of_dict_counts_keys():
    assert count_items({'a': 1, 'b': 2}) == 2


# ---------------------------------------------------------------------------
# pluck / getter
# ---------------------------------------------------------------------------

DATA = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]


def test_pluck_string_key_from_dicts():
    assert list(pluck('name', DATA)) == ['Cheese', 'Pies']


def test_pluck_index_list_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_integer_index():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_element_list_returns_one_tuples():
    assert list(pluck(['name'], DATA)) == [('Cheese',), ('Pies',)]


def test_pluck_default_fills_missing_index():
    assert list(pluck(0, [[], [7]], default=None)) == [None, 7]


def test_pluck_index_list_with_default():
    assert list(pluck([0, 5], [[1, 2], [3]], default=0)) == [(1, 0), (3, 0)]


def test_pluck_key_with_default_for_missing_keys():
    assert list(pluck('x', [{'x': 1}, {}], default='d')) == [1, 'd']


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('name', [{}]))


def test_pluck_empty_sequence_of_sequences_is_empty():
    assert list(pluck('a', [])) == []


def test_getter_integer_index():
    assert getter(1)('abc') == 'b'


def test_getter_string_key():
    assert getter('k')({'k': 2}) == 2


def test_getter_single_element_list_returns_tuple():
    assert getter([0])([9]) == (9,)


def test_getter_single_key_list_on_dict_returns_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_multi_element_list_returns_tuple():
    assert getter([0, 2])([5, 6, 7]) == (5, 7)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])('anything') == ()


# ---------------------------------------------------------------------------
# join
# ---------------------------------------------------------------------------

def test_join_inner_yields_only_matching_pairs():
    assert list(join(_identity, [1, 2, 3], _identity, [2, 3, 4])) == [(2, 2), (3, 3)]


def test_join_full_outer_pairs_unmatched_with_none_on_both_sides():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert result == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_left_outer_pairs_unmatched_left_with_right_default():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4],
                       right_default=None))
    assert result == [(2, 2), (3, 3), (1, None)]


def test_join_right_outer_pairs_unmatched_right_with_left_default():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4],
                       left_default=None))
    assert result == [(2, 2), (3, 3), (None, 4)]


def test_join_full_outer_with_empty_right_keeps_all_left():
    result = list(join(_identity, [1, 2], _identity, [],
                       left_default=None, right_default=None))
    assert result == [(1, None), (2, None)]


def test_join_left_outer_with_empty_right_uses_right_default():
    result = list(join(_identity, [1, 2], _identity, [], right_default=0))
    assert result == [(1, 0), (2, 0)]


def test_join_right_outer_with_empty_left_uses_left_default():
    result = list(join(_identity, [], _identity, [1, 2], left_default=None))
    assert result == [(None, 1), (None, 2)]


def test_join_inner_with_empty_left_is_empty():
    assert list(join(_identity, [], _identity, [1, 2])) == []


def test_join_non_callable_index_keys_use_getter():
    result = list(join(0, [(1, 'a'), (2, 'b')], 0, [(2, 'x')]))
    assert result == [((2, 'b'), (2, 'x'))]


def test_join_friends_and_cities_documented_example():
    result = join(second, FRIENDS, first, CITIES)
    pairs = sorted((a, d) for ((a, b), (c, d)) in result)
    assert pairs == [('Alice', 'Berlin'),
                     ('Alice', 'Paris'),
                     ('Alice', 'Shanghai'),
                     ('Edith', 'Chicago'),
                     ('Edith', 'NYC'),
                     ('Zhao', 'Berlin'),
                     ('Zhao', 'Chicago'),
                     ('Zhao', 'NYC'),
                     ('Zhao', 'Paris')]


# ---------------------------------------------------------------------------
# diff
# ---------------------------------------------------------------------------

def test_diff_two_tuples_reports_differing_positions():
    assert list(diff((1, 2, 3), (1, 2, 10, 100))) == [(3, 10)]


def test_diff_two_lists_reports_differing_positions():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_default_pads_shorter_sequence():
    assert list(diff((1, 2, 3), (1, 2, 10, 100), default=None)) == [
        (3, 10), (None, 100)]


def test_diff_key_function_is_used_for_comparison():
    assert list(diff(('apples', 'bananas'), ('Apples', 'Oranges'), key=str.lower)) == [
        ('bananas', 'Oranges')]


def test_diff_three_sequences_reports_items_not_all_equal():
    assert list(diff((1, 2, 3), (1, 2, 3), (1, 5, 3))) == [(2, 2, 5)]


def test_diff_identical_sequences_yield_nothing():
    assert list(diff((1, 2), (1, 2))) == []


def test_diff_single_list_argument_wraps_sequences():
    assert list(diff([[1, 2, 3], [1, 2, 10, 100]])) == [(3, 10)]


def test_diff_single_sequence_raises_type_error_too_few():
    with pytest.raises(TypeError, match='Too few sequences'):
        list(diff((1, 2)))


def test_diff_no_arguments_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


# ---------------------------------------------------------------------------
# topk
# ---------------------------------------------------------------------------

def test_topk_returns_largest_in_descending_order():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_with_negated_key_returns_smallest():
    assert topk(2, [1, 100, 10, 1000], key=lambda x: -x) == (1, 10)


def test_topk_with_integer_index_key():
    assert topk(1, [(1, 'a'), (2, 'b')], key=0) == ((2, 'b'),)


def test_topk_zero_returns_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_k_larger_than_length_returns_all_sorted():
    assert topk(5, [3, 1]) == (3, 1)


def test_topk_empty_input_is_empty_tuple():
    assert topk(2, []) == ()


# ---------------------------------------------------------------------------
# peek / peekn
# ---------------------------------------------------------------------------

def test_peek_returns_first_and_restores_full_sequence():
    head, seq = peek([0, 1, 2, 3, 4])
    assert head == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peek_on_iterator_does_not_lose_first_item():
    head, seq = peek(iter([1, 2, 3]))
    assert head == 1
    assert list(seq) == [1, 2, 3]


def test_peek_empty_sequence_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_returns_first_n_as_tuple_and_restores_sequence():
    head, seq = peekn(2, [0, 1, 2, 3, 4])
    assert head == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    head, seq = peekn(0, [1, 2])
    assert head == ()
    assert list(seq) == [1, 2]


def test_peekn_more_than_length_returns_available_items():
    head, seq = peekn(10, [1, 2])
    assert head == (1, 2)
    assert list(seq) == [1, 2]


def test_peekn_empty_sequence():
    head, seq = peekn(2, [])
    assert head == ()
    assert list(seq) == []


def test_peekn_on_iterator_keeps_all_items():
    head, seq = peekn(2, iter([1, 2, 3]))
    assert head == (1, 2)
    assert list(seq) == [1, 2, 3]


# ---------------------------------------------------------------------------
# random_sample
# ---------------------------------------------------------------------------

def test_random_sample_probability_one_keeps_every_item():
    seq = list(range(20))
    assert list(random_sample(1.0, seq, random_state=1)) == seq


def test_random_sample_probability_zero_keeps_nothing():
    assert list(random_sample(0.0, list(range(20)), random_state=1)) == []


def test_random_sample_default_random_state_with_certain_probability():
    assert list(random_sample(1.0, [1, 2, 3])) == [1, 2, 3]


def test_random_sample_seeded_matches_reference_stream():
    seq = list(range(100))
    assert list(random_sample(0.1, seq, random_state=2016)) == _reference_sample(
        0.1, seq, 2016)


def test_random_sample_seeded_matches_documented_sample():
    seq = list(range(100))
    assert list(random_sample(0.1, seq, random_state=2016)) == DOC_SEED_SAMPLE


def test_random_sample_same_seed_is_repeatable():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_accepts_random_instance_and_advances_it():
    seq = list(range(100))
    rng = random.Random(2016)
    assert list(random_sample(0.1, seq, random_state=rng)) == DOC_SEED_SAMPLE

    reference = random.Random(2016)
    for _ in range(100):
        reference.random()
    assert rng.random() == reference.random()


def test_random_sample_uses_custom_object_with_random_method():
    fake = _FixedRandom([0.1, 0.9, 0.4])
    assert list(random_sample(0.5, ['a', 'b', 'c'], random_state=fake)) == ['a', 'c']


def test_random_sample_comparison_is_strictly_less_than_probability():
    fake = _FixedRandom([0.5])
    assert list(random_sample(0.5, [1], random_state=fake)) == []


def test_random_sample_is_lazy_and_does_not_draw_until_iterated():
    rng = random.Random(7)
    state = rng.getstate()
    random_sample(0.5, [1, 2, 3], random_state=rng)
    assert rng.getstate() == state


def test_random_sample_empty_sequence_is_empty():
    assert list(random_sample(0.5, [], random_state=3)) == []


def test_random_sample_infinite_input_with_certain_probability_is_lazy():
    result = itertools.islice(random_sample(1.0, itertools.count()), 3)
    assert list(result) == [0, 1, 2]


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_exports_getter_and_no_pad_marker():
    assert callable(toolz.itertoolz.getter)
    assert toolz.itertoolz.no_pad == '__no__pad__'

import itertools
import operator
from random import Random

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    accumulate,
    cons,
    concat,
    concatv,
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
    _get,
    _merge_sorted_binary,
    _merge_sorted_binary_key,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class _Keyed(object):
    """Item whose every index lookup returns a fixed key.

    Lets groupby/join hash it, because groupby/join apply an itemgetter to
    each item.
    """

    def __init__(self, key, name):
        self.key = key
        self.name = name

    def __getitem__(self, _index):
        return self.key


def _label(x):
    return x.name if isinstance(x, _Keyed) else x


def _labels(pairs):
    return [tuple(_label(x) for x in pair) for pair in pairs]


class _Scripted(object):
    """Random-like object returning a scripted sequence of floats."""

    def __init__(self, values):
        self._values = iter(values)

    def random(self):
        return next(self._values)


class _Iterable(object):
    def __iter__(self):
        return iter([])


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_exports_expected_names():
    assert toolz.itertoolz.__all__ == (
        'remove', 'accumulate', 'groupby', 'merge_sorted', 'interleave',
        'unique', 'isiterable', 'isdistinct', 'take', 'drop', 'take_nth',
        'first', 'second', 'nth', 'last', 'get', 'concat', 'concatv',
        'mapcat', 'cons', 'interpose', 'frequencies', 'reduceby', 'iterate',
        'sliding_window', 'partition', 'partition_all', 'count', 'pluck',
        'join', 'tail', 'diff', 'topk', 'peek', 'peekn', 'random_sample')


def test_module_all_names_are_attributes():
    for name in toolz.itertoolz.__all__:
        assert hasattr(toolz.itertoolz, name)


# ---------------------------------------------------------------------------
# remove
# ---------------------------------------------------------------------------

def test_remove_drops_items_where_predicate_true():
    assert list(remove(lambda x: x % 2 == 0, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_gives_empty_output():
    assert list(remove(bool, [])) == []


def test_remove_predicate_never_true_keeps_everything():
    assert list(remove(lambda x: False, 'ab')) == ['a', 'b']


def test_remove_returns_lazy_iterator():
    it = remove(lambda x: False, iter([1, 2]))
    assert iter(it) is it
    assert next(it) == 1


# ---------------------------------------------------------------------------
# accumulate
# ---------------------------------------------------------------------------

def test_accumulate_running_sum():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_running_product():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_value_yields_initial_first():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_initial_used_for_empty_input():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_single_element_without_initial():
    assert list(accumulate(operator.add, [5])) == [5]


def test_accumulate_initial_none_is_a_real_value():
    result = list(accumulate(lambda a, b: (a, b), [1], None))
    assert result == [None, (None, 1)]


def test_accumulate_works_on_strings():
    assert list(accumulate(operator.add, 'abc')) == ['a', 'ab', 'abc']


def test_accumulate_is_lazy_on_infinite_input():
    result = list(itertools.islice(accumulate(operator.add, itertools.count(1)), 4))
    assert result == [1, 3, 6, 10]


# ---------------------------------------------------------------------------
# groupby
# NOTE: this module's groupby applies getter() to callable keys and uses
# non-callable keys directly. These tests pin that current behaviour.
# ---------------------------------------------------------------------------

def test_groupby_callable_key_on_plain_strings_raises_typeerror():
    with pytest.raises(TypeError):
        groupby(len, ['Alice', 'Bob'])


def test_groupby_callable_key_on_plain_ints_raises_typeerror():
    with pytest.raises(TypeError):
        groupby(lambda x: x % 2, [1, 2, 3])


def test_groupby_non_callable_key_raises_typeerror():
    with pytest.raises(TypeError):
        groupby('gender', [{'gender': 'F'}])


def test_groupby_empty_sequence_returns_empty_dict_for_any_key():
    assert groupby(len, []) == {}
    assert groupby('gender', []) == {}


def test_groupby_callable_key_with_keyed_items_groups_in_order():
    items = [_Keyed('a', '1'), _Keyed('b', '2'), _Keyed('a', '3')]
    result = groupby(lambda _item: None, items)
    assert {k: [i.name for i in v] for k, v in result.items()} == {
        'a': ['1', '3'],
        'b': ['2'],
    }


def test_groupby_returns_plain_dict():
    result = groupby(lambda _item: None, [_Keyed('a', '1')])
    assert type(result) is dict


def test_groupby_unhashable_key_raises_typeerror():
    with pytest.raises(TypeError):
        groupby(lambda _item: None, [_Keyed(['x'], 'n')])


# ---------------------------------------------------------------------------
# merge_sorted and its private helpers
# ---------------------------------------------------------------------------

def test_merge_sorted_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_no_sequences_returns_iterator():
    result = merge_sorted()
    assert iter(result) is result


def test_merge_sorted_single_sequence_is_passed_through_unsorted():
    assert list(merge_sorted([3, 1, 2])) == [3, 1, 2]


def test_merge_sorted_single_sequence_ignores_key():
    assert list(merge_sorted([3, 1], key=lambda x: x)) == [3, 1]


def test_merge_sorted_two_sequences():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_strings_docstring_example():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_with_empty_first_sequence():
    assert list(merge_sorted([], [1])) == [1]


def test_merge_sorted_with_empty_second_sequence():
    assert list(merge_sorted([1], [])) == [1]


def test_merge_sorted_both_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_duplicates_are_kept():
    assert list(merge_sorted([1, 2], [1, 2])) == [1, 1, 2, 2]


def test_merge_sorted_left_run_longer_than_right():
    assert list(merge_sorted([1, 2, 3], [1])) == [1, 1, 2, 3]


def test_merge_sorted_right_single_element_between_left_values():
    assert list(merge_sorted([2], [1, 3])) == [1, 2, 3]


def test_merge_sorted_three_sequences():
    assert list(merge_sorted([1, 4], [2, 5], [3, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_many_sequences_are_merged_sorted():
    result = list(merge_sorted([1, 5, 9], [2, 3], [4, 6, 7]))
    assert result == [1, 2, 3, 4, 5, 6, 7, 9]


def test_merge_sorted_four_single_element_sequences():
    assert list(merge_sorted([1], [2], [3], [4])) == [1, 2, 3, 4]


def test_merge_sorted_with_key_docstring_example():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_with_key_descending_sequences():
    result = list(merge_sorted([5, 3, 1], [4, 2], key=lambda x: -x))
    assert result == [5, 4, 3, 2, 1]


def test_merge_sorted_key_none_uses_plain_comparison():
    assert list(merge_sorted([1, 3], [2], key=None)) == [1, 2, 3]


def test_merge_sorted_unknown_kwargs_are_ignored():
    assert list(merge_sorted([1, 3], [2], unused=True)) == [1, 2, 3]


def test_merge_sorted_two_sequences_returns_generator():
    result = merge_sorted([1], [2])
    assert iter(result) is result


def test_merge_sorted_binary_helper_two_sequences():
    assert list(_merge_sorted_binary(([1, 4], [2, 3]))) == [1, 2, 3, 4]


def test_merge_sorted_binary_helper_three_sequences():
    assert list(_merge_sorted_binary(([1], [2], [3]))) == [1, 2, 3]


def test_merge_sorted_binary_helper_empty_second_sequence():
    assert list(_merge_sorted_binary(([1, 2], []))) == [1, 2]


def test_merge_sorted_binary_key_helper_two_sequences():
    result = list(_merge_sorted_binary_key(([1, 3], [2]), lambda x: x))
    assert result == [1, 2, 3]


def test_merge_sorted_binary_key_helper_empty_first_sequence():
    assert list(_merge_sorted_binary_key(([], [1, 2]), lambda x: x)) == [1, 2]


# ---------------------------------------------------------------------------
# interleave
# ---------------------------------------------------------------------------

def test_interleave_equal_length_sequences():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_docstring_example():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_empty_outer_sequence():
    assert list(interleave([])) == []


def test_interleave_single_sequence_is_unchanged():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_shorter_second_sequence():
    assert list(interleave([[1, 2, 3], [4]])) == [1, 4, 2, 3]


def test_interleave_longer_second_sequence():
    assert list(interleave([[1, 2], [3, 4, 5, 6]])) == [1, 3, 2, 4, 5, 6]


def test_interleave_empty_first_sequence_is_skipped():
    assert list(interleave([[], [1]])) == [1]


def test_interleave_three_sequences_with_different_lengths():
    assert list(interleave([[1], [2, 3], [4, 5, 6]])) == [1, 2, 4, 3, 5, 6]


def test_interleave_infinite_sequences_are_lazy():
    result = list(itertools.islice(interleave([itertools.count(), itertools.count(10)]), 6))
    assert result == [0, 10, 1, 11, 2, 12]


def test_interleave_returns_generator():
    result = interleave([[1]])
    assert iter(result) is result


# ---------------------------------------------------------------------------
# unique
# ---------------------------------------------------------------------------

def test_unique_without_duplicates_keeps_order():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_removes_duplicates_keeping_first_occurrence():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_string_keeps_first_occurrences():
    assert list(unique('abracadabra')) == ['a', 'b', 'r', 'c', 'd']


def test_unique_with_key_function_docstring_example():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_empty_input():
    assert list(unique([])) == []


def test_unique_unhashable_items_raise_typeerror():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_key_applied_to_each_item_once_per_comparison():
    result = list(unique([1, 1.0, 2], key=lambda x: int(x)))
    assert result == [1, 2]


# ---------------------------------------------------------------------------
# isiterable
# ---------------------------------------------------------------------------

def test_isiterable_list_is_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_true():
    assert isiterable('abc') is True


def test_isiterable_int_is_false():
    assert isiterable(5) is False


def test_isiterable_none_is_false():
    assert isiterable(None) is False


def test_isiterable_empty_iterator_is_true():
    assert isiterable(iter([])) is True


def test_isiterable_generator_is_true():
    assert isiterable(x for x in []) is True


def test_isiterable_custom_iterable_is_true():
    assert isiterable(_Iterable()) is True


def test_isiterable_plain_object_is_false():
    assert isiterable(object()) is False


# ---------------------------------------------------------------------------
# isdistinct
# ---------------------------------------------------------------------------

def test_isdistinct_list_all_distinct():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_list_with_duplicate():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeated_letter():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_letters_distinct():
    assert isdistinct("World") is True


def test_isdistinct_empty_list_is_true():
    assert isdistinct([]) is True


def test_isdistinct_tuple_with_duplicate():
    assert isdistinct((1, 1)) is False


def test_isdistinct_iterator_all_distinct():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_with_duplicate():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_iterator_stops_at_first_duplicate_leaving_rest():
    it = iter([1, 1, 2])
    assert isdistinct(it) is False
    assert list(it) == [2]


def test_isdistinct_generator_with_duplicate():
    assert isdistinct(x for x in [1, 2, 2]) is False


def test_isdistinct_unhashable_list_items_raise_typeerror():
    with pytest.raises(TypeError):
        isdistinct([[1], [1]])


def test_isdistinct_unhashable_iterator_items_raise_typeerror():
    with pytest.raises(TypeError):
        isdistinct(iter([[1]]))


# ---------------------------------------------------------------------------
# take / drop / take_nth
# ---------------------------------------------------------------------------

def test_take_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_gives_empty():
    assert list(take(0, [1, 2])) == []


def test_take_more_than_length_gives_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_take_negative_count_raises_valueerror():
    with pytest.raises(ValueError):
        take(-1, [1, 2])


def test_drop_skips_first_n_items():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_gives_empty():
    assert list(drop(5, [1, 2])) == []


def test_drop_from_infinite_iterator():
    assert list(itertools.islice(drop(2, itertools.count()), 3)) == [2, 3, 4]


def test_drop_negative_count_raises_valueerror():
    with pytest.raises(ValueError):
        drop(-1, [1])


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_returns_all():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_on_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_on_empty_input():
    assert list(take_nth(5, [])) == []


def test_take_nth_zero_step_raises_valueerror():
    with pytest.raises(ValueError):
        take_nth(0, [1])


# ---------------------------------------------------------------------------
# first / second / nth / last
# ---------------------------------------------------------------------------

def test_first_of_string():
    assert first('ABC') == 'A'


def test_first_of_iterator_consumes_one_item():
    it = iter([5, 6])
    assert first(it) == 5
    assert list(it) == [6]


def test_first_of_dict_is_first_key():
    assert first({'x': 1}) == 'x'


def test_first_empty_raises_stopiteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_of_string():
    assert second('ABC') == 'B'


def test_second_of_list():
    assert second([1, 2, 3]) == 2


def test_second_with_one_item_raises_stopiteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_empty_raises_stopiteration():
    with pytest.raises(StopIteration):
        second([])


def test_nth_string_docstring_example():
    assert nth(1, 'ABC') == 'B'


def test_nth_tuple_index_zero():
    assert nth(0, (7, 8)) == 7


def test_nth_negative_index_on_list():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_on_range_uses_sequence_indexing():
    assert nth(1, range(3)) == 1


def test_nth_on_iterator_uses_islice():
    assert nth(2, iter([1, 2, 3, 4])) == 3


def test_nth_on_generator():
    assert nth(1, (x for x in 'ab')) == 'b'


def test_nth_on_dict_iterates_keys():
    assert nth(1, {'a': 1, 'b': 2}) == 'b'


def test_nth_out_of_range_sequence_raises_indexerror():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_out_of_range_iterator_raises_stopiteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1, 2]))


def test_nth_negative_index_on_iterator_raises_valueerror():
    with pytest.raises(ValueError):
        nth(-1, iter([1]))


def test_last_string_docstring_example():
    assert last('ABC') == 'C'


def test_last_of_list():
    assert last([1, 2, 3]) == 3


def test_last_of_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_of_range():
    assert last(range(5)) == 4


def test_last_of_dict_is_last_key():
    assert last({'a': 1, 'b': 2}) == 'b'


def test_last_empty_list_raises_indexerror():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_indexerror():
    with pytest.raises(IndexError):
        last(iter([]))


# ---------------------------------------------------------------------------
# rest
# ---------------------------------------------------------------------------

def test_rest_drops_first_item():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_rest_of_empty_is_empty():
    assert list(rest([])) == []


# ---------------------------------------------------------------------------
# get and _get
# ---------------------------------------------------------------------------

PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}


def test_get_string_index_docstring_example():
    assert get(1, 'ABC') == 'B'


def test_get_negative_index():
    assert get(-1, 'ABC') == 'C'


def test_get_dict_key():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_dict_key_with_falsy_value_present():
    assert get('x', {'x': 0}, 9) == 0


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_list_of_one_index_returns_one_tuple():
    assert get([1], 'ABC') == ('B',)


def test_get_empty_index_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_list_of_dict_keys():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_list_with_default_for_missing_key():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_list_with_default_for_missing_index():
    assert get([5], 'ABC', 'z') == ('z',)


def test_get_empty_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', None) == ()


def test_get_missing_dict_key_with_default():
    assert get('x', {}, None) is None


def test_get_missing_dict_key_without_default_raises_keyerror():
    with pytest.raises(KeyError):
        get('x', {})


def test_get_out_of_range_index_without_default_raises_indexerror():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_out_of_range_index_with_default():
    assert get(5, 'ABC', 'd') == 'd'


def test_get_list_missing_dict_key_without_default_raises_keyerror():
    with pytest.raises(KeyError):
        get(['Alice', 'Dennis'], PHONEBOOK)


def test_get_non_list_unhashable_index_with_default_returns_default():
    assert get(None, 'ABC', 'd') == 'd'


def test_get_non_list_unhashable_index_without_default_raises_typeerror():
    with pytest.raises(TypeError):
        get(None, 'ABC')


def test_get_tuple_index_on_string_raises_typeerror():
    with pytest.raises(TypeError):
        get((0, 1), 'ABC')


def test_get_tuple_key_on_dict_works():
    assert get(('a', 'b'), {('a', 'b'): 1}) == 1


def test_private_get_returns_value():
    assert _get(1, 'AB', None) == 'B'


def test_private_get_returns_default_for_index_error():
    assert _get(5, 'AB', 'd') == 'd'


def test_private_get_returns_default_for_key_error():
    assert _get('x', {}, 0) == 0


def test_private_get_returns_present_falsy_value():
    assert _get('x', {'x': 0}, 9) == 0


def test_private_get_propagates_typeerror():
    with pytest.raises(TypeError):
        _get(None, 'AB', 'd')


# ---------------------------------------------------------------------------
# concat / concatv / mapcat / cons
# ---------------------------------------------------------------------------

def test_concat_docstring_example():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_iterable():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_sequences():
    assert list(concat(iter([[1], [2]]))) == [1, 2]


def test_concat_with_infinite_inner_sequence():
    assert list(take(4, concat([[1, 2], itertools.count(10)]))) == [1, 2, 10, 11]


def test_concatv_no_arguments_gives_empty():
    assert list(concatv()) == []


def test_concatv_docstring_example():
    assert list(concatv([], ["a"], ["b", "c"])) == ['a', 'b', 'c']


def test_concatv_strings():
    assert list(concatv('ab', 'c')) == ['a', 'b', 'c']


def test_mapcat_docstring_example():
    result = list(mapcat(lambda s: [c.upper() for c in s],
                         [["a", "b"], ["c", "d", "e"]]))
    assert result == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_duplicates_each_item():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_mapcat_empty_input():
    assert list(mapcat(lambda x: x, [])) == []


def test_cons_docstring_example():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_none_onto_empty():
    assert list(cons(None, [])) == [None]


def test_cons_onto_infinite_sequence():
    assert list(take(3, cons(0, itertools.count(1)))) == [0, 1, 2]


# ---------------------------------------------------------------------------
# interpose
# ---------------------------------------------------------------------------

def test_interpose_docstring_example():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_gives_no_separator():
    assert list(interpose(0, [5])) == [5]


def test_interpose_empty_input_raises_stopiteration():
    with pytest.raises(StopIteration):
        interpose('a', [])


def test_interpose_infinite_input_is_lazy():
    result = list(itertools.islice(interpose('x', itertools.count()), 5))
    assert result == [0, 'x', 1, 'x', 2]


# ---------------------------------------------------------------------------
# frequencies
# ---------------------------------------------------------------------------

def test_frequencies_docstring_example():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_input():
    assert frequencies([]) == {}


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_returns_plain_dict():
    assert type(frequencies('a')) is dict


def test_frequencies_unhashable_items_raise_typeerror():
    with pytest.raises(TypeError):
        frequencies([[1]])


# ---------------------------------------------------------------------------
# reduceby
# ---------------------------------------------------------------------------

def _iseven(x):
    return x % 2 == 0


def test_reduceby_sum_without_init():
    assert reduceby(_iseven, operator.add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_product_without_init():
    assert reduceby(_iseven, operator.mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_empty_input_without_init_gives_empty_dict():
    assert reduceby(lambda x: x, operator.add, []) == {}


def test_reduceby_single_item_group_is_item_itself():
    assert reduceby(lambda x: x, operator.add, [7]) == {7: 7}


def test_reduceby_non_callable_key_uses_getter():
    rows = [('a', 1), ('b', 2), ('a', 3)]
    result = reduceby(0, lambda acc, item: (acc[0], acc[1] + item[1]), rows)
    assert result == {'a': ('a', 4), 'b': ('b', 2)}


def test_reduceby_non_callable_init_raises_typeerror():
    # Current behaviour: a non-callable init is called as init() when a new
    # key is first seen, so an int init raises TypeError.
    with pytest.raises(TypeError):
        reduceby(_iseven, operator.add, [1, 2, 3, 4, 5], 0)


def test_reduceby_non_callable_init_on_empty_input_gives_empty_dict():
    assert reduceby(_iseven, operator.add, [], 0) == {}


def test_reduceby_callable_init_is_stored_not_called():
    def factory():
        return 'called'

    result = reduceby(lambda x: 'k', lambda acc, x: (acc, x), [1, 2], init=factory)
    assert result['k'][1] == 2
    assert result['k'][0][1] == 1
    assert result['k'][0][0] is factory


def test_reduceby_callable_init_on_empty_input():
    assert reduceby(lambda x: x, operator.add, [], init=lambda: 0) == {}


def test_reduceby_returns_plain_dict():
    assert type(reduceby(_iseven, operator.add, [1, 2])) is dict


# ---------------------------------------------------------------------------
# iterate
# ---------------------------------------------------------------------------

def test_iterate_counts_up_from_start():
    def inc(x):
        return x + 1

    assert list(itertools.islice(iterate(inc, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(itertools.islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_returns_generator():
    result = iterate(lambda x: x, 0)
    assert iter(result) is result


# ---------------------------------------------------------------------------
# sliding_window
# ---------------------------------------------------------------------------

def test_sliding_window_docstring_example():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_size_three_triples():
    assert list(sliding_window(3, [1, 2, 3])) == [(1, 2, 3)]


def test_sliding_window_longer_than_sequence_gives_empty():
    assert list(sliding_window(3, [1, 2])) == []


def test_sliding_window_empty_input():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_size_zero_gives_empty():
    assert list(sliding_window(0, [1, 2])) == []


def test_sliding_window_negative_size_raises_valueerror():
    with pytest.raises(ValueError):
        sliding_window(-1, [1])


def test_sliding_window_on_string():
    assert list(sliding_window(2, 'abc')) == [('a', 'b'), ('b', 'c')]


def test_sliding_window_mean_docstring_example():
    mean = lambda seq: float(sum(seq)) / len(seq)
    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


def test_sliding_window_infinite_input_is_lazy():
    result = list(itertools.islice(sliding_window(2, itertools.count()), 3))
    assert result == [(0, 1), (1, 2), (2, 3)]


# ---------------------------------------------------------------------------
# partition
# ---------------------------------------------------------------------------

def test_partition_even_split():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_without_pad():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pad_none_fills_tail():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pad_string_fills_tail():
    assert list(partition(3, [1, 2, 3, 4, 5], pad='x')) == [(1, 2, 3), (4, 5, 'x')]


def test_partition_single_incomplete_group_with_pad_none():
    assert list(partition(2, [1, 2, 3], pad=None)) == [(1, 2), (3, None)]


def test_partition_empty_input():
    assert list(partition(2, [])) == []


def test_partition_zero_size_gives_empty():
    assert list(partition(0, [1, 2])) == []


def test_partition_zero_size_with_pad_gives_empty():
    assert list(partition(0, [1, 2], pad=None)) == []


def test_partition_negative_size_gives_empty():
    assert list(partition(-1, [1, 2])) == []


def test_partition_returns_iterator():
    result = partition(2, [1, 2])
    assert iter(result) is result


# ---------------------------------------------------------------------------
# partition_all
# ---------------------------------------------------------------------------

def test_partition_all_even_split():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_tail_from_list():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_three_with_remainder_two():
    assert list(partition_all(3, [1, 2, 3, 4, 5])) == [(1, 2, 3), (4, 5)]


def test_partition_all_single_short_group():
    assert list(partition_all(3, [1])) == [(1,)]


def test_partition_all_exact_single_group():
    assert list(partition_all(3, [1, 2, 3])) == [(1, 2, 3)]


def test_partition_all_empty_input():
    assert list(partition_all(2, [])) == []


def test_partition_all_zero_size_gives_empty():
    assert list(partition_all(0, [1, 2])) == []


def test_partition_all_none_value_is_not_mistaken_for_padding():
    assert list(partition_all(2, [1, None, 3])) == [(1, None), (3,)]


def test_partition_all_range_uses_length_branch():
    assert list(partition_all(2, range(5))) == [(0, 1), (2, 3), (4,)]


def test_partition_all_iterator_remainder_one_uses_search():
    assert list(partition_all(2, iter([1, 2, 3, 4, 5]))) == [(1, 2), (3, 4), (5,)]


def test_partition_all_iterator_remainder_two_uses_search():
    assert list(partition_all(4, iter([1, 2, 3, 4, 5, 6]))) == [(1, 2, 3, 4), (5, 6)]


def test_partition_all_iterator_remainder_three_uses_search():
    assert list(partition_all(4, iter([1, 2, 3, 4, 5, 6, 7]))) == [(1, 2, 3, 4), (5, 6, 7)]


def test_partition_all_iterator_exact_multiple():
    assert list(partition_all(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


# ---------------------------------------------------------------------------
# count
# ---------------------------------------------------------------------------

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_string():
    assert count('abc') == 3


def test_count_dict_uses_len():
    assert count({'a': 1}) == 1


def test_count_range_uses_len():
    assert count(range(7)) == 7


def test_count_iterator_counts_by_consuming():
    assert count(iter([1, 2])) == 2


def test_count_empty_generator():
    assert count(x for x in []) == 0


def test_count_empty_tuple():
    assert count(()) == 0


# ---------------------------------------------------------------------------
# pluck
# ---------------------------------------------------------------------------

def test_pluck_dict_key_docstring_example():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indices_docstring_example():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_element_index_list_gives_one_tuple():
    assert list(pluck([0], [[1, 2]])) == [(1,)]


def test_pluck_empty_index_list_gives_empty_tuples():
    assert list(pluck([], [[1]])) == [()]


def test_pluck_empty_input():
    assert list(pluck(1, [])) == []


def test_pluck_with_default_for_missing_key():
    assert list(pluck('a', [{'a': 1}, {}], default=None)) == [1, None]


def test_pluck_scalar_index_with_default():
    assert list(pluck('x', [{'a': 1}], default=0)) == [0]


def test_pluck_list_index_with_default_for_missing_index():
    assert list(pluck([0, 9], [[1]], default=-1)) == [(1, -1)]


def test_pluck_scalar_index_out_of_range_with_default():
    assert list(pluck(5, [[1]], default='d')) == ['d']


def test_pluck_missing_key_without_default_raises_on_consumption():
    with pytest.raises(KeyError):
        list(pluck('x', [{}]))


# ---------------------------------------------------------------------------
# getter
# ---------------------------------------------------------------------------

def test_getter_scalar_index():
    assert getter(0)([9, 8]) == 9


def test_getter_scalar_string_key():
    assert getter('k')({'k': 3}) == 3


def test_getter_single_item_list_returns_tuple():
    assert getter(['a'])({'a': 1, 'b': 2}) == (1,)


def test_getter_multi_item_list_returns_tuple():
    assert getter(['a', 'b'])({'a': 1, 'b': 2}) == (1, 2)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])('anything') == ()


def test_getter_single_index_list_on_list():
    assert getter([0])([7]) == (7,)


def test_getter_missing_key_raises_keyerror():
    with pytest.raises(KeyError):
        getter(['a'])({})


def test_getter_out_of_range_raises_indexerror():
    with pytest.raises(IndexError):
        getter(2)([1])


# ---------------------------------------------------------------------------
# join
# NOTE: this module's join wraps the left key in groupby, which applies
# getter() again. Non-empty left sequences of plain items therefore raise
# TypeError, and only items that accept an arbitrary key (like _Keyed) match.
# ---------------------------------------------------------------------------

_LEFT = [_Keyed('k1', 'L1'), _Keyed('k2', 'L2')]
_RIGHT = [_Keyed('k1', 'R1'), _Keyed('k3', 'R3')]


def test_join_inner_keeps_only_matches():
    result = list(join(0, _LEFT, 0, _RIGHT))
    assert _labels(result) == [('L1', 'R1')]


def test_join_right_default_keeps_unmatched_right_items():
    result = list(join(0, _LEFT, 0, _RIGHT, left_default='LD'))
    assert _labels(result) == [('L1', 'R1'), ('LD', 'R3')]


def test_join_right_default_only_keeps_unmatched_left_items():
    result = list(join(0, _LEFT, 0, _RIGHT, right_default='RD'))
    assert _labels(result) == [('L1', 'R1'), ('L2', 'RD')]


def test_join_full_outer_duplicates_matched_left_rows():
    # Current behaviour: the full join marks only None as seen, so matched
    # left keys are emitted a second time paired with right_default.
    result = list(join(0, _LEFT, 0, _RIGHT, left_default='LD', right_default='RD'))
    assert _labels(result) == [
        ('L1', 'R1'),
        ('LD', 'R3'),
        ('L1', 'RD'),
        ('L2', 'RD'),
    ]


def test_join_duplicate_left_keys_multiply_matches():
    left = [_Keyed('k1', 'L1'), _Keyed('k1', 'L1b')]
    result = list(join(0, left, 0, [_Keyed('k1', 'R1')]))
    assert _labels(result) == [('L1', 'R1'), ('L1b', 'R1')]


def test_join_callable_rightkey_is_used_directly():
    result = list(join(0, _LEFT, lambda r: r.key, _RIGHT))
    assert _labels(result) == [('L1', 'R1')]


def test_join_empty_left_inner_yields_nothing():
    assert list(join(0, [], 0, [('a', 1)])) == []


def test_join_empty_left_right_join_pads_left():
    assert list(join(0, [], 0, [('a', 1)], left_default=None)) == [(None, ('a', 1))]


def test_join_empty_left_full_join_pads_left():
    result = list(join(0, [], 0, [('a', 1)], left_default=None, right_default=None))
    assert result == [(None, ('a', 1))]


def test_join_empty_left_left_join_yields_nothing():
    assert list(join(0, [], 0, [('a', 1)], right_default=None)) == []


def test_join_empty_both_sides():
    assert list(join(0, [], 0, [])) == []


def test_join_nonempty_plain_left_items_raise_typeerror():
    with pytest.raises(TypeError):
        list(join(0, [('a', 1)], 0, [('a', 2)]))


# ---------------------------------------------------------------------------
# diff
# NOTE: this module's diff applies `key` only when it is None, and calls
# map(None, ...) otherwise. The tests pin the current behaviour.
# ---------------------------------------------------------------------------

def test_diff_without_key_raises_typeerror():
    with pytest.raises(TypeError):
        list(diff([1, 2, 3], [1, 2, 10, 100]))


def test_diff_with_default_and_no_key_raises_typeerror():
    with pytest.raises(TypeError):
        list(diff([1, 2, 3], [1, 2, 10, 100], default=None))


def test_diff_empty_sequences_without_key_gives_empty():
    assert list(diff([], [])) == []


def test_diff_with_identity_key_yields_unequal_positions():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], key=lambda x: x)) == [(3, 10)]


def test_diff_with_key_compares_raw_items_not_keys():
    # Current behaviour: key is not applied, so 'apples' != 'Apples'.
    result = list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
    assert result == [('apples', 'Apples'), ('bananas', 'Oranges')]


def test_diff_with_default_and_key_pads_shorter_sequence():
    result = list(diff([1, 2, 3], [1, 2, 10, 100], key=lambda x: x, default=None))
    assert result == [(3, 10), (None, 100)]


def test_diff_three_sequences_with_key():
    result = list(diff([1, 2], [1, 3], [1, 4], key=lambda x: x))
    assert result == [(2, 3, 4)]


def test_diff_single_list_argument_is_unpacked_into_sequences():
    assert list(diff([[1, 2], [1, 3]], key=lambda x: x)) == [(2, 3)]


def test_diff_single_non_list_argument_raises_typeerror():
    with pytest.raises(TypeError):
        list(diff((1, 2)))


def test_diff_no_arguments_raises_typeerror():
    with pytest.raises(TypeError):
        list(diff())


def test_diff_single_list_of_scalars_raises_typeerror():
    with pytest.raises(TypeError):
        list(diff([1, 2]))


# ---------------------------------------------------------------------------
# topk
# ---------------------------------------------------------------------------

def test_topk_docstring_example():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function_docstring_example():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_zero_gives_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_k_larger_than_length_returns_all_sorted_descending():
    assert topk(10, [3, 1]) == (3, 1)


def test_topk_one_uses_max_path():
    assert topk(1, [1, 5, 3]) == (5,)


def test_topk_one_on_empty_input():
    assert topk(1, []) == ()


def test_topk_empty_input():
    assert topk(2, []) == ()


def test_topk_generator_input():
    assert topk(2, (x for x in [1, 5, 3])) == (5, 3)


def test_topk_string_key_uses_getter():
    assert topk(1, [{'a': 1}, {'a': 3}], key='a') == ({'a': 3},)


def test_topk_list_key_uses_getter():
    assert topk(1, [[1, 2], [3, 4]], key=[1]) == ([3, 4],)


def test_topk_callable_key_reverses_order():
    assert topk(2, [1, 5, 3], key=lambda x: -x) == (1, 3)


# ---------------------------------------------------------------------------
# peek / peekn
# ---------------------------------------------------------------------------

def test_peek_returns_first_and_equivalent_sequence():
    first_item, seq = peek([0, 1, 2, 3, 4])
    assert first_item == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peek_on_string():
    first_item, seq = peek('ab')
    assert first_item == 'a'
    assert list(seq) == ['a', 'b']


def test_peek_on_iterator():
    first_item, seq = peek(iter([9]))
    assert first_item == 9
    assert list(seq) == [9]


def test_peek_empty_raises_stopiteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_docstring_example():
    first_two, seq = peekn(2, [0, 1, 2, 3, 4])
    assert first_two == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_gives_empty_tuple():
    peeked, seq = peekn(0, [1, 2])
    assert peeked == ()
    assert list(seq) == [1, 2]


def test_peekn_more_than_length_gives_all_items():
    peeked, seq = peekn(10, [1, 2])
    assert peeked == (1, 2)
    assert list(seq) == [1, 2]


def test_peekn_on_iterator():
    peeked, seq = peekn(2, iter([1]))
    assert peeked == (1,)
    assert list(seq) == [1]


def test_peekn_negative_raises_valueerror():
    with pytest.raises(ValueError):
        peekn(-1, [1])


# ---------------------------------------------------------------------------
# random_sample
# ---------------------------------------------------------------------------

def test_random_sample_keeps_values_below_probability():
    result = random_sample(0.5, ['a', 'b', 'c'],
                           random_state=_Scripted([0.1, 0.6, 0.4]))
    assert list(result) == ['a', 'c']


def test_random_sample_boundary_equal_to_probability_is_dropped():
    result = random_sample(0.5, ['a'], random_state=_Scripted([0.5]))
    assert list(result) == []


def test_random_sample_probability_one_keeps_all():
    result = random_sample(1.0, [1, 2], random_state=_Scripted([0.0, 0.999]))
    assert list(result) == [1, 2]


def test_random_sample_probability_zero_keeps_none():
    result = random_sample(0.0, [1, 2], random_state=_Scripted([0.0, 0.5]))
    assert list(result) == []


def test_random_sample_empty_input():
    assert list(random_sample(0.5, [], random_state=_Scripted([]))) == []


def test_random_sample_integer_seed_is_deterministic():
    first_run = list(random_sample(0.1, range(100), random_state=2016))
    second_run = list(random_sample(0.1, range(100), random_state=2016))
    assert first_run == second_run


def test_random_sample_integer_seed_matches_random_object_with_same_seed():
    from_seed = list(random_sample(0.1, range(100), random_state=2016))
    from_object = list(random_sample(0.1, range(100), random_state=Random(2016)))
    assert from_seed == from_object


def test_random_sample_without_state_probability_one_keeps_all():
    assert list(random_sample(1.0, [1, 2, 3])) == [1, 2, 3]


def test_random_sample_without_state_probability_zero_keeps_none():
    assert list(random_sample(0.0, [1, 2, 3])) == []


def test_random_sample_returns_filter_iterator():
    result = random_sample(0.5, [1], random_state=_Scripted([0.1]))
    assert iter(result) is result

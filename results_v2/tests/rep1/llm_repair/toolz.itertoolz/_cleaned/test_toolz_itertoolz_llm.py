import collections
import itertools
from functools import partial
from operator import add, mul
from random import Random

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    _get,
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


def _iseven(x):
    return x % 2 == 0


def _identity(x):
    return x


class _Sized:
    def __len__(self):
        return 42

    def __iter__(self):
        raise AssertionError("count must not iterate a sized object")


class _KeyErrorOnSlice:
    def __getitem__(self, key):
        raise KeyError(key)

    def __iter__(self):
        return iter([1, 2, 3])


class _FakeRandom:
    def __init__(self, values):
        self._values = iter(values)
        self.calls = 0

    def random(self):
        self.calls += 1
        return next(self._values)


PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}


# ---------------------------------------------------------------- module

def test_all_lists_exact_public_names():
    assert toolz.itertoolz.__all__ == (
        'remove', 'accumulate', 'groupby', 'merge_sorted', 'interleave',
        'unique', 'isiterable', 'isdistinct', 'take', 'drop', 'take_nth',
        'first', 'second', 'nth', 'last', 'get', 'concat', 'concatv',
        'mapcat', 'cons', 'interpose', 'frequencies', 'reduceby', 'iterate',
        'sliding_window', 'partition', 'partition_all', 'count', 'pluck',
        'join', 'tail', 'diff', 'topk', 'peek', 'peekn', 'random_sample',
    )


def test_all_names_are_defined_and_callable():
    for name in toolz.itertoolz.__all__:
        assert callable(getattr(toolz.itertoolz, name))


def test_no_pad_sentinel_value():
    assert no_pad == '__no__pad__'


# ---------------------------------------------------------------- remove

def test_remove_drops_items_where_predicate_true():
    assert list(remove(_iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_gives_empty():
    assert list(remove(bool, [])) == []


def test_remove_uses_truthiness_of_predicate_result():
    assert list(remove(bool, [0, 1, '', 'a', None, [], [0]])) == [0, '', None, []]


def test_remove_returns_lazy_iterator():
    it = remove(bool, [1, 0])
    assert iter(it) is it
    assert next(it) == 0


# ---------------------------------------------------------------- accumulate

def test_accumulate_add_without_initial():
    assert list(accumulate(add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_without_initial():
    assert list(accumulate(mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_prepends_initial_value():
    assert list(accumulate(add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_with_initial_yields_only_initial():
    assert list(accumulate(add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(add, [])) == []


def test_accumulate_single_element_without_initial():
    assert list(accumulate(add, [7])) == [7]


def test_accumulate_none_initial_is_used_as_a_value():
    result = list(accumulate(lambda a, b: f"{a}{b}", ["a", "b"], None))
    assert result == [None, "Nonea", "Noneab"]


def test_accumulate_calls_binop_lazily():
    calls = []

    def binop(a, b):
        calls.append((a, b))
        return a + b

    it = accumulate(binop, [1, 2, 3])
    assert calls == []
    assert next(it) == 1
    assert calls == []
    assert next(it) == 3
    assert calls == [(1, 2)]


def test_accumulate_accepts_plain_iterator():
    assert list(accumulate(add, iter([1, 2]))) == [1, 3]


# ---------------------------------------------------------------- groupby

def test_groupby_callable_key_len():
    names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
    assert groupby(len, names) == {
        3: ['Bob', 'Dan'],
        5: ['Alice', 'Edith', 'Frank'],
        7: ['Charlie'],
    }


def test_groupby_predicate_key():
    assert groupby(_iseven, [1, 2, 3, 4, 5, 6, 7, 8]) == {
        False: [1, 3, 5, 7],
        True: [2, 4, 6, 8],
    }


def test_groupby_string_key_indexes_dict_members():
    people = [{'name': 'Alice', 'gender': 'F'},
              {'name': 'Bob', 'gender': 'M'},
              {'name': 'Charlie', 'gender': 'M'}]
    assert groupby('gender', people) == {
        'F': [{'name': 'Alice', 'gender': 'F'}],
        'M': [{'name': 'Bob', 'gender': 'M'}, {'name': 'Charlie', 'gender': 'M'}],
    }


def test_groupby_integer_key_indexes_sequence():
    assert groupby(0, [[1, 2], [3, 4], [1, 9]]) == {
        1: [[1, 2], [1, 9]],
        3: [[3, 4]],
    }


def test_groupby_single_item_list_key_gives_tuple_keys():
    assert groupby([0], [[1], [1], [2]]) == {(1,): [[1], [1]], (2,): [[2]]}


def test_groupby_multi_item_list_key_gives_tuple_keys():
    data = [[1, 2, 3], [1, 2, 4], [2, 2, 0]]
    assert groupby([0, 1], data) == {(1, 2): [[1, 2, 3], [1, 2, 4]], (2, 2): [[2, 2, 0]]}


def test_groupby_empty_list_key_groups_everything_under_empty_tuple():
    assert groupby([], [1, 2]) == {(): [1, 2]}


def test_groupby_empty_sequence_gives_empty_dict():
    result = groupby(len, [])
    assert result == {}
    assert type(result) is dict


def test_groupby_returns_plain_dict_with_ordered_groups():
    result = groupby(_iseven, [4, 1, 2])
    assert type(result) is dict
    assert result[True] == [4, 2]
    assert result[False] == [1]


# ---------------------------------------------------------------- merge_sorted

def test_merge_sorted_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_returned_unchanged():
    assert list(merge_sorted([3, 1, 2])) == [3, 1, 2]


def test_merge_sorted_single_sequence_ignores_key():
    assert list(merge_sorted([3, 1, 2], key=lambda x: -x)) == [3, 1, 2]


def test_merge_sorted_two_sequences():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_sequences_of_strings():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_three_sequences():
    assert list(merge_sorted([1, 4, 7], [2, 5, 8], [3, 6, 9])) == list(range(1, 10))


def test_merge_sorted_four_sequences_recurses():
    assert list(merge_sorted([1], [3], [2], [4])) == [1, 2, 3, 4]


def test_merge_sorted_unequal_lengths():
    assert list(merge_sorted([1, 2, 3, 10], [4, 5])) == [1, 2, 3, 4, 5, 10]


def test_merge_sorted_empty_first_sequence():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_empty_second_sequence():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_both_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_second_exhausts_early_then_first_tail_emitted():
    assert list(merge_sorted([1, 5], [2])) == [1, 2, 5]


def test_merge_sorted_remaining_first_sequence_items_emitted_after_break():
    assert list(merge_sorted([1, 5, 9, 10], [2])) == [1, 2, 5, 9, 10]


def test_merge_sorted_first_sequence_tail_after_second_exhausted():
    assert list(merge_sorted([1], [2, 3, 4])) == [1, 2, 3, 4]


def test_merge_sorted_is_lazy_over_infinite_inputs():
    result = merge_sorted(itertools.count(0, 2), itertools.count(1, 2))
    assert list(itertools.islice(result, 5)) == [0, 1, 2, 3, 4]


def test_merge_sorted_key_docstring_example():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_key_ties_prefer_left_sequence():
    result = merge_sorted([(1, 'a')], [(1, 'b')], key=lambda x: x[0])
    assert list(result) == [(1, 'a'), (1, 'b')]


def test_merge_sorted_key_sorts_by_key():
    assert list(merge_sorted([1, 5, 9], [2, 3], key=lambda x: x)) == [1, 2, 3, 5, 9]


def test_merge_sorted_key_three_sequences():
    result = merge_sorted([1, 7], [2, 8], [3, 9], key=lambda x: x)
    assert list(result) == [1, 2, 3, 7, 8, 9]


def test_merge_sorted_key_empty_first_sequence():
    assert list(merge_sorted([], [1], key=abs)) == [1]


def test_merge_sorted_key_empty_second_sequence():
    assert list(merge_sorted([1], [], key=abs)) == [1]


def test_merge_sorted_key_both_empty():
    assert list(merge_sorted([], [], key=abs)) == []


def test_merge_sorted_explicit_none_key_uses_plain_comparison():
    assert list(merge_sorted([1, 3], [2], key=None)) == [1, 2, 3]


# ---------------------------------------------------------------- interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_tuple_of_strings_unequal_lengths():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_no_sequences_is_empty():
    assert list(interleave([])) == []


def test_interleave_empty_first_sequence():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_both_empty():
    assert list(interleave([[], []])) == []


def test_interleave_first_shorter_then_remaining_second_emitted():
    assert list(interleave([[1], [2, 3, 4]])) == [1, 2, 3, 4]


def test_interleave_single_sequence_passthrough():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_generators_of_unequal_length():
    seqs = [(x for x in [1, 2]), (y for y in [3])]
    assert list(interleave(seqs)) == [1, 3, 2]


def test_interleave_three_sequences():
    assert list(interleave([[1, 4], [2, 5], [3, 6]])) == [1, 2, 3, 4, 5, 6]


def test_interleave_infinite_sequences_are_lazy():
    result = interleave([itertools.count(0), itertools.count(100)])
    assert list(itertools.islice(result, 6)) == [0, 100, 1, 101, 2, 102]


# ---------------------------------------------------------------- unique

def test_unique_tuple_without_duplicates():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_removes_repeats_keeping_first():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_preserves_first_occurrence_order():
    assert list(unique('banana')) == ['b', 'a', 'n']


def test_unique_empty_input():
    assert list(unique([])) == []


def test_unique_with_key_keeps_first_per_key():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_explicit_none_key_is_identity():
    assert list(unique([1, 1, 2], key=None)) == [1, 2]


def test_unique_keeps_none_as_a_value():
    assert list(unique([None, None, 1])) == [None, 1]


def test_unique_unhashable_item_raises_type_error():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_unhashable_key_value_raises_type_error():
    with pytest.raises(TypeError):
        list(unique([1, 2], key=lambda x: [x]))


def test_unique_is_lazy_iterator():
    it = unique(iter([1, 1]))
    assert iter(it) is it
    assert next(it) == 1


# ---------------------------------------------------------------- isiterable

def test_isiterable_list_is_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_true():
    assert isiterable('abc') is True


def test_isiterable_int_is_false():
    assert isiterable(5) is False


def test_isiterable_none_is_false():
    assert isiterable(None) is False


def test_isiterable_generator_and_dict_are_true():
    assert isiterable(x for x in []) is True
    assert isiterable({}) is True


def test_isiterable_plain_object_is_false():
    assert isiterable(object()) is False


# ---------------------------------------------------------------- isdistinct

def test_isdistinct_list_all_distinct():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_list_with_duplicate():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_duplicate_letter():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_distinct():
    assert isdistinct("World") is True


def test_isdistinct_empty_sequence_is_true():
    assert isdistinct([]) is True


def test_isdistinct_empty_iterator_is_true():
    assert isdistinct(iter([])) is True


def test_isdistinct_iterator_with_duplicate_is_false():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_iterator_all_distinct_is_true():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_generator_with_duplicate_is_false():
    assert isdistinct(x for x in [1, 1]) is False


def test_isdistinct_set_input_uses_length_comparison():
    assert isdistinct({1, 2}) is True


def test_isdistinct_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct(5)


def test_isdistinct_unhashable_sequence_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct([[1], [2]])


def test_isdistinct_unhashable_iterator_item_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct(iter([[1], [1]]))


# ---------------------------------------------------------------- take

def test_take_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_gives_empty():
    assert list(take(0, [1, 2])) == []


def test_take_more_than_available_gives_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_accepts_iterator():
    assert list(take(2, iter([1, 2, 3]))) == [1, 2]


def test_take_negative_raises_value_error():
    with pytest.raises(ValueError):
        take(-1, [1])


# ---------------------------------------------------------------- drop

def test_drop_skips_first_n_items():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_gives_empty():
    assert list(drop(5, [1, 2])) == []


def test_drop_negative_raises_value_error():
    with pytest.raises(ValueError):
        drop(-1, [1])


def test_rest_is_partial_of_drop_one():
    assert isinstance(rest, partial)
    assert rest.func is drop
    assert rest.args == (1,)
    assert list(rest([1, 2, 3])) == [2, 3]


# ---------------------------------------------------------------- take_nth

def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_everything():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_every_third_of_range():
    assert list(take_nth(3, range(7))) == [0, 3, 6]


def test_take_nth_empty_input():
    assert list(take_nth(5, [])) == []


def test_take_nth_zero_step_raises_value_error():
    with pytest.raises(ValueError):
        take_nth(0, [1])


# ---------------------------------------------------------------- first / second

def test_first_of_string():
    assert first('ABC') == 'A'


def test_first_single_element():
    assert first([5]) == 5


def test_first_of_iterator():
    assert first(iter([9, 8])) == 9


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_of_string():
    assert second('ABC') == 'B'


def test_second_of_two_element_list():
    assert second([1, 2]) == 2


def test_second_of_iterator_consumes_two_items():
    it = iter([1, 2, 3])
    assert second(it) == 2
    assert next(it) == 3


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([])


# ---------------------------------------------------------------- nth

def test_nth_string_index():
    assert nth(1, 'ABC') == 'B'


def test_nth_zero_index_of_list():
    assert nth(0, [1, 2]) == 1


def test_nth_negative_index_of_list():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_range_uses_sequence_indexing():
    assert nth(2, range(5)) == 2


def test_nth_tuple_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, (1, 2))


def test_nth_iterator_uses_islice():
    assert nth(1, iter([1, 2])) == 2


def test_nth_generator_uses_islice():
    assert nth(1, (x for x in 'abc')) == 'b'


def test_nth_dict_uses_iteration_order():
    assert nth(0, {'a': 1}) == 'a'


def test_nth_set_single_element():
    assert nth(0, {5}) == 5


def test_nth_iterator_past_end_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1, 2]))


def test_nth_negative_index_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        nth(-1, iter([1]))


# ---------------------------------------------------------------- last

def test_last_of_string():
    assert last('ABC') == 'C'


def test_last_of_list():
    assert last([1, 2, 3]) == 3


def test_last_of_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_of_generator():
    assert last(x for x in range(4)) == 3


def test_last_of_range():
    assert last(range(4)) == 3


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


# ---------------------------------------------------------------- _get

def test_private_get_returns_item():
    assert _get(0, 'ab', None) == 'a'


def test_private_get_index_error_returns_default():
    assert _get(5, 'ab', 'd') == 'd'


def test_private_get_key_error_returns_default():
    assert _get('k', {}, 1) == 1


def test_private_get_present_key_ignores_default():
    assert _get('k', {'k': 2}, 1) == 2


def test_private_get_type_error_propagates():
    with pytest.raises(TypeError):
        _get('k', [1], 'd')


# ---------------------------------------------------------------- get

def test_get_string_index():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indexes_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_dict_key():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_list_of_dict_keys_returns_tuple():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_single_item_list_returns_one_tuple():
    assert get(['Alice'], PHONEBOOK) == ('555-1234',)


def test_get_list_with_missing_key_uses_default_per_item():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_missing_dict_key_with_default_none():
    assert get('Dennis', PHONEBOOK, None) is None


def test_get_missing_dict_key_with_default_value():
    assert get('Dennis', PHONEBOOK, 'x') == 'x'


def test_get_missing_dict_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('Zed', PHONEBOOK)


def test_get_out_of_range_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get(9, 'ABC')


def test_get_out_of_range_with_default_returns_default():
    assert get(9, 'ABC', '?') == '?'


def test_get_empty_list_index_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_empty_list_index_with_default_returns_empty_tuple():
    assert get([], 'ABC', '?') == ()


def test_get_three_indexes_on_string():
    assert get([0, 1, 2], 'ABC') == ('A', 'B', 'C')


def test_get_list_index_out_of_range_without_default_raises():
    with pytest.raises(IndexError):
        get([1, 9], 'ABC')


def test_get_list_index_out_of_range_with_default_uses_default():
    assert get([1, 9], 'ABC', '?') == ('B', '?')


def test_get_single_index_list_with_default():
    assert get([1], 'ABC', '?') == ('B',)


def test_get_non_integer_index_on_list_without_default_raises_type_error():
    with pytest.raises(TypeError):
        get('a', [1, 2])


def test_get_non_integer_index_on_list_with_default_returns_default():
    assert get('a', [1, 2], 'dflt') == 'dflt'


def test_get_index_error_on_empty_list_with_default_none():
    assert get(0, [], None) is None


def test_get_index_error_on_empty_list_without_default_raises():
    with pytest.raises(IndexError):
        get(0, [])


# ---------------------------------------------------------------- getter

def test_getter_string_key():
    assert getter('a')({'a': 1}) == 1


def test_getter_integer_index():
    assert getter(0)([9, 8]) == 9


def test_getter_single_item_list_returns_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_multi_item_list_returns_tuple():
    assert getter(['a', 'b'])({'a': 1, 'b': 2}) == (1, 2)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])({'a': 1}) == ()


def test_getter_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        getter(['a'])({})


def test_getter_slice_of_string_index_one():
    assert getter(1)('ab') == 'b'


# ---------------------------------------------------------------- tail

def test_tail_list_returns_list_slice():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_zero_returns_whole_list_quirk():
    assert tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_larger_than_length_returns_whole_list():
    assert tail(10, [1, 2]) == [1, 2]


def test_tail_tuple_returns_tuple_slice():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_string_returns_string_slice():
    assert tail(2, 'abc') == 'bc'


def test_tail_iterator_uses_deque():
    assert tail(2, iter([1, 2, 3])) == (2, 3)


def test_tail_deque_uses_deque_fallback():
    assert tail(2, collections.deque([1, 2, 3])) == (2, 3)


def test_tail_iterator_larger_than_length():
    assert tail(3, iter([1])) == (1,)


def test_tail_zero_on_iterator_gives_empty_tuple():
    assert tail(0, iter([1, 2])) == ()


def test_tail_key_error_on_slice_falls_back_to_deque():
    assert tail(2, _KeyErrorOnSlice()) == (2, 3)


def test_tail_negative_on_list_slices_from_front():
    assert tail(-1, [1, 2, 3]) == [2, 3]


def test_tail_negative_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        tail(-1, iter([1, 2, 3]))


def test_tail_empty_list():
    assert tail(1, []) == []


# ---------------------------------------------------------------- concat / concatv

def test_concat_nested_lists():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_no_sequences_is_empty():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_sequences():
    assert list(concat(x for x in [[1], [2]])) == [1, 2]


def test_concat_strings_yields_characters():
    assert list(concat(['ab', 'cd'])) == list('abcd')


def test_concat_first_infinite_sequence_blocks_rest_only_as_lazy():
    result = concat([itertools.count(0)])
    assert list(itertools.islice(result, 3)) == [0, 1, 2]


def test_concatv_variadic_example():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_is_empty():
    assert list(concatv()) == []


def test_concatv_tuples():
    assert list(concatv((1,), (2,))) == [1, 2]


# ---------------------------------------------------------------- mapcat

def test_mapcat_upper_case_characters():
    result = mapcat(lambda s: [c.upper() for c in s], [['a', 'b'], ['c', 'd', 'e']])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_duplicates_each_item():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_mapcat_empty_input():
    assert list(mapcat(lambda x: x, [])) == []


# ---------------------------------------------------------------- cons

def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty_sequence():
    assert list(cons(0, [])) == [0]


def test_cons_onto_infinite_sequence_is_lazy():
    assert list(itertools.islice(cons('x', itertools.count()), 3)) == ['x', 0, 1]


# ---------------------------------------------------------------- interpose

def test_interpose_inserts_between_elements():
    assert list(interpose('a', [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_gets_no_separator():
    assert list(interpose(0, [5])) == [5]


def test_interpose_none_separator():
    assert list(interpose(None, 'ab')) == ['a', None, 'b']


def test_interpose_empty_sequence_raises_stop_iteration_eagerly():
    with pytest.raises(StopIteration):
        interpose('a', [])


def test_interpose_infinite_sequence_is_lazy():
    result = interpose('-', itertools.count())
    assert list(itertools.islice(result, 5)) == [0, '-', 1, '-', 2]


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_strings():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2,
    }


def test_frequencies_empty_gives_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_returns_plain_dict():
    assert type(frequencies([1, 1])) is dict


def test_frequencies_unhashable_item_raises_type_error():
    with pytest.raises(TypeError):
        frequencies([[1]])


# ---------------------------------------------------------------- reduceby

def test_reduceby_sum_by_predicate():
    assert reduceby(_iseven, add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_product_by_predicate():
    assert reduceby(_iseven, mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_with_constant_init_and_string_key():
    projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},
                {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
                {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
                {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_creates_fresh_value_per_key():
    result = reduceby(lambda x: x % 2, lambda acc, x: acc + [x], [1, 2, 3], list)
    assert result == {1: [1, 3], 0: [2]}


def test_reduceby_set_init_docstring_example():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(_iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_without_init_uses_first_item_per_key():
    assert reduceby(_iseven, add, [1, 2, 3]) == {False: 4, True: 2}


def test_reduceby_single_item_without_init():
    assert reduceby(_identity, add, [5]) == {5: 5}


def test_reduceby_empty_sequence_gives_empty_dict():
    assert reduceby(len, add, [], 0) == {}


def test_reduceby_integer_key_index():
    result = reduceby(0, lambda acc, x: acc + x[1], [('a', 1), ('a', 2), ('b', 5)], 0)
    assert result == {'a': 3, 'b': 5}


def test_reduceby_none_init_is_a_value_not_absence():
    result = reduceby(lambda x: x % 2, lambda a, x: (a or 0) + x, [1, 2, 3], None)
    assert result == {1: 4, 0: 2}


def test_reduceby_string_init_constant():
    assert reduceby(len, lambda a, x: a + x, ['a', 'bb', 'c'], '') == {1: 'ac', 2: 'bb'}


def test_reduceby_returns_plain_dict():
    assert type(reduceby(_iseven, add, [1, 2])) is dict


# ---------------------------------------------------------------- iterate

def test_iterate_increment_sequence():
    assert list(itertools.islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(itertools.islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_calls_function_lazily():
    calls = []

    def f(x):
        calls.append(x)
        return x + 1

    it = iterate(f, 0)
    assert calls == []
    assert next(it) == 0
    assert calls == []
    assert next(it) == 1
    assert calls == [0]


# ---------------------------------------------------------------- sliding_window

def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_triples():
    assert list(sliding_window(3, [1, 2, 3, 4])) == [(1, 2, 3), (2, 3, 4)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_larger_than_sequence_gives_nothing():
    assert list(sliding_window(4, [1, 2])) == []


def test_sliding_window_empty_sequence():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_size_zero_gives_nothing():
    assert list(sliding_window(0, [1, 2])) == []


def test_sliding_window_string_input():
    assert list(sliding_window(2, 'abc')) == [('a', 'b'), ('b', 'c')]


def test_sliding_window_negative_size_raises_value_error():
    with pytest.raises(ValueError):
        sliding_window(-1, [1])


# ---------------------------------------------------------------- partition

def test_partition_even_split():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_final_tuple():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_final_tuple_with_none():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pad_with_exact_multiple_adds_nothing():
    assert list(partition(2, [1, 2, 3, 4], pad=None)) == [(1, 2), (3, 4)]


def test_partition_custom_pad_value():
    assert list(partition(2, [1, 2, 3], pad='x')) == [(1, 2), (3, 'x')]


def test_partition_three_sized_chunks():
    assert list(partition(3, [1, 2, 3, 4, 5, 6])) == [(1, 2, 3), (4, 5, 6)]


def test_partition_size_larger_than_sequence_gives_nothing():
    assert list(partition(5, [1, 2])) == []


def test_partition_padded_larger_than_sequence_gives_one_tuple():
    assert list(partition(5, [1, 2], pad=0)) == [(1, 2, 0, 0, 0)]


def test_partition_empty_sequence():
    assert list(partition(2, [])) == []


def test_partition_size_zero_gives_nothing():
    assert list(partition(0, [1, 2])) == []


def test_partition_accepts_generator():
    assert list(partition(2, (x for x in [1, 2, 3, 4]))) == [(1, 2), (3, 4)]


# ---------------------------------------------------------------- partition_all

def test_partition_all_even_split():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_three_with_remainder_two():
    assert list(partition_all(3, [1, 2, 3, 4, 5])) == [(1, 2, 3), (4, 5)]


def test_partition_all_size_one():
    assert list(partition_all(1, [1, 2])) == [(1,), (2,)]


def test_partition_all_empty_sequence():
    assert list(partition_all(2, [])) == []


def test_partition_all_single_short_tuple():
    assert list(partition_all(2, [1, 2])) == [(1, 2)]


def test_partition_all_list_remainder_one():
    assert list(partition_all(2, [1, 2, 3])) == [(1, 2), (3,)]


def test_partition_all_list_length_seven_size_three():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7])) == [(1, 2, 3), (4, 5, 6), (7,)]


def test_partition_all_generator_remainder_uses_binary_search():
    assert list(partition_all(2, (x for x in [1, 2, 3]))) == [(1, 2), (3,)]


def test_partition_all_generator_remainder_of_two_in_size_three():
    assert list(partition_all(3, (x for x in [1, 2, 3, 4, 5]))) == [(1, 2, 3), (4, 5)]


def test_partition_all_generator_single_item_remainder():
    assert list(partition_all(3, (x for x in [1]))) == [(1,)]


def test_partition_all_generator_exact_multiple():
    assert list(partition_all(2, (x for x in [1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_generator_single_item_in_size_two():
    assert list(partition_all(2, (x for x in [1]))) == [(1,)]


def test_partition_all_generator_size_four_remainder_one():
    assert list(partition_all(4, (x for x in [1, 2, 3, 4, 5]))) == [(1, 2, 3, 4), (5,)]


# ---------------------------------------------------------------- count

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_empty_string():
    assert count('') == 0


def test_count_iterator_uses_iteration():
    assert count(iter([1, 2])) == 2


def test_count_generator():
    assert count(x for x in range(4)) == 4


def test_count_range():
    assert count(range(5)) == 5


def test_count_prefers_len_over_iteration():
    assert count(_Sized()) == 42


# ---------------------------------------------------------------- pluck

def test_pluck_string_key_over_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_list_of_indexes_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_integer_index():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_item_list_returns_one_tuples():
    assert list(pluck(['a'], [{'a': 1}])) == [(1,)]


def test_pluck_empty_list_returns_empty_tuples():
    assert list(pluck([], [[1]])) == [()]


def test_pluck_with_default_for_missing_key():
    assert list(pluck('x', [{'x': 1}, {}], 0)) == [1, 0]


def test_pluck_list_with_default_per_item():
    assert list(pluck(['a', 'b'], [{'a': 1}, {'b': 2}], 0)) == [(1, 0), (0, 2)]


def test_pluck_out_of_range_index_with_default():
    assert list(pluck(5, ['ab'], '?')) == ['?']


def test_pluck_default_none_is_a_value():
    assert list(pluck('x', [{'x': 1}, {}], None)) == [1, None]


def test_pluck_missing_key_without_default_raises_on_iteration():
    with pytest.raises(KeyError):
        list(pluck('x', [{}]))


def test_pluck_empty_sequences():
    assert list(pluck(0, [])) == []


# ---------------------------------------------------------------- join

def test_join_inner_join_with_duplicate_keys():
    left = [(1, 'a'), (2, 'b'), (2, 'c')]
    right = [(2, 'X'), (3, 'Y'), (1, 'Z')]
    result = list(join(lambda x: x[0], left, lambda x: x[0], right))
    assert result == [
        ((2, 'b'), (2, 'X')),
        ((2, 'c'), (2, 'X')),
        ((1, 'a'), (1, 'Z')),
    ]


def test_join_inner_join_no_matches():
    assert list(join(_identity, [1], _identity, [2])) == []


def test_join_inner_join_empty_left():
    assert list(join(_identity, [], _identity, [1])) == []


def test_join_inner_join_multiple_left_matches_for_one_right():
    assert list(join(_identity, [1, 1], _identity, [1])) == [(1, 1), (1, 1)]


def test_join_right_join_with_none_default():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4], left_default=None))
    assert result == [(2, 2), (3, 3), (None, 4)]


def test_join_left_join_with_right_default():
    result = list(join(_identity, [1, 2], _identity, [2], right_default='R'))
    assert result == [(2, 2), (1, 'R')]


def test_join_full_join_docstring_example():
    result = list(join(_identity, [1, 2, 3], _identity, [2, 3, 4],
                       left_default=None, right_default=None))
    assert result == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_full_join_with_custom_defaults():
    result = list(join(_identity, [1], _identity, [2],
                       left_default='L', right_default='R'))
    assert result == [('L', 2), (1, 'R')]


def test_join_index_keys_with_integer_index():
    result = list(join(0, [(1, 'a')], 0, [(1, 'b')]))
    assert result == [((1, 'a'), (1, 'b'))]


def test_join_list_keys_match_on_multiple_indexes():
    result = list(join([0, 1], [(1, 2, 'x')], [0, 1], [(1, 2, 'y')]))
    assert result == [((1, 2, 'x'), (1, 2, 'y'))]


def test_join_right_side_is_consumed_lazily():
    result = join(_identity, [1], _identity, itertools.count())
    assert list(itertools.islice(result, 1)) == [(1, 1)]


# ---------------------------------------------------------------- diff

def test_diff_basic_difference_truncates_to_shortest():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_default_pads_shorter_sequence():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_key_function_docstring_example():
    result = diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower)
    assert list(result) == [('bananas', 'Oranges')]


def test_diff_equal_sequences_give_nothing():
    assert list(diff([1, 2], [1, 2])) == []


def test_diff_three_sequences_reports_non_unanimous_positions():
    assert list(diff([1, 2], [1, 2], [1, 3])) == [(2, 2, 3)]


def test_diff_single_list_argument_is_unwrapped():
    assert list(diff([[1, 2], [1, 3]])) == [(2, 3)]


def test_diff_zip_truncation_hides_extra_items():
    assert list(diff([1, 2], [1, 2, 3])) == []


def test_diff_default_with_key():
    assert list(diff([1], [1, 2], default=0, key=lambda x: x)) == [(0, 2)]


def test_diff_key_compares_by_key_values():
    assert list(diff([1, 2], [1, 3], key=lambda x: x % 2)) == [(2, 3)]


def test_diff_single_non_list_sequence_raises_type_error():
    with pytest.raises(TypeError):
        list(diff((1, 2)))


def test_diff_no_sequences_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


# ---------------------------------------------------------------- topk

def test_topk_two_largest_numbers():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function_docstring_example():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_zero_gives_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_larger_than_length_gives_all_sorted_desc():
    assert topk(5, [1, 2]) == (2, 1)


def test_topk_one_uses_max_path():
    assert topk(1, [3, 9, 2]) == (9,)


def test_topk_empty_input():
    assert topk(3, []) == ()


def test_topk_integer_key_index():
    assert topk(1, [(1, 'a'), (3, 'b')], key=0) == ((3, 'b'),)


def test_topk_list_key_index():
    assert topk(1, [(1, 2), (1, 3)], key=[1]) == ((1, 3),)


def test_topk_explicit_none_key():
    assert topk(2, [3, 1, 2], key=None) == (3, 2)


def test_topk_accepts_iterator():
    assert topk(2, iter([5, 1, 4])) == (5, 4)


# ---------------------------------------------------------------- peek

def test_peek_returns_first_and_restored_sequence():
    head, restored = peek([0, 1, 2, 3, 4])
    assert head == 0
    assert list(restored) == [0, 1, 2, 3, 4]


def test_peek_consumes_only_one_item_from_iterator_but_restores_it():
    source = iter([5, 6, 7])
    head, restored = peek(source)
    assert head == 5
    assert list(restored) == [5, 6, 7]


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


# ---------------------------------------------------------------- peekn

def test_peekn_returns_tuple_and_restored_sequence():
    head, restored = peekn(2, [0, 1, 2, 3, 4])
    assert head == (0, 1)
    assert list(restored) == [0, 1, 2, 3, 4]


def test_peekn_zero_gives_empty_tuple_and_full_sequence():
    head, restored = peekn(0, [1, 2])
    assert head == ()
    assert list(restored) == [1, 2]


def test_peekn_more_than_available_gives_all_items():
    head, restored = peekn(5, [1, 2])
    assert head == (1, 2)
    assert list(restored) == [1, 2]


def test_peekn_iterator_restores_consumed_items():
    head, restored = peekn(2, iter([1, 2, 3]))
    assert head == (1, 2)
    assert list(restored) == [1, 2, 3]


def test_peekn_single_item_list():
    head, restored = peekn(2, [1])
    assert head == (1,)
    assert list(restored) == [1]


def test_peekn_negative_raises_value_error():
    with pytest.raises(ValueError):
        peekn(-1, [1])


# ---------------------------------------------------------------- random_sample

def test_random_sample_seeded_matches_documented_sample():
    seq = list(range(100))
    assert list(random_sample(0.1, seq, random_state=2016)) == [
        7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98,
    ]


def test_random_sample_same_seed_is_repeatable():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_accepts_random_instance():
    seq = list(range(100))
    result = list(random_sample(0.1, seq, random_state=Random(2016)))
    assert result == [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]


def test_random_sample_probability_zero_gives_nothing():
    assert list(random_sample(0, range(10), random_state=1)) == []


def test_random_sample_probability_one_gives_everything():
    assert list(random_sample(1, range(10), random_state=1)) == list(range(10))


def test_random_sample_unseeded_probability_one_gives_everything():
    assert list(random_sample(1, [1, 2, 3])) == [1, 2, 3]


def test_random_sample_unseeded_probability_zero_gives_nothing():
    assert list(random_sample(0, [1, 2, 3])) == []


def test_random_sample_uses_custom_object_with_random_method():
    fake = _FakeRandom([0.05, 0.5, 0.01])
    result = list(random_sample(0.1, 'abc', random_state=fake))
    assert result == ['a', 'c']
    assert fake.calls == 3


def test_random_sample_returns_lazy_iterator():
    result = random_sample(0.5, [1, 2], random_state=1)
    assert iter(result) is result

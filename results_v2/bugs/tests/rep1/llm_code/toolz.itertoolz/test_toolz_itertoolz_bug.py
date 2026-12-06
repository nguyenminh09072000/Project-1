"""Regression tests for toolz.itertoolz.

These tests pin the behaviour of the current implementation. Where the
implementation differs from its docstrings (for example, ``merge_sorted`` with
several inputs, ``groupby`` on non-empty input, or ``topk`` without a key), the
test asserts the actual result or exception so that any change in behaviour is
detected.
"""
import itertools
import operator
import random

import pytest

import toolz.itertoolz
from toolz.itertoolz import (
    _get,
    _merge_sorted_binary,
    _merge_sorted_binary_key,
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


PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}


def iseven(x):
    return x % 2 == 0


def identity(x):
    return x


class FakeRandom:
    """Object exposing a ``random`` method that returns scripted floats."""

    def __init__(self, values):
        self._values = iter(values)

    def random(self):
        return next(self._values)


@pytest.fixture
def patched_groupby(monkeypatch):
    """Replace the (currently broken) groupby with a correct grouping.

    Used only to exercise the join() branch logic, which depends on groupby
    returning a dict of key -> list of items.
    """
    def _groupby(key, seq):
        result = {}
        for item in seq:
            result.setdefault(key(item), []).append(item)
        return result

    monkeypatch.setattr(toolz.itertoolz, 'groupby', _groupby)


# ---------------------------------------------------------------- module


def test_module_no_pad_sentinel_value():
    assert toolz.itertoolz.no_pad == '__no__pad__'


def test_module_all_names_are_defined_and_callable():
    for name in toolz.itertoolz.__all__:
        assert callable(getattr(toolz.itertoolz, name)), name


def test_module_rest_is_drop_partial():
    assert list(rest([1, 2, 3])) == [2, 3]
    assert list(rest([])) == []


# ---------------------------------------------------------------- remove


def test_remove_drops_items_where_predicate_true():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_keeps_all_when_predicate_always_false():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_empty_sequence_returns_empty():
    assert list(remove(bool, [])) == []


def test_remove_uses_truthiness_of_predicate_result():
    assert list(remove(bool, [0, 1, '', 'a', None])) == [0, '', None]


# ---------------------------------------------------------------- accumulate


def test_accumulate_running_sum():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_running_product():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_empty_sequence_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_single_element_yielded_unchanged():
    assert list(accumulate(operator.add, [7])) == [7]


def test_accumulate_initial_is_prepended():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_initial_on_empty_sequence_yields_initial():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_initial_none_is_used_as_a_value():
    def binop(a, b):
        return (a or 0) + b
    assert list(accumulate(binop, [1, 2], None)) == [None, 1, 3]


def test_accumulate_is_lazy_and_calls_binop_on_demand():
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


def test_accumulate_non_iterable_raises_type_error_on_consumption():
    with pytest.raises(TypeError):
        list(accumulate(operator.add, 5))


# ---------------------------------------------------------------- groupby


def test_groupby_empty_sequence_returns_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_empty_sequence_with_non_callable_key_returns_empty_dict():
    assert groupby('gender', []) == {}


def test_groupby_non_empty_sequence_raises_type_error():
    # Current implementation calls None(item) because defaultdict default is None.
    with pytest.raises(TypeError, match="NoneType"):
        groupby(len, ['a'])


def test_groupby_non_empty_with_non_callable_key_raises_type_error():
    with pytest.raises(TypeError):
        groupby('gender', [{'gender': 'F'}])


# ---------------------------------------------------------------- merge_sorted


def test_merge_sorted_no_arguments_returns_empty_iterator():
    assert list(merge_sorted()) == []


def test_merge_sorted_multiple_sequences_returns_only_first_sequence():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 3, 5]


def test_merge_sorted_multiple_sequences_first_empty():
    assert list(merge_sorted([], [1, 2])) == []


def test_merge_sorted_multiple_sequences_ignores_key_keyword():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 3]


def test_merge_sorted_non_iterable_first_argument_raises_at_call():
    with pytest.raises(TypeError):
        merge_sorted(5, [1])


def test_merge_sorted_single_sequence_hits_unbounded_recursion():
    # merge_sorted routes a single sequence through _merge_sorted_binary, which
    # recurses on an empty tuple forever; iteration ends in RecursionError.
    with pytest.raises(RecursionError):
        list(merge_sorted([1, 2, 3]))


def test_merge_sorted_single_sequence_with_key_hits_unbounded_recursion():
    with pytest.raises(RecursionError):
        list(merge_sorted([1, 2, 3], key=lambda x: x))


def test_merge_sorted_binary_two_sequences_interleaves_in_order():
    assert list(_merge_sorted_binary(([1, 3, 5], [2, 4, 6]))) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_binary_remaining_left_run_after_right_exhausted():
    assert list(_merge_sorted_binary(([5, 6], [1, 2]))) == [1, 2, 5, 6]


def test_merge_sorted_binary_left_run_with_tail_after_break():
    assert list(_merge_sorted_binary(([1, 4, 5, 8], [2, 3, 6]))) == [1, 2, 3, 4, 5, 6, 8]


def test_merge_sorted_binary_empty_left():
    assert list(_merge_sorted_binary(([], [1, 2]))) == [1, 2]


def test_merge_sorted_binary_empty_right():
    assert list(_merge_sorted_binary(([1, 2], []))) == [1, 2]


def test_merge_sorted_binary_both_empty():
    assert list(_merge_sorted_binary(([], []))) == []


def test_merge_sorted_binary_three_sequences_uses_recursion():
    assert list(_merge_sorted_binary(([1, 4], [2, 5], [3, 6]))) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_binary_key_orders_by_key():
    result = list(_merge_sorted_binary_key((['a', 'ccc'], ['bb', 'dddd']), len))
    assert result == ['a', 'bb', 'ccc', 'dddd']


def test_merge_sorted_binary_key_descending_keys():
    result = list(_merge_sorted_binary_key(([6, 3], [5, 2]), lambda x: -x))
    assert result == [6, 5, 3, 2]


def test_merge_sorted_binary_key_ties_keep_left_sequence_first():
    result = list(_merge_sorted_binary_key((['x1', 'x2'], ['x3', 'x4']), lambda s: s[0]))
    assert result == ['x1', 'x2', 'x3', 'x4']


def test_merge_sorted_binary_key_empty_inputs():
    assert list(_merge_sorted_binary_key(([], []), len)) == []
    assert list(_merge_sorted_binary_key(([1, 2], []), identity)) == [1, 2]
    assert list(_merge_sorted_binary_key(([], [1, 2]), identity)) == [1, 2]


# ---------------------------------------------------------------- interleave


def test_interleave_equal_length_sequences():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_first_shorter_drains_remaining_second():
    assert list(interleave([[1], [2, 3, 4]])) == [1, 2, 3, 4]


def test_interleave_second_shorter_drains_remaining_first():
    assert list(interleave([[1, 2, 3], [9]])) == [1, 9, 2, 3]


def test_interleave_first_empty():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_no_sequences_yields_nothing():
    assert list(interleave([])) == []


def test_interleave_single_sequence_returned_in_order():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_accepts_generator_of_sequences():
    assert list(interleave(iter([[1, 2], [3]]))) == [1, 3, 2]


def test_interleave_infinite_sequences():
    result = itertools.islice(interleave([itertools.count(), itertools.count(10)]), 4)
    assert list(result) == [0, 10, 1, 11]


# ---------------------------------------------------------------- unique


def test_unique_removes_duplicates_keeping_first_occurrence():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_no_duplicates_preserves_order():
    assert list(unique([3, 1, 2])) == [3, 1, 2]


def test_unique_empty_sequence():
    assert list(unique([])) == []


def test_unique_with_key_function():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_key_none_same_as_no_key():
    assert list(unique([1, 1, 2], key=None)) == [1, 2]


def test_unique_key_keeps_first_item_for_each_key():
    assert list(unique(['a', 'A', 'b', 'B'], key=str.lower)) == ['a', 'b']


def test_unique_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_unhashable_key_values_raise_type_error():
    with pytest.raises(TypeError):
        list(unique([1, 2], key=lambda x: [x]))


# ---------------------------------------------------------------- isiterable / isdistinct


def test_isiterable_list_is_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_is_true():
    assert isiterable('abc') is True


def test_isiterable_int_is_false():
    assert isiterable(5) is False


def test_isiterable_none_is_false():
    assert isiterable(None) is False


def test_isiterable_generator_is_true():
    assert isiterable(x for x in []) is True


def test_isiterable_getitem_only_object_is_true():
    class SeqLike:
        def __getitem__(self, i):
            raise IndexError(i)

    assert isiterable(SeqLike()) is True


def test_isdistinct_all_distinct_list():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_list_with_duplicate():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_empty_list_is_true():
    assert isdistinct([]) is True


def test_isdistinct_string_with_repeated_character():
    assert isdistinct("Hello") is False


def test_isdistinct_string_all_distinct():
    assert isdistinct("World") is True


def test_isdistinct_set_is_true():
    assert isdistinct({1, 2}) is True


def test_isdistinct_iterator_stops_at_first_duplicate():
    it = iter([1, 1, 2, 3])
    assert isdistinct(it) is False
    assert list(it) == [2, 3]


def test_isdistinct_iterator_all_distinct_consumes_all():
    it = iter([1, 2, 3])
    assert isdistinct(it) is True
    assert list(it) == []


def test_isdistinct_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        isdistinct([[1], [2]])


# ---------------------------------------------------------------- take / drop / take_nth


def test_take_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_returns_empty():
    assert list(take(0, [1, 2])) == []


def test_take_more_than_length_returns_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_from_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_take_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        take(-1, [1, 2])


def test_drop_skips_first_n():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_returns_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        drop(-1, [1])


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_all():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_range_every_third():
    assert list(take_nth(3, range(7))) == [0, 3, 6]


def test_take_nth_empty_sequence():
    assert list(take_nth(2, [])) == []


def test_take_nth_zero_step_raises_value_error():
    with pytest.raises(ValueError):
        take_nth(0, [1])


def test_take_nth_negative_step_raises_value_error():
    with pytest.raises(ValueError):
        take_nth(-1, [1])


# ---------------------------------------------------------------- first / second / nth / last


def test_first_of_string():
    assert first('ABC') == 'A'


def test_first_of_single_element_list():
    assert first([9]) == 9


def test_first_of_iterator():
    assert first(iter([4, 5])) == 4


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_of_string():
    assert second('ABC') == 'B'


def test_second_of_iterator():
    assert second(iter([1, 2, 3])) == 2


def test_second_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([])


def test_nth_string_index():
    assert nth(1, 'ABC') == 'B'


def test_nth_tuple_index_zero():
    assert nth(0, (9, 8)) == 9


def test_nth_negative_index_on_list():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_range_sequence():
    assert nth(2, range(10)) == 2


def test_nth_out_of_range_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_iterator_uses_islice():
    assert nth(2, iter([1, 2, 3, 4])) == 3


def test_nth_dict_iterates_keys_when_not_a_sequence():
    assert nth(1, {'a': 1, 'b': 2}) == 'b'


def test_nth_iterator_past_end_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1, 2]))


def test_nth_negative_index_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        nth(-1, iter([1, 2]))


def test_last_of_string():
    assert last('ABC') == 'C'


def test_last_of_list():
    assert last([1, 2, 3]) == 3


def test_last_of_tuple():
    assert last((1, 2)) == 2


def test_last_of_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_of_dict_is_last_key():
    assert last({'a': 1, 'b': 2}) == 'b'


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


# ---------------------------------------------------------------- tail


def test_tail_list_last_n():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_string_returns_string_slice():
    assert tail(2, 'abcd') == 'cd'


def test_tail_tuple_returns_tuple_slice():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_iterator_uses_deque():
    assert tail(2, iter([1, 2, 3, 4])) == (3, 4)


def test_tail_range_slice():
    assert list(tail(2, range(5))) == [3, 4]


def test_tail_n_larger_than_sequence_returns_all():
    assert tail(10, [1, 2]) == [1, 2]


def test_tail_zero_on_list_returns_whole_list():
    # seq[-0:] is seq[0:], so the whole list is returned.
    assert tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_zero_on_iterator_returns_empty_tuple():
    assert tail(0, iter([1, 2])) == ()


def test_tail_dict_uses_key_iteration():
    assert tail(1, {'a': 1, 'b': 2}) == ('b',)


def test_tail_negative_n_on_list_slices_from_index_one():
    assert tail(-1, [1, 2, 3]) == [2, 3]


def test_tail_negative_n_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        tail(-1, iter([1, 2]))


def test_tail_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        tail(1, 5)


# ---------------------------------------------------------------- get / _get


def test_get_index_into_string():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_single_index_list_returns_one_tuple():
    assert get([1], 'ABC') == ('B',)


def test_get_empty_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_dict_key():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_list_of_dict_keys_returns_tuple():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_single_dict_key_list_returns_tuple():
    assert get(['Alice'], PHONEBOOK, None) == ('555-1234',)


def test_get_list_with_default_fills_missing_with_default():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_index_out_of_range_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('Dennis', PHONEBOOK)


def test_get_missing_key_with_default_returns_default():
    assert get('Dennis', PHONEBOOK, 'none') == 'none'


def test_get_index_out_of_range_with_default_returns_default():
    assert get(10, [1, 2], 'd') == 'd'


def test_get_default_none_is_returned_for_missing_index():
    assert get(5, 'AB', None) is None


def test_get_list_missing_index_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get([0, 9], 'AB')


def test_get_list_missing_index_with_default_uses_default():
    assert get([0, 9], 'AB', '?') == ('A', '?')


def test_get_single_item_list_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        get(['x'], {'a': 1})


def test_get_tuple_index_is_not_treated_as_list_and_raises_type_error():
    with pytest.raises(TypeError):
        get((1, 2), 'ABC')


def test_get_unsupported_index_without_default_raises_type_error():
    with pytest.raises(TypeError):
        get(None, 'ABC')


def test_get_unsupported_index_with_default_returns_default():
    assert get(None, 'ABC', 'x') == 'x'


def test_get_empty_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', 'x') == ()


def test_private_get_returns_default_on_key_error():
    assert _get('k', {}, 'd') == 'd'


def test_private_get_returns_default_on_index_error():
    assert _get(3, [1], 'd') == 'd'


def test_private_get_returns_value_when_present():
    assert _get(0, [9], 'd') == 9


# ---------------------------------------------------------------- getter


def test_getter_scalar_index():
    assert getter(1)([5, 6]) == 6


def test_getter_scalar_key():
    assert getter('a')({'a': 1}) == 1


def test_getter_single_item_list_returns_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_multi_item_list_returns_tuple():
    assert getter([0, 2])((1, 2, 3)) == (1, 3)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])('anything') == ()


def test_getter_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        getter('z')({'a': 1})


def test_getter_single_item_list_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        getter(['z'])({})


# ---------------------------------------------------------------- concat family


def test_concat_flattens_one_level():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_sequence():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_iterables():
    assert list(concat(iter([[1], [2]]))) == [1, 2]


def test_concat_infinite_first_member_blocks_rest():
    assert list(itertools.islice(concat([itertools.count(), [9]]), 3)) == [0, 1, 2]


def test_concat_non_iterable_member_raises_type_error():
    with pytest.raises(TypeError):
        list(concat([5]))


def test_concatv_variadic_arguments():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_is_empty():
    assert list(concatv()) == []


def test_concatv_strings_yield_characters():
    assert list(concatv('ab', 'c')) == ['a', 'b', 'c']


def test_mapcat_applies_function_and_concatenates():
    result = mapcat(lambda s: [c.upper() for c in s], [['a', 'b'], ['c', 'd', 'e']])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_empty_sequences():
    assert list(mapcat(lambda x: x, [])) == []


def test_mapcat_function_returning_pairs():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


# ---------------------------------------------------------------- cons / interpose


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty():
    assert list(cons(0, [])) == [0]


def test_cons_onto_infinite_sequence():
    assert list(itertools.islice(cons(-1, itertools.count()), 3)) == [-1, 0, 1]


def test_cons_onto_string_yields_characters():
    assert list(cons('a', 'bc')) == ['a', 'b', 'c']


def test_interpose_inserts_between_elements():
    assert list(interpose('a', [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose(0, [5])) == [5]


def test_interpose_none_element():
    assert list(interpose(None, ['x', 'y'])) == ['x', None, 'y']


def test_interpose_empty_sequence_raises_stop_iteration_at_call():
    with pytest.raises(StopIteration):
        interpose('a', [])


def test_interpose_infinite_sequence():
    result = itertools.islice(interpose('-', itertools.count()), 5)
    assert list(result) == [0, '-', 1, '-', 2]


# ---------------------------------------------------------------- frequencies


def test_frequencies_counts_occurrences():
    assert frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat']) == {
        'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_returns_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_returns_plain_dict():
    assert type(frequencies('aab')) is dict


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_none_values():
    assert frequencies([None, None]) == {None: 2}


def test_frequencies_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        frequencies([[1]])


# ---------------------------------------------------------------- reduceby


def test_reduceby_without_init_uses_first_item_as_seed_sum():
    assert reduceby(iseven, operator.add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_without_init_product():
    assert reduceby(iseven, operator.mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_constant_init_with_key_name():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_is_used_as_factory_for_sets():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}


def test_reduceby_callable_init_list_factory():
    result = reduceby(lambda x: x % 2, lambda acc, x: acc + [x], [1, 2, 3, 4], list)
    assert result == {1: [1, 3], 0: [2, 4]}


def test_reduceby_constant_init_applied_to_each_new_key():
    assert reduceby(lambda x: 'k', operator.add, [1, 2, 3], 10) == {'k': 16}


def test_reduceby_none_init_is_constant_value():
    def binop(a, b):
        return (a or 0) + b
    assert reduceby(lambda x: 0, binop, [1, 2], None) == {0: 3}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert reduceby(iseven, operator.add, [], 0) == {}


def test_reduceby_without_init_does_not_call_binop_for_first_item_of_each_key():
    calls = []

    def binop(a, b):
        calls.append((a, b))
        return a + b

    result = reduceby(lambda x: x % 2, binop, [1, 3, 4])
    assert result == {1: 4, 0: 4}
    assert calls == [(1, 3)]


def test_reduceby_non_callable_index_key():
    result = reduceby(0, lambda acc, x: acc + x[1], [('a', 1), ('a', 2), ('b', 5)], 0)
    assert result == {'a': 3, 'b': 5}


# ---------------------------------------------------------------- iterate


def test_iterate_yields_value_then_applies_function():
    assert list(itertools.islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(itertools.islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_function_not_called_until_needed():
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


def test_sliding_window_sequence_shorter_than_window_yields_nothing():
    assert list(sliding_window(5, [1, 2])) == []


def test_sliding_window_empty_sequence():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_string_source():
    assert list(sliding_window(2, 'abc')) == [('a', 'b'), ('b', 'c')]


def test_sliding_window_infinite_source():
    result = itertools.islice(sliding_window(2, itertools.count()), 3)
    assert list(result) == [(0, 1), (1, 2), (2, 3)]


def test_sliding_window_negative_size_raises_value_error():
    with pytest.raises(ValueError):
        sliding_window(-1, [1])


# ---------------------------------------------------------------- partition / partition_all


def test_partition_even_split():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_by_default():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pad_none_fills_incomplete_tail():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_custom_pad_value():
    assert list(partition(3, [1, 2, 3, 4], pad=0)) == [(1, 2, 3), (4, 0, 0)]


def test_partition_explicit_no_pad_sentinel_drops_tail():
    assert list(partition(2, [1, 2, 3], pad=toolz.itertoolz.no_pad)) == [(1, 2)]


def test_partition_empty_sequence():
    assert list(partition(2, [])) == []


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_zero_size_yields_nothing():
    assert list(partition(0, [1, 2])) == []
    assert list(partition(0, [1, 2], pad=None)) == []


def test_partition_negative_size_yields_nothing():
    assert list(partition(-1, [1, 2])) == []


def test_partition_accepts_iterator():
    assert list(partition(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_even_split():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_tail():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_short_tail_of_two_with_size_three():
    assert list(partition_all(3, [1, 2, 3, 4, 5])) == [(1, 2, 3), (4, 5)]


def test_partition_all_single_short_group():
    assert list(partition_all(3, [1, 2, 3, 4])) == [(1, 2, 3), (4,)]


def test_partition_all_exact_multiple_has_no_extra_group():
    assert list(partition_all(2, [1, 2, 3, 4, 5, 6])) == [(1, 2), (3, 4), (5, 6)]


def test_partition_all_size_one():
    assert list(partition_all(1, [1, 2, 3])) == [(1,), (2,), (3,)]


def test_partition_all_sequence_shorter_than_n():
    assert list(partition_all(5, [1, 2])) == [(1, 2)]


def test_partition_all_empty_sequence():
    assert list(partition_all(2, [])) == []


def test_partition_all_zero_size_yields_nothing():
    assert list(partition_all(0, [1, 2])) == []


def test_partition_all_iterator_short_tail_uses_binary_search():
    assert list(partition_all(3, iter([1, 2, 3, 4]))) == [(1, 2, 3), (4,)]


def test_partition_all_iterator_exact_multiple():
    assert list(partition_all(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_iterator_binary_search_middle_tail():
    assert list(partition_all(4, iter(range(6)))) == [(0, 1, 2, 3), (4, 5)]


def test_partition_all_iterator_shorter_than_n():
    assert list(partition_all(3, iter([1, 2]))) == [(1, 2)]


# ---------------------------------------------------------------- count


def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_string():
    assert count('abcd') == 4


def test_count_empty_dict():
    assert count({}) == 0


def test_count_iterator_consumes_items():
    assert count(iter([1, 2])) == 2


def test_count_generator():
    assert count(x for x in range(5)) == 5


def test_count_uses_len_without_iterating():
    class Sized:
        def __len__(self):
            return 42

        def __iter__(self):
            raise AssertionError('should not iterate')

    assert count(Sized()) == 42


# ---------------------------------------------------------------- pluck


DATA = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]


def test_pluck_single_key_from_dicts():
    assert list(pluck('name', DATA)) == ['Cheese', 'Pies']


def test_pluck_multiple_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_scalar_index_on_lists():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_item_list_returns_one_tuples():
    assert list(pluck(['name'], DATA)) == [('Cheese',), ('Pies',)]


def test_pluck_empty_list_index_returns_empty_tuples():
    assert list(pluck([], DATA)) == [(), ()]


def test_pluck_with_default_fills_missing_scalar():
    assert list(pluck('x', [{'x': 1}, {}], 0)) == [1, 0]


def test_pluck_with_default_and_list_index():
    assert list(pluck(['a', 'b'], [{'a': 1}, {'b': 2}], None)) == [(1, None), (None, 2)]


def test_pluck_with_default_out_of_range_index():
    assert list(pluck(5, [[1, 2]], 'd')) == ['d']


def test_pluck_with_none_default_is_used_as_default():
    assert list(pluck('x', [{}], None)) == [None]


def test_pluck_missing_key_without_default_raises_on_iteration():
    result = pluck('x', [{}])
    with pytest.raises(KeyError):
        list(result)


# ---------------------------------------------------------------- join (real groupby)


def test_join_non_empty_left_raises_type_error_with_current_groupby():
    with pytest.raises(TypeError):
        list(join(identity, [1], identity, [1], left_default=None))


def test_join_empty_left_full_outer_yields_unmatched_right_items():
    result = join(identity, [], identity, [1, 2], left_default=None, right_default=None)
    assert list(result) == [(None, 1), (None, 2)]


def test_join_empty_left_inner_yields_nothing():
    assert list(join(identity, [], identity, [1, 2], left_default=None)) == []


def test_join_empty_left_without_defaults_yields_nothing():
    assert list(join(identity, [], identity, [1, 2])) == []


def test_join_empty_left_left_join_yields_nothing():
    assert list(join(identity, [], identity, [1, 2], right_default=0)) == []


def test_join_empty_left_index_keys_full_outer():
    result = join(1, [], 0, [(1, 'x')], left_default=None, right_default=None)
    assert list(result) == [(None, (1, 'x'))]


# ---------------------------------------------------------------- join (patched groupby)


def test_join_inner_with_left_default_only(patched_groupby):
    result = join(identity, [1, 2, 3], identity, [2, 3, 4], left_default=None)
    assert list(result) == [(2, 2), (3, 3)]


def test_join_without_defaults_yields_nothing(patched_groupby):
    assert list(join(identity, [1, 2], identity, [2])) == []


def test_join_left_join_with_right_default_only(patched_groupby):
    result = join(identity, [1, 2, 3], identity, [2, 3, 4], right_default=None)
    assert list(result) == [(2, 2), (3, 3), (1, None)]


def test_join_full_outer_pairs_unmatched_with_defaults(patched_groupby):
    result = join(identity, [1, 2, 3], identity, [2, 3, 4],
                  left_default=None, right_default=None)
    assert list(result) == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_full_outer_duplicate_right_items_each_match(patched_groupby):
    result = join(identity, [1], identity, [1, 1], left_default='L', right_default='R')
    assert list(result) == [(1, 1), (1, 1)]


def test_join_multiple_left_matches_for_one_key(patched_groupby):
    result = join(1, [('a', 1), ('b', 1)], 1, [('z', 1)], left_default=None)
    assert list(result) == [(('a', 1), ('z', 1)), (('b', 1), ('z', 1))]


def test_join_index_keys_inner(patched_groupby):
    result = join(0, [('k', 1)], 0, [('k', 2)], left_default=None)
    assert list(result) == [(('k', 1), ('k', 2))]


def test_join_left_unmatched_repeated_for_each_left_match(patched_groupby):
    result = join(identity, [1, 1], identity, [], right_default='R')
    assert list(result) == [(1, 'R'), (1, 'R')]


def test_join_full_outer_with_empty_right_yields_all_left(patched_groupby):
    result = join(identity, [1, 2], identity, [], left_default=None, right_default=None)
    assert list(result) == [(1, None), (2, None)]


def test_join_with_key_functions_first_and_second(patched_groupby):
    result = join(second, [('Alice', 'Bob')], first, [('Bob', 'NYC')], left_default=None)
    assert list(result) == [(('Alice', 'Bob'), ('Bob', 'NYC'))]


# ---------------------------------------------------------------- diff


def test_diff_tuples_reports_differing_positions():
    assert list(diff((1, 2, 3), (1, 2, 10, 100))) == [(3, 10)]


def test_diff_default_pads_shorter_sequence():
    assert list(diff((1, 2, 3), (1, 2, 10, 100), default=None)) == [(3, 10), (None, 100)]


def test_diff_key_compares_transformed_values():
    result = diff(('apples', 'bananas'), ('Apples', 'Oranges'), key=str.lower)
    assert list(result) == [('bananas', 'Oranges')]


def test_diff_three_sequences():
    assert list(diff((1, 2), (1, 3), (1, 4))) == [(2, 3, 4)]


def test_diff_identical_sequences_yield_nothing():
    assert list(diff((1, 2), (1, 2))) == []


def test_diff_truncates_to_shortest_without_default():
    assert list(diff((1,), (1, 2))) == []


def test_diff_single_sequence_raises_type_error():
    with pytest.raises(TypeError, match='Too few sequences'):
        list(diff((1, 2),))


def test_diff_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        list(diff())


def test_diff_list_first_argument_is_treated_as_collection_of_sequences():
    # The first argument is a list, so it replaces the sequence arguments and
    # the second argument is ignored.
    assert list(diff([[1, 2], [1, 3]], [9, 9])) == [(2, 3)]


def test_diff_list_first_with_flat_items_raises_type_error():
    with pytest.raises(TypeError):
        list(diff([1, 2, 3], [1, 2, 10, 100]))


def test_diff_single_list_argument_raises_too_few_sequences():
    with pytest.raises(TypeError, match='Too few sequences'):
        list(diff([[1, 2], [1, 3]]))


# ---------------------------------------------------------------- topk


def test_topk_without_key_raises_type_error():
    # key=None is wrapped in getter(None), which indexes items with None.
    with pytest.raises(TypeError):
        topk(2, [1, 100, 10, 1000])


def test_topk_identity_key_returns_largest_descending():
    assert topk(2, [1, 100, 10, 1000], key=identity) == (1000, 100)


def test_topk_key_function_orders_by_key():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_k_larger_than_sequence_returns_all_sorted():
    assert topk(10, [1, 2], key=identity) == (2, 1)


def test_topk_zero_returns_empty_tuple():
    assert topk(0, [1, 2], key=identity) == ()


def test_topk_empty_sequence_without_key_returns_empty_tuple():
    assert topk(3, []) == ()


def test_topk_returns_tuple():
    assert isinstance(topk(1, [3, 1], key=identity), tuple)


# ---------------------------------------------------------------- peek / peekn


def test_peek_returns_first_and_restores_sequence():
    head, rest_it = peek([0, 1, 2, 3, 4])
    assert head == 0
    assert list(rest_it) == [0, 1, 2, 3, 4]


def test_peek_on_iterator_consumes_exactly_one_item():
    it = iter([1, 2, 3])
    head, rest_it = peek(it)
    assert head == 1
    assert next(it) == 2
    assert list(rest_it) == [1, 3]


def test_peek_single_element():
    head, rest_it = peek(['only'])
    assert head == 'only'
    assert list(rest_it) == ['only']


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_returns_tuple_and_restores_sequence():
    head, rest_it = peekn(2, [0, 1, 2, 3, 4])
    assert head == (0, 1)
    assert list(rest_it) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    head, rest_it = peekn(0, [1, 2])
    assert head == ()
    assert list(rest_it) == [1, 2]


def test_peekn_more_than_available_returns_all():
    head, rest_it = peekn(10, [1, 2])
    assert head == (1, 2)
    assert list(rest_it) == [1, 2]


def test_peekn_empty_sequence():
    head, rest_it = peekn(2, [])
    assert head == ()
    assert list(rest_it) == []


def test_peekn_negative_raises_value_error():
    with pytest.raises(ValueError):
        peekn(-1, [1])


# ---------------------------------------------------------------- random_sample


def test_random_sample_probability_one_keeps_everything():
    assert list(random_sample(1.0, [1, 2, 3], random_state=0)) == [1, 2, 3]


def test_random_sample_probability_one_with_default_state():
    assert list(random_sample(1.0, [1, 2])) == [1, 2]


def test_random_sample_probability_zero_keeps_nothing():
    assert list(random_sample(0.0, [1, 2, 3], random_state=0)) == []


def test_random_sample_empty_sequence():
    assert list(random_sample(0.5, [], random_state=1)) == []


def test_random_sample_int_seed_matches_manual_draws():
    seq = list(range(100))
    rnd = random.Random(2016)
    expected = [x for x in seq if rnd.random() < 0.1]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_same_seed_is_deterministic():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=2016))
    second_run = list(random_sample(0.1, seq, random_state=2016))
    assert first_run == second_run


def test_random_sample_random_object_equivalent_to_int_seed():
    seq = list(range(100))
    via_obj = list(random_sample(0.1, seq, random_state=random.Random(2016)))
    via_seed = list(random_sample(0.1, seq, random_state=2016))
    assert via_obj == via_seed


def test_random_sample_custom_object_uses_its_random_method():
    result = random_sample(0.5, [1, 2, 3, 4], random_state=FakeRandom([0.1, 0.6, 0.4, 0.9]))
    assert list(result) == [1, 3]


def test_random_sample_comparison_is_strictly_less_than():
    result = random_sample(0.5, [1], random_state=FakeRandom([0.5]))
    assert list(result) == []


def test_random_sample_returns_filter_and_draws_lazily():
    rs = random.Random(7)
    before = rs.getstate()
    result = random_sample(0.5, [1, 2, 3], random_state=rs)
    assert isinstance(result, filter)
    assert rs.getstate() == before
    list(result)
    assert rs.getstate() != before

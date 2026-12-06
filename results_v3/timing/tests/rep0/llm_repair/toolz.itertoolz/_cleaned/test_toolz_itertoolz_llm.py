import itertools
import operator
import random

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
    drop as _drop,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _identity(x):
    return x


def _boom(a, b):
    raise AssertionError("binop must not be called")


class _FakeRandom:
    """Object with a ``random`` method returning scripted values."""

    def __init__(self, values):
        self._values = list(values)
        self.calls = 0

    def random(self):
        value = self._values[self.calls]
        self.calls += 1
        return value


class _KeyErrorOnSlice:
    """Sequence-like object whose slicing raises KeyError (not TypeError)."""

    def __init__(self, items):
        self._items = list(items)

    def __getitem__(self, index):
        raise KeyError(index)

    def __iter__(self):
        return iter(self._items)


class _GetItemOnly:
    """Supports the legacy sequence protocol only (no __iter__)."""

    def __getitem__(self, i):
        if i < 2:
            return i
        raise IndexError(i)


class _Sized:
    """Has __len__ but is not iterable."""

    def __len__(self):
        return 7


# ---------------------------------------------------------------------------
# remove
# ---------------------------------------------------------------------------

def test_remove_drops_items_where_predicate_is_true():
    assert list(remove(lambda x: x % 2 == 0, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_gives_empty_result():
    assert list(remove(lambda x: True, [])) == []


def test_remove_predicate_always_false_keeps_everything():
    assert list(remove(lambda x: False, [1, 2])) == [1, 2]


def test_remove_uses_truthiness_of_predicate_result():
    assert list(remove(bool, [0, 1, '', 'a', None])) == [0, '', None]


def test_remove_returns_lazy_iterator():
    calls = []

    def pred(x):
        calls.append(x)
        return False

    result = remove(pred, [1, 2])
    assert iter(result) is result
    assert calls == []
    assert list(result) == [1, 2]
    assert calls == [1, 2]


# ---------------------------------------------------------------------------
# accumulate
# ---------------------------------------------------------------------------

def test_accumulate_add_gives_running_sum():
    assert list(accumulate(operator.add, [1, 2, 3, 4, 5])) == [1, 3, 6, 10, 15]


def test_accumulate_mul_gives_running_product():
    assert list(accumulate(operator.mul, [1, 2, 3, 4, 5])) == [1, 2, 6, 24, 120]


def test_accumulate_with_initial_yields_initial_first():
    assert list(accumulate(operator.add, [1, 2, 3], -1)) == [-1, 0, 2, 5]


def test_accumulate_empty_with_initial_yields_only_initial():
    assert list(accumulate(operator.add, [], 1)) == [1]


def test_accumulate_empty_without_initial_yields_nothing():
    assert list(accumulate(operator.add, [])) == []


def test_accumulate_single_element_yields_it_without_calling_binop():
    assert list(accumulate(_boom, [5])) == [5]


def test_accumulate_falsy_zero_initial_is_used():
    assert list(accumulate(operator.add, [], 0)) == [0]
    assert list(accumulate(operator.add, [1], 0)) == [0, 1]


def test_accumulate_none_initial_is_treated_as_a_value():
    # None is not the sentinel, so it becomes the seed and add(None, 1) fails.
    with pytest.raises(TypeError):
        list(accumulate(operator.add, [1], None))


def test_accumulate_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        list(accumulate(operator.add, 5))


def test_accumulate_works_lazily_on_infinite_input():
    assert list(itertools.islice(accumulate(operator.add, itertools.count(1)), 3)) == [1, 3, 6]


def test_accumulate_string_concatenation():
    assert list(accumulate(operator.add, ['a', 'b', 'c'])) == ['a', 'ab', 'abc']


# ---------------------------------------------------------------------------
# groupby
# ---------------------------------------------------------------------------

def test_groupby_callable_key_partitions_by_result():
    result = groupby(lambda x: x % 2 == 0, [1, 2, 3, 4, 5, 6, 7, 8])
    assert result == {False: [1, 3, 5, 7], True: [2, 4, 6, 8]}


def test_groupby_non_callable_key_looks_up_item_by_key():
    people = [
        {'name': 'Alice', 'gender': 'F'},
        {'name': 'Bob', 'gender': 'M'},
        {'name': 'Charlie', 'gender': 'M'},
    ]
    result = groupby('gender', people)
    assert result == {'F': [people[0]], 'M': [people[1], people[2]]}


def test_groupby_integer_index_key():
    data = [(1, 'a'), (1, 'b'), (2, 'c')]
    assert groupby(0, data) == {1: [(1, 'a'), (1, 'b')], 2: [(2, 'c')]}


def test_groupby_single_element_list_key_produces_tuple_keys():
    data = [(1, 'a'), (1, 'b'), (2, 'c')]
    assert groupby([0], data) == {(1,): [(1, 'a'), (1, 'b')], (2,): [(2, 'c')]}


def test_groupby_multi_element_list_key_produces_tuple_keys():
    data = [(1, 'a'), (1, 'a'), (1, 'b')]
    assert groupby([0, 1], data) == {(1, 'a'): [(1, 'a'), (1, 'a')], (1, 'b'): [(1, 'b')]}


def test_groupby_empty_list_key_puts_everything_under_empty_tuple():
    assert groupby([], [1, 2]) == {(): [1, 2]}


def test_groupby_empty_sequence_returns_empty_dict():
    assert groupby(lambda x: x, []) == {}


def test_groupby_returns_plain_dict_with_list_values():
    result = groupby(lambda x: x % 3, [4, 3, 2, 1])
    assert type(result) is dict
    assert type(result[1]) is list


def test_groupby_keys_follow_first_seen_order_and_values_keep_input_order():
    result = groupby(lambda x: x % 3, [4, 3, 2, 1])
    assert list(result.keys()) == [1, 0, 2]
    assert result == {1: [4, 1], 0: [3], 2: [2]}


def test_groupby_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        groupby(lambda x: x, [[1]])


def test_groupby_missing_member_raises_key_error():
    with pytest.raises(KeyError):
        groupby('gender', [{'name': 'x'}])


# ---------------------------------------------------------------------------
# merge_sorted
# ---------------------------------------------------------------------------

def test_merge_sorted_no_sequences_is_empty():
    assert list(merge_sorted()) == []


def test_merge_sorted_single_sequence_is_returned_unchanged():
    assert list(merge_sorted([3, 1, 2])) == [3, 1, 2]


def test_merge_sorted_single_iterator_returns_same_iterator():
    it = iter([1, 2])
    assert merge_sorted(it) is it


def test_merge_sorted_two_sequences_docstring_example():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_three_strings():
    assert ''.join(merge_sorted('abc', 'abc', 'abc')) == 'aaabbbccc'


def test_merge_sorted_four_sequences_uses_recursive_tree():
    assert list(merge_sorted([1, 5], [2, 6], [3, 7], [4, 8])) == [1, 2, 3, 4, 5, 6, 7, 8]


def test_merge_sorted_uneven_lengths_three_sequences():
    assert list(merge_sorted([1, 4, 9], [2], [3, 5, 6, 10])) == [1, 2, 3, 4, 5, 6, 9, 10]


def test_merge_sorted_empty_first_sequence():
    assert list(merge_sorted([], [1, 2])) == [1, 2]


def test_merge_sorted_empty_second_sequence():
    assert list(merge_sorted([1, 2], [])) == [1, 2]


def test_merge_sorted_both_empty():
    assert list(merge_sorted([], [])) == []


def test_merge_sorted_first_sequence_exhausted_first_branch():
    assert list(merge_sorted([1], [2, 3])) == [1, 2, 3]


def test_merge_sorted_tail_of_second_sequence_after_break():
    # Exercises the inner-loop break path where the second sequence still has items.
    assert list(merge_sorted([5], [1, 2])) == [1, 2, 5]


def test_merge_sorted_inner_break_then_outer_continues():
    assert list(merge_sorted([5, 6], [1, 7, 8])) == [1, 5, 6, 7, 8]


def test_merge_sorted_outer_break_path():
    assert list(merge_sorted([1, 4], [2, 3])) == [1, 2, 3, 4]


def test_merge_sorted_works_lazily_on_infinite_inputs():
    result = merge_sorted(itertools.count(0, 2), itertools.count(1, 2))
    assert list(itertools.islice(result, 5)) == [0, 1, 2, 3, 4]


def test_merge_sorted_key_docstring_example():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 1, 3, 3]


def test_merge_sorted_key_with_descending_order():
    assert list(merge_sorted([5, 2], [4, 1], key=lambda x: -x)) == [5, 4, 2, 1]


def test_merge_sorted_key_four_sequences():
    result = merge_sorted([1, 5], [2, 6], [3, 7], [4, 8], key=_identity)
    assert list(result) == [1, 2, 3, 4, 5, 6, 7, 8]


def test_merge_sorted_key_empty_sequences():
    assert list(merge_sorted([], [], key=_identity)) == []
    assert list(merge_sorted([], [1, 2], key=_identity)) == [1, 2]
    assert list(merge_sorted([1, 2], [], key=_identity)) == [1, 2]


def test_merge_sorted_key_single_sequence_is_not_sorted():
    assert list(merge_sorted([3, 1], key=_identity)) == [3, 1]


def test_merge_sorted_key_no_sequences_is_empty():
    assert list(merge_sorted(key=_identity)) == []


def test_merge_sorted_explicit_none_key_uses_natural_order():
    assert list(merge_sorted([1, 3], [2], key=None)) == [1, 2, 3]


def test_merge_sorted_ignores_unknown_keyword_arguments():
    assert list(merge_sorted([1, 3], [2], other=1)) == [1, 2, 3]


# ---------------------------------------------------------------------------
# interleave
# ---------------------------------------------------------------------------

def test_interleave_two_lists_docstring_example():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_docstring_example():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_uneven_lengths_drains_longer_sequence():
    assert list(interleave([[1], [2, 3, 4]])) == [1, 2, 3, 4]


def test_interleave_three_uneven_sequences_round_robin():
    assert list(interleave([[1, 2, 3], [4], [5, 6]])) == [1, 4, 5, 2, 6, 3]


def test_interleave_empty_sequence_of_sequences():
    assert list(interleave([])) == []


def test_interleave_single_sequence_is_returned_in_order():
    assert list(interleave([[1, 2, 3]])) == [1, 2, 3]


def test_interleave_leading_empty_sequence_is_skipped():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_infinite_sequences_are_lazy():
    result = interleave([itertools.count(), itertools.count(10)])
    assert list(itertools.islice(result, 4)) == [0, 10, 1, 11]


# ---------------------------------------------------------------------------
# unique
# ---------------------------------------------------------------------------

def test_unique_removes_duplicates_keeping_first_occurrence():
    assert tuple(unique((1, 2, 1, 3))) == (1, 2, 3)


def test_unique_no_duplicates_is_unchanged():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_first_occurrence_order_is_kept():
    assert list(unique([2, 1, 2, 1])) == [2, 1]


def test_unique_with_key_docstring_example():
    assert tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ('cat', 'mouse')


def test_unique_empty_input():
    assert list(unique([])) == []


def test_unique_equal_values_of_different_types_collapse():
    assert list(unique([0, False, 1])) == [0, 1]


def test_unique_none_values_are_handled():
    assert list(unique([None, None, 1])) == [None, 1]


def test_unique_unhashable_item_raises_type_error():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_unhashable_key_value_raises_type_error():
    with pytest.raises(TypeError):
        list(unique([1], key=lambda x: [x]))


def test_unique_is_lazy_on_infinite_input():
    assert list(itertools.islice(unique(itertools.count()), 3)) == [0, 1, 2]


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


def test_isiterable_iterator_and_dict_are_true():
    assert isiterable(iter([])) is True
    assert isiterable({}) is True
    assert isiterable(b'x') is True


def test_isiterable_bool_and_float_are_false():
    assert isiterable(True) is False
    assert isiterable(3.14) is False


def test_isiterable_plain_object_is_false():
    assert isiterable(object()) is False


def test_isiterable_getitem_only_object_is_true():
    assert isiterable(_GetItemOnly()) is True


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


def test_isdistinct_empty_string_is_true():
    assert isdistinct('') is True


def test_isdistinct_single_element_is_true():
    assert isdistinct([7]) is True


def test_isdistinct_iterator_all_distinct():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_with_duplicate():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_empty_iterator_is_true():
    assert isdistinct(iter([])) is True


def test_isdistinct_generator_with_duplicate():
    assert isdistinct(x for x in [3, 3]) is False


def test_isdistinct_set_input_uses_length_comparison():
    assert isdistinct({1, 2}) is True


def test_isdistinct_int_and_string_are_different():
    assert isdistinct((1, '1')) is True


def test_isdistinct_unhashable_in_sequence_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct([[1], [2]])


def test_isdistinct_unhashable_in_iterator_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct(iter([[1], [1]]))


# ---------------------------------------------------------------------------
# take / drop / take_nth / rest
# ---------------------------------------------------------------------------

def test_take_first_n_items():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_gives_empty():
    assert list(take(0, [1, 2, 3])) == []


def test_take_more_than_length_gives_all_items():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_is_lazy_on_infinite_input():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_take_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        take(-1, [1])


def test_drop_skips_first_n_items():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_length_gives_empty():
    assert list(drop(10, [1])) == []


def test_drop_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        drop(-1, [1])


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_everything():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_on_range():
    assert list(take_nth(3, range(7))) == [0, 3, 6]


def test_take_nth_zero_step_raises_value_error():
    with pytest.raises(ValueError):
        take_nth(0, [1])


def test_rest_drops_first_element():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_rest_of_single_element_is_empty():
    assert list(rest([1])) == []


# ---------------------------------------------------------------------------
# first / second / nth / last / tail
# ---------------------------------------------------------------------------

def test_first_of_string():
    assert first('ABC') == 'A'


def test_first_of_iterator():
    assert first(iter([9, 8])) == 9


def test_first_of_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_of_string():
    assert second('ABC') == 'B'


def test_second_of_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_of_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([])


def test_nth_docstring_example():
    assert nth(1, 'ABC') == 'B'


def test_nth_negative_index_on_list():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_zero_on_tuple():
    assert nth(0, (9, 8)) == 9


def test_nth_out_of_range_on_sequence_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_on_iterator_skips_items():
    assert nth(2, iter([1, 2, 3, 4])) == 3


def test_nth_zero_on_iterator():
    assert nth(0, iter([7])) == 7


def test_nth_out_of_range_on_iterator_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(5, iter([1, 2]))


def test_nth_on_range_uses_sequence_indexing():
    assert nth(1, range(5)) == 1


def test_nth_on_non_sequence_mapping_iterates_keys():
    assert nth(1, {'a': 1, 'b': 2}) == 'b'


def test_nth_negative_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        nth(-1, iter([1, 2]))


def test_last_of_string():
    assert last('ABC') == 'C'


def test_last_of_single_element_list():
    assert last([1]) == 1


def test_last_of_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_of_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_of_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


def test_tail_docstring_example():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_on_tuple_returns_tuple_slice():
    assert tail(2, (1, 2, 3)) == (2, 3)


def test_tail_on_generator_uses_deque_fallback():
    assert tail(2, (x for x in [1, 2, 3, 4, 5])) == (4, 5)


def test_tail_zero_returns_whole_sequence_quirk():
    # seq[-0:] is seq[0:], so n=0 returns everything for sliceable inputs.
    assert tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_zero_on_iterator_returns_empty_tuple():
    assert tail(0, iter([1, 2, 3])) == ()


def test_tail_larger_than_length_returns_all():
    assert tail(10, [1, 2]) == [1, 2]


def test_tail_negative_on_list_quirk():
    assert tail(-1, [1, 2, 3]) == [2, 3]


def test_tail_negative_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        tail(-1, iter([1, 2, 3]))


def test_tail_key_error_on_slice_falls_back_to_deque():
    assert tail(2, _KeyErrorOnSlice([1, 2, 3])) == (2, 3)


def test_tail_of_empty_list_is_empty():
    assert tail(1, []) == []


# ---------------------------------------------------------------------------
# get
# ---------------------------------------------------------------------------

PHONEBOOK = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}


def test_get_index_on_string_docstring_example():
    assert get(1, 'ABC') == 'B'


def test_get_list_of_indices_docstring_example():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_key_on_dict_docstring_example():
    assert get('Alice', PHONEBOOK) == '555-1234'


def test_get_list_of_keys_on_dict():
    assert get(['Alice', 'Bob'], PHONEBOOK) == ('555-1234', '555-5678')


def test_get_list_with_default_for_missing_key():
    assert get(['Alice', 'Dennis'], PHONEBOOK, None) == ('555-1234', None)


def test_get_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get('Dennis', PHONEBOOK)


def test_get_missing_key_in_list_without_default_raises_key_error():
    with pytest.raises(KeyError):
        get(['Alice', 'Dennis'], PHONEBOOK)


def test_get_missing_key_with_default_returns_default():
    assert get('Dennis', PHONEBOOK, 'none') == 'none'


def test_get_falsy_default_zero_is_returned():
    assert get('Dennis', PHONEBOOK, 0) == 0


def test_get_out_of_range_index_without_default_raises_index_error():
    with pytest.raises(IndexError):
        get(10, 'ABC')


def test_get_out_of_range_index_with_default_returns_default():
    assert get(10, 'ABC', 'x') == 'x'


def test_get_list_of_indices_on_list():
    assert get([0, 2], [10, 20, 30]) == (10, 30)


def test_get_list_with_out_of_range_index_and_default():
    assert get([0, 5], [10, 20], 'd') == (10, 'd')


def test_get_single_element_list_returns_one_tuple():
    assert get([0], 'ABC') == ('A',)


def test_get_single_element_list_key_on_dict():
    assert get(['A'], {'A': 1}) == (1,)


def test_get_empty_list_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_empty_list_with_default_returns_empty_tuple():
    assert get([], [1], 0) == ()


def test_get_none_container_raises_type_error():
    with pytest.raises(TypeError):
        get(5, None)


def test_get_none_container_with_default_returns_default():
    assert get(5, None, 'd') == 'd'


# ---------------------------------------------------------------------------
# concat / concatv / mapcat / cons / interpose
# ---------------------------------------------------------------------------

def test_concat_docstring_example():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_accepts_generator_of_sequences():
    assert list(concat(x for x in [[1], [2]])) == [1, 2]


def test_concat_empty_outer_sequence():
    assert list(concat([])) == []


def test_concat_empty_inner_sequences():
    assert list(concat([[], []])) == []


def test_concat_infinite_first_sequence_is_lazy():
    assert list(itertools.islice(concat([itertools.count(), ['x']]), 3)) == [0, 1, 2]


def test_concatv_docstring_example():
    assert list(concatv([], ["a"], ["b", "c"])) == ['a', 'b', 'c']


def test_concatv_no_arguments_is_empty():
    assert list(concatv()) == []


def test_mapcat_docstring_example():
    result = mapcat(lambda s: [c.upper() for c in s], [["a", "b"], ["c", "d", "e"]])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_empty_input():
    assert list(mapcat(_identity, [])) == []


def test_mapcat_duplicates_each_element():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_cons_docstring_example():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_onto_empty_sequence():
    assert list(cons(0, [])) == [0]


def test_cons_onto_infinite_sequence_is_lazy():
    assert list(itertools.islice(cons('x', itertools.count()), 3)) == ['x', 0, 1]


def test_interpose_docstring_example():
    assert list(interpose("a", [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_has_no_separator():
    assert list(interpose('a', [1])) == [1]


def test_interpose_zero_separator():
    assert list(interpose(0, [1, 2])) == [1, 0, 2]


def test_interpose_string_input():
    assert ''.join(interpose('-', 'abc')) == 'a-b-c'


def test_interpose_empty_sequence_raises_stop_iteration_eagerly():
    with pytest.raises(StopIteration):
        interpose(',', [])


def test_interpose_infinite_sequence_is_lazy():
    assert list(itertools.islice(interpose(0, itertools.count()), 5)) == [0, 0, 1, 0, 2]


# ---------------------------------------------------------------------------
# frequencies
# ---------------------------------------------------------------------------

def test_frequencies_counts_each_value():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_empty_input():
    assert frequencies([]) == {}


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_equal_values_of_different_types_merge_under_first_key():
    result = frequencies([1, 1.0, True])
    assert result == {1: 3}
    assert type(next(iter(result))) is int


def test_frequencies_returns_plain_dict():
    assert type(frequencies([1])) is dict


def test_frequencies_unhashable_item_raises_type_error():
    with pytest.raises(TypeError):
        frequencies([[1]])


# ---------------------------------------------------------------------------
# reduceby
# ---------------------------------------------------------------------------

def _iseven(x):
    return x % 2 == 0


def test_reduceby_add_without_init_docstring_example():
    assert reduceby(_iseven, operator.add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_mul_without_init_docstring_example():
    assert reduceby(_iseven, operator.mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_non_callable_key_with_constant_init():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_is_used_as_factory():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(_iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {True: {2, 4}, False: {1, 3}}
    assert type(result[True]) is set


def test_reduceby_none_init_is_a_value_not_a_sentinel():
    result = reduceby(lambda x: x % 2, lambda acc, x: (acc or 0) + x, [1, 2, 3], None)
    assert result == {1: 4, 0: 2}


def test_reduceby_key_by_index_with_constant_init():
    data = [(1, 2), (1, 3), (2, 5)]
    result = reduceby(0, lambda acc, item: acc + item[1], data, 0)
    assert result == {1: 5, 2: 5}


def test_reduceby_single_item_without_init_is_that_item():
    assert reduceby(_identity, operator.add, [7]) == {7: 7}


def test_reduceby_empty_sequence_returns_empty_dict():
    assert reduceby(_identity, operator.add, []) == {}


def test_reduceby_returns_plain_dict():
    assert type(reduceby(_iseven, operator.add, [1])) is dict


# ---------------------------------------------------------------------------
# iterate
# ---------------------------------------------------------------------------

def test_iterate_increment_sequence():
    assert list(itertools.islice(iterate(lambda x: x + 1, 0), 3)) == [0, 1, 2]


def test_iterate_powers_of_two():
    assert list(itertools.islice(iterate(lambda x: x * 2, 1), 4)) == [1, 2, 4, 8]


def test_iterate_does_not_call_func_before_it_is_needed():
    calls = []

    def f(x):
        calls.append(x)
        return x + 1

    gen = iterate(f, 0)
    assert calls == []
    assert next(gen) == 0
    assert calls == []
    assert next(gen) == 1
    assert calls == [0]
    assert next(gen) == 2
    assert calls == [0, 1]


def test_iterate_returns_generator():
    gen = iterate(_identity, 1)
    assert iter(gen) is gen


# ---------------------------------------------------------------------------
# sliding_window
# ---------------------------------------------------------------------------

def test_sliding_window_pairs_docstring_example():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_triples():
    assert list(sliding_window(3, [1, 2, 3, 4])) == [(1, 2, 3), (2, 3, 4)]


def test_sliding_window_size_one_gives_singletons():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_larger_than_sequence_is_empty():
    assert list(sliding_window(5, [1, 2])) == []


def test_sliding_window_empty_sequence_is_empty():
    assert list(sliding_window(2, [])) == []


def test_sliding_window_zero_size_quirk_is_empty():
    assert list(sliding_window(0, [1, 2])) == []


def test_sliding_window_negative_size_raises_value_error():
    with pytest.raises(ValueError):
        sliding_window(-1, [1])


def test_sliding_window_infinite_input_is_lazy():
    result = sliding_window(2, itertools.count())
    assert list(itertools.islice(result, 3)) == [(0, 1), (1, 2), (2, 3)]


def test_sliding_window_mean_docstring_example():
    mean = lambda seq: float(sum(seq)) / len(seq)
    assert list(map(mean, sliding_window(2, [1, 2, 3, 4]))) == [1.5, 2.5, 3.5]


# ---------------------------------------------------------------------------
# partition
# ---------------------------------------------------------------------------

def test_partition_even_division_docstring_example():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_final_tuple_by_default():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_final_tuple_with_none():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pads_with_falsy_zero():
    assert list(partition(2, [1, 2, 3], pad=0)) == [(1, 2), (3, 0)]


def test_partition_empty_sequence():
    assert list(partition(3, [])) == []


def test_partition_size_one():
    assert list(partition(1, [1, 2])) == [(1,), (2,)]


def test_partition_size_larger_than_sequence_without_pad_is_empty():
    assert list(partition(5, [1, 2])) == []


def test_partition_size_larger_than_sequence_with_pad_fills_once():
    assert list(partition(5, [1, 2], pad=None)) == [(1, 2, None, None, None)]


def test_partition_size_zero_quirk_is_empty():
    assert list(partition(0, [1, 2])) == []


def test_partition_works_on_infinite_iterator():
    assert list(itertools.islice(partition(2, itertools.count()), 2)) == [(0, 1), (2, 3)]


# ---------------------------------------------------------------------------
# partition_all
# ---------------------------------------------------------------------------

def test_partition_all_even_division_docstring_example():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_short_final_tuple_docstring_example():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_three_with_remainder_two():
    assert list(partition_all(3, [1, 2, 3, 4, 5, 6, 7, 8])) == [(1, 2, 3), (4, 5, 6), (7, 8)]


def test_partition_all_empty_sequence():
    assert list(partition_all(2, [])) == []


def test_partition_all_single_element_with_len():
    assert list(partition_all(2, [1])) == [(1,)]


def test_partition_all_exact_single_group():
    assert list(partition_all(3, [1, 2, 3])) == [(1, 2, 3)]


def test_partition_all_preserves_none_values_as_data():
    assert list(partition_all(2, [1, None])) == [(1, None)]


def test_partition_all_size_zero_quirk_is_empty():
    assert list(partition_all(0, [1, 2])) == []


def test_partition_all_iterator_short_final_group_uses_binary_search():
    assert list(partition_all(2, iter([1, 2, 3, 4, 5]))) == [(1, 2), (3, 4), (5,)]


def test_partition_all_iterator_three_with_remainder_one():
    assert list(partition_all(3, iter(range(7)))) == [(0, 1, 2), (3, 4, 5), (6,)]


def test_partition_all_iterator_single_short_group():
    assert list(partition_all(4, iter([0, 1]))) == [(0, 1)]


def test_partition_all_iterator_single_element_short_group():
    assert list(partition_all(4, iter([0]))) == [(0,)]


def test_partition_all_iterator_exact_groups_take_else_branch():
    assert list(partition_all(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_iterator_empty():
    assert list(partition_all(2, iter([]))) == []


# ---------------------------------------------------------------------------
# count
# ---------------------------------------------------------------------------

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_empty_string():
    assert count('') == 0


def test_count_empty_tuple():
    assert count(()) == 0


def test_count_iterator_consumes_and_counts():
    assert count(iter([1, 2])) == 2


def test_count_generator():
    assert count(x for x in range(4)) == 4


def test_count_map_object_without_len():
    assert count(map(str, [1, 2])) == 2


def test_count_range_uses_len():
    assert count(range(5)) == 5


def test_count_dict_counts_keys():
    assert count({'a': 1}) == 1


def test_count_object_with_len_uses_len_not_iteration():
    assert count(_Sized()) == 7


# ---------------------------------------------------------------------------
# pluck
# ---------------------------------------------------------------------------

def test_pluck_docstring_example_single_key():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_docstring_example_list_of_indices():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index():
    assert list(pluck(0, [[1, 2], [3, 4]])) == [1, 3]


def test_pluck_single_element_list_returns_one_tuples():
    assert list(pluck(['a'], [{'a': 1}])) == [(1,)]


def test_pluck_empty_list_index_returns_empty_tuples():
    assert list(pluck([], [[1]])) == [()]


def test_pluck_without_default_missing_key_raises_key_error_when_consumed():
    result = pluck('name', [{}])
    with pytest.raises(KeyError):
        list(result)


def test_pluck_with_default_uses_default_for_missing_key():
    assert list(pluck('x', [{'x': 1}, {}], 0)) == [1, 0]


def test_pluck_with_default_and_list_index_fills_missing_fields():
    data = [{'name': 'Alice'}]
    assert list(pluck(['name', 'age'], data, None)) == [('Alice', None)]


def test_pluck_with_default_on_sequence_out_of_range():
    assert list(pluck(5, [[1]], 'd')) == ['d']


def test_pluck_with_default_returns_lazy_generator():
    calls = []

    class Recorder(dict):
        def get(self, key, default=None):  # pragma: no cover - not used
            calls.append(key)
            return default

    result = pluck('x', [{'x': 1}], 0)
    assert calls == []
    assert list(result) == [1]


def test_pluck_without_default_returns_lazy_map():
    result = pluck('x', [{'x': 1}])
    assert iter(result) is result


# ---------------------------------------------------------------------------
# getter (helper used by groupby, join, reduceby, pluck, topk)
# ---------------------------------------------------------------------------

def test_getter_integer_index():
    assert getter(0)('abc') == 'a'


def test_getter_string_key():
    assert getter('a')({'a': 1}) == 1


def test_getter_single_element_list_returns_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_single_index_list_returns_tuple():
    assert getter([0])([5, 6]) == (5,)


def test_getter_multiple_keys_returns_tuple():
    assert getter(['a', 'b'])({'a': 1, 'b': 2}) == (1, 2)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])({'a': 1}) == ()


def test_getter_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        getter('z')({'a': 1})


def test_getter_out_of_range_index_raises_index_error():
    with pytest.raises(IndexError):
        getter(5)([1])


# ---------------------------------------------------------------------------
# join
# ---------------------------------------------------------------------------

def test_join_inner_with_index_keys_matches_only_common_keys():
    left = [('a', 1), ('b', 2)]
    right = [('a', 9), ('c', 3)]
    assert list(join(0, left, 0, right)) == [(('a', 1), ('a', 9))]


def test_join_inner_yields_all_left_matches_for_each_right_item():
    left = [('x', 2), ('y', 2)]
    assert list(join(lambda t: t[1], left, _identity, [2])) == [
        (('x', 2), 2),
        (('y', 2), 2),
    ]


def test_join_inner_follows_right_sequence_order():
    assert list(join(_identity, [1, 2], _identity, [2, 1])) == [(2, 2), (1, 1)]


def test_join_inner_no_matches_is_empty():
    assert list(join(_identity, [1], _identity, [2])) == []


def test_join_inner_drops_unmatched_left_items():
    assert list(join(_identity, [1, 9], _identity, [1, 5])) == [(1, 1)]


def test_join_inner_with_non_callable_index_keys_on_both_sides():
    assert list(join(1, [('a', 'x')], 0, [('x', 'b')])) == [(('a', 'x'), ('x', 'b'))]


def test_join_right_outer_pairs_unmatched_right_with_left_default():
    assert list(join(_identity, [1], _identity, [1, 5], left_default=None)) == [
        (1, 1),
        (None, 5),
    ]


def test_join_right_outer_drops_unmatched_left_items():
    assert list(join(_identity, [1, 9], _identity, [1], left_default=None)) == [(1, 1)]


def test_join_left_outer_pairs_unmatched_left_with_right_default():
    assert list(join(_identity, [1, 2], _identity, [2], right_default=None)) == [
        (2, 2),
        (1, None),
    ]


def test_join_left_outer_with_no_right_matches():
    assert list(join(_identity, [1], _identity, [], right_default=None)) == [(1, None)]


def test_join_full_outer_docstring_example():
    result = join(
        _identity, [1, 2, 3],
        _identity, [2, 3, 4],
        left_default=None, right_default=None,
    )
    assert list(result) == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_inner_is_lazy_on_infinite_right_side():
    result = join(_identity, [1, 2], _identity, itertools.count(1))
    assert list(itertools.islice(result, 2)) == [(1, 1), (2, 2)]


def test_join_unhashable_left_key_raises_type_error():
    with pytest.raises(TypeError):
        list(join(_identity, [[1]], _identity, [1]))


# ---------------------------------------------------------------------------
# diff
# ---------------------------------------------------------------------------

def test_diff_docstring_example_without_default():
    assert list(diff([1, 2, 3], [1, 2, 10, 100])) == [(3, 10)]


def test_diff_with_default_pads_shorter_sequence():
    assert list(diff([1, 2, 3], [1, 2, 10, 100], default=None)) == [(3, 10), (None, 100)]


def test_diff_with_key_docstring_example():
    result = diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower)
    assert list(result) == [('bananas', 'Oranges')]


def test_diff_key_can_make_items_equal():
    assert list(diff([-1], [1], key=abs)) == []


def test_diff_without_key_detects_difference():
    assert list(diff([-1], [1])) == [(-1, 1)]


def test_diff_single_list_argument_of_sequences():
    assert list(diff([[1, 2], [1, 3]])) == [(2, 3)]


def test_diff_three_sequences():
    assert list(diff([1, 2], [1, 3], [1, 2])) == [(2, 3, 2)]


def test_diff_equal_values_of_different_types_are_equal():
    assert list(diff([1], [1.0])) == []


def test_diff_default_on_mismatched_lengths_reports_extra_item():
    assert list(diff([1], [1, 1], default=None)) == [(None, 1)]


def test_diff_two_empty_sequences_is_empty():
    assert list(diff([], [])) == []


def test_diff_no_arguments_raises_type_error():
    with pytest.raises(TypeError):
        list(diff())


def test_diff_single_tuple_argument_raises_type_error():
    with pytest.raises(TypeError):
        list(diff((1, 2)))


def test_diff_single_list_of_one_sequence_raises_type_error():
    with pytest.raises(TypeError):
        list(diff([[1]]))


# ---------------------------------------------------------------------------
# topk
# ---------------------------------------------------------------------------

def test_topk_docstring_example():
    assert topk(2, [1, 100, 10, 1000]) == (1000, 100)


def test_topk_with_key_function_docstring_example():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_with_index_key():
    assert topk(1, [(1, 'a'), (3, 'b'), (2, 'c')], key=0) == ((3, 'b'),)


def test_topk_with_negating_key_returns_smallest():
    assert topk(2, [1, 2, 3], key=lambda x: -x) == (1, 2)


def test_topk_zero_returns_empty_tuple():
    assert topk(0, [1, 2]) == ()


def test_topk_empty_input_returns_empty_tuple():
    assert topk(1, []) == ()


def test_topk_k_larger_than_input_returns_all_sorted_descending():
    assert topk(5, [3, 1]) == (3, 1)


def test_topk_accepts_iterator():
    assert topk(2, iter([5, 9, 1])) == (9, 5)


def test_topk_keeps_duplicates():
    assert topk(3, [2, 2, 1]) == (2, 2, 1)


def test_topk_returns_tuple():
    assert isinstance(topk(1, [1]), tuple)


# ---------------------------------------------------------------------------
# peek / peekn
# ---------------------------------------------------------------------------

def test_peek_docstring_example():
    seq = [0, 1, 2, 3, 4]
    head, seq = peek(seq)
    assert head == 0
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peek_on_iterator_consumes_only_first_element_from_original():
    original = iter([1, 2, 3])
    head, rest_seq = peek(original)
    assert head == 1
    # next(original) consumes 2 from the shared iterator, so rest_seq
    # yields the peeked 1 followed by the remaining 3.
    assert next(original) == 2
    assert list(rest_seq) == [1, 3]


def test_peek_empty_sequence_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_docstring_example():
    seq = [0, 1, 2, 3, 4]
    first_two, seq = peekn(2, seq)
    assert first_two == (0, 1)
    assert list(seq) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple_and_full_sequence():
    head, seq = peekn(0, [1, 2])
    assert head == ()
    assert list(seq) == [1, 2]


def test_peekn_more_than_length_returns_available_items():
    head, seq = peekn(5, [1, 2])
    assert head == (1, 2)
    assert list(seq) == [1, 2]


def test_peekn_empty_sequence():
    head, seq = peekn(2, [])
    assert head == ()
    assert list(seq) == []


def test_peekn_on_iterator_consumes_from_original():
    original = iter(range(5))
    head, rest_seq = peekn(2, original)
    assert head == (0, 1)
    # next(original) consumes 2, so the rest of the chain is the peeked
    # (0, 1) followed by the unconsumed 3 and 4.
    assert next(original) == 2
    assert list(rest_seq) == [0, 1, 3, 4]


def test_peekn_returns_tuple_type():
    head, _ = peekn(1, [1])
    assert type(head) is tuple


# ---------------------------------------------------------------------------
# random_sample
# ---------------------------------------------------------------------------

def test_random_sample_seeded_docstring_example():
    seq = list(range(100))
    expected = [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
    assert list(random_sample(0.1, seq, random_state=2016)) == expected


def test_random_sample_same_seed_is_reproducible():
    seq = list(range(100))
    first_run = list(random_sample(0.1, seq, random_state=42))
    second_run = list(random_sample(0.1, seq, random_state=42))
    assert first_run == second_run


def test_random_sample_random_instance_matches_integer_seed():
    seq = list(range(100))
    by_int = list(random_sample(0.1, seq, random_state=2016))
    by_instance = list(random_sample(0.1, seq, random_state=random.Random(2016)))
    assert by_int == by_instance


def test_random_sample_uses_strict_less_than_comparison():
    # 0.5 < 0.5 is False, so the item is excluded.
    assert list(random_sample(0.5, ['a'], random_state=_FakeRandom([0.5]))) == []


def test_random_sample_keeps_items_below_probability():
    fake = _FakeRandom([0.1, 0.9, 0.4, 0.6])
    result = list(random_sample(0.5, ['a', 'b', 'c', 'd'], random_state=fake))
    assert result == ['a', 'c']


def test_random_sample_probability_zero_keeps_nothing():
    assert list(random_sample(0.0, ['a'], random_state=_FakeRandom([0.0]))) == []


def test_random_sample_probability_one_keeps_everything():
    assert list(random_sample(1.0, ['a'], random_state=_FakeRandom([0.999]))) == ['a']


def test_random_sample_probability_zero_without_state_is_empty():
    assert list(random_sample(0, range(5))) == []


def test_random_sample_probability_one_without_state_keeps_all():
    assert list(random_sample(1.0, range(3))) == [0, 1, 2]


def test_random_sample_empty_sequence():
    assert list(random_sample(0.5, [], random_state=_FakeRandom([]))) == []


def test_random_sample_is_lazy():
    fake = _FakeRandom([0.1, 0.1, 0.1])
    result = random_sample(0.5, [1, 2, 3], random_state=fake)
    assert fake.calls == 0
    assert iter(result) is result
    assert list(result) == [1, 2, 3]
    assert fake.calls == 3


def test_random_sample_zero_seed_matches_random_zero():
    seq = list(range(50))
    by_int = list(random_sample(0.2, seq, random_state=0))
    by_instance = list(random_sample(0.2, seq, random_state=random.Random(0)))
    assert by_int == by_instance

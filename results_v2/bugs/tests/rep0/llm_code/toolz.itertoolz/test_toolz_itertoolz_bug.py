import itertools
import operator
from itertools import islice
from random import Random

import pytest

import toolz.itertoolz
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
    _get,
    _merge_sorted_binary,
    _merge_sorted_binary_key,
)


def identity(x):
    return x


def iseven(x):
    return x % 2 == 0


class _FakeRandom:
    """Object exposing ``random()`` that replays a fixed list of floats."""

    def __init__(self, values):
        self._values = iter(values)
        self.calls = 0

    def random(self):
        self.calls += 1
        return next(self._values)


@pytest.fixture
def working_groupby(monkeypatch):
    """
    Replace the module-level groupby with a correct implementation so that the
    branches of join() that sit after the groupby call can be exercised.
    """

    def _groupby(key, seq):
        if not callable(key):
            key = getter(key)
        out = {}
        for item in seq:
            out.setdefault(key(item), []).append(item)
        return out

    monkeypatch.setattr(toolz.itertoolz, "groupby", _groupby)


# ---------------------------------------------------------------- module level

def test_module_all_lists_public_api_in_order():
    assert toolz.itertoolz.__all__ == (
        'remove', 'accumulate', 'groupby', 'merge_sorted', 'interleave',
        'unique', 'isiterable', 'isdistinct', 'take', 'drop', 'take_nth',
        'first', 'second', 'nth', 'last', 'get', 'concat', 'concatv',
        'mapcat', 'cons', 'interpose', 'frequencies', 'reduceby', 'iterate',
        'sliding_window', 'partition', 'partition_all', 'count', 'pluck',
        'join', 'tail', 'diff', 'topk', 'peek', 'peekn', 'random_sample',
    )


def test_no_pad_sentinel_value():
    assert toolz.itertoolz.no_pad == '__no__pad__'


# ---------------------------------------------------------------- remove

def test_remove_drops_items_where_predicate_is_true():
    assert list(remove(iseven, [1, 2, 3, 4])) == [1, 3]


def test_remove_empty_input_gives_empty_result():
    assert list(remove(iseven, [])) == []


def test_remove_none_predicate_removes_truthy_items():
    # filterfalse(None, ...) keeps falsy items.
    assert list(remove(None, [0, 1, '', 'a', None])) == [0, '', None]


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


def test_accumulate_initial_zero_is_used_as_a_value():
    assert list(accumulate(operator.add, [1, 2], 0)) == [0, 1, 3]


def test_accumulate_initial_none_is_used_as_a_value():
    assert list(accumulate(lambda a, b: (a or 0) + b, [1, 2], None)) == [None, 1, 3]


def test_accumulate_strings_concatenate():
    assert list(accumulate(operator.add, ['a', 'b', 'c'])) == ['a', 'ab', 'abc']


def test_accumulate_accepts_iterator_input():
    assert list(accumulate(operator.add, iter([1, 2]))) == [1, 3]


def test_accumulate_is_lazy():
    calls = []

    def binop(a, b):
        calls.append((a, b))
        return a + b

    gen = accumulate(binop, [1, 2, 3])
    assert calls == []
    assert next(gen) == 1
    assert calls == []
    assert next(gen) == 3
    assert calls == [(1, 2)]


# ---------------------------------------------------------------- groupby

def test_groupby_empty_sequence_callable_key_returns_empty_dict():
    assert groupby(len, []) == {}


def test_groupby_empty_sequence_index_key_returns_empty_dict():
    assert groupby('gender', []) == {}


def test_groupby_nonempty_sequence_raises_type_error():
    # The implementation calls None(item) because the defaultdict default is None.
    with pytest.raises(TypeError):
        groupby(len, ['a'])


def test_groupby_nonempty_index_key_raises_type_error():
    with pytest.raises(TypeError):
        groupby('gender', [{'gender': 'F'}])


# ---------------------------------------------------------------- merge_sorted

def test_merge_sorted_no_arguments_returns_empty_iterator():
    assert list(merge_sorted()) == []


def test_merge_sorted_multiple_sequences_returns_only_first_sequence():
    assert list(merge_sorted([1, 3, 5], [2, 4, 6])) == [1, 3, 5]


def test_merge_sorted_multiple_strings_returns_first_string():
    assert list(merge_sorted('abc', 'abc', 'abc')) == ['a', 'b', 'c']


def test_merge_sorted_key_is_ignored_for_multiple_sequences():
    assert list(merge_sorted([2, 3], [1, 3], key=lambda x: x // 3)) == [2, 3]


def test_merge_sorted_multiple_sequences_with_empty_first():
    assert list(merge_sorted([], [1, 2])) == []


def test_merge_sorted_single_sequence_raises_recursion_error():
    with pytest.raises(RecursionError):
        list(merge_sorted([1, 2, 3]))


def test_merge_sorted_single_empty_sequence_raises_recursion_error():
    with pytest.raises(RecursionError):
        list(merge_sorted([]))


def test_merge_sorted_single_sequence_with_key_raises_recursion_error():
    with pytest.raises(RecursionError):
        list(merge_sorted([1, 2], key=lambda x: x))


def test_merge_sorted_multiple_sequences_returns_iterator_not_list():
    result = merge_sorted([1], [2])
    assert next(result) == 1


# ---------------------------------------------------------------- _merge_sorted_binary

def test_merge_sorted_binary_interleaves_two_sequences():
    assert list(_merge_sorted_binary(([1, 3, 5], [2, 4, 6]))) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_binary_single_element_each():
    assert list(_merge_sorted_binary(([1], [2]))) == [1, 2]


def test_merge_sorted_binary_first_seq_larger_values_tail_of_second():
    assert list(_merge_sorted_binary(([3], [1, 2]))) == [1, 2, 3]


def test_merge_sorted_binary_second_seq_drained_before_first_tail():
    assert list(_merge_sorted_binary(([3, 4], [1, 2]))) == [1, 2, 3, 4]


def test_merge_sorted_binary_tail_of_first_after_exhausting_second():
    assert list(_merge_sorted_binary(([1, 2, 5], [3]))) == [1, 2, 3, 5]


def test_merge_sorted_binary_empty_second_yields_first():
    assert list(_merge_sorted_binary(([1, 2], []))) == [1, 2]


def test_merge_sorted_binary_empty_first_yields_second():
    assert list(_merge_sorted_binary(([], [1, 2]))) == [1, 2]


def test_merge_sorted_binary_both_empty_yields_nothing():
    assert list(_merge_sorted_binary(([], []))) == []


def test_merge_sorted_binary_three_sequences():
    assert list(_merge_sorted_binary(([1, 4], [2, 5], [3, 6]))) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_binary_four_sequences():
    assert list(_merge_sorted_binary(([1], [3], [2], [4]))) == [1, 2, 3, 4]


# ---------------------------------------------------------------- _merge_sorted_binary_key

def test_merge_sorted_binary_key_docstring_example():
    key = lambda x: x // 3
    assert list(_merge_sorted_binary_key(([2, 3], [1, 3]), key)) == [2, 1, 3, 3]


def test_merge_sorted_binary_key_identity_interleaves():
    key = lambda x: x
    assert list(_merge_sorted_binary_key(([1, 3, 5], [2, 4, 6]), key)) == [1, 2, 3, 4, 5, 6]


def test_merge_sorted_binary_key_ties_prefer_first_sequence():
    key = lambda t: t[0]
    assert list(_merge_sorted_binary_key(([(1, 'a')], [(1, 'b')]), key)) == [(1, 'a'), (1, 'b')]


def test_merge_sorted_binary_key_second_exhausted_early():
    key = lambda x: x
    assert list(_merge_sorted_binary_key(([3, 4], [1, 2]), key)) == [1, 2, 3, 4]


def test_merge_sorted_binary_key_empty_second_yields_first():
    key = lambda t: t[0]
    assert list(_merge_sorted_binary_key(([(1, 'a')], []), key)) == [(1, 'a')]


def test_merge_sorted_binary_key_empty_first_yields_second():
    key = lambda t: t[0]
    assert list(_merge_sorted_binary_key(([], [(1, 'b')]), key)) == [(1, 'b')]


# ---------------------------------------------------------------- interleave

def test_interleave_two_lists():
    assert list(interleave([[1, 2], [3, 4]])) == [1, 3, 2, 4]


def test_interleave_strings_unequal_length():
    assert ''.join(interleave(('ABC', 'XY'))) == 'AXBYC'


def test_interleave_no_sequences_yields_nothing():
    assert list(interleave([])) == []


def test_interleave_empty_first_sequence_skipped():
    assert list(interleave([[], [1, 2]])) == [1, 2]


def test_interleave_longer_first_sequence_tail():
    assert list(interleave([[1, 2, 3], [4]])) == [1, 4, 2, 3]


def test_interleave_three_single_element_sequences():
    assert list(interleave([[1], [2], [3]])) == [1, 2, 3]


def test_interleave_infinite_sequences_are_lazy():
    seqs = [itertools.count(), itertools.count(100)]
    assert list(islice(interleave(seqs), 6)) == [0, 100, 1, 101, 2, 102]


# ---------------------------------------------------------------- unique

def test_unique_without_duplicates_is_unchanged():
    assert tuple(unique((1, 2, 3))) == (1, 2, 3)


def test_unique_removes_later_duplicates_keeping_first():
    assert list(unique([1, 2, 1, 3])) == [1, 2, 3]


def test_unique_key_function_defines_identity():
    assert list(unique(['cat', 'mouse', 'dog', 'hen'], key=len)) == ['cat', 'mouse']


def test_unique_key_yields_original_item_not_key():
    assert list(unique(['a', 'A', 'b'], key=str.lower)) == ['a', 'b']


def test_unique_empty_input_gives_empty_result():
    assert list(unique([])) == []


def test_unique_treats_equal_numbers_as_duplicates():
    assert list(unique([1, 1.0, True, 2])) == [1, 2]


def test_unique_none_and_zero_are_distinct():
    assert list(unique([None, 0, None, 0])) == [None, 0]


def test_unique_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        list(unique([[1], [1]]))


def test_unique_unhashable_key_result_raises_type_error():
    with pytest.raises(TypeError):
        list(unique([1, 2], key=lambda x: [x]))


def test_unique_is_lazy_over_infinite_input():
    assert list(islice(unique(itertools.count()), 3)) == [0, 1, 2]


# ---------------------------------------------------------------- isiterable

def test_isiterable_list_true():
    assert isiterable([1, 2, 3]) is True


def test_isiterable_string_true():
    assert isiterable('abc') is True


def test_isiterable_int_false():
    assert isiterable(5) is False


def test_isiterable_none_false():
    assert isiterable(None) is False


def test_isiterable_iterator_true():
    assert isiterable(iter([])) is True


# ---------------------------------------------------------------- isdistinct

def test_isdistinct_all_unique_list():
    assert isdistinct([1, 2, 3]) is True


def test_isdistinct_repeated_value_list():
    assert isdistinct([1, 2, 1]) is False


def test_isdistinct_string_with_repeat_is_false():
    assert isdistinct('Hello') is False


def test_isdistinct_string_all_unique_is_true():
    assert isdistinct('World') is True


def test_isdistinct_empty_list_is_true():
    assert isdistinct([]) is True


def test_isdistinct_iterator_all_unique_is_true():
    assert isdistinct(iter([1, 2, 3])) is True


def test_isdistinct_iterator_with_repeat_is_false():
    assert isdistinct(iter([1, 2, 1])) is False


def test_isdistinct_empty_iterator_is_true():
    assert isdistinct(iter([])) is True


def test_isdistinct_non_iterator_collection_uses_set_length():
    assert isdistinct({1, 2}) is True
    assert isdistinct({'a': 1, 'b': 2}) is True


def test_isdistinct_unhashable_non_iterator_raises_type_error():
    with pytest.raises(TypeError):
        isdistinct([[1], [2]])


# ---------------------------------------------------------------- take / drop / take_nth

def test_take_first_n_elements():
    assert list(take(2, [10, 20, 30, 40, 50])) == [10, 20]


def test_take_zero_gives_empty():
    assert list(take(0, [1, 2])) == []


def test_take_more_than_available_gives_all():
    assert list(take(10, [1, 2])) == [1, 2]


def test_take_negative_raises_value_error_eagerly():
    with pytest.raises(ValueError):
        take(-1, [1, 2])


def test_take_is_lazy_over_infinite_iterator():
    assert list(take(3, itertools.count())) == [0, 1, 2]


def test_drop_skips_first_n():
    assert list(drop(2, [10, 20, 30, 40, 50])) == [30, 40, 50]


def test_drop_zero_keeps_everything():
    assert list(drop(0, [1, 2])) == [1, 2]


def test_drop_more_than_available_gives_empty():
    assert list(drop(10, [1, 2])) == []


def test_drop_negative_raises_value_error_eagerly():
    with pytest.raises(ValueError):
        drop(-1, [1, 2])


def test_rest_drops_first_element():
    assert list(rest([1, 2, 3])) == [2, 3]


def test_rest_of_single_element_is_empty():
    assert list(rest([1])) == []


def test_take_nth_every_second_item():
    assert list(take_nth(2, [10, 20, 30, 40, 50])) == [10, 30, 50]


def test_take_nth_one_keeps_everything():
    assert list(take_nth(1, [1, 2, 3])) == [1, 2, 3]


def test_take_nth_three_over_range():
    assert list(take_nth(3, range(10))) == [0, 3, 6, 9]


def test_take_nth_zero_step_raises_value_error_eagerly():
    with pytest.raises(ValueError):
        take_nth(0, [1, 2])


def test_take_nth_negative_step_raises_value_error_eagerly():
    with pytest.raises(ValueError):
        take_nth(-2, [1, 2])


# ---------------------------------------------------------------- first / second / nth / last

def test_first_returns_first_element_of_string():
    assert first('ABC') == 'A'


def test_first_of_iterator():
    assert first(iter([7, 8])) == 7


def test_first_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        first([])


def test_second_returns_second_element():
    assert second('ABC') == 'B'


def test_second_with_single_element_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([1])


def test_second_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        second([])


def test_nth_string_index():
    assert nth(1, 'ABC') == 'B'


def test_nth_tuple_index():
    assert nth(0, (5, 6)) == 5


def test_nth_negative_index_on_list():
    assert nth(-1, [1, 2, 3]) == 3


def test_nth_out_of_range_list_raises_index_error():
    with pytest.raises(IndexError):
        nth(5, [1, 2])


def test_nth_range_uses_sequence_indexing():
    assert nth(2, range(5)) == 2


def test_nth_iterator_consumes_up_to_index():
    it = iter([1, 2, 3, 4])
    assert nth(2, it) == 3
    assert list(it) == [4]


def test_nth_iterator_past_end_raises_stop_iteration():
    with pytest.raises(StopIteration):
        nth(3, iter([1, 2]))


def test_nth_negative_index_on_iterator_raises_value_error():
    with pytest.raises(ValueError):
        nth(-1, iter([1, 2]))


def test_nth_dict_uses_iteration_not_indexing():
    assert nth(1, {'a': 1, 'b': 2}) == 'b'


def test_nth_set_zero_index():
    assert nth(0, {42}) == 42


def test_last_of_list():
    assert last([1, 2, 3]) == 3


def test_last_of_string():
    assert last('ABC') == 'C'


def test_last_of_iterator():
    assert last(iter([1, 2, 3])) == 3


def test_last_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        last([])


def test_last_empty_iterator_raises_index_error():
    with pytest.raises(IndexError):
        last(iter([]))


# ---------------------------------------------------------------- tail

def test_tail_last_n_of_list():
    assert tail(2, [10, 20, 30, 40, 50]) == [40, 50]


def test_tail_zero_returns_whole_list_due_to_negative_zero_slice():
    assert tail(0, [1, 2, 3]) == [1, 2, 3]


def test_tail_negative_n_slices_from_front():
    assert tail(-1, [1, 2, 3]) == [2, 3]


def test_tail_n_larger_than_length_returns_all():
    assert tail(10, [1, 2]) == [1, 2]


def test_tail_string_returns_string_slice():
    assert tail(2, 'ABC') == 'BC'


def test_tail_empty_list_returns_empty_list():
    assert tail(1, []) == []


def test_tail_generator_returns_tuple_of_last_items():
    assert tail(2, iter(range(5))) == (3, 4)


def test_tail_generator_zero_returns_empty_tuple():
    assert tail(0, iter([1, 2, 3])) == ()


def test_tail_generator_negative_raises_value_error():
    with pytest.raises(ValueError):
        tail(-1, iter([1, 2]))


def test_tail_dict_uses_deque_fallback_on_key_error_or_type_error():
    assert tail(2, {'a': 1, 'b': 2, 'c': 3}) == ('b', 'c')


def test_tail_set_uses_deque_fallback():
    assert tail(1, {7}) == (7,)


# ---------------------------------------------------------------- get

def test_get_index_into_string():
    assert get(1, 'ABC') == 'B'


def test_get_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        get(5, 'ABC')


def test_get_out_of_range_with_default_returns_default():
    assert get(5, 'ABC', None) == None  # noqa: E711 - explicit identity check below
    assert get(5, 'ABC', None) is None


def test_get_dict_key():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
    assert get('Alice', phonebook) == '555-1234'


def test_get_missing_dict_key_raises_key_error():
    phonebook = {'Alice': '555-1234'}
    with pytest.raises(KeyError):
        get('Dennis', phonebook)


def test_get_missing_dict_key_with_default():
    phonebook = {'Alice': '555-1234'}
    assert get('Dennis', phonebook, None) is None


def test_get_list_of_indices_on_string_returns_tuple():
    assert get([1, 2], 'ABC') == ('B', 'C')


def test_get_list_of_keys_on_dict_returns_tuple():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678'}
    assert get(['Alice', 'Bob'], phonebook) == ('555-1234', '555-5678')


def test_get_list_of_keys_with_default_fills_missing():
    phonebook = {'Alice': '555-1234', 'Bob': '555-5678'}
    assert get(['Alice', 'Dennis'], phonebook, None) == ('555-1234', None)


def test_get_list_of_missing_keys_without_default_raises_key_error():
    phonebook = {'Alice': '555-1234'}
    with pytest.raises(KeyError):
        get(['Alice', 'Dennis'], phonebook)


def test_get_single_item_list_returns_one_tuple():
    assert get([1], 'ABC') == ('B',)


def test_get_empty_list_without_default_returns_empty_tuple():
    assert get([], 'ABC') == ()


def test_get_empty_list_with_default_returns_empty_tuple():
    assert get([], 'ABC', None) == ()


def test_get_list_with_out_of_range_index_raises_index_error():
    with pytest.raises(IndexError):
        get([0, 10], 'ABC')


def test_get_list_with_out_of_range_index_and_default():
    assert get([0, 10], 'ABC', None) == ('A', None)


def test_get_list_on_list_container():
    assert get([0, 1], [5, 6]) == (5, 6)


def test_get_non_subscriptable_without_default_reraises_type_error():
    with pytest.raises(TypeError):
        get('x', 5)


def test_get_none_index_with_default_returns_default():
    assert get(None, 'ABC', 'd') == 'd'


def test_get_none_index_without_default_raises_type_error():
    with pytest.raises(TypeError):
        get(None, 'ABC')


def test_private_get_returns_item():
    assert _get(0, [9], None) == 9


def test_private_get_index_error_returns_default():
    assert _get(5, [9], 'x') == 'x'


def test_private_get_key_error_returns_default():
    assert _get('k', {}, 0) == 0


def test_private_get_other_error_propagates():
    with pytest.raises(TypeError):
        _get(None, 'abc', None)


# ---------------------------------------------------------------- concat family

def test_concat_flattens_one_level():
    assert list(concat([[], [1], [2, 3]])) == [1, 2, 3]


def test_concat_empty_outer_gives_empty():
    assert list(concat([])) == []


def test_concat_accepts_generator_of_iterables():
    assert list(concat(x for x in [[1], (2,)])) == [1, 2]


def test_concat_non_iterable_element_raises_type_error():
    with pytest.raises(TypeError):
        list(concat([1]))


def test_concat_handles_infinite_first_sequence():
    assert list(islice(concat([itertools.count(), [9]]), 3)) == [0, 1, 2]


def test_concatv_variadic():
    assert list(concatv([], ['a'], ['b', 'c'])) == ['a', 'b', 'c']


def test_concatv_no_arguments_gives_empty():
    assert list(concatv()) == []


def test_concatv_strings():
    assert list(concatv('ab', 'c')) == ['a', 'b', 'c']


def test_mapcat_uppercases_each_inner_sequence():
    result = mapcat(lambda s: [c.upper() for c in s], [['a', 'b'], ['c', 'd', 'e']])
    assert list(result) == ['A', 'B', 'C', 'D', 'E']


def test_mapcat_empty_input_gives_empty():
    assert list(mapcat(lambda x: x, [])) == []


def test_mapcat_duplicates_each_item():
    assert list(mapcat(lambda x: [x, x], [1, 2])) == [1, 1, 2, 2]


def test_cons_prepends_element():
    assert list(cons(1, [2, 3])) == [1, 2, 3]


def test_cons_none_onto_empty():
    assert list(cons(None, [])) == [None]


def test_cons_prepends_to_infinite_sequence():
    assert list(islice(cons(0, itertools.count(1)), 3)) == [0, 1, 2]


# ---------------------------------------------------------------- interpose

def test_interpose_inserts_between_elements():
    assert list(interpose('a', [1, 2, 3])) == [1, 'a', 2, 'a', 3]


def test_interpose_single_element_no_insertion():
    assert list(interpose(0, [5])) == [5]


def test_interpose_none_element():
    assert list(interpose(None, [1, 2])) == [1, None, 2]


def test_interpose_accepts_iterator():
    assert list(interpose('-', iter('ab'))) == ['a', '-', 'b']


def test_interpose_empty_sequence_raises_stop_iteration_eagerly():
    with pytest.raises(StopIteration):
        interpose('a', [])


# ---------------------------------------------------------------- frequencies

def test_frequencies_counts_values():
    result = frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])
    assert result == {'cat': 3, 'ox': 1, 'pig': 2}


def test_frequencies_returns_plain_dict():
    assert type(frequencies('aab')) is dict


def test_frequencies_string_characters():
    assert frequencies('aab') == {'a': 2, 'b': 1}


def test_frequencies_empty_gives_empty_dict():
    assert frequencies([]) == {}


def test_frequencies_unhashable_items_raise_type_error():
    with pytest.raises(TypeError):
        frequencies([[1]])


# ---------------------------------------------------------------- reduceby

def test_reduceby_add_with_predicate_key():
    assert reduceby(iseven, operator.add, [1, 2, 3, 4, 5]) == {False: 9, True: 6}


def test_reduceby_mul_with_predicate_key():
    assert reduceby(iseven, operator.mul, [1, 2, 3, 4, 5]) == {False: 15, True: 8}


def test_reduceby_index_key_with_scalar_init():
    projects = [
        {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
        {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
        {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
        {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
    ]
    result = reduceby('state', lambda acc, x: acc + x['cost'], projects, 0)
    assert result == {'CA': 1200000, 'IL': 2100000}


def test_reduceby_callable_init_creates_fresh_state_per_key():
    def set_add(s, i):
        s.add(i)
        return s

    result = reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)
    assert result == {False: {1, 3}, True: {2, 4}}


def test_reduceby_without_init_uses_first_item_raw():
    result = reduceby(lambda x: x[0], lambda a, b: a + b, ['ab', 'ac', 'bd'])
    assert result == {'a': 'abac', 'b': 'bd'}


def test_reduceby_single_item_group_keeps_raw_item():
    assert reduceby(iseven, operator.add, [2]) == {True: 2}


def test_reduceby_empty_sequence_gives_empty_dict():
    assert reduceby(iseven, operator.add, []) == {}


def test_reduceby_empty_sequence_with_init_gives_empty_dict():
    assert reduceby(iseven, operator.add, [], 0) == {}


def test_reduceby_index_key_with_tuple_items_and_init():
    result = reduceby(0, lambda acc, x: acc + x[1], [(1, 10), (1, 20), (2, 5)], 0)
    assert result == {1: 30, 2: 5}


def test_reduceby_non_callable_init_is_shared_across_keys():
    # A non-callable init is wrapped in a lambda returning the same object,
    # so a mutating binop shares one list between all keys.
    def append(acc, x):
        acc.append(x)
        return acc

    result = reduceby(lambda x: x % 2, append, [1, 2, 3], [])
    assert result[0] is result[1]
    assert result[1] == [1, 2, 3]


def test_reduceby_none_init_is_used_as_value():
    with pytest.raises(TypeError):
        reduceby(lambda x: 'k', lambda a, b: a + b, [1, 2], None)


# ---------------------------------------------------------------- iterate

def test_iterate_yields_repeated_applications():
    assert list(islice(iterate(lambda x: x * 2, 1), 5)) == [1, 2, 4, 8, 16]


def test_iterate_starts_with_initial_value():
    assert next(iterate(lambda x: x + 1, 0)) == 0


def test_iterate_applies_function_lazily():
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


# ---------------------------------------------------------------- sliding_window

def test_sliding_window_pairs():
    assert list(sliding_window(2, [1, 2, 3, 4])) == [(1, 2), (2, 3), (3, 4)]


def test_sliding_window_triples_over_range():
    assert list(sliding_window(3, range(5))) == [(0, 1, 2), (1, 2, 3), (2, 3, 4)]


def test_sliding_window_size_one():
    assert list(sliding_window(1, [1, 2])) == [(1,), (2,)]


def test_sliding_window_size_equal_to_length():
    assert list(sliding_window(2, [1, 2])) == [(1, 2)]


def test_sliding_window_size_larger_than_length_gives_empty():
    assert list(sliding_window(5, [1, 2])) == []


def test_sliding_window_zero_size_gives_empty():
    assert list(sliding_window(0, [1, 2])) == []


def test_sliding_window_negative_size_raises_value_error():
    with pytest.raises(ValueError):
        sliding_window(-1, [1, 2])


def test_sliding_window_accepts_generator():
    assert list(sliding_window(2, (x for x in [1, 2, 3]))) == [(1, 2), (2, 3)]


def test_sliding_window_empty_input():
    assert list(sliding_window(2, [])) == []


# ---------------------------------------------------------------- partition

def test_partition_even_length():
    assert list(partition(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_drops_incomplete_tail_by_default():
    assert list(partition(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4)]


def test_partition_pads_incomplete_tail_with_pad_value():
    assert list(partition(2, [1, 2, 3, 4, 5], pad=None)) == [(1, 2), (3, 4), (5, None)]


def test_partition_pad_string_value():
    assert list(partition(3, [1, 2], pad='x')) == [(1, 2, 'x')]


def test_partition_string_input():
    assert list(partition(2, 'abcd')) == [('a', 'b'), ('c', 'd')]


def test_partition_empty_input():
    assert list(partition(3, [])) == []


def test_partition_empty_input_with_pad():
    assert list(partition(3, [], pad=None)) == []


def test_partition_zero_size_gives_empty():
    assert list(partition(0, [1, 2])) == []


def test_partition_zero_size_with_pad_gives_empty():
    assert list(partition(0, [1, 2], pad=None)) == []


def test_partition_negative_size_gives_empty():
    assert list(partition(-1, [1, 2])) == []


def test_partition_size_larger_than_length_is_dropped():
    assert list(partition(5, [1, 2])) == []


# ---------------------------------------------------------------- partition_all

def test_partition_all_even_length():
    assert list(partition_all(2, [1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_partition_all_keeps_short_final_tuple():
    assert list(partition_all(2, [1, 2, 3, 4, 5])) == [(1, 2), (3, 4), (5,)]


def test_partition_all_exact_single_group():
    assert list(partition_all(3, [1, 2, 3])) == [(1, 2, 3)]


def test_partition_all_single_short_group_list():
    assert list(partition_all(4, [1])) == [(1,)]


def test_partition_all_multiple_full_groups_list():
    assert list(partition_all(2, [1, 2, 3, 4, 5, 6])) == [(1, 2), (3, 4), (5, 6)]


def test_partition_all_empty_input_gives_nothing():
    assert list(partition_all(2, [])) == []


def test_partition_all_iterator_short_final_group_uses_binary_search():
    assert list(partition_all(3, iter([1, 2, 3, 4]))) == [(1, 2, 3), (4,)]


def test_partition_all_iterator_single_element_group():
    assert list(partition_all(4, iter([1]))) == [(1,)]


def test_partition_all_iterator_exact_multiple():
    assert list(partition_all(2, iter([1, 2, 3, 4]))) == [(1, 2), (3, 4)]


def test_partition_all_iterator_partial_group_size_two():
    assert list(partition_all(2, iter([1, 2, 3]))) == [(1, 2), (3,)]


def test_partition_all_zero_size_gives_nothing():
    assert list(partition_all(0, [1, 2])) == []


# ---------------------------------------------------------------- count

def test_count_list():
    assert count([1, 2, 3]) == 3


def test_count_empty_string():
    assert count('') == 0


def test_count_iterator_without_len():
    assert count(iter([1, 2])) == 2


def test_count_generator():
    assert count(x for x in range(4)) == 4


def test_count_dict_uses_len():
    assert count({'a': 1, 'b': 2}) == 2


def test_count_range():
    assert count(range(7)) == 7


# ---------------------------------------------------------------- pluck / getter

def test_pluck_single_key_over_dicts():
    data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
    assert list(pluck('name', data)) == ['Cheese', 'Pies']


def test_pluck_multiple_indices_returns_tuples():
    assert list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]])) == [(1, 2), (4, 5)]


def test_pluck_single_index_over_lists():
    assert list(pluck(0, [[9], [8]])) == [9, 8]


def test_pluck_single_item_list_returns_one_tuples():
    assert list(pluck([0], [[1, 2], [3]])) == [(1,), (3,)]


def test_pluck_empty_list_index_returns_empty_tuples():
    assert list(pluck([], [[1]])) == [()]


def test_pluck_missing_key_with_default_uses_default():
    result = pluck('missing', [{'a': 1}, {'missing': 2}], default=None)
    assert list(result) == [None, 2]


def test_pluck_list_index_with_default():
    result = pluck(['name', 'x'], [{'name': 'A'}], default='-')
    assert list(result) == [('A', '-')]


def test_pluck_integer_index_with_default_out_of_range():
    assert list(pluck(1, [[1, 2], [3]], default=0)) == [2, 0]


def test_pluck_empty_list_index_with_default():
    assert list(pluck([], [[1]], default=0)) == [()]


def test_pluck_empty_sequences_gives_empty():
    assert list(pluck('a', [])) == []


def test_pluck_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck('missing', [{'a': 1}]))


def test_pluck_list_missing_key_without_default_raises_key_error():
    with pytest.raises(KeyError):
        list(pluck(['a', 'z'], [{'a': 1}]))


def test_getter_single_item_list_returns_one_tuple():
    assert getter(['a'])({'a': 1}) == (1,)


def test_getter_empty_list_returns_empty_tuple():
    assert getter([])({'a': 1}) == ()


def test_getter_multi_item_list_returns_tuple_of_items():
    assert getter(['a', 'b'])({'a': 1, 'b': 2, 'c': 3}) == (1, 2)


def test_getter_integer_index_returns_item():
    assert getter(0)([5, 6]) == 5


def test_getter_string_key_returns_value():
    assert getter('a')({'a': 2}) == 2


def test_getter_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        getter('a')({})


def test_getter_single_item_list_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        getter(['a'])({})


# ---------------------------------------------------------------- join (real module)

def test_join_nonempty_left_raises_type_error_because_of_groupby():
    with pytest.raises(TypeError):
        list(join(identity, [1], identity, [1], left_default=None))


def test_join_empty_left_with_left_default_only_yields_nothing():
    assert list(join(identity, [], identity, [1, 2], left_default=None)) == []


def test_join_empty_left_without_defaults_yields_nothing():
    assert list(join(identity, [], identity, [1, 2])) == []


def test_join_empty_left_with_right_default_only_yields_nothing():
    assert list(join(identity, [], identity, [1, 2], right_default=None)) == []


def test_join_empty_left_full_join_pads_unmatched_right():
    result = join(identity, [], identity, [1, 2],
                  left_default=None, right_default=None)
    assert list(result) == [(None, 1), (None, 2)]


def test_join_empty_both_sides_gives_nothing():
    assert list(join(identity, [], identity, [])) == []


# ---------------------------------------------------------------- join (groupby repaired)

def test_join_inner_drops_unmatched_right_items(working_groupby):
    result = join(identity, [1, 2, 3], identity, [2, 3, 4], left_default=None)
    assert list(result) == [(2, 2), (3, 3)]


def test_join_without_defaults_yields_nothing(working_groupby):
    assert list(join(identity, [1, 2, 3], identity, [2, 3, 4])) == []


def test_join_left_join_appends_unmatched_left_with_right_default(working_groupby):
    result = join(identity, [1, 2, 3], identity, [2, 3, 4], right_default=None)
    assert list(result) == [(2, 2), (3, 3), (1, None)]


def test_join_full_join_matches_docstring(working_groupby):
    result = join(identity, [1, 2, 3], identity, [2, 3, 4],
                  left_default=None, right_default=None)
    assert list(result) == [(2, 2), (3, 3), (None, 4), (1, None)]


def test_join_duplicate_left_matches_yield_each_pair(working_groupby):
    result = join(identity, [1, 1], identity, [1], left_default=None)
    assert list(result) == [(1, 1), (1, 1)]


def test_join_left_duplicates_unmatched_with_right_default(working_groupby):
    result = join(identity, [1, 1], identity, [2], right_default=None)
    assert list(result) == [(1, None), (1, None)]


def test_join_non_callable_keys_are_indices(working_groupby):
    result = join(1, [('x', 'k')], 0, [('k', 'v')], left_default=None)
    assert list(result) == [(('x', 'k'), ('k', 'v'))]


def test_join_friends_and_cities_inner(working_groupby):
    friends = [('Alice', 'Edith'),
               ('Alice', 'Zhao'),
               ('Edith', 'Alice'),
               ('Zhao', 'Alice'),
               ('Zhao', 'Edith')]
    cities = [('Alice', 'NYC'),
              ('Alice', 'Chicago'),
              ('Dan', 'Sydney'),
              ('Edith', 'Paris'),
              ('Edith', 'Berlin'),
              ('Zhao', 'Shanghai')]
    result = join(second, friends, first, cities, left_default=None)
    assert list(result) == [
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

def test_diff_truncates_to_shortest_without_default():
    assert list(diff((1, 2, 3), (1, 2, 10, 100))) == [(3, 10)]


def test_diff_default_pads_shorter_sequence():
    assert list(diff((1, 2, 3), (1, 2, 10, 100), default=None)) == [(3, 10), (None, 100)]


def test_diff_key_function_compares_keys():
    result = diff(('apples', 'bananas'), ('Apples', 'Oranges'), key=str.lower)
    assert list(result) == [('bananas', 'Oranges')]


def test_diff_identical_sequences_yield_nothing():
    assert list(diff((1, 2), (1, 2))) == []


def test_diff_three_sequences_all_differ_at_position():
    assert list(diff((1, 2), (1, 3), (1, 4))) == [(2, 3, 4)]


def test_diff_three_sequences_partial_agreement_is_reported():
    assert list(diff((1, 1), (1, 1), (1, 2))) == [(1, 1, 2)]


def test_diff_string_sequences():
    assert list(diff('ab', 'ac')) == [('b', 'c')]


def test_diff_list_first_argument_is_unwrapped_as_sequence_of_sequences():
    assert list(diff([(1, 2), (1, 3)], [(0, 0)])) == [(2, 3)]


def test_diff_list_first_argument_with_default():
    assert list(diff([(1, 2), (1, 3, 9)], [], default=0)) == [(2, 3), (0, 9)]


def test_diff_docstring_list_example_raises_type_error():
    # A list first argument is unwrapped, so zip(*[1, 2, 3]) receives ints.
    with pytest.raises(TypeError):
        list(diff([1, 2, 3], [1, 2, 10, 100]))


def test_diff_single_non_list_sequence_raises_type_error():
    with pytest.raises(TypeError):
        list(diff((1, 2)))


def test_diff_single_list_argument_raises_type_error():
    with pytest.raises(TypeError):
        list(diff([1, 2]))


def test_diff_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        list(diff())


# ---------------------------------------------------------------- topk

def test_topk_identity_key_returns_largest_descending():
    assert topk(2, [1, 100, 10, 1000], key=lambda x: x) == (1000, 100)


def test_topk_without_key_raises_type_error():
    # topk replaces a None key with getter(None), i.e. itemgetter(None).
    with pytest.raises(TypeError):
        topk(2, [1, 100, 10, 1000])


def test_topk_len_key_example():
    assert topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len) == ('Charlie', 'Alice')


def test_topk_k_larger_than_size_returns_all_sorted_descending():
    assert topk(5, [3, 1, 2], key=lambda x: x) == (3, 2, 1)


def test_topk_k_one_returns_maximum_tuple():
    assert topk(1, [3, 9, 2], key=lambda x: x) == (9,)


def test_topk_zero_returns_empty_tuple():
    assert topk(0, [1, 2, 3], key=lambda x: x) == ()


def test_topk_negative_k_returns_empty_tuple():
    assert topk(-1, [1, 2], key=lambda x: x) == ()


def test_topk_accepts_iterator():
    assert topk(2, iter([5, 1, 9, 7]), key=lambda x: x) == (9, 7)


# ---------------------------------------------------------------- peek / peekn

def test_peek_returns_first_and_restored_sequence():
    head, restored = peek([0, 1, 2, 3, 4])
    assert head == 0
    assert list(restored) == [0, 1, 2, 3, 4]


def test_peek_on_iterator_keeps_all_items():
    head, restored = peek(iter([1, 2, 3]))
    assert head == 1
    assert list(restored) == [1, 2, 3]


def test_peek_empty_raises_stop_iteration():
    with pytest.raises(StopIteration):
        peek([])


def test_peekn_returns_tuple_and_restored_sequence():
    head, restored = peekn(2, [0, 1, 2, 3, 4])
    assert head == (0, 1)
    assert list(restored) == [0, 1, 2, 3, 4]


def test_peekn_zero_returns_empty_tuple():
    head, restored = peekn(0, [1, 2])
    assert head == ()
    assert list(restored) == [1, 2]


def test_peekn_more_than_available_returns_what_exists():
    head, restored = peekn(10, [1, 2])
    assert head == (1, 2)
    assert list(restored) == [1, 2]


def test_peekn_consumes_from_iterator_then_restores():
    it = iter(range(5))
    head, restored = peekn(2, it)
    assert head == (0, 1)
    assert list(restored) == [0, 1, 2, 3, 4]


def test_peekn_negative_raises_value_error():
    with pytest.raises(ValueError):
        peekn(-1, [1])


# ---------------------------------------------------------------- random_sample

def test_random_sample_zero_probability_selects_nothing():
    assert list(random_sample(0, range(10))) == []


def test_random_sample_probability_one_selects_everything():
    assert list(random_sample(1.0, [1, 2, 3], random_state=3)) == [1, 2, 3]


def test_random_sample_with_fake_random_object_thresholds_values():
    fake = _FakeRandom([0.1, 0.9, 0.5])
    assert list(random_sample(0.5, ['a', 'b', 'c'], random_state=fake)) == ['a']


def test_random_sample_comparison_is_strict_less_than():
    fake = _FakeRandom([0.5])
    assert list(random_sample(0.5, ['x'], random_state=fake)) == []


def test_random_sample_is_lazy():
    fake = _FakeRandom([0.1, 0.9])
    gen = random_sample(0.5, ['a', 'b'], random_state=fake)
    assert fake.calls == 0
    assert next(gen) == 'a'
    assert fake.calls == 1


def test_random_sample_same_seed_gives_same_sample():
    seq = list(range(100))
    first_run = list(random_sample(0.3, seq, random_state=2016))
    second_run = list(random_sample(0.3, seq, random_state=2016))
    assert first_run == second_run
    assert first_run == sorted(first_run)
    assert set(first_run) <= set(seq)


def test_random_sample_random_object_matches_integer_seed():
    seq = list(range(100))
    from_object = list(random_sample(0.1, seq, random_state=Random(2016)))
    from_seed = list(random_sample(0.1, seq, random_state=2016))
    assert from_object == from_seed

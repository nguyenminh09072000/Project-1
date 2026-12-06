"""Unit tests for toolz.dicttoolz.

Assertions encode the documented intent of each function. Tests marked
"BUG" describe behaviour the docstrings promise but the current
implementation does not deliver, so they are expected to fail.
"""
from collections import OrderedDict

import pytest

import toolz.dicttoolz
from toolz.dicttoolz import (
    merge,
    merge_with,
    valmap,
    keymap,
    itemmap,
    valfilter,
    keyfilter,
    itemfilter,
    assoc,
    dissoc,
    assoc_in,
    update_in,
    get_in,
    _get_factory,
)


def inc(x):
    return x + 1


def _sample(*args, **kwargs):
    pass


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_api():
    assert set(toolz.dicttoolz.__all__) == {
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    }
    assert len(toolz.dicttoolz.__all__) == 13


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict():
    assert _get_factory(_sample, {}) is dict


def test_get_factory_returns_supplied_factory():
    assert _get_factory(_sample, {'factory': OrderedDict}) is OrderedDict


def test_get_factory_consumes_factory_entry_from_kwargs():
    kwargs = {'factory': OrderedDict}
    _get_factory(_sample, kwargs)
    assert kwargs == {}


def test_get_factory_rejects_unexpected_keyword():
    with pytest.raises(TypeError,
                       match=r"_sample\(\) got an unexpected keyword argument 'bad'"):
        _get_factory(_sample, {'bad': 1})


def test_get_factory_rejects_unexpected_keyword_alongside_factory():
    with pytest.raises(TypeError,
                       match=r"_sample\(\) got an unexpected keyword argument 'bad'"):
        _get_factory(_sample, {'factory': dict, 'bad': 1})


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_wins():
    assert merge({'a': 1}, {'a': 2, 'b': 2}, {'a': 3}) == {'a': 3, 'b': 2}


def test_merge_returns_new_dict_object():
    a = {1: 1}
    b = {2: 2}
    result = merge(a, b)
    assert result is not a
    assert result is not b
    assert type(result) is dict


def test_merge_does_not_mutate_inputs():
    a = {1: 1}
    b = {1: 2}
    merge(a, b)
    assert a == {1: 1}
    assert b == {1: 2}


def test_merge_two_empty_dicts_gives_empty_dict():
    assert merge({}, {}) == {}


def test_merge_with_empty_second_dict_keeps_first():
    assert merge({1: 2}, {}) == {1: 2}


def test_merge_single_empty_dict_gives_empty_dict():
    assert merge({}) == {}


def test_merge_single_dict_argument_is_copied():
    # BUG: single Mapping argument is unpacked into its keys, so
    # rv.update(<key>) raises TypeError instead of copying the dict.
    assert merge({1: 2}) == {1: 2}


def test_merge_list_of_dicts_single_argument():
    assert merge([{1: 2}, {3: 4}]) == {1: 2, 3: 4}


def test_merge_list_with_one_dict_single_argument():
    assert merge([{1: 2}]) == {1: 2}


def test_merge_no_arguments_returns_empty_dict():
    # BUG: dicts[0] is evaluated with an empty tuple -> IndexError.
    assert merge() == {}


def test_merge_factory_keyword_builds_requested_type():
    result = merge({1: 2}, {3: 4}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {1: 2, 3: 4}


def test_merge_factory_keyword_with_list_argument():
    result = merge([{1: 2}, {3: 4}], factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {1: 2, 3: 4}


def test_merge_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"merge\(\) got an unexpected keyword argument 'bogus'"):
        merge({1: 2}, {3: 4}, bogus=1)


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_shared_keys():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_keeps_keys_unique_to_one_dict():
    assert merge_with(sum, {1: 1}, {2: 2}) == {1: 1, 2: 2}


def test_merge_with_passes_values_as_list_in_order():
    result = merge_with(lambda xs: xs, {1: 'a', 2: 'b'}, {1: 'c'})
    assert result == {1: ['a', 'c'], 2: ['b']}


def test_merge_with_three_dicts_collects_all_values():
    assert merge_with(len, {1: 'a'}, {1: 'b'}, {1: 'c'}) == {1: 3}


def test_merge_with_calls_func_once_per_key_in_order():
    calls = []

    def recorder(xs):
        calls.append(list(xs))
        return sum(xs)

    merge_with(recorder, {1: 1, 2: 2}, {1: 3})
    assert calls == [[1, 3], [2]]


def test_merge_with_list_argument_of_dicts():
    assert merge_with(sum, [{1: 1}, {1: 2}]) == {1: 3}


def test_merge_with_empty_dict_argument_gives_empty_dict():
    assert merge_with(sum, {}) == {}


def test_merge_with_no_dicts_returns_empty_dict():
    # BUG: dicts[0] is evaluated with an empty tuple -> IndexError.
    assert merge_with(sum) == {}


def test_merge_with_single_dict_applies_func_to_singleton_lists():
    # BUG: a single Mapping argument is unpacked into its keys, so
    # d.items() is called on a key and raises AttributeError.
    assert merge_with(len, {'a': 'xyz'}) == {'a': 1}


def test_merge_with_factory_keyword_builds_requested_type():
    result = merge_with(sum, {1: 1}, {1: 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {1: 3}


def test_merge_with_does_not_mutate_inputs():
    a = {1: 1}
    b = {1: 2}
    merge_with(sum, a, b)
    assert a == {1: 1}
    assert b == {1: 2}


def test_merge_with_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"merge_with\(\) got an unexpected keyword argument 'bogus'"):
        merge_with(sum, {1: 1}, {1: 2}, bogus=1)


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_values():
    assert valmap(inc, {'a': 1, 'b': 2}) == {'a': 2, 'b': 3}


def test_valmap_keeps_keys_unchanged():
    assert valmap(lambda v: v * 2, {10: 1, 20: 2}) == {10: 2, 20: 4}


def test_valmap_empty_dict_gives_empty_dict():
    assert valmap(inc, {}) == {}


def test_valmap_calls_func_once_per_value_in_order():
    seen = []

    def rec(v):
        seen.append(v)
        return v

    valmap(rec, {'a': 1, 'b': 2})
    assert seen == [1, 2]


def test_valmap_default_factory_is_dict():
    assert type(valmap(inc, {'a': 1})) is dict


def test_valmap_factory_keyword_builds_requested_type():
    result = valmap(inc, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 2}


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(inc, d)
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_keys():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_keeps_values_unchanged():
    assert keymap(str, {1: [1, 2]}) == {'1': [1, 2]}


def test_keymap_key_collision_last_value_wins():
    assert keymap(lambda k: 0, {1: 'a', 2: 'b'}) == {0: 'b'}


def test_keymap_empty_dict_gives_empty_dict():
    assert keymap(str, {}) == {}


def test_keymap_factory_keyword_builds_requested_type():
    result = keymap(str.upper, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'A': 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'Alice': 10, 'Bob': 20})
    assert result == {10: 'Alice', 20: 'Bob'}


def test_itemmap_can_transform_key_and_value():
    assert itemmap(lambda kv: (kv[0] * 2, kv[1] + 1), {1: 1, 2: 2}) == {2: 2, 4: 3}


def test_itemmap_func_receives_key_value_tuples():
    seen = []

    def rec(item):
        seen.append(item)
        return item

    result = itemmap(rec, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]
    assert result == {'a': 1, 'b': 2}


def test_itemmap_empty_dict_gives_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_factory_keyword_builds_requested_type():
    result = itemmap(lambda kv: kv, {1: 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {1: 2}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def _iseven(x):
    return x % 2 == 0


def test_valfilter_keeps_items_with_matching_values():
    assert valfilter(_iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_all_rejected_gives_empty_dict():
    assert valfilter(lambda v: False, {1: 1, 2: 3}) == {}


def test_valfilter_all_accepted_keeps_everything():
    assert valfilter(lambda v: True, {1: 1, 2: 3}) == {1: 1, 2: 3}


def test_valfilter_empty_dict_gives_empty_dict():
    assert valfilter(_iseven, {}) == {}


def test_valfilter_predicate_receives_values_in_order():
    seen = []

    def rec(v):
        seen.append(v)
        return True

    valfilter(rec, {1: 2, 2: 3, 3: 4, 4: 5})
    assert seen == [2, 3, 4, 5]


def test_valfilter_factory_keyword_builds_requested_type():
    result = valfilter(_iseven, {1: 2, 2: 3}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {1: 2}


def test_valfilter_does_not_mutate_input():
    d = {1: 2, 2: 3}
    valfilter(_iseven, d)
    assert d == {1: 2, 2: 3}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_with_matching_keys():
    assert keyfilter(_iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_ignores_values():
    assert keyfilter(lambda k: k == 'a', {'a': 0, 'b': 0}) == {'a': 0}


def test_keyfilter_predicate_receives_keys_in_order():
    seen = []

    def rec(k):
        seen.append(k)
        return True

    keyfilter(rec, {1: 2, 2: 3, 3: 4, 4: 5})
    assert seen == [1, 2, 3, 4]


def test_keyfilter_none_match_gives_empty_dict():
    assert keyfilter(lambda k: False, {1: 2}) == {}


def test_keyfilter_empty_dict_gives_empty_dict():
    assert keyfilter(_iseven, {}) == {}


def test_keyfilter_factory_keyword_builds_requested_type():
    result = keyfilter(_iseven, {2: 3}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {2: 3}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def _isvalid(item):
    k, v = item
    return k % 2 == 0 and v < 4


def test_itemfilter_keeps_items_matching_predicate():
    assert itemfilter(_isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []

    def rec(item):
        seen.append(item)
        return False

    itemfilter(rec, {1: 2, 2: 3})
    assert seen == [(1, 2), (2, 3)]


def test_itemfilter_all_rejected_gives_empty_dict():
    assert itemfilter(lambda item: False, {1: 2}) == {}


def test_itemfilter_empty_dict_gives_empty_dict():
    assert itemfilter(_isvalid, {}) == {}


def test_itemfilter_factory_keyword_builds_requested_type():
    result = itemfilter(lambda item: True, {1: 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {1: 2}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_overwrites_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_does_not_mutate_original():
    d = {'x': 1}
    assoc(d, 'x', 2)
    assert d == {'x': 1}


def test_assoc_returns_new_object():
    d = {'x': 1}
    result = assoc(d, 'x', 1)
    assert result is not d
    assert result == {'x': 1}


def test_assoc_on_empty_dict():
    assert assoc({}, 'a', None) == {'a': None}


def test_assoc_falsy_value_is_stored():
    assert assoc({}, 'k', 0) == {'k': 0}


def test_assoc_positional_factory_builds_requested_type():
    result = assoc({'x': 1}, 'y', 2, OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'x': 1, 'y': 2}


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_all_keys():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_copy():
    d = {'x': 1}
    result = dissoc(d)
    assert result == {'x': 1}
    assert result is not d


def test_dissoc_small_key_count_branch_removes_only_given_key():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'a', 'b') == {'c': 3, 'd': 4, 'e': 5}


def test_dissoc_large_key_count_branch_removes_only_given_keys():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'a', 'b', 'c') == {'d': 4, 'e': 5}


def test_dissoc_large_key_count_branch_removes_all_keys():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'a', 'b', 'c', 'd') == {'e': 5}


def test_dissoc_large_key_count_branch_ignores_missing_keys():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'a', 'b', 'z', 'y') == {'c': 3, 'd': 4, 'e': 5}


def test_dissoc_small_key_count_branch_ignores_missing_key():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'z') == d


def test_dissoc_empty_dict_no_keys():
    assert dissoc({}) == {}


def test_dissoc_empty_dict_with_key():
    assert dissoc({}, 'a') == {}


def test_dissoc_does_not_mutate_input():
    d = {'x': 1, 'y': 2}
    dissoc(d, 'y')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_factory_keyword_builds_requested_type():
    result = dissoc({'x': 1, 'y': 2}, 'y', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'x': 1}


def test_dissoc_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"dissoc\(\) got an unexpected keyword argument 'bogus'"):
        dissoc({'x': 1}, 'x', bogus=1)


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_replaces_existing_top_level_key():
    assert assoc_in({'a': 1}, ['a'], 2) == {'a': 2}


def test_assoc_in_replaces_existing_nested_key():
    assert assoc_in({'a': {'b': 1}}, ['a', 'b'], 2) == {'a': {'b': 2}}


def test_assoc_in_preserves_sibling_keys():
    assert assoc_in({'a': {'b': 1, 'c': 3}}, ['a', 'b'], 2) == {'a': {'b': 2, 'c': 3}}


def test_assoc_in_does_not_mutate_original():
    d = {'a': {'b': 1}}
    assoc_in(d, ['a', 'b'], 2)
    assert d == {'a': {'b': 1}}


def test_assoc_in_none_value_is_stored():
    assert assoc_in({'a': 1}, ['a'], None) == {'a': None}


def test_assoc_in_positional_factory_builds_requested_type():
    result = assoc_in({'a': 1}, ['a'], 2, OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 2}


def test_assoc_in_missing_top_level_key_is_added():
    # BUG: update_in tests `k not in d` on the wrong branch, so it calls
    # d[k] for a missing key and raises KeyError.
    assert assoc_in({}, ['a'], 1) == {'a': 1}


def test_assoc_in_missing_nested_key_is_added():
    assert assoc_in({'a': {'b': 1}}, ['a', 'c'], 2) == {'a': {'b': 1, 'c': 2}}


def test_assoc_in_creates_intermediate_dicts():
    assert assoc_in({}, ['x', 'y'], 5) == {'x': {'y': 5}}


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_applies_func_to_existing_top_level_value():
    # BUG: existing key takes the func(default) branch, so inc(None) raises.
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_applies_func_to_existing_value():
    assert update_in({'a': 5}, ['a'], lambda x: x * 2) == {'a': 10}


def test_update_in_func_receives_existing_value():
    seen = []

    def rec(x):
        seen.append(x)
        return x

    result = update_in({'a': 5}, ['a'], rec)
    assert seen == [5]
    assert result == {'a': 5}


def test_update_in_applies_func_to_existing_nested_value():
    assert update_in({'a': {'b': 1}}, ['a', 'b'], inc) == {'a': {'b': 2}}


def test_update_in_missing_key_uses_default():
    assert update_in({}, ['a'], inc, 0) == {'a': 1}


def test_update_in_missing_key_default_none_passed_to_func():
    assert update_in({}, ['a'], lambda x: x) == {'a': None}


def test_update_in_func_receives_default_for_missing_key():
    seen = []

    def rec(x):
        seen.append(x)
        return x

    result = update_in({}, ['a'], rec, default='dflt')
    assert seen == ['dflt']
    assert result == {'a': 'dflt'}


def test_update_in_creates_nested_path_for_missing_keys():
    assert update_in({}, [1, 2, 3], str, default='bar') == {1: {2: {3: 'bar'}}}


def test_update_in_preserves_unrelated_keys_when_creating_path():
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {1: 'foo', 2: {3: {4: 1}}}


def test_update_in_accepts_tuple_keys():
    assert update_in({'a': 1}, ('a',), lambda x: 2) == {'a': 2}


def test_update_in_does_not_mutate_original():
    d = {'a': {'b': 1}}
    update_in(d, ['a', 'b'], lambda x: 99, 0)
    assert d == {'a': {'b': 1}}


def test_update_in_positional_factory_builds_requested_type():
    result = update_in({'a': 1}, ['a'], lambda x: 2, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 2}


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

@pytest.fixture
def transaction():
    return {
        'name': 'Alice',
        'purchase': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
        'credit card': '5555-1234-1234-1234',
    }


def test_get_in_nested_list_index(transaction):
    assert get_in(['purchase', 'items', 0], transaction) == 'Apple'


def test_get_in_top_level_key(transaction):
    assert get_in(['name'], transaction) == 'Alice'


def test_get_in_missing_key_returns_none_by_default(transaction):
    assert get_in(['purchase', 'total'], transaction) is None


def test_get_in_string_used_as_list_index_returns_none(transaction):
    assert get_in(['purchase', 'items', 'apple'], transaction) is None


def test_get_in_out_of_range_index_returns_none(transaction):
    assert get_in(['purchase', 'items', 10], transaction) is None


def test_get_in_missing_key_returns_custom_default(transaction):
    assert get_in(['purchase', 'total'], transaction, 0) == 0


def test_get_in_falsy_custom_default_is_returned():
    assert get_in(['missing'], {}, default=False) is False


def test_get_in_no_keys_returns_collection():
    d = {'a': 1}
    assert get_in([], d) is d


def test_get_in_no_keys_on_scalar_returns_scalar():
    assert get_in([], 5) == 5


def test_get_in_present_none_value_not_replaced_by_default():
    assert get_in(['a'], {'a': None}, default=5) is None


def test_get_in_present_falsy_value_not_replaced_by_default():
    assert get_in(['a'], {'a': 0}, default=5) == 0


def test_get_in_nested_dicts():
    assert get_in(['a', 'b', 'c'], {'a': {'b': {'c': 3}}}) == 3


def test_get_in_tuple_index():
    assert get_in([1], (10, 20)) == 20


def test_get_in_string_index():
    assert get_in([0], 'abc') == 'a'


def test_get_in_index_error_returns_default():
    assert get_in([5], [1, 2], default='d') == 'd'


def test_get_in_type_error_returns_default():
    assert get_in(['x'], 5, default='d') == 'd'


def test_get_in_none_intermediate_returns_default():
    assert get_in(['a', 'b'], {'a': None}, default=7) == 7


def test_get_in_no_default_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([3], [1], no_default=True)


def test_get_in_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['x'], 5, no_default=True)


def test_get_in_no_default_raises_even_when_default_given():
    with pytest.raises(KeyError):
        get_in(['y'], {}, default=3, no_default=True)


def test_get_in_no_default_present_key_returns_value():
    assert get_in(['a'], {'a': 1}, no_default=True) == 1


def test_get_in_unrelated_exception_propagates():
    class Bad:
        def __getitem__(self, key):
            raise ValueError('boom')

    with pytest.raises(ValueError, match='boom'):
        get_in(['a'], Bad())

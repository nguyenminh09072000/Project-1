import collections
import re

import pytest

import toolz.dicttoolz
from toolz.dicttoolz import (
    _get_factory,
    assoc,
    assoc_in,
    dissoc,
    get_in,
    itemfilter,
    itemmap,
    keyfilter,
    keymap,
    merge,
    merge_with,
    update_in,
    valfilter,
    valmap,
)

OrderedDict = collections.OrderedDict


def _sample():
    pass


def _iseven(x):
    return x % 2 == 0


def _inc(x):
    return x + 1


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_api():
    expected = [
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    ]
    assert sorted(toolz.dicttoolz.__all__) == sorted(expected)


def test_module_all_names_are_callable():
    for name in toolz.dicttoolz.__all__:
        assert callable(getattr(toolz.dicttoolz, name))


# ---------------------------------------------------------------------------
# _get_factory (private helper with real logic)
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict():
    assert _get_factory(_sample, {}) is dict


def test_get_factory_returns_supplied_factory():
    assert _get_factory(_sample, {'factory': list}) is list


def test_get_factory_removes_factory_key_from_kwargs():
    kwargs = {'factory': list}
    _get_factory(_sample, kwargs)
    assert kwargs == {}


def test_get_factory_rejects_unknown_keyword():
    with pytest.raises(TypeError, match=re.escape(
            "_sample() got an unexpected keyword argument 'bogus'")):
        _get_factory(_sample, {'bogus': 1})


def test_get_factory_rejects_unknown_keyword_alongside_factory():
    with pytest.raises(TypeError):
        _get_factory(_sample, {'factory': list, 'bogus': 1})


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_wins():
    assert merge({'a': 1}, {'a': 2, 'b': 2}, {'b': 3}) == {'a': 2, 'b': 3}


def test_merge_single_dict_returns_equal_copy():
    d = {'a': 1}
    result = merge(d)
    assert result == {'a': 1}
    assert result is not d


def test_merge_does_not_mutate_inputs():
    a = {'a': 1}
    b = {'a': 2, 'b': 3}
    merge(a, b)
    assert a == {'a': 1}
    assert b == {'a': 2, 'b': 3}


def test_merge_returns_plain_dict_by_default():
    assert type(merge({'a': 1}, {'b': 2})) is dict


def test_merge_uses_factory_for_multiple_dicts():
    result = merge({'a': 1}, {'b': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [('a', 1), ('b', 2)]


def test_merge_uses_factory_for_single_dict():
    result = merge({'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_merge_empty_dicts_returns_empty_dict():
    assert merge({}, {}) == {}


def test_merge_empty_list_returns_empty_dict():
    assert merge([]) == {}


def test_merge_rejects_unknown_keyword():
    with pytest.raises(TypeError, match=re.escape(
            "merge() got an unexpected keyword argument 'foo'")):
        merge({1: 2}, foo=1)


def test_merge_accepts_single_list_of_dicts():
    # Documented intent: merge a collection of dictionaries.
    assert merge([{1: 'one'}, {2: 'two'}]) == {1: 'one', 2: 'two'}


def test_merge_list_of_dicts_later_takes_precedence():
    assert merge([{'a': 1}, {'a': 2}]) == {'a': 2}


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values_from_docstring():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_all_values_as_list():
    result = merge_with(lambda vals: vals, {1: 'a'}, {1: 'b'})
    assert result == {1: ['a', 'b']}


def test_merge_with_preserves_argument_order_of_values():
    result = merge_with(lambda vals: vals, {'k': 1}, {'k': 2}, {'k': 3})
    assert result == {'k': [1, 2, 3]}


def test_merge_with_key_in_one_dict_gets_singleton_list():
    result = merge_with(lambda vals: vals, {1: 'a'}, {2: 'b'})
    assert result == {1: ['a'], 2: ['b']}


def test_merge_with_single_dict_applies_func_to_singleton_lists():
    assert merge_with(sum, {1: 1, 2: 2}) == {1: 1, 2: 2}


def test_merge_with_single_list_of_dicts():
    assert merge_with(sum, [{1: 1}, {1: 10}]) == {1: 11}


def test_merge_with_empty_dicts_returns_empty_dict():
    assert merge_with(sum, {}, {}) == {}


def test_merge_with_uses_factory():
    result = merge_with(sum, {1: 1}, {1: 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {1: 3}


def test_merge_with_rejects_unknown_keyword():
    with pytest.raises(TypeError, match=re.escape(
            "merge_with() got an unexpected keyword argument 'bogus'")):
        merge_with(sum, {1: 1}, {1: 2}, bogus=1)


def test_merge_with_does_not_mutate_inputs():
    a = {1: 1}
    b = {1: 2}
    merge_with(sum, a, b)
    assert a == {1: 1}
    assert b == {1: 2}


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_values():
    assert valmap(_inc, {'a': 1, 'b': 2}) == {'a': 2, 'b': 3}


def test_valmap_docstring_example_sum():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert valmap(sum, bills) == {'Alice': 65, 'Bob': 45}


def test_valmap_keeps_keys_unchanged():
    result = valmap(lambda v: v * 2, {'a': 1, 'b': 2})
    assert set(result) == {'a', 'b'}


def test_valmap_calls_func_once_per_value_in_order():
    calls = []

    def record(v):
        calls.append(v)
        return v

    valmap(record, {'a': 1, 'b': 2})
    assert calls == [1, 2]


def test_valmap_empty_dict_returns_empty_dict():
    assert valmap(_inc, {}) == {}


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(_inc, d)
    assert d == {'a': 1}


def test_valmap_uses_factory():
    result = valmap(lambda v: v * 2, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 2}


def test_valmap_can_return_none_values():
    assert valmap(lambda v: None, {'a': 1}) == {'a': None}


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_keys():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_docstring_example_lower():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert keymap(str.lower, bills) == {'alice': [20, 15, 30], 'bob': [10, 35]}


def test_keymap_keeps_values_unchanged():
    values = [1, 2]
    result = keymap(str.upper, {'a': values})
    assert result['A'] is values


def test_keymap_collision_last_value_wins():
    assert keymap(lambda k: 'same', {'a': 1, 'b': 2}) == {'same': 2}


def test_keymap_empty_dict_returns_empty_dict():
    assert keymap(str.upper, {}) == {}


def test_keymap_does_not_mutate_input():
    d = {'a': 1}
    keymap(str.upper, d)
    assert d == {'a': 1}


def test_keymap_uses_factory():
    result = keymap(str.upper, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'A': 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'Alice': 10, 'Bob': 20})
    assert result == {10: 'Alice', 20: 'Bob'}


def test_itemmap_func_receives_key_value_tuples():
    seen = []

    def record(item):
        seen.append(item)
        return item

    result = itemmap(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]
    assert all(type(item) is tuple for item in seen)
    assert result == {'a': 1, 'b': 2}


def test_itemmap_can_transform_both_key_and_value():
    result = itemmap(lambda kv: (kv[0] * 2, kv[1] + 1), {1: 1, 2: 2})
    assert result == {2: 2, 4: 3}


def test_itemmap_empty_dict_returns_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_uses_factory():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {1: 'a'}


def test_itemmap_does_not_mutate_input():
    d = {'a': 1}
    itemmap(lambda kv: (kv[1], kv[0]), d)
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_matching_values_from_docstring():
    assert valfilter(_iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_predicate_receives_values_not_keys():
    assert valfilter(lambda v: v == 1, {1: 2, 2: 1}) == {2: 1}


def test_valfilter_no_matches_returns_empty_dict():
    assert valfilter(lambda v: False, {'a': 1}) == {}


def test_valfilter_all_matches_returns_equal_copy():
    d = {'a': 1, 'b': 2}
    result = valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_empty_dict_returns_empty_dict():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_uses_factory():
    result = valfilter(lambda v: v > 0, {'a': 1, 'b': -1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_valfilter_does_not_mutate_input():
    d = {'a': 1, 'b': 2}
    valfilter(lambda v: v > 1, d)
    assert d == {'a': 1, 'b': 2}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_matching_keys_from_docstring():
    assert keyfilter(_iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_not_values():
    assert keyfilter(lambda k: k == 'b', {'a': 1, 'b': 2}) == {'b': 2}


def test_keyfilter_no_matches_returns_empty_dict():
    assert keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_empty_dict_returns_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_uses_factory():
    result = keyfilter(_iseven, {2: 'x', 3: 'y'}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {2: 'x'}


def test_keyfilter_does_not_mutate_input():
    d = {1: 'a', 2: 'b'}
    keyfilter(_iseven, d)
    assert d == {1: 'a', 2: 'b'}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_docstring_example():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []

    def record(item):
        seen.append(item)
        return False

    assert itemfilter(record, {'a': 1, 'b': 2}) == {}
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_can_compare_key_and_value():
    assert itemfilter(lambda kv: kv[0] < kv[1], {1: 2, 3: 2}) == {1: 2}


def test_itemfilter_empty_dict_returns_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_uses_factory():
    result = itemfilter(lambda kv: True, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_itemfilter_does_not_mutate_input():
    d = {'a': 1, 'b': 2}
    itemfilter(lambda kv: kv[1] > 1, d)
    assert d == {'a': 1, 'b': 2}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_replaces_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_mutate_original():
    d = {'x': 1}
    assoc(d, 'x', 2)
    assert d == {'x': 1}


def test_assoc_returns_new_object():
    d = {'x': 1}
    assert assoc(d, 'x', 1) is not d


def test_assoc_on_empty_dict():
    assert assoc({}, 'a', None) == {'a': None}


def test_assoc_uses_factory():
    result = assoc({'x': 1}, 'y', 2, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'x': 1, 'y': 2}


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_multiple_keys():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_equal_copy():
    d = {'x': 1}
    result = dissoc(d)
    assert result == {'x': 1}
    assert result is not d


def test_dissoc_empty_dict_returns_empty_dict():
    assert dissoc({}, 'a') == {}


def test_dissoc_small_key_count_branch_removes_keys():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'a', 'b') == {'c': 3, 'd': 4, 'e': 5}


def test_dissoc_large_key_count_branch_removes_keys():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'a', 'b', 'c') == {'d': 4, 'e': 5}


def test_dissoc_small_key_count_branch_with_missing_keys():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'z', 'a') == {'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_large_key_count_branch_with_missing_keys():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'z', 'a', 'y') == {'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_removing_all_keys_returns_empty_dict():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'a', 'b', 'c', 'd', 'e') == {}


def test_dissoc_small_branch_does_not_mutate_original():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    dissoc(d, 'a', 'b')
    assert d == {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_large_branch_does_not_mutate_original():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    dissoc(d, 'a', 'b', 'c')
    assert d == {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_uses_factory_small_branch():
    result = dissoc({'x': 1, 'y': 2}, 'y', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'x': 1}


def test_dissoc_uses_factory_large_branch():
    result = dissoc({'x': 1, 'y': 2}, 'x', 'y', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {}


def test_dissoc_rejects_unknown_keyword():
    with pytest.raises(TypeError, match=re.escape(
            "dissoc() got an unexpected keyword argument 'bogus'")):
        dissoc({'x': 1}, 'x', bogus=1)


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_single_key_adds_value():
    assert assoc_in({}, ['a'], 1) == {'a': 1}


def test_assoc_in_single_key_replaces_value():
    assert assoc_in({'a': 0}, ['a'], 1) == {'a': 1}


def test_assoc_in_creates_nested_path():
    assert assoc_in({}, ['a', 'b', 'c'], 1) == {'a': {'b': {'c': 1}}}


def test_assoc_in_preserves_sibling_keys():
    d = {'a': {'b': 1, 'c': 2}}
    assert assoc_in(d, ['a', 'b'], 9) == {'a': {'b': 9, 'c': 2}}


def test_assoc_in_does_not_mutate_original():
    d = {'a': {'b': 1, 'c': 2}}
    assoc_in(d, ['a', 'b'], 9)
    assert d == {'a': {'b': 1, 'c': 2}}


def test_assoc_in_replaces_container_value_wholesale():
    assert assoc_in({'a': [1, 2]}, ['a'], 'x') == {'a': 'x'}


def test_assoc_in_purchase_example_preserves_other_fields():
    purchase = {
        'name': 'Alice',
        'order': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
        'credit card': '5555-1234-1234-1234',
    }
    expected = {
        'name': 'Alice',
        'order': {'items': ['Apple', 'Orange'], 'costs': [0.25, 1.00]},
        'credit card': '5555-1234-1234-1234',
    }
    assert assoc_in(purchase, ['order', 'costs'], [0.25, 1.00]) == expected


def test_assoc_in_uses_factory_at_all_levels():
    result = assoc_in({}, ['a', 'b'], 1, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result['a']) is OrderedDict
    assert result == {'a': {'b': 1}}


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_single_key_applies_func():
    assert update_in({'a': 0}, ['a'], _inc) == {'a': 1}


def test_update_in_single_key_ignores_default_when_present():
    assert update_in({'a': 1}, ['a'], _inc, default=100) == {'a': 2}


def test_update_in_nested_existing_path():
    assert update_in({'a': {'b': 1}}, ['a', 'b'], _inc) == {'a': {'b': 2}}


def test_update_in_three_level_path():
    d = {'a': {'b': {'c': 1}}}
    assert update_in(d, ['a', 'b', 'c'], lambda x: x * 10) == {'a': {'b': {'c': 10}}}


def test_update_in_does_not_mutate_original():
    d = {'a': {'b': 1}}
    update_in(d, ['a', 'b'], _inc)
    assert d == {'a': {'b': 1}}


def test_update_in_returns_new_top_level_object():
    d = {'a': 0}
    assert update_in(d, ['a'], _inc) is not d


def test_update_in_docstring_transaction_example():
    transaction = {
        'name': 'Alice',
        'purchase': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
        'credit card': '5555-1234-1234-1234',
    }
    expected = {
        'name': 'Alice',
        'purchase': {'items': ['Apple', 'Orange'], 'costs': 1.75},
        'credit card': '5555-1234-1234-1234',
    }
    assert update_in(transaction, ['purchase', 'costs'], sum) == expected


def test_update_in_missing_top_key_creates_nested_dicts():
    assert update_in({}, [1, 2, 3], str, default='bar') == {1: {2: {3: 'bar'}}}


def test_update_in_missing_intermediate_keeps_existing_siblings():
    assert update_in({1: 'foo'}, [2, 3, 4], _inc, 0) == {1: 'foo', 2: {3: {4: 1}}}


def test_update_in_missing_final_key_uses_default():
    assert update_in({'a': {}}, ['a', 'b'], _inc, default=0) == {'a': {'b': 1}}


def test_update_in_default_passed_to_func_for_single_missing_key():
    assert update_in({}, ['x'], lambda v: v * 2, default=21) == {'x': 42}


def test_update_in_default_is_none_when_omitted():
    assert update_in({}, ['x'], lambda v: v) == {'x': None}


def test_update_in_func_receives_existing_value():
    assert update_in({'a': [1, 2]}, ['a'], lambda l: l + [3]) == {'a': [1, 2, 3]}


def test_update_in_accepts_tuple_keys():
    assert update_in({'a': {'b': 1}}, ('a', 'b'), _inc) == {'a': {'b': 2}}


def test_update_in_uses_factory_at_all_levels_for_new_path():
    result = update_in({}, ['a', 'b'], lambda x: x, default=1, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result['a']) is OrderedDict
    assert result == {'a': {'b': 1}}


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


def test_get_in_nested_dict_and_list(transaction):
    assert get_in(['purchase', 'items', 0], transaction) == 'Apple'


def test_get_in_top_level_key(transaction):
    assert get_in(['name'], transaction) == 'Alice'


def test_get_in_tuple_keys(transaction):
    assert get_in(('purchase', 'items', 1), transaction) == 'Orange'


def test_get_in_missing_key_returns_default_none(transaction):
    assert get_in(['purchase', 'total'], transaction) is None


def test_get_in_string_index_on_list_returns_default(transaction):
    assert get_in(['purchase', 'items', 'apple'], transaction) is None


def test_get_in_index_out_of_range_returns_default(transaction):
    assert get_in(['purchase', 'items', 10], transaction) is None


def test_get_in_custom_default_returned(transaction):
    assert get_in(['purchase', 'total'], transaction, 0) == 0


def test_get_in_falsy_default_is_returned_exactly():
    assert get_in(['x'], {}, default=False) is False


def test_get_in_found_none_value_is_returned_not_default():
    assert get_in(['a'], {'a': None}, default='x') is None


def test_get_in_none_intermediate_returns_default():
    assert get_in(['a', 'b'], {'a': None}, default='x') == 'x'


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert get_in([], coll) is coll


def test_get_in_list_root_nested_index():
    assert get_in([1, 0], [[1], [2]]) == 2


def test_get_in_no_default_raises_keyerror_with_key():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_raises_indexerror():
    with pytest.raises(IndexError):
        get_in([5], [1, 2], no_default=True)


def test_get_in_no_default_raises_typeerror():
    with pytest.raises(TypeError):
        get_in(['a', 'b'], {'a': 5}, no_default=True)


def test_get_in_no_default_ignores_default_argument():
    with pytest.raises(KeyError):
        get_in(['y'], {}, default=0, no_default=True)


def test_get_in_no_default_returns_value_when_found(transaction):
    assert get_in(['name'], transaction, no_default=True) == 'Alice'

"""Regression tests for toolz.dicttoolz.

These tests pin down what the current implementation actually does.

Known divergences from the docstrings, captured here as current behaviour:
  * update_in() checks ``if k not in d`` before calling ``func(d[k])``, which is
    inverted relative to the docstring. As a result it raises KeyError when the
    final key is missing and calls ``func(default)`` when the final key exists.
    Because of this, assoc_in() can only replace existing keys; it cannot create
    new ones. The docstring examples for update_in() that create paths raise
    KeyError.
  * merge() and merge_with() treat a single Mapping argument as a collection of
    dicts, so a lone dict argument fails.
"""
import re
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
)
from toolz.dicttoolz import _get_factory


def _transaction():
    # Fresh copy each call so tests never share mutable state.
    return {
        'name': 'Alice',
        'purchase': {
            'items': ['Apple', 'Orange'],
            'costs': [0.50, 1.25],
        },
        'credit card': '5555-1234-1234-1234',
    }


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_names_in_order():
    assert toolz.dicttoolz.__all__ == (
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    )


def test_module_all_names_are_callable_attributes():
    for name in toolz.dicttoolz.__all__:
        assert callable(getattr(toolz.dicttoolz, name))


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict_and_leaves_kwargs_empty():
    kwargs = {}
    assert _get_factory(merge, kwargs) is dict
    assert kwargs == {}


def test_get_factory_returns_supplied_factory_and_pops_it():
    kwargs = {'factory': OrderedDict}
    assert _get_factory(merge, kwargs) is OrderedDict
    assert kwargs == {}


def test_get_factory_raises_type_error_for_unexpected_keyword():
    kwargs = {'bogus': 1}
    with pytest.raises(TypeError, match=re.escape(
            "merge() got an unexpected keyword argument 'bogus'")):
        _get_factory(merge, kwargs)


def test_get_factory_reports_last_unexpected_keyword_when_several():
    kwargs = {'first': 1, 'second': 2}
    with pytest.raises(TypeError, match=re.escape(
            "dissoc() got an unexpected keyword argument 'second'")):
        _get_factory(dissoc, kwargs)


def test_get_factory_unexpected_keyword_alongside_factory():
    kwargs = {'factory': OrderedDict, 'extra': 0}
    with pytest.raises(TypeError, match=re.escape(
            "merge() got an unexpected keyword argument 'extra'")):
        _get_factory(merge, kwargs)


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_value_wins():
    assert merge({'a': 1}, {'a': 2, 'b': 2}, {'a': 3}) == {'a': 3, 'b': 2}


def test_merge_accepts_single_list_of_dicts():
    assert merge([{'a': 1}, {'b': 2}, {'a': 3}]) == {'a': 3, 'b': 2}


def test_merge_accepts_iterator_of_dicts():
    assert merge(iter([{'a': 1}, {'b': 2}])) == {'a': 1, 'b': 2}


def test_merge_empty_list_returns_empty_dict():
    assert merge([]) == {}


def test_merge_empty_dicts_returns_empty_dict():
    assert merge({}, {}) == {}


def test_merge_returns_new_object_and_leaves_inputs_unchanged():
    a = {'x': 1}
    b = {'y': 2}
    result = merge(a, b)
    assert result == {'x': 1, 'y': 2}
    assert result is not a
    assert result is not b
    assert a == {'x': 1}
    assert b == {'y': 2}


def test_merge_mapping_then_list_accepts_pair_list():
    assert merge({'a': 1}, [('b', 2)]) == {'a': 1, 'b': 2}


def test_merge_non_mapping_first_argument_ignores_remaining_arguments():
    # The first argument is not a Mapping, so only dicts[0] is iterated.
    assert merge([{'a': 1}], {'b': 2}) == {'a': 1}


def test_merge_single_mapping_argument_raises_value_error():
    # A lone dict is treated as a collection; its string key 'a' is then
    # passed to dict.update and fails.
    with pytest.raises(ValueError):
        merge({'a': 1})


def test_merge_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        merge()


def test_merge_factory_keyword_builds_factory_result():
    result = merge({'a': 1}, {'b': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [('a', 1), ('b', 2)]


def test_merge_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            "merge() got an unexpected keyword argument 'bogus'")):
        merge({'a': 1}, {'b': 2}, bogus=True)


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values_for_shared_keys():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_keeps_keys_present_in_only_one_dict():
    assert merge_with(sum, {'a': 1}, {'b': 2}) == {'a': 1, 'b': 2}


def test_merge_with_passes_values_as_list_in_argument_order():
    result = merge_with(lambda vals: vals, {'a': 1}, {'a': 2}, {'a': 3})
    assert result == {'a': [1, 2, 3]}
    assert type(result['a']) is list


def test_merge_with_calls_func_once_per_key():
    calls = []

    def record_sum(vals):
        calls.append(list(vals))
        return sum(vals)

    result = merge_with(record_sum, {'a': 1, 'b': 2}, {'a': 3})
    assert result == {'a': 4, 'b': 2}
    assert sorted(calls) == [[1, 3], [2]]


def test_merge_with_single_list_of_dicts():
    assert merge_with(sum, [{'a': 1}, {'a': 2}]) == {'a': 3}


def test_merge_with_empty_list_returns_empty_dict():
    assert merge_with(sum, []) == {}


def test_merge_with_no_dicts_raises_index_error():
    with pytest.raises(IndexError):
        merge_with(sum)


def test_merge_with_result_key_order_follows_first_appearance():
    result = merge_with(lambda vals: vals[0], {'b': 1}, {'a': 2}, {'b': 3})
    assert list(result) == ['b', 'a']
    assert result == {'b': 1, 'a': 2}


def test_merge_with_factory_keyword_builds_factory_result():
    result = merge_with(sum, {'a': 1}, {'a': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('a', 3)])


def test_merge_with_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            "merge_with() got an unexpected keyword argument 'bogus'")):
        merge_with(sum, {'a': 1}, bogus=1)


def test_merge_with_single_mapping_argument_raises_attribute_error():
    # Lone dict is iterated by key; the string key has no .items().
    with pytest.raises(AttributeError):
        merge_with(sum, {'a': 1})


def test_merge_with_returns_func_result_verbatim_including_none():
    assert merge_with(lambda vals: None, {'a': 1}) == {'a': None}


def test_merge_with_does_not_mutate_inputs():
    a = {'a': 1}
    b = {'a': 2}
    merge_with(sum, a, b)
    assert a == {'a': 1}
    assert b == {'a': 2}


def test_merge_with_propagates_func_exception():
    with pytest.raises(ZeroDivisionError):
        merge_with(lambda vals: 1 / 0, {'a': 1})


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_each_value():
    assert valmap(lambda x: x * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_docstring_sum_over_lists():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert valmap(sum, bills) == {"Alice": 65, "Bob": 45}


def test_valmap_keys_are_preserved_in_order():
    assert list(valmap(str, {'x': 1, 'y': 2})) == ['x', 'y']


def test_valmap_empty_dict_returns_empty_dict():
    assert valmap(str, {}) == {}


def test_valmap_calls_func_in_dict_order():
    seen = []
    valmap(lambda v: seen.append(v), {'b': 1, 'a': 2})
    assert seen == [1, 2]


def test_valmap_factory_argument_builds_factory_result():
    result = valmap(str, {'a': 1}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('a', '1')])


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(lambda v: v + 1, d)
    assert d == {'a': 1}


def test_valmap_non_mapping_raises_attribute_error():
    with pytest.raises(AttributeError):
        valmap(str, [('a', 1)])


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_transforms_keys_and_keeps_values():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_docstring_example():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert keymap(str.lower, bills) == {
        'alice': [20, 15, 30],
        'bob': [10, 35],
    }


def test_keymap_collision_last_value_wins():
    assert keymap(lambda k: 'x', {'a': 1, 'b': 2, 'c': 3}) == {'x': 3}


def test_keymap_empty_dict_returns_empty_dict():
    assert keymap(str.upper, {}) == {}


def test_keymap_factory_argument_builds_factory_result():
    result = keymap(str.upper, {'a': 1}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('A', 1)])


def test_keymap_does_not_mutate_input():
    d = {'a': 1}
    keymap(str.upper, d)
    assert d == {'a': 1}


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
    assert result == {'a': 1, 'b': 2}


def test_itemmap_can_transform_both_key_and_value():
    assert itemmap(lambda kv: (kv[0].upper(), kv[1] * 10), {'a': 1}) == {'A': 10}


def test_itemmap_non_pair_result_with_one_char_key_raises_value_error():
    # The returned 'a' is iterated by dict.update as a length-1 element.
    with pytest.raises(ValueError):
        itemmap(lambda kv: kv[0], {'a': 1})


def test_itemmap_empty_dict_returns_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_factory_argument_builds_factory_result():
    result = itemmap(lambda kv: kv, {'a': 1}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('a', 1)])


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_matches():
    iseven = lambda x: x % 2 == 0
    assert valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_predicate_receives_values_only():
    seen = []
    valfilter(lambda v: seen.append(v) or True, {'a': 1, 'b': 2})
    assert seen == [1, 2]


def test_valfilter_falsy_values_are_dropped():
    result = valfilter(bool, {'a': 0, 'b': 1, 'c': None, 'd': ''})
    assert result == {'b': 1}


def test_valfilter_no_matches_returns_empty_dict():
    assert valfilter(lambda v: False, {'a': 1}) == {}


def test_valfilter_all_matches_returns_equal_copy():
    d = {'a': 1, 'b': 2}
    result = valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_empty_dict_returns_empty_dict():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_factory_argument_builds_factory_result():
    result = valfilter(lambda v: v > 1, {'a': 1, 'b': 2}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('b', 2)])


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_matches():
    iseven = lambda x: x % 2 == 0
    assert keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_only():
    seen = []
    keyfilter(lambda k: seen.append(k) or True, {'a': 1, 'b': 2})
    assert seen == ['a', 'b']


def test_keyfilter_string_prefix_predicate():
    d = {'apple': 1, 'banana': 2, 'avocado': 3}
    assert keyfilter(lambda k: k.startswith('a'), d) == {'apple': 1, 'avocado': 3}


def test_keyfilter_empty_dict_returns_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_factory_argument_builds_factory_result():
    result = keyfilter(lambda k: k == 'a', {'a': 1, 'b': 2}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('a', 1)])


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_docstring_example():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert itemfilter(isvalid, d) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []

    def record(item):
        seen.append(item)
        return False

    itemfilter(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_all_rejected_returns_empty_dict():
    assert itemfilter(lambda item: False, {'a': 1}) == {}


def test_itemfilter_empty_dict_returns_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_argument_builds_factory_result():
    result = itemfilter(lambda kv: kv[1] > 1, {'a': 1, 'b': 2}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('b', 2)])


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_replaces_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key_and_keeps_others():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_into_empty_dict():
    assert assoc({}, 'a', None) == {'a': None}


def test_assoc_does_not_modify_original():
    original = {'x': 1}
    result = assoc(original, 'y', 2)
    assert original == {'x': 1}
    assert result is not original


def test_assoc_factory_argument_builds_factory_result():
    result = assoc({'x': 1}, 'y', 2, OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [('x', 1), ('y', 2)]


def test_assoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        assoc({}, ['k'], 1)


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_all_given_keys():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_equal_copy():
    d = {'x': 1, 'y': 2}
    result = dissoc(d)
    assert result == d
    assert result is not d


def test_dissoc_does_not_modify_original():
    d = {'x': 1, 'y': 2}
    dissoc(d, 'x')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_empty_dict_with_key_returns_empty_dict():
    assert dissoc({}, 'a') == {}


def test_dissoc_removes_key_whose_value_is_none():
    assert dissoc({'a': None, 'b': 1}, 'a') == {'b': 1}


def test_dissoc_if_branch_removes_keys_from_large_dict():
    # len(keys)=2 < 10 * 0.6 -> copy-then-delete branch.
    d = {i: i * i for i in range(10)}
    assert dissoc(d, 0, 1) == {i: i * i for i in range(2, 10)}


def test_dissoc_if_branch_ignores_missing_key():
    d = {i: i for i in range(10)}
    assert dissoc(d, 'missing') == d


def test_dissoc_else_branch_keeps_remaining_keys():
    # len(keys)=2 >= 3 * 0.6 -> rebuild-from-remaining branch.
    d = {'a': 1, 'b': 2, 'c': 3}
    assert dissoc(d, 'a', 'b') == {'c': 3}


def test_dissoc_else_branch_ignores_missing_keys():
    d = {'a': 1, 'b': 2}
    assert dissoc(d, 'z', 'a') == {'b': 2}


def test_dissoc_factory_argument_on_if_branch():
    result = dissoc({'a': 1, 'b': 2}, 'a', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [('b', 2)]


def test_dissoc_factory_argument_on_else_branch():
    result = dissoc({'a': 1, 'b': 2}, 'a', 'b', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict()


def test_dissoc_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            "dissoc() got an unexpected keyword argument 'bogus'")):
        dissoc({'a': 1}, 'a', bogus=1)


def test_dissoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        dissoc({'a': 1}, ['a'])


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_single_key_applies_func_to_default_not_existing_value():
    # Current behaviour: func receives `default`, not d['a'].
    assert update_in({'a': 0}, ['a'], lambda x: x + 1, 10) == {'a': 11}


def test_update_in_single_key_default_none_is_passed_to_func():
    assert update_in({'a': 1}, ['a'], str) == {'a': 'None'}


def test_update_in_single_key_none_default_with_arithmetic_raises_type_error():
    with pytest.raises(TypeError):
        update_in({'a': 0}, ['a'], lambda x: x + 1)


def test_update_in_nested_existing_path_updates_leaf():
    d = {'a': {'b': 1}}
    result = update_in(d, ['a', 'b'], lambda x: x + 1, 10)
    assert result == {'a': {'b': 11}}


def test_update_in_nested_does_not_mutate_original():
    d = {'a': {'b': 1}}
    update_in(d, ['a', 'b'], lambda x: x + 1, 10)
    assert d == {'a': {'b': 1}}


def test_update_in_three_levels_deep():
    d = {'a': {'b': {'c': 1}}}
    result = update_in(d, ['a', 'b', 'c'], lambda x: x * 10, 7)
    assert result == {'a': {'b': {'c': 70}}}


def test_update_in_keeps_sibling_keys_at_every_level():
    d = {'a': {'b': 1, 'z': 5}, 'q': 9}
    result = update_in(d, ['a', 'b'], lambda x: 0, 3)
    assert result == {'a': {'b': 0, 'z': 5}, 'q': 9}


def test_update_in_keys_given_as_tuple():
    assert update_in({'a': {'b': 1}}, ('a', 'b'), lambda x: 7, 0) == {'a': {'b': 7}}


def test_update_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        update_in({'a': 1}, [], str)


def test_update_in_missing_top_level_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        update_in({}, ['a'], lambda x: x, 1)
    assert excinfo.value.args == ('a',)


def test_update_in_missing_leaf_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        update_in({'a': {}}, ['a', 'b'], lambda x: x, 1)
    assert excinfo.value.args == ('b',)


def test_update_in_missing_intermediate_key_raises_key_error_for_leaf():
    with pytest.raises(KeyError) as excinfo:
        update_in({}, ['a', 'b'], lambda x: x, 1)
    assert excinfo.value.args == ('b',)


def test_update_in_docstring_missing_path_raises_key_error():
    # Docstring claims {1: {2: {3: 'bar'}}}; current code raises instead.
    with pytest.raises(KeyError) as excinfo:
        update_in({}, [1, 2, 3], str, default='bar')
    assert excinfo.value.args == (3,)


def test_update_in_docstring_partial_path_raises_key_error():
    # Docstring claims {1: 'foo', 2: {3: {4: 1}}}; current code raises instead.
    with pytest.raises(KeyError) as excinfo:
        update_in({1: 'foo'}, [2, 3, 4], lambda x: x + 1, 0)
    assert excinfo.value.args == (4,)


def test_update_in_factory_builds_top_level_result():
    result = update_in({'a': 1}, ['a'], str, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('a', 'None')])


def test_update_in_factory_builds_nested_results():
    result = update_in({'a': {'b': 1}}, ['a', 'b'], lambda x: x, 5,
                       factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result['a']) is OrderedDict
    assert result == {'a': {'b': 5}}


def test_update_in_top_level_original_not_mutated():
    d = {'a': 1}
    update_in(d, ['a'], str)
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_replaces_existing_top_level_value():
    assert assoc_in({'a': 1}, ['a'], 5) == {'a': 5}


def test_assoc_in_replaces_existing_nested_value():
    d = {'x': {'y': 1, 'z': 2}}
    assert assoc_in(d, ['x', 'y'], 9) == {'x': {'y': 9, 'z': 2}}


def test_assoc_in_does_not_modify_original():
    d = {'x': {'y': 1}}
    assoc_in(d, ['x', 'y'], 2)
    assert d == {'x': {'y': 1}}


def test_assoc_in_none_value_is_stored():
    assert assoc_in({'a': 1}, ['a'], None) == {'a': None}


def test_assoc_in_missing_top_level_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        assoc_in({}, ['a'], 1)
    assert excinfo.value.args == ('a',)


def test_assoc_in_missing_nested_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        assoc_in({'x': {}}, ['x', 'y'], 1)
    assert excinfo.value.args == ('y',)


def test_assoc_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        assoc_in({'a': 1}, [], 2)


def test_assoc_in_factory_argument_builds_factory_result():
    result = assoc_in({'a': 1}, ['a'], 2, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('a', 2)])


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_dict_value():
    assert get_in(['a', 'b'], {'a': {'b': 1}}) == 1


def test_get_in_docstring_examples():
    t = _transaction()
    assert get_in(['purchase', 'items', 0], t) == 'Apple'
    assert get_in(['name'], t) == 'Alice'
    assert get_in(['purchase', 'costs', 1], t) == 1.25


def test_get_in_keys_given_as_tuple():
    assert get_in(('a', 'b'), {'a': {'b': 2}}) == 2


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert get_in([], coll) is coll


def test_get_in_missing_key_returns_default_none():
    assert get_in(['x'], {}) is None


def test_get_in_missing_key_returns_positional_default():
    assert get_in(['x'], {}, 'd') == 'd'


def test_get_in_missing_key_returns_keyword_default():
    assert get_in(['x'], {}, default=0) == 0


def test_get_in_falsy_default_is_returned_as_is():
    assert get_in(['x'], {}, default=False) is False


def test_get_in_present_none_value_is_not_replaced_by_default():
    assert get_in(['a'], {'a': None}, default='d') is None


def test_get_in_list_index_out_of_range_returns_default():
    assert get_in([10], [1, 2], default='x') == 'x'


def test_get_in_string_key_on_list_returns_default():
    assert get_in(['apple'], [1, 2], default='x') == 'x'


def test_get_in_non_subscriptable_intermediate_returns_default():
    assert get_in(['a', 'k'], {'a': 5}) is None


def test_get_in_none_collection_returns_default():
    assert get_in(['a'], None, default=1) == 1


def test_get_in_docstring_missing_nested_key_returns_default():
    t = _transaction()
    assert get_in(['purchase', 'total'], t) is None
    assert get_in(['purchase', 'total'], t, 0) == 0


def test_get_in_no_default_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([5], [1, 2], no_default=True)


def test_get_in_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['a', 'k'], {'a': 5}, no_default=True)


def test_get_in_no_default_returns_found_value_ignoring_default():
    assert get_in(['a'], {'a': 1}, default=99, no_default=True) == 1


def test_get_in_other_exceptions_propagate():
    class Boom:
        def __getitem__(self, key):
            raise ValueError('boom')

    with pytest.raises(ValueError):
        get_in(['k'], Boom())

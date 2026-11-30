import collections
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


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def transaction():
    return {
        'name': 'Alice',
        'purchase': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
        'credit card': '5555-1234-1234-1234',
    }


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_api():
    assert toolz.dicttoolz.__all__ == (
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    )


# ---------------------------------------------------------------------------
# _get_factory (private helper with real logic)
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict_and_leaves_kwargs_empty():
    kwargs = {}
    assert _get_factory(merge, kwargs) is dict
    assert kwargs == {}


def test_get_factory_returns_supplied_factory_and_pops_it():
    kwargs = {'factory': OrderedDict}
    assert _get_factory(merge, kwargs) is OrderedDict
    assert kwargs == {}


def test_get_factory_unexpected_kwarg_raises_type_error_with_function_name():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge, {'bogus': 1})
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_get_factory_reports_last_unexpected_kwarg():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(dissoc, {'a': 1, 'b': 2})
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'b'"


def test_get_factory_factory_plus_unexpected_kwarg_still_raises():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge_with, {'factory': OrderedDict, 'x': 1})
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'x'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dicts_take_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_value_wins():
    assert merge({'a': 1}, {'a': 2}, {'a': 3, 'b': 4}) == {'a': 3, 'b': 4}


def test_merge_single_list_of_dicts():
    assert merge([{'a': 1}, {'b': 2}, {'a': 9}]) == {'a': 9, 'b': 2}


def test_merge_single_tuple_of_dicts():
    assert merge(({'x': 1},)) == {'x': 1}


def test_merge_empty_list_returns_empty_dict():
    assert merge([]) == {}


def test_merge_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        merge()


def test_merge_empty_dicts_contribute_nothing():
    assert merge({}, {'a': 1}, {}) == {'a': 1}


def test_merge_returns_new_dict_and_does_not_mutate_inputs():
    a = {'a': 1}
    b = {'b': 2}
    result = merge(a, b)
    assert result == {'a': 1, 'b': 2}
    assert result is not a
    assert result is not b
    assert a == {'a': 1}
    assert b == {'b': 2}


def test_merge_factory_keyword_builds_requested_type():
    result = merge({'a': 1}, {'b': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [('a', 1), ('b', 2)]


def test_merge_factory_keyword_with_single_list_argument():
    result = merge([{'a': 1}], factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_merge_default_factory_is_dict():
    assert type(merge({'a': 1}, {'b': 2})) is dict


def test_merge_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge({'a': 1}, {'b': 2}, bogus=True)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_merge_unexpected_kwarg_error_names_last_kwarg():
    with pytest.raises(TypeError) as excinfo:
        merge({}, a=1, b=2)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'b'"


def test_merge_non_mapping_first_arg_with_multiple_args_uses_first_arg_only():
    # first argument is not a Mapping, so it is treated as the iterable of dicts
    assert merge([{'a': 1}], {'b': 2}) == {'a': 1}


def test_merge_none_as_only_argument_raises_type_error():
    with pytest.raises(TypeError):
        merge(None)


def test_merge_none_as_first_of_two_arguments_raises_type_error():
    with pytest.raises(TypeError):
        merge(None, {'a': 1})


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sum_combines_values():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_in_argument_order_as_list():
    seen = []

    def record(vs):
        seen.append(vs)
        return len(vs)

    result = merge_with(record, {'a': 1}, {'a': 2}, {'a': 3})
    assert result == {'a': 3}
    assert seen == [[1, 2, 3]]


def test_merge_with_keys_present_in_one_dict_get_singleton_lists():
    assert merge_with(list, {'a': 1}, {'b': 2}) == {'a': [1], 'b': [2]}


def test_merge_with_result_keys_follow_first_seen_order():
    result = merge_with(sum, {'b': 1, 'a': 2}, {'c': 3, 'a': 4})
    assert list(result.keys()) == ['b', 'a', 'c']
    assert result == {'b': 1, 'a': 6, 'c': 3}


def test_merge_with_len_function_counts_occurrences():
    assert merge_with(len, {'a': 1}, {'a': 2, 'b': 3}) == {'a': 2, 'b': 1}


def test_merge_with_single_list_argument():
    assert merge_with(sum, [{'a': 1}, {'a': 2}]) == {'a': 3}


def test_merge_with_single_empty_dict_returns_empty_dict():
    assert merge_with(sum, {}) == {}


def test_merge_with_empty_list_returns_empty_dict():
    assert merge_with(sum, []) == {}


def test_merge_with_no_dicts_raises_index_error():
    with pytest.raises(IndexError):
        merge_with(sum)


def test_merge_with_non_mapping_first_arg_uses_first_arg_only():
    assert merge_with(sum, [{'a': 1}], {'a': 2}) == {'a': 1}


def test_merge_with_factory_keyword_builds_requested_type():
    result = merge_with(sum, {'a': 1}, {'a': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 3}


def test_merge_with_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge_with(sum, {}, {}, bogus=1)
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'bogus'"


def test_merge_with_does_not_mutate_inputs():
    a = {'a': 1}
    b = {'a': 2}
    result = merge_with(sum, a, b)
    assert result == {'a': 3}
    assert a == {'a': 1}
    assert b == {'a': 2}


def test_merge_with_propagates_function_exception():
    def boom(vs):
        raise ValueError('boom')

    with pytest.raises(ValueError, match='boom'):
        merge_with(boom, {'a': 1})


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_function_to_values():
    assert valmap(lambda v: v * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_keeps_keys_and_insertion_order():
    result = valmap(str, {'z': 1, 'a': 2})
    assert list(result.items()) == [('z', '1'), ('a', '2')]


def test_valmap_empty_dict_returns_empty_dict():
    assert valmap(str, {}) == {}


def test_valmap_calls_function_once_per_value_in_order():
    calls = []

    def record(v):
        calls.append(v)
        return v

    valmap(record, {'a': 1, 'b': 2})
    assert calls == [1, 2]


def test_valmap_factory_keyword_builds_requested_type():
    result = valmap(lambda v: v, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_valmap_factory_passed_positionally():
    result = valmap(lambda v: v, {'a': 1}, OrderedDict)
    assert type(result) is OrderedDict


def test_valmap_returns_new_dict_and_does_not_mutate_input():
    d = {'a': 1}
    result = valmap(lambda v: v + 1, d)
    assert result == {'a': 2}
    assert result is not d
    assert d == {'a': 1}


def test_valmap_propagates_function_exception():
    with pytest.raises(ZeroDivisionError):
        valmap(lambda v: 1 / v, {'a': 0})


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_function_to_keys():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_key_collision_later_value_wins():
    result = keymap(str.upper, {'a': 1, 'A': 2})
    assert result == {'A': 2}


def test_keymap_leaves_values_unchanged():
    assert keymap(lambda k: k + 1, {1: 'x'}) == {2: 'x'}


def test_keymap_empty_dict_returns_empty_dict():
    assert keymap(str.upper, {}) == {}


def test_keymap_factory_keyword_builds_requested_type():
    result = keymap(str.upper, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'A': 1}


def test_keymap_returns_new_dict_and_does_not_mutate_input():
    d = {'a': 1}
    result = keymap(str.upper, d)
    assert result is not d
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'Alice': 10, 'Bob': 20})
    assert result == {10: 'Alice', 20: 'Bob'}


def test_itemmap_function_receives_key_value_tuples_in_order():
    seen = []

    def record(item):
        seen.append(item)
        return item

    itemmap(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemmap_can_transform_keys_and_values_together():
    assert itemmap(lambda kv: (kv[0].upper(), kv[1] * 10), {'a': 1}) == {'A': 10}


def test_itemmap_empty_dict_returns_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_factory_keyword_builds_requested_type():
    result = itemmap(lambda kv: kv, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_itemmap_non_pair_result_raises_type_error():
    with pytest.raises(TypeError):
        itemmap(lambda kv: 1, {'a': 1})


def test_itemmap_wrong_length_result_raises_value_error():
    with pytest.raises(ValueError):
        itemmap(lambda kv: (1, 2, 3), {'a': 1})


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_matches_predicate():
    def iseven(x):
        return x % 2 == 0

    assert valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_no_matches_returns_empty_dict():
    assert valfilter(lambda v: False, {'a': 1, 'b': 2}) == {}


def test_valfilter_all_matches_returns_equal_new_dict():
    d = {'a': 1, 'b': 2}
    result = valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_preserves_insertion_order():
    result = valfilter(lambda v: v > 0, {'b': 1, 'a': 2, 'c': -1, 'd': 3})
    assert list(result) == ['b', 'a', 'd']


def test_valfilter_predicate_receives_values_only():
    seen = []

    def record(v):
        seen.append(v)
        return True

    valfilter(record, {'a': 1, 'b': 2})
    assert seen == [1, 2]


def test_valfilter_empty_dict_returns_empty_dict():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_factory_keyword_builds_requested_type():
    result = valfilter(lambda v: v > 1, {'a': 1, 'b': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'b': 2}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_matches_predicate():
    def iseven(x):
        return x % 2 == 0

    assert keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_no_matches_returns_empty_dict():
    assert keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_predicate_receives_keys_only():
    seen = []

    def record(k):
        seen.append(k)
        return True

    keyfilter(record, {'a': 1, 'b': 2})
    assert seen == ['a', 'b']


def test_keyfilter_preserves_insertion_order():
    result = keyfilter(lambda k: k != 'x', {'b': 1, 'x': 2, 'a': 3})
    assert list(result) == ['b', 'a']


def test_keyfilter_factory_keyword_builds_requested_type():
    result = keyfilter(lambda k: k == 'a', {'a': 1, 'b': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_keyfilter_empty_dict_returns_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_predicate_on_key_value_tuple():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_tuples_in_order():
    seen = []

    def record(item):
        seen.append(item)
        return False

    itemfilter(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_can_compare_key_and_value():
    assert itemfilter(lambda kv: kv[0] < kv[1], {1: 2, 3: 2}) == {1: 2}


def test_itemfilter_no_matches_returns_empty_dict():
    assert itemfilter(lambda item: False, {'a': 1}) == {}


def test_itemfilter_factory_keyword_builds_requested_type():
    result = itemfilter(lambda kv: kv[1] > 1, {'a': 1, 'b': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'b': 2}


def test_itemfilter_empty_dict_returns_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_overwrites_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_into_empty_dict():
    assert assoc({}, 'a', 1) == {'a': 1}


def test_assoc_does_not_mutate_original_and_returns_new_object():
    d = {'x': 1}
    result = assoc(d, 'x', 2)
    assert result == {'x': 2}
    assert result is not d
    assert d == {'x': 1}


def test_assoc_stores_none_value_under_key():
    result = assoc({}, 'a', None)
    assert 'a' in result
    assert result['a'] is None


def test_assoc_factory_keyword_builds_requested_type():
    result = assoc({'x': 1}, 'y', 2, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [('x', 1), ('y', 2)]


def test_assoc_factory_passed_positionally():
    result = assoc({'x': 1}, 'y', 2, OrderedDict)
    assert type(result) is OrderedDict


def test_assoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        assoc({}, [1], 2)


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key_copy_branch():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_multiple_keys_copy_branch():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'a', 'b') == {'c': 3, 'd': 4, 'e': 5}


def test_dissoc_removes_all_keys_set_branch():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_partial_removal_set_branch_ignores_missing_key():
    d = {'x': 1, 'y': 2, 'z': 3, 'w': 4}
    assert dissoc(d, 'x', 'y', 'q') == {'z': 3, 'w': 4}


def test_dissoc_missing_key_ignored_copy_branch():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'zzz') == d


def test_dissoc_missing_key_ignored_set_branch():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_equal_new_dict():
    d = {'x': 1}
    result = dissoc(d)
    assert result == {'x': 1}
    assert result is not d


def test_dissoc_empty_dict_no_keys_returns_empty_dict():
    assert dissoc({}) == {}


def test_dissoc_empty_dict_with_key_returns_empty_dict():
    assert dissoc({}, 'a') == {}


def test_dissoc_does_not_mutate_input_copy_branch():
    d = {'a': 1, 'b': 2}
    result = dissoc(d, 'a')
    assert result == {'b': 2}
    assert d == {'a': 1, 'b': 2}


def test_dissoc_does_not_mutate_input_set_branch():
    d = {'a': 1, 'b': 2, 'c': 3}
    result = dissoc(d, 'a', 'b', 'c')
    assert result == {}
    assert d == {'a': 1, 'b': 2, 'c': 3}


def test_dissoc_factory_keyword_copy_branch_preserves_order():
    result = dissoc({'a': 1, 'b': 2}, 'a', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [('b', 2)]


def test_dissoc_factory_keyword_set_branch_builds_requested_type():
    result = dissoc({'a': 1, 'b': 2, 'c': 3}, 'a', 'b', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'c': 3}


def test_dissoc_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        dissoc({'a': 1}, 'a', bogus=1)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------------
# assoc_in
#
# NOTE: these tests pin the current behaviour of update_in, which is used by
# assoc_in. In the current code the final-step condition is inverted relative
# to the docstring: when the final key exists, func(default) is applied, and
# when it is missing, d[key] is evaluated and raises KeyError. assoc_in passes
# value as default, so it works for existing keys and raises KeyError for
# missing ones.
# ---------------------------------------------------------------------------

def test_assoc_in_replaces_existing_top_level_value():
    assert assoc_in({'a': 0}, ['a'], 5) == {'a': 5}


def test_assoc_in_replaces_nested_value_and_keeps_siblings():
    d = {'order': {'items': ['Apple'], 'costs': [0.5]}, 'name': 'Alice'}
    result = assoc_in(d, ['order', 'costs'], [0.25, 1.0])
    assert result == {
        'order': {'items': ['Apple'], 'costs': [0.25, 1.0]},
        'name': 'Alice',
    }


def test_assoc_in_does_not_mutate_original():
    d = {'a': {'b': 1}}
    result = assoc_in(d, ['a', 'b'], 2)
    assert result == {'a': {'b': 2}}
    assert d == {'a': {'b': 1}}


def test_assoc_in_value_none_is_stored():
    assert assoc_in({'a': 1}, ['a'], None) == {'a': None}


def test_assoc_in_missing_top_level_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        assoc_in({}, ['a'], 1)
    assert excinfo.value.args == ('a',)


def test_assoc_in_missing_final_nested_key_raises_key_error():
    with pytest.raises(KeyError):
        assoc_in({'a': {}}, ['a', 'b'], 1)


def test_assoc_in_missing_intermediate_key_raises_key_error():
    with pytest.raises(KeyError):
        assoc_in({}, ['a', 'b'], 1)


def test_assoc_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        assoc_in({'a': 1}, [], 2)


def test_assoc_in_factory_keyword_builds_requested_type_at_each_level():
    result = assoc_in({'a': {'b': 1}}, ['a', 'b'], 2, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result['a']) is OrderedDict
    assert result == {'a': {'b': 2}}


def test_assoc_in_non_mapping_intermediate_raises_type_error():
    with pytest.raises(TypeError):
        assoc_in({'a': 1}, ['a', 'b'], 2)


# ---------------------------------------------------------------------------
# update_in
# (see the note above assoc_in about the current final-step behaviour)
# ---------------------------------------------------------------------------

def test_update_in_applies_func_to_default_when_key_present():
    assert update_in({'a': 0}, ['a'], lambda x: x + 1, 5) == {'a': 6}


def test_update_in_func_receives_default_not_existing_value():
    assert update_in({'a': 0}, ['a'], lambda x: ('got', x)) == {'a': ('got', None)}


def test_update_in_default_defaults_to_none():
    assert update_in({'a': 0}, ['a'], lambda x: x) == {'a': None}


def test_update_in_single_missing_key_raises_key_error():
    with pytest.raises(KeyError):
        update_in({}, ['a'], lambda x: x, 1)


def test_update_in_nested_present_path_applies_func_to_default():
    d = {'a': {'b': 1}}
    result = update_in(d, ['a', 'b'], lambda x: x + 1, 5)
    assert result == {'a': {'b': 6}}
    assert d == {'a': {'b': 1}}


def test_update_in_three_levels_uses_default_not_stored_value():
    d = {'a': {'b': {'c': 1}}}
    result = update_in(d, ['a', 'b', 'c'], lambda x: x + 1, 0)
    # func is applied to default 0 -> 1, not to the stored value 1 -> 2
    assert result == {'a': {'b': {'c': 1}}}


def test_update_in_missing_intermediate_key_raises_key_error():
    with pytest.raises(KeyError):
        update_in({}, ['a', 'b'], lambda x: x, 5)


def test_update_in_missing_final_key_in_existing_parent_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        update_in({'a': {}}, ['a', 'b'], lambda x: x, 5)
    assert excinfo.value.args == ('b',)


def test_update_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        update_in({'a': 1}, [], lambda x: x)


def test_update_in_tuple_keys_accepted():
    assert update_in({'a': {'b': 1}}, ('a', 'b'), lambda x: x * 10, 3) == {'a': {'b': 30}}


def test_update_in_non_mapping_intermediate_raises_type_error():
    with pytest.raises(TypeError):
        update_in({'a': 1}, ['a', 'b'], lambda x: x, 0)


def test_update_in_factory_keyword_builds_requested_type_at_each_level():
    result = update_in({'a': {'b': 1}}, ['a', 'b'], lambda x: x + 1, 5, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result['a']) is OrderedDict
    assert result == {'a': {'b': 6}}


def test_update_in_factory_passed_positionally():
    result = update_in({'a': 1}, ['a'], lambda x: x + 1, 0, OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_list_index(transaction):
    assert get_in(['purchase', 'items', 0], transaction) == 'Apple'


def test_get_in_top_level_key(transaction):
    assert get_in(['name'], transaction) == 'Alice'


def test_get_in_nested_float_in_list(transaction):
    assert get_in(['purchase', 'costs', 1], transaction) == 1.25


def test_get_in_missing_key_returns_default_none(transaction):
    assert get_in(['purchase', 'total'], transaction) is None


def test_get_in_missing_key_returns_custom_default(transaction):
    assert get_in(['purchase', 'total'], transaction, 0) == 0


def test_get_in_string_index_on_list_returns_default(transaction):
    assert get_in(['purchase', 'items', 'apple'], transaction) is None


def test_get_in_index_out_of_range_returns_default(transaction):
    assert get_in(['purchase', 'items', 10], transaction) is None


def test_get_in_unhashable_key_on_dict_returns_default():
    assert get_in([['x']], {'a': 1}) is None


def test_get_in_missing_intermediate_key_returns_default():
    assert get_in(['x', 'y'], {}) is None


def test_get_in_non_subscriptable_intermediate_returns_default():
    assert get_in(['a', 'b'], {'a': 1}) is None


def test_get_in_positional_default_argument():
    assert get_in(['x'], {}, 7) == 7


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_index_error_is_reraised():
    with pytest.raises(IndexError):
        get_in([10], [1, 2], no_default=True)


def test_get_in_no_default_type_error_is_reraised():
    with pytest.raises(TypeError):
        get_in(['apple'], [1, 2], no_default=True)


def test_get_in_no_default_with_explicit_default_still_raises():
    with pytest.raises(KeyError):
        get_in(['x'], {}, 7, True)


def test_get_in_no_default_found_returns_value():
    assert get_in(['a'], {'a': 1}, no_default=True) == 1


def test_get_in_found_none_value_is_not_replaced_by_default():
    assert get_in(['a'], {'a': None}, default=5) is None


def test_get_in_found_falsy_value_is_not_replaced_by_default():
    assert get_in(['a'], {'a': 0}, default=9) == 0


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert get_in([], coll) is coll
    assert get_in([], 5) == 5


def test_get_in_string_collection_with_integer_key():
    assert get_in([0], 'abc') == 'a'


def test_get_in_list_of_dicts():
    assert get_in([1, 'k'], [{'k': 1}, {'k': 2}]) == 2


def test_get_in_tuple_keys():
    assert get_in(('a', 'b', 'c'), {'a': {'b': {'c': 42}}}) == 42


def test_get_in_non_subscriptable_intermediate_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['a', 'b'], {'a': 1}, no_default=True)

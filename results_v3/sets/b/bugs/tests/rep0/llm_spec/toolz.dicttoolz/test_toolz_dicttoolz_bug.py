import collections

import pytest

import toolz.dicttoolz as dicttoolz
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


TRANSACTION = {
    'name': 'Alice',
    'purchase': {
        'items': ['Apple', 'Orange'],
        'costs': [0.50, 1.25],
    },
    'credit card': '5555-1234-1234-1234',
}


# ---------------------------------------------------------------------------
# Module-level API
# ---------------------------------------------------------------------------

def test_all_exports_exactly_the_public_functions():
    expected = {
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    }
    assert set(dicttoolz.__all__) == expected
    assert len(dicttoolz.__all__) == 13


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict():
    assert _get_factory(merge, {}) is dict


def test_get_factory_returns_supplied_factory():
    assert _get_factory(merge, {'factory': collections.OrderedDict}) is collections.OrderedDict


def test_get_factory_unexpected_kwarg_raises_type_error_with_message():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge, {'bogus': 1})
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_get_factory_factory_plus_unexpected_kwarg_raises():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(dissoc, {'factory': dict, 'bogus': 1})
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_wins():
    assert merge({'a': 1}, {'a': 2, 'b': 2}, {'b': 3}) == {'a': 2, 'b': 3}


def test_merge_does_not_mutate_inputs():
    d1 = {'a': 1}
    d2 = {'b': 2}
    merge(d1, d2)
    assert d1 == {'a': 1}
    assert d2 == {'b': 2}


def test_merge_returns_new_object_for_multiple_dicts():
    d = {'a': 1}
    result = merge(d, {'b': 2})
    assert result is not d


def test_merge_single_dict_returns_copy():
    d = {'a': 1}
    result = merge(d)
    assert result == {'a': 1}
    assert result is not d


def test_merge_empty_dicts_returns_empty():
    assert merge({}, {}) == {}


def test_merge_empty_with_nonempty():
    assert merge({}, {'a': 1}) == {'a': 1}


def test_merge_default_factory_is_dict():
    assert type(merge({'a': 1}, {'b': 2})) is dict


def test_merge_custom_factory_builds_result_type_and_order():
    result = merge({'a': 1}, {'b': 2}, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert list(result.items()) == [('a', 1), ('b', 2)]


def test_merge_factory_called_exactly_once_with_no_args():
    calls = []

    def factory():
        calls.append(None)
        return {}

    merge({'a': 1}, {'b': 2}, factory=factory)
    assert calls == [None]


def test_merge_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge({'a': 1}, bogus=1)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_merge_single_list_of_dicts_argument_is_unpacked():
    # BUG: the check uses `len(dicts) != 1`, so a single iterable of dicts is
    # not unpacked. Documented intent: a collection of dicts is merged.
    assert merge([{1: 2}, {3: 4}]) == {1: 2, 3: 4}


def test_merge_single_tuple_of_dicts_argument_is_unpacked():
    # BUG: same root cause as above.
    assert merge(({'a': 1}, {'a': 2})) == {'a': 2}


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values_for_shared_keys():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_key_in_only_one_dict_gets_singleton_list():
    assert merge_with(sum, {1: 1, 2: 2}, {2: 20, 3: 30}) == {1: 1, 2: 22, 3: 30}


def test_merge_with_func_receives_values_in_order():
    result = merge_with(lambda vs: vs, {'a': 1}, {'a': 2}, {'a': 3})
    assert result == {'a': [1, 2, 3]}


def test_merge_with_func_receives_a_list():
    result = merge_with(type, {'a': 1}, {'a': 2})
    assert result == {'a': list}


def test_merge_with_func_called_once_per_key():
    calls = []

    def f(vs):
        calls.append(tuple(vs))
        return sum(vs)

    result = merge_with(f, {1: 1, 2: 2}, {1: 10})
    assert result == {1: 11, 2: 2}
    assert sorted(calls) == [(1, 10), (2,)]


def test_merge_with_does_not_mutate_inputs():
    d1 = {1: 1}
    d2 = {1: 2}
    merge_with(sum, d1, d2)
    assert d1 == {1: 1}
    assert d2 == {1: 2}


def test_merge_with_single_list_of_dicts_argument():
    assert merge_with(sum, [{1: 1, 2: 2}, {1: 10}]) == {1: 11, 2: 2}


def test_merge_with_empty_list_argument_returns_empty():
    assert merge_with(sum, []) == {}


def test_merge_with_empty_dicts_returns_empty():
    assert merge_with(sum, {}, {}) == {}


def test_merge_with_custom_factory():
    result = merge_with(sum, {1: 1}, {1: 2}, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {1: 3}


def test_merge_with_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge_with(sum, {1: 1}, {1: 2}, bogus=True)
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'bogus'"


def test_merge_with_single_dict_argument_applies_func_to_singleton_lists():
    # BUG: `len(dicts) == 1 or ...` unpacks a lone dict into its keys,
    # causing AttributeError. Documented intent: a single dict is valid input.
    assert merge_with(sum, {1: 1, 2: 2}) == {1: 1, 2: 2}


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_values():
    assert valmap(lambda x: x + 1, {'a': 1, 'b': 2}) == {'a': 2, 'b': 3}


def test_valmap_docstring_example_with_lists():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert valmap(sum, bills) == {"Alice": 65, "Bob": 45}


def test_valmap_keeps_keys_unchanged():
    assert set(valmap(str, {1: 1, 2: 2})) == {1, 2}


def test_valmap_empty_input_returns_empty():
    assert valmap(str, {}) == {}


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(lambda x: x * 10, d)
    assert d == {'a': 1}


def test_valmap_applies_func_once_per_value_in_order():
    calls = []
    valmap(lambda x: calls.append(x), {'a': 1, 'b': 2})
    assert calls == [1, 2]


def test_valmap_custom_factory():
    result = valmap(lambda x: x, {'a': 1}, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_keys():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_keeps_values_unchanged():
    assert keymap(str.upper, {'a': [1]}) == {'A': [1]}


def test_keymap_collision_later_key_wins():
    assert keymap(lambda k: 'x', {'a': 1, 'b': 2}) == {'x': 2}


def test_keymap_empty_input_returns_empty():
    assert keymap(str.upper, {}) == {}


def test_keymap_does_not_mutate_input():
    d = {'a': 1}
    keymap(str.upper, d)
    assert d == {'a': 1}


def test_keymap_custom_factory():
    result = keymap(str.upper, {'a': 1}, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {'A': 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_func_returns_new_key_value_pairs():
    assert itemmap(lambda kv: (kv[1], kv[0]), {'a': 1}) == {1: 'a'}


def test_itemmap_transforms_keys_and_values_independently():
    result = itemmap(lambda kv: (kv[0] * 2, kv[1] + 1), {1: 10, 2: 20})
    assert result == {2: 11, 4: 21}


def test_itemmap_docstring_example_with_reversed():
    accountids = {"Alice": 10, "Bob": 20}
    assert itemmap(reversed, accountids) == {10: "Alice", 20: "Bob"}


def test_itemmap_empty_input_returns_empty():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_custom_factory():
    result = itemmap(lambda kv: kv, {'a': 1}, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {'a': 1}


def test_itemmap_does_not_mutate_input():
    d = {'a': 1}
    itemmap(lambda kv: (kv[1], kv[0]), d)
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_matches():
    iseven = lambda x: x % 2 == 0
    assert valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_no_matches_returns_empty():
    assert valfilter(lambda v: False, {'a': 1, 'b': 2}) == {}


def test_valfilter_all_match_returns_full_copy():
    d = {'a': 1, 'b': 2}
    result = valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_empty_input_returns_empty():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_predicate_receives_values():
    seen = []
    valfilter(lambda v: seen.append(v) or True, {'a': 1, 'b': 2})
    assert seen == [1, 2]


def test_valfilter_falsy_values_are_tested_not_skipped():
    assert valfilter(bool, {'a': 0, 'b': 1}) == {'b': 1}


def test_valfilter_does_not_mutate_input():
    d = {'a': 1, 'b': 2}
    valfilter(lambda v: v > 1, d)
    assert d == {'a': 1, 'b': 2}


def test_valfilter_custom_factory():
    result = valfilter(lambda v: True, {'a': 1}, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_matches():
    iseven = lambda x: x % 2 == 0
    assert keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys():
    seen = []
    keyfilter(lambda k: seen.append(k) or True, {'a': 1, 'b': 2})
    assert seen == ['a', 'b']


def test_keyfilter_no_matches_returns_empty():
    assert keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_empty_input_returns_empty():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_does_not_mutate_input():
    d = {1: 'a', 2: 'b'}
    keyfilter(lambda k: k == 1, d)
    assert d == {1: 'a', 2: 'b'}


def test_keyfilter_custom_factory():
    result = keyfilter(lambda k: True, {'a': 1}, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_docstring_example_keeps_matching_items():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert itemfilter(isvalid, d) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []
    itemfilter(lambda item: seen.append(item) or True, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_no_matches_returns_empty():
    assert itemfilter(lambda item: False, {'a': 1}) == {}


def test_itemfilter_empty_input_returns_empty():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_does_not_mutate_input():
    d = {'a': 1, 'b': 2}
    itemfilter(lambda item: item[1] > 1, d)
    assert d == {'a': 1, 'b': 2}


def test_itemfilter_custom_factory():
    result = itemfilter(lambda item: True, {'a': 1}, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_overwrites_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_mutate_input():
    d = {'x': 1}
    assoc(d, 'x', 2)
    assert d == {'x': 1}


def test_assoc_returns_new_object():
    d = {'x': 1}
    assert assoc(d, 'x', 1) is not d


def test_assoc_into_empty_dict():
    assert assoc({}, 'a', None) == {'a': None}


def test_assoc_stores_value_by_reference():
    value = [1]
    assert assoc({}, 'a', value)['a'] is value


def test_assoc_custom_factory():
    result = assoc({'x': 1}, 'y', 2, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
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


def test_dissoc_no_keys_returns_copy():
    d = {'x': 1}
    result = dissoc(d)
    assert result == {'x': 1}
    assert result is not d


def test_dissoc_does_not_mutate_input():
    d = {'x': 1, 'y': 2}
    dissoc(d, 'y')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_empty_dict_no_keys():
    assert dissoc({}) == {}


def test_dissoc_empty_dict_with_missing_key():
    assert dissoc({}, 'a') == {}


def test_dissoc_few_keys_relative_to_size_uses_delete_path():
    # len(keys)=5 < 10 * 0.6 = 6
    d = {i: i for i in range(10)}
    assert dissoc(d, 0, 1, 2, 3, 4) == {i: i for i in range(5, 10)}


def test_dissoc_threshold_boundary_uses_rebuild_path_with_same_result():
    # len(keys)=6 is not < 10 * 0.6 = 6, so the rebuild path is taken.
    d = {i: i for i in range(10)}
    assert dissoc(d, 0, 1, 2, 3, 4, 5) == {i: i for i in range(6, 10)}


def test_dissoc_many_keys_with_missing_entries_rebuild_path():
    assert dissoc({'x': 1}, 'a', 'b') == {'x': 1}


def test_dissoc_custom_factory_delete_path():
    result = dissoc({'x': 1, 'y': 2}, 'y', factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {'x': 1}


def test_dissoc_custom_factory_rebuild_path():
    result = dissoc({'x': 1, 'y': 2}, 'x', 'y', factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {}


def test_dissoc_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        dissoc({'x': 1}, 'x', bogus=1)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_dict_then_list_index():
    assert get_in(['purchase', 'items', 0], TRANSACTION) == 'Apple'


def test_get_in_top_level_key():
    assert get_in(['name'], TRANSACTION) == 'Alice'


def test_get_in_empty_keys_returns_collection_itself():
    d = {'a': 1}
    assert get_in([], d) is d


def test_get_in_tuple_path_accepted():
    assert get_in(('a', 'b'), {'a': {'b': 2}}) == 2


def test_get_in_missing_key_returns_default_none():
    assert get_in(['purchase', 'total'], TRANSACTION) is None


def test_get_in_missing_key_returns_custom_default():
    assert get_in(['purchase', 'total'], TRANSACTION, 0) == 0


def test_get_in_index_out_of_range_returns_default():
    assert get_in(['purchase', 'items', 10], TRANSACTION, 'd') == 'd'


def test_get_in_string_key_on_list_returns_default():
    assert get_in(['purchase', 'items', 'apple'], TRANSACTION, 'd') == 'd'


def test_get_in_non_subscriptable_value_returns_default():
    # 'Alice'['x'] raises TypeError
    assert get_in(['name', 'x'], TRANSACTION, 'd') == 'd'


def test_get_in_none_collection_returns_default():
    assert get_in(['a'], None, 'd') == 'd'


def test_get_in_unhashable_key_returns_default():
    assert get_in([[1]], {}, 'd') == 'd'


def test_get_in_found_none_value_is_returned_not_default():
    assert get_in(['a'], {'a': None}, 'd') is None


def test_get_in_found_falsy_value_is_returned():
    result = get_in(['a'], {'a': 0}, 'd')
    assert result == 0
    assert type(result) is int


def test_get_in_string_index_on_string_value():
    assert get_in([1], 'abc') == 'b'


def test_get_in_default_passed_positionally():
    assert get_in(['missing'], {}, 'fallback') == 'fallback'


def test_get_in_no_default_raises_key_error_with_key():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([5], [1], no_default=True)


def test_get_in_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['a', 'b'], {'a': 5}, no_default=True)


def test_get_in_no_default_true_still_returns_found_value():
    assert get_in(['name'], TRANSACTION, no_default=True) == 'Alice'


def test_get_in_no_default_takes_precedence_over_default():
    with pytest.raises(KeyError):
        get_in(['x'], {}, 'd', no_default=True)


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_single_key_replaces_existing_value():
    assert assoc_in({'a': 1}, ['a'], 2) == {'a': 2}


def test_assoc_in_single_key_adds_missing_value():
    assert assoc_in({}, ['a'], 1) == {'a': 1}


def test_assoc_in_nested_existing_path_replaces_leaf():
    assert assoc_in({'a': {'b': 1}}, ['a', 'b'], 2) == {'a': {'b': 2}}


def test_assoc_in_does_not_mutate_input():
    d = {'a': {'b': 1}}
    assoc_in(d, ['a', 'b'], 2)
    assert d == {'a': {'b': 1}}


def test_assoc_in_preserves_sibling_keys():
    # BUG: the nested dict is rebuilt empty, dropping sibling 'c'.
    assert assoc_in({'a': {'b': 1, 'c': 3}}, ['a', 'b'], 2) == {'a': {'b': 2, 'c': 3}}


def test_assoc_in_creates_nested_dicts_for_missing_path():
    # BUG: `if k not in d: d = d[k]` raises KeyError for missing intermediate keys.
    assert assoc_in({}, ['a', 'b'], 1) == {'a': {'b': 1}}


def test_assoc_in_custom_factory_single_key():
    result = assoc_in({'a': 1}, ['a'], 2, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {'a': 2}


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_single_key_applies_func():
    assert update_in({'a': 0}, ['a'], lambda x: x + 1) == {'a': 1}


def test_update_in_single_missing_key_uses_default():
    assert update_in({}, ['a'], lambda x: x + 1, 10) == {'a': 11}


def test_update_in_single_missing_key_default_is_none():
    assert update_in({}, ['a'], lambda x: x) == {'a': None}


def test_update_in_single_existing_key_ignores_default():
    assert update_in({'a': 5}, ['a'], lambda x: x * 2, 100) == {'a': 10}


def test_update_in_single_key_keeps_other_keys():
    assert update_in({'a': 1, 'b': 2}, ['a'], lambda x: x + 1) == {'a': 2, 'b': 2}


def test_update_in_single_key_does_not_mutate_input():
    d = {'a': 0}
    update_in(d, ['a'], lambda x: x + 1)
    assert d == {'a': 0}


def test_update_in_func_receives_existing_value():
    seen = []
    update_in({'a': 'x'}, ['a'], lambda v: seen.append(v) or v)
    assert seen == ['x']


def test_update_in_missing_key_func_receives_default():
    seen = []
    update_in({}, ['a'], lambda v: seen.append(v) or v, 'dflt')
    assert seen == ['dflt']


def test_update_in_single_key_custom_factory():
    result = update_in({'a': 1}, ['a'], lambda x: x, factory=collections.OrderedDict)
    assert type(result) is collections.OrderedDict
    assert result == {'a': 1}


def test_update_in_nested_existing_path_applies_func():
    # BUG: the existing-path branch replaces the nested dict with an empty one.
    assert update_in({'a': {'b': 1}}, ['a', 'b'], lambda x: x + 1) == {'a': {'b': 2}}


def test_update_in_nested_preserves_sibling_keys():
    # BUG: siblings of the updated key are dropped.
    result = update_in({'a': {'b': 1, 'c': 3}}, ['a', 'b'], lambda x: x + 1)
    assert result == {'a': {'b': 2, 'c': 3}}


def test_update_in_nested_does_not_mutate_input():
    d = {'a': {'b': 1}}
    update_in(d, ['a', 'b'], lambda x: x + 1)
    assert d == {'a': {'b': 1}}


def test_update_in_docstring_example_transaction_costs_sum():
    # BUG: the same nested-path logic applies sum() to an empty dict.
    result = update_in(TRANSACTION, ['purchase', 'costs'], sum)
    assert result == {
        'name': 'Alice',
        'purchase': {'items': ['Apple', 'Orange'], 'costs': 1.75},
        'credit card': '5555-1234-1234-1234',
    }


def test_update_in_docstring_example_missing_nested_path_creates_dicts():
    # BUG: `if k not in d: d = d[k]` raises KeyError for missing intermediate keys.
    assert update_in({}, [1, 2, 3], str, default="bar") == {1: {2: {3: 'bar'}}}


def test_update_in_docstring_example_partial_path_creates_remaining_dicts():
    # BUG: same as above.
    assert update_in({1: 'foo'}, [2, 3, 4], lambda x: x + 1, 0) == {
        1: 'foo',
        2: {3: {4: 1}},
    }


def test_update_in_nested_missing_path_uses_default_at_leaf():
    # BUG: intermediate dicts cannot be created.
    assert update_in({}, ['a', 'b'], lambda x: x + 1, 0) == {'a': {'b': 1}}

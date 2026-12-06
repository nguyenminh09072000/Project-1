import re
from collections import ChainMap, OrderedDict

import pytest

import toolz.dicttoolz
from toolz.dicttoolz import (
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
from toolz.dicttoolz import _get_factory


def sample_func(*args, **kwargs):
    return None


def inc(x):
    return x + 1


def make_transaction():
    return {
        'name': 'Alice',
        'purchase': {
            'items': ['Apple', 'Orange'],
            'costs': [0.50, 1.25],
        },
        'credit card': '5555-1234-1234-1234',
    }


def boom(*args):
    raise AssertionError("function should not have been called")


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_all_exports_public_api():
    assert set(toolz.dicttoolz.__all__) == {
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    }


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict_when_no_kwargs():
    assert _get_factory(sample_func, {}) is dict


def test_get_factory_returns_supplied_factory_and_pops_it():
    kwargs = {'factory': OrderedDict}
    assert _get_factory(sample_func, kwargs) is OrderedDict
    assert kwargs == {}


def test_get_factory_unexpected_keyword_raises_type_error():
    kwargs = {'bogus': 1}
    with pytest.raises(TypeError, match=re.escape(
            "sample_func() got an unexpected keyword argument 'bogus'")):
        _get_factory(sample_func, kwargs)


def test_get_factory_factory_plus_unexpected_keyword_raises_type_error():
    kwargs = {'factory': list, 'bogus': 1}
    with pytest.raises(TypeError, match=re.escape(
            "sample_func() got an unexpected keyword argument 'bogus'")):
        _get_factory(sample_func, kwargs)


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_value_wins():
    assert merge({'a': 1}, {'a': 2}, {'a': 3}) == {'a': 3}


def test_merge_returns_new_object_and_does_not_mutate_inputs():
    a = {1: 1}
    b = {2: 2}
    result = merge(a, b)
    assert result == {1: 1, 2: 2}
    assert result is not a
    assert result is not b
    assert a == {1: 1}
    assert b == {2: 2}


def test_merge_accepts_single_list_of_dicts():
    assert merge([{1: 1}, {2: 2}]) == {1: 1, 2: 2}


def test_merge_accepts_single_tuple_of_dicts_with_precedence():
    assert merge(({'a': 1}, {'a': 9})) == {'a': 9}


def test_merge_empty_list_argument_returns_empty_dict():
    assert merge([]) == {}


def test_merge_empty_dict_inputs_return_empty_dict():
    assert merge({}, {}) == {}


def test_merge_single_dict_returns_equal_copy():
    original = {1: 2}
    result = merge(original)
    assert result == {1: 2}
    assert result is not original


def test_merge_no_arguments_returns_empty_dict():
    assert merge() == {}


def test_merge_accepts_non_dict_mapping_inputs():
    assert merge({1: 1}, ChainMap({2: 2})) == {1: 1, 2: 2}


def test_merge_factory_keyword_builds_result_with_factory():
    result = merge({1: 2}, {3: 4}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 2, 3: 4}
    assert list(result) == [1, 3]


def test_merge_factory_with_list_argument():
    result = merge([{1: 2}, {3: 4}], factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 2, 3: 4}


def test_merge_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            "merge() got an unexpected keyword argument 'bogus'")):
        merge({}, {}, bogus=1)


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values_of_shared_keys():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_in_order_as_list():
    calls = []

    def total(values):
        calls.append(list(values))
        return sum(values)

    result = merge_with(total, {'a': 1}, {'a': 2}, {'a': 3})
    assert result == {'a': 6}
    assert calls == [[1, 2, 3]]


def test_merge_with_key_in_single_dict_gets_singleton_list():
    result = merge_with(lambda vs: vs, {1: 'a'}, {2: 'b'})
    assert result == {1: ['a'], 2: ['b']}


def test_merge_with_key_missing_from_some_dicts():
    assert merge_with(sum, {'a': 1}, {'b': 2}, {'a': 10}) == {'a': 11, 'b': 2}


def test_merge_with_single_dict_applies_func_to_singleton_lists():
    assert merge_with(list, {'a': 1}) == {'a': [1]}


def test_merge_with_single_list_of_dicts_sums_values():
    assert merge_with(sum, [{1: 1}, {1: 2}]) == {1: 3}


def test_merge_with_empty_dicts_returns_empty_without_calling_func():
    assert merge_with(boom, {}, {}) == {}


def test_merge_with_no_dicts_returns_empty_dict():
    assert merge_with(sum) == {}


def test_merge_with_preserves_first_seen_key_order():
    result = merge_with(sum, {'b': 1, 'a': 2}, {'c': 3, 'a': 4})
    assert result == {'a': 6, 'b': 1, 'c': 3}
    assert list(result) == ['b', 'a', 'c']


def test_merge_with_factory_keyword_builds_result_with_factory():
    result = merge_with(sum, {1: 1}, {1: 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 3}


def test_merge_with_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            "merge_with() got an unexpected keyword argument 'bogus'")):
        merge_with(sum, {}, bogus=1)


def test_merge_with_does_not_mutate_inputs():
    a = {1: 1}
    b = {1: 2}
    merge_with(sum, a, b)
    assert a == {1: 1}
    assert b == {1: 2}


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_each_value():
    assert valmap(lambda x: x * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_doc_example_sums_lists():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert valmap(sum, bills) == {'Alice': 65, 'Bob': 45}


def test_valmap_calls_func_once_per_value():
    calls = []
    valmap(lambda v: calls.append(v) or v, {'a': 1, 'b': 2})
    assert calls == [1, 2]


def test_valmap_empty_dict_returns_empty_without_calling_func():
    assert valmap(boom, {}) == {}


def test_valmap_preserves_keys_and_order():
    result = valmap(str, {'x': 1, 'y': 2})
    assert result == {'x': '1', 'y': '2'}
    assert list(result) == ['x', 'y']


def test_valmap_factory_keyword_positional_builds_result_with_factory():
    result = valmap(str, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': '1'}


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(inc, d)
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_each_key_keeping_values():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_doc_example_lowercases_names():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert keymap(str.lower, bills) == {
        'alice': [20, 15, 30],
        'bob': [10, 35],
    }


def test_keymap_key_collision_later_entry_wins():
    assert keymap(lambda k: 'same', {'a': 1, 'b': 2}) == {'same': 2}


def test_keymap_empty_dict_returns_empty_without_calling_func():
    assert keymap(boom, {}) == {}


def test_keymap_factory_keyword_builds_result_with_factory():
    result = keymap(str.upper, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'A': 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value_via_func():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'Alice': 10, 'Bob': 20})
    assert result == {10: 'Alice', 20: 'Bob'}


def test_itemmap_doc_example_with_reversed():
    assert itemmap(reversed, {'Alice': 10, 'Bob': 20}) == {
        10: 'Alice',
        20: 'Bob',
    }


def test_itemmap_func_receives_key_value_tuples_in_order():
    seen = []

    def record(item):
        seen.append(item)
        return item

    itemmap(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemmap_can_change_both_key_and_value():
    assert itemmap(lambda kv: (kv[0] + '!', kv[1] * 10), {'a': 1}) == {'a!': 10}


def test_itemmap_empty_dict_returns_empty_without_calling_func():
    assert itemmap(boom, {}) == {}


def test_itemmap_factory_keyword_builds_result_with_factory():
    result = itemmap(lambda kv: kv, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_doc_example_keeps_even_values():
    iseven = lambda x: x % 2 == 0
    assert valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_no_matches_returns_empty_dict():
    assert valfilter(lambda v: v > 100, {'a': 1, 'b': 2}) == {}


def test_valfilter_all_match_returns_equal_copy():
    d = {'a': 1, 'b': 2}
    result = valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_empty_dict_returns_empty():
    assert valfilter(boom, {}) == {}


def test_valfilter_keeps_falsy_values_that_satisfy_predicate():
    assert valfilter(lambda v: v is not None, {'a': None, 'b': 0}) == {'b': 0}


def test_valfilter_predicate_receives_values_not_keys():
    assert valfilter(lambda v: v > 1, {'a': 1, 'b': 2}) == {'b': 2}


def test_valfilter_factory_keyword_builds_result_with_factory():
    result = valfilter(lambda v: v > 0, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


def test_valfilter_does_not_mutate_input():
    d = {'a': 1, 'b': 2}
    valfilter(lambda v: v > 1, d)
    assert d == {'a': 1, 'b': 2}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_doc_example_keeps_even_keys():
    iseven = lambda x: x % 2 == 0
    assert keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_not_values():
    result = keyfilter(lambda k: k.startswith('a'),
                       {'apple': 1, 'banana': 2, 'avocado': 3})
    assert result == {'apple': 1, 'avocado': 3}


def test_keyfilter_no_matches_returns_empty_dict():
    assert keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_empty_dict_returns_empty_without_calling_predicate():
    assert keyfilter(boom, {}) == {}


def test_keyfilter_factory_keyword_builds_result_with_factory():
    result = keyfilter(lambda k: True, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_doc_example_uses_key_and_value():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuples_in_order():
    seen = []

    def record(item):
        seen.append(item)
        return True

    itemfilter(record, {1: 2, 2: 3})
    assert seen == [(1, 2), (2, 3)]


def test_itemfilter_no_matches_returns_empty_dict():
    assert itemfilter(lambda kv: False, {'a': 1}) == {}


def test_itemfilter_empty_dict_returns_empty_without_calling_predicate():
    assert itemfilter(boom, {}) == {}


def test_itemfilter_factory_keyword_builds_result_with_factory():
    result = itemfilter(lambda kv: kv[1] > 1, {'a': 1, 'b': 2},
                        factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'b': 2}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_replaces_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_mutate_input_and_returns_new_object():
    d = {'x': 1}
    result = assoc(d, 'y', 3)
    assert d == {'x': 1}
    assert result is not d


def test_assoc_into_empty_dict():
    assert assoc({}, 'a', 1) == {'a': 1}


def test_assoc_none_value_is_stored():
    result = assoc({}, 'a', None)
    assert 'a' in result
    assert result['a'] is None


def test_assoc_existing_key_keeps_position():
    assert list(assoc({'a': 1, 'b': 2}, 'a', 9)) == ['a', 'b']


def test_assoc_factory_keyword_builds_result_with_factory():
    result = assoc({'x': 1}, 'y', 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'x': 1, 'y': 2}
    assert list(result) == ['x', 'y']


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_doc_example_removes_one_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_doc_example_removes_all_keys():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_few_keys_from_large_dict_removes_only_those_keys():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'a') == {'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_many_keys_removes_only_those_keys():
    assert dissoc({'a': 1, 'b': 2, 'c': 3}, 'a', 'b') == {'c': 3}


def test_dissoc_many_keys_including_missing_key():
    assert dissoc({'a': 1, 'b': 2, 'c': 3}, 'a', 'zzz') == {'b': 2, 'c': 3}


def test_dissoc_removing_every_key_returns_empty_dict():
    assert dissoc({'x': 1, 'y': 2}, 'x', 'y') == {}


def test_dissoc_no_keys_returns_equal_copy():
    d = {'a': 1}
    result = dissoc(d)
    assert result == {'a': 1}
    assert result is not d


def test_dissoc_empty_dict_returns_empty():
    assert dissoc({}, 'a') == {}


def test_dissoc_falsy_remaining_values_are_kept():
    assert dissoc({'a': 0, 'b': None}, 'a') == {'b': None}


def test_dissoc_does_not_mutate_input():
    d = {'x': 1, 'y': 2}
    dissoc(d, 'y')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_factory_keyword_builds_result_with_factory():
    result = dissoc({'a': 1, 'b': 2}, 'a', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'b': 2}


def test_dissoc_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            "dissoc() got an unexpected keyword argument 'bogus'")):
        dissoc({'a': 1}, 'a', bogus=1)


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_replaces_existing_nested_value():
    purchase = {
        'name': 'Alice',
        'order': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
        'credit card': '5555-1234-1234-1234',
    }
    result = assoc_in(purchase, ['order', 'costs'], [0.25, 1.00])
    assert result == {
        'name': 'Alice',
        'order': {'items': ['Apple', 'Orange'], 'costs': [0.25, 1.00]},
        'credit card': '5555-1234-1234-1234',
    }
    assert purchase['order']['costs'] == [0.50, 1.25]


def test_assoc_in_replaces_existing_top_level_key():
    assert assoc_in({'a': 1, 'b': 2}, ['a'], 9) == {'a': 9, 'b': 2}


def test_assoc_in_new_top_level_key_in_empty_dict():
    assert assoc_in({}, ['a'], 1) == {'a': 1}


def test_assoc_in_creates_missing_nested_dicts():
    assert assoc_in({}, ['a', 'b', 'c'], 1) == {'a': {'b': {'c': 1}}}


def test_assoc_in_value_replaces_whole_subtree():
    assert assoc_in({'a': {'b': 1, 'c': 2}}, ['a'], 5) == {'a': 5}


def test_assoc_in_does_not_mutate_input():
    d = {'a': {'b': 1}}
    result = assoc_in(d, ['a', 'b'], 2)
    assert result == {'a': {'b': 2}}
    assert d == {'a': {'b': 1}}


def test_assoc_in_none_value_is_stored():
    assert assoc_in({'a': 1}, ['a'], None) == {'a': None}


def test_assoc_in_factory_keyword_builds_nested_factories():
    result = assoc_in({'a': {'b': 1}}, ['a', 'b'], 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 2}}


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_doc_example_top_level_key():
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_nested_existing_key_applies_func():
    assert update_in({'a': {'b': 1}}, ['a', 'b'], inc) == {'a': {'b': 2}}


def test_update_in_three_level_existing_key():
    assert update_in({'a': {'b': {'c': 1}}}, ['a', 'b', 'c'],
                     lambda x: x * 5) == {'a': {'b': {'c': 5}}}


def test_update_in_func_receives_existing_value_not_default():
    assert update_in({'a': 10}, ['a'], lambda x: x * 2, default=999) == {'a': 20}


def test_update_in_missing_key_passes_default_to_func():
    assert update_in({}, ['a'], lambda x: x, default='dflt') == {'a': 'dflt'}


def test_update_in_missing_key_default_is_none_by_default():
    assert update_in({}, ['a'], lambda x: ('got', x)) == {'a': ('got', None)}


def test_update_in_doc_example_missing_top_level_key_with_default():
    assert update_in({}, [1, 2, 3], str, default="bar") == {
        1: {2: {3: 'bar'}}
    }


def test_update_in_doc_example_missing_nested_path():
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {
        1: 'foo',
        2: {3: {4: 1}},
    }


def test_update_in_missing_final_key_in_existing_nested_dict():
    assert update_in({'a': {'b': 1}}, ['a', 'c'], lambda x: x, default=3) == {
        'a': {'b': 1, 'c': 3}
    }


def test_update_in_missing_intermediate_keeps_other_keys():
    assert update_in({'x': 1}, ['a', 'b'], lambda x: x, default=7) == {
        'x': 1,
        'a': {'b': 7},
    }


def test_update_in_tuple_keys_are_accepted():
    assert update_in({'a': 1}, ('a',), inc) == {'a': 2}


def test_update_in_does_not_mutate_original_nested_input():
    d = {'a': {'b': 1}}
    result = update_in(d, ['a', 'b'], inc)
    assert result == {'a': {'b': 2}}
    assert d == {'a': {'b': 1}}


def test_update_in_factory_keyword_builds_nested_factories():
    result = update_in({'a': {'b': 1}}, ['a', 'b'], inc, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 2}}


def test_update_in_transaction_sum_of_costs():
    transaction = make_transaction()
    result = update_in(transaction, ['purchase', 'costs'], sum)
    assert result['purchase']['costs'] == pytest.approx(1.75)
    assert result['purchase']['items'] == ['Apple', 'Orange']
    assert result['name'] == 'Alice'
    assert transaction['purchase']['costs'] == [0.50, 1.25]


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_doc_example_nested_list_index():
    assert get_in(['purchase', 'items', 0], make_transaction()) == 'Apple'


def test_get_in_doc_example_top_level_key():
    assert get_in(['name'], make_transaction()) == 'Alice'


def test_get_in_missing_key_returns_none_by_default():
    assert get_in(['purchase', 'total'], make_transaction()) is None


def test_get_in_string_index_on_list_returns_none_by_default():
    assert get_in(['purchase', 'items', 'apple'], make_transaction()) is None


def test_get_in_out_of_range_index_returns_none_by_default():
    assert get_in(['purchase', 'items', 10], make_transaction()) is None


def test_get_in_missing_key_returns_supplied_default():
    assert get_in(['purchase', 'total'], make_transaction(), 0) == 0


def test_get_in_missing_key_returns_supplied_default_object():
    assert get_in(['zz'], {}, default='missing') == 'missing'


def test_get_in_found_falsy_value_is_returned_not_default():
    assert get_in(['a'], {'a': 0}, 'd') == 0


def test_get_in_found_none_value_is_returned_not_default():
    assert get_in(['a'], {'a': None}, 'd') is None


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert get_in([], coll) is coll


def test_get_in_negative_index():
    assert get_in([-1], [1, 2, 3]) == 3


def test_get_in_tuple_keys_are_accepted():
    assert get_in(('a', 'b'), {'a': {'b': 2}}) == 2


def test_get_in_missing_intermediate_returns_default():
    assert get_in(['a', 'b'], {}, 'd') == 'd'


def test_get_in_non_subscriptable_intermediate_returns_default():
    assert get_in(['a', 'b'], {'a': 5}, 'd') == 'd'


def test_get_in_none_collection_returns_default():
    assert get_in(['a'], None) is None


def test_get_in_no_default_raises_key_error_with_key():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_nested_missing_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['a', 'b'], {'a': {}}, no_default=True)
    assert excinfo.value.args == ('b',)


def test_get_in_no_default_index_error_is_raised():
    with pytest.raises(IndexError):
        get_in([5], [1, 2], no_default=True)


def test_get_in_no_default_type_error_is_raised():
    with pytest.raises(TypeError):
        get_in(['apple'], [1, 2], no_default=True)


def test_get_in_no_default_raises_even_when_default_given():
    with pytest.raises(KeyError):
        get_in(['y'], {}, default=0, no_default=True)


def test_get_in_no_default_returns_found_value():
    assert get_in(['name'], make_transaction(), no_default=True) == 'Alice'

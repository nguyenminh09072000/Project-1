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
# Helpers
# ---------------------------------------------------------------------------

def inc(x):
    return x + 1


class SpyDict(dict):
    """dict subclass that records how many times ``update`` was called."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update_calls = 0

    def update(self, *args, **kwargs):
        self.update_calls += 1
        super().update(*args, **kwargs)


def make_transaction():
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

def test_all_lists_public_api():
    assert set(toolz.dicttoolz.__all__) == {
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    }


def test_all_names_are_callable_attributes():
    for name in toolz.dicttoolz.__all__:
        assert callable(getattr(toolz.dicttoolz, name))


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict():
    assert _get_factory(merge, {}) is dict


def test_get_factory_returns_supplied_factory():
    assert _get_factory(merge, {'factory': OrderedDict}) is OrderedDict


def test_get_factory_removes_factory_entry_from_kwargs():
    kwargs = {'factory': OrderedDict}
    _get_factory(merge, kwargs)
    assert kwargs == {}


def test_get_factory_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge, {'bogus': 1})
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_get_factory_message_uses_function_name():
    def custom_name():
        pass

    with pytest.raises(TypeError) as excinfo:
        _get_factory(custom_name, {'z': 1})
    assert str(excinfo.value) == "custom_name() got an unexpected keyword argument 'z'"


def test_get_factory_extra_keyword_alongside_factory_raises():
    kwargs = {'factory': OrderedDict, 'extra': 1}
    with pytest.raises(TypeError) as excinfo:
        _get_factory(dissoc, kwargs)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'extra'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_wins():
    assert merge({'a': 1}, {'a': 2, 'b': 2}, {'a': 3}) == {'a': 3, 'b': 2}


def test_merge_single_dict_returns_equal_new_object():
    d = {'a': 1}
    result = merge(d)
    assert result == {'a': 1}
    assert result is not d


def test_merge_empty_dicts_returns_empty():
    assert merge({}, {}) == {}


def test_merge_does_not_mutate_inputs():
    a = {'x': 1}
    b = {'x': 2}
    merge(a, b)
    assert a == {'x': 1}
    assert b == {'x': 2}


def test_merge_accepts_single_list_of_dicts():
    assert merge([{1: 2}, {3: 4}]) == {1: 2, 3: 4}


def test_merge_accepts_tuple_of_dicts_with_later_precedence():
    assert merge(({'a': 1}, {'a': 5, 'b': 2})) == {'a': 5, 'b': 2}


def test_merge_factory_creates_result_type():
    result = merge({'a': 1}, {'b': 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1, 'b': 2}
    assert list(result) == ['a', 'b']


def test_merge_default_result_type_is_dict():
    assert type(merge({'a': 1}, {'b': 2})) is dict


def test_merge_unexpected_keyword_raises():
    with pytest.raises(TypeError) as excinfo:
        merge({'a': 1}, bogus=1)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values_for_shared_keys():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_single_dict_wraps_value_in_list():
    assert merge_with(len, {'a': 'xyz'}) == {'a': 1}


def test_merge_with_func_receives_list_of_values_in_order():
    captured = []

    def capture(vals):
        captured.append(vals)
        return vals

    result = merge_with(capture, {'a': 1}, {'a': 2}, {'a': 3})
    assert captured == [[1, 2, 3]]
    assert result == {'a': [1, 2, 3]}


def test_merge_with_applies_func_once_per_key():
    result = merge_with(len, {'a': 'x', 'b': 'y'}, {'a': 'z'})
    assert result == {'a': 2, 'b': 1}


def test_merge_with_keys_unique_to_one_dict_are_kept():
    assert merge_with(sum, {'a': 1}, {'b': 2}) == {'a': 1, 'b': 2}


def test_merge_with_empty_dicts_returns_empty():
    assert merge_with(sum, {}, {}) == {}


def test_merge_with_single_empty_dict_returns_empty():
    assert merge_with(sum, {}) == {}


def test_merge_with_does_not_mutate_inputs():
    a = {'x': 1}
    b = {'x': 2}
    merge_with(sum, a, b)
    assert a == {'x': 1}
    assert b == {'x': 2}


def test_merge_with_factory_creates_result_type():
    result = merge_with(sum, {'a': 1}, {'a': 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 3}


def test_merge_with_unexpected_keyword_raises():
    with pytest.raises(TypeError) as excinfo:
        merge_with(sum, {'a': 1}, bogus=1)
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'bogus'"


def test_merge_with_accepts_single_list_of_dicts():
    assert merge_with(sum, [{1: 1}, {1: 10}]) == {1: 11}


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_function_to_values():
    assert valmap(inc, {'a': 1, 'b': 2}) == {'a': 2, 'b': 3}


def test_valmap_leaves_keys_unchanged():
    assert valmap(str, {1: 2}) == {1: '2'}


def test_valmap_function_called_once_per_value_in_order():
    calls = []

    def record(v):
        calls.append(v)
        return v

    valmap(record, {'a': 1, 'b': 2})
    assert calls == [1, 2]


def test_valmap_empty_dict_returns_empty():
    assert valmap(inc, {}) == {}


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(inc, d)
    assert d == {'a': 1}


def test_valmap_default_result_type_is_dict():
    assert type(valmap(inc, {'a': 1})) is dict


def test_valmap_factory_passed_positionally():
    result = valmap(inc, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 2}


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_function_to_keys():
    assert keymap(str, {1: 'a', 2: 'b'}) == {'1': 'a', '2': 'b'}


def test_keymap_leaves_values_unchanged():
    assert keymap(str.upper, {'a': [1, 2]}) == {'A': [1, 2]}


def test_keymap_collision_later_key_wins():
    assert keymap(lambda k: 0, {1: 'a', 2: 'b'}) == {0: 'b'}


def test_keymap_function_receives_keys_in_order():
    calls = []

    def record(k):
        calls.append(k)
        return k

    keymap(record, {1: 'a', 2: 'b'})
    assert calls == [1, 2]


def test_keymap_empty_dict_returns_empty():
    assert keymap(str, {}) == {}


def test_keymap_factory_passed_positionally():
    result = keymap(str, {1: 'a'}, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'1': 'a'}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_keys_and_values():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'Alice': 10, 'Bob': 20})
    assert result == {10: 'Alice', 20: 'Bob'}


def test_itemmap_function_receives_key_value_tuples():
    seen = []

    def record(item):
        seen.append(item)
        return item

    result = itemmap(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]
    assert result == {'a': 1, 'b': 2}


def test_itemmap_can_transform_key_and_value():
    assert itemmap(lambda kv: (kv[0] * 2, kv[1] + 1), {'a': 1}) == {'aa': 2}


def test_itemmap_empty_dict_returns_empty():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_returned_pair_of_wrong_length_raises_value_error():
    with pytest.raises(ValueError):
        itemmap(lambda kv: (kv[0], kv[1], 0), {'a': 1})


def test_itemmap_factory_creates_result_type():
    result = itemmap(lambda kv: kv, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_matches():
    iseven = lambda x: x % 2 == 0
    assert valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_predicate_receives_values_only():
    seen = []

    def record(v):
        seen.append(v)
        return True

    valfilter(record, {1: 2, 2: 3, 3: 4, 4: 5})
    assert seen == [2, 3, 4, 5]


def test_valfilter_no_matches_returns_empty():
    assert valfilter(lambda v: False, {'a': 1}) == {}


def test_valfilter_all_match_returns_equal_new_object():
    d = {'a': 1, 'b': 2}
    result = valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_empty_dict_returns_empty():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_does_not_mutate_input():
    d = {'a': 1, 'b': 2}
    valfilter(lambda v: v > 1, d)
    assert d == {'a': 1, 'b': 2}


def test_valfilter_factory_creates_result_type():
    result = valfilter(lambda v: True, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_matches():
    iseven = lambda x: x % 2 == 0
    assert keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_only():
    seen = []

    def record(k):
        seen.append(k)
        return True

    keyfilter(record, {1: 2, 2: 3, 3: 4, 4: 5})
    assert seen == [1, 2, 3, 4]


def test_keyfilter_no_matches_returns_empty():
    assert keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_empty_dict_returns_empty():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_factory_creates_result_type():
    result = keyfilter(lambda k: True, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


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
        return True

    itemfilter(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_can_use_key_and_value_together():
    assert itemfilter(lambda kv: kv[0] < kv[1], {1: 2, 3: 2}) == {1: 2}


def test_itemfilter_empty_dict_returns_empty():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_creates_result_type():
    result = itemfilter(lambda item: True, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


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
    assert assoc({}, 'a', 1) == {'a': 1}


def test_assoc_stores_none_value():
    result = assoc({}, 'a', None)
    assert 'a' in result
    assert result['a'] is None


def test_assoc_factory_creates_result_type():
    result = assoc({'x': 1}, 'y', 2, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'x': 1, 'y': 2}


def test_assoc_default_result_type_is_dict():
    assert type(assoc({'x': 1}, 'y', 2)) is dict


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_all_keys():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_equal_new_object():
    d = {'x': 1}
    result = dissoc(d)
    assert result == {'x': 1}
    assert result is not d


def test_dissoc_empty_dict_returns_empty():
    assert dissoc({}, 'a') == {}


def test_dissoc_duplicate_keys_in_large_removal_branch():
    assert dissoc({'x': 1, 'y': 2}, 'x', 'x') == {'y': 2}


def test_dissoc_missing_key_ignored_on_copy_path():
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    assert dissoc(d, 'zz') == d


def test_dissoc_removal_path_keeps_remaining_keys():
    d = {'a': 1, 'b': 2, 'c': 3}
    assert dissoc(d, 'a', 'b') == {'c': 3}


def test_dissoc_removing_every_key_on_rebuild_path():
    assert dissoc({1: 1, 2: 2, 3: 3}, 1, 2, 3) == {}


def test_dissoc_few_keys_uses_copy_and_delete_path():
    d = {i: i for i in range(10)}
    result = dissoc(d, 0, 1, 2, 3, 4, factory=SpyDict)
    assert result == {5: 5, 6: 6, 7: 7, 8: 8, 9: 9}
    assert result.update_calls == 1


def test_dissoc_many_keys_uses_rebuild_path():
    d = {i: i for i in range(10)}
    result = dissoc(d, 0, 1, 2, 3, 4, 5, 6, factory=SpyDict)
    assert result == {7: 7, 8: 8, 9: 9}
    assert result.update_calls == 0


def test_dissoc_does_not_mutate_original_on_copy_path():
    d = {'x': 1, 'y': 2, 'z': 3, 'w': 4, 'v': 5, 'u': 6, 'q': 7, 'r': 8, 's': 9, 't': 10}
    dissoc(d, 'x')
    assert d == {'x': 1, 'y': 2, 'z': 3, 'w': 4, 'v': 5, 'u': 6, 'q': 7, 'r': 8, 's': 9, 't': 10}


def test_dissoc_does_not_mutate_original_on_rebuild_path():
    d = {'x': 1, 'y': 2}
    dissoc(d, 'x', 'y')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_factory_creates_result_type():
    result = dissoc({'x': 1, 'y': 2}, 'y', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'x': 1}


def test_dissoc_unexpected_keyword_raises():
    with pytest.raises(TypeError) as excinfo:
        dissoc({'x': 1}, 'x', bogus=1)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_replaces_existing_top_level_key():
    assert assoc_in({'a': 1}, ['a'], 2) == {'a': 2}


def test_assoc_in_replaces_existing_nested_value():
    assert assoc_in({'a': {'b': 1}}, ['a', 'b'], 5) == {'a': {'b': 5}}


def test_assoc_in_preserves_sibling_keys():
    d = {'a': {'b': 1, 'c': 2}, 'z': 3}
    assert assoc_in(d, ['a', 'b'], 9) == {'a': {'b': 9, 'c': 2}, 'z': 3}


def test_assoc_in_does_not_mutate_original():
    d = {'a': {'b': 1}}
    assoc_in(d, ['a', 'b'], 5)
    assert d == {'a': {'b': 1}}


def test_assoc_in_accepts_none_value():
    assert assoc_in({'a': 1}, ['a'], None) == {'a': None}


def test_assoc_in_docstring_style_nested_list_replacement():
    d = {
        'name': 'Alice',
        'order': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
    }
    result = assoc_in(d, ['order', 'costs'], [0.25, 1.00])
    assert result == {
        'name': 'Alice',
        'order': {'items': ['Apple', 'Orange'], 'costs': [0.25, 1.00]},
    }


def test_assoc_in_factory_creates_result_type():
    result = assoc_in({'a': 1}, ['a'], 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 2}


def test_assoc_in_creates_missing_top_level_key():
    assert assoc_in({}, ['a'], 1) == {'a': 1}


def test_assoc_in_creates_missing_nested_path():
    assert assoc_in({}, ['a', 'b'], 1) == {'a': {'b': 1}}


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_applies_function_to_existing_top_level_value():
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_applies_function_to_existing_nested_value():
    assert update_in({'a': {'b': 1}}, ['a', 'b'], inc) == {'a': {'b': 2}}


def test_update_in_passes_existing_value_not_default_to_func():
    assert update_in({'a': 1}, ['a'], lambda x: x, default=99) == {'a': 1}


def test_update_in_does_not_mutate_original_nested():
    d = {'a': {'b': 1}}
    update_in(d, ['a', 'b'], lambda x: 'new')
    assert d == {'a': {'b': 1}}


def test_update_in_does_not_mutate_original_top_level():
    d = {'a': 1}
    update_in(d, ['a'], lambda x: 'v')
    assert d == {'a': 1}


def test_update_in_preserves_sibling_keys():
    d = {'a': {'b': 1}, 'z': 2}
    assert update_in(d, ['a', 'b'], lambda x: 'new') == {'a': {'b': 'new'}, 'z': 2}


def test_update_in_accepts_tuple_keys():
    assert update_in({'a': {'b': 1}}, ('a', 'b'), lambda x: 'new') == {'a': {'b': 'new'}}


def test_update_in_factory_creates_result_type():
    result = update_in({'a': 1}, ['a'], lambda x: 'v', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 'v'}


def test_update_in_docstring_transaction_sum():
    transaction = make_transaction()
    result = update_in(transaction, ['purchase', 'costs'], sum)
    assert result == {
        'name': 'Alice',
        'credit card': '5555-1234-1234-1234',
        'purchase': {'costs': 1.75, 'items': ['Apple', 'Orange']},
    }


def test_update_in_creates_missing_top_level_key_with_func_of_default():
    assert update_in({}, ['a'], lambda x: x * 2, default=3) == {'a': 6}


def test_update_in_missing_key_default_none_passed_to_func():
    assert update_in({}, ['a'], lambda x: x) == {'a': None}


def test_update_in_creates_nested_dicts_for_missing_path():
    assert update_in({}, [1, 2, 3], str, default='bar') == {1: {2: {3: 'bar'}}}


def test_update_in_creates_remaining_path_under_existing_prefix():
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {1: 'foo', 2: {3: {4: 1}}}


def test_update_in_missing_nested_key_uses_default_for_func():
    assert update_in({}, ['a', 'b'], lambda x: x, default='D') == {'a': {'b': 'D'}}


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_dict_and_list_index():
    assert get_in(['purchase', 'items', 0], make_transaction()) == 'Apple'


def test_get_in_top_level_key():
    assert get_in(['name'], make_transaction()) == 'Alice'


def test_get_in_missing_key_returns_default_none():
    assert get_in(['purchase', 'total'], make_transaction()) is None


def test_get_in_string_index_on_list_returns_default_none():
    assert get_in(['purchase', 'items', 'apple'], make_transaction()) is None


def test_get_in_out_of_range_index_returns_default_none():
    assert get_in(['purchase', 'items', 10], make_transaction()) is None


def test_get_in_missing_key_returns_supplied_default():
    result = get_in(['purchase', 'total'], make_transaction(), 0)
    assert result == 0
    assert type(result) is int


def test_get_in_missing_key_returns_supplied_string_default():
    assert get_in(['purchase', 'total'], make_transaction(), 'D') == 'D'


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        get_in(['purchase', 'items', 10], make_transaction(), no_default=True)


def test_get_in_no_default_bad_index_type_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['name', 'x'], make_transaction(), no_default=True)


def test_get_in_no_default_raises_even_when_default_given():
    with pytest.raises(KeyError):
        get_in(['x'], {}, default=1, no_default=True)


def test_get_in_no_default_returns_value_when_found():
    assert get_in(['a'], {'a': 0}, no_default=True) == 0


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert get_in([], coll) is coll


def test_get_in_empty_keys_ignores_default():
    assert get_in([], {}, default=5) == {}


def test_get_in_accepts_tuple_keys():
    assert get_in(('purchase', 'items', 0), make_transaction()) == 'Apple'


def test_get_in_returns_stored_none_instead_of_default():
    assert get_in(['x'], {'x': None}, 'D') is None


def test_get_in_returns_stored_falsy_value_instead_of_default():
    assert get_in(['a', 'b'], {'a': {'b': 0}}, 'D') == 0


def test_get_in_negative_list_index():
    assert get_in([-1], [1, 2]) == 2


def test_get_in_string_collection_index():
    assert get_in([0], 'abc') == 'a'


def test_get_in_missing_middle_key_returns_default():
    assert get_in(['a', 'z', 'q'], {'a': {}}, 'D') == 'D'


def test_get_in_none_collection_returns_default():
    assert get_in(['a'], None, default='d') == 'd'


def test_get_in_other_exceptions_propagate():
    class Boom:
        def __getitem__(self, key):
            raise ValueError('boom')

    with pytest.raises(ValueError):
        get_in([0], Boom())

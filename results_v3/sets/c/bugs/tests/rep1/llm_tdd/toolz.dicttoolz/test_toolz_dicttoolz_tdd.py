import pytest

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


def inc(x):
    return x + 1


# ---------------------------------------------------------------- merge

def test_merge_combines_two_dicts_with_disjoint_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_later_dict_overrides_earlier_for_same_key():
    assert merge({'k': 'first'}, {'k': 'second'}) == {'k': 'second'}


def test_merge_three_dicts_last_wins_across_all():
    assert merge({'a': 1}, {'a': 2, 'b': 2}, {'b': 3}) == {'a': 2, 'b': 3}


def test_merge_single_dict_returns_equal_content():
    assert merge({'a': 1}) == {'a': 1}


def test_merge_returns_dict_type():
    assert isinstance(merge({1: 1}, {2: 2}), dict)


# ----------------------------------------------------------- merge_with

def test_merge_with_sum_example():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_as_list():
    result = merge_with(list, {1: 1}, {1: 10})
    assert result == {1: [1, 10]}
    assert isinstance(result[1], list)


def test_merge_with_passes_values_in_dict_order():
    result = merge_with(list, {'k': 'a'}, {'k': 'b'}, {'k': 'c'})
    assert result == {'k': ['a', 'b', 'c']}


def test_merge_with_key_in_single_dict_gets_single_element_list():
    assert merge_with(sum, {1: 1}, {2: 2}) == {1: 1, 2: 2}


def test_merge_with_func_applied_to_single_element_list():
    assert merge_with(lambda vals: vals[0] * 100, {1: 5}) == {1: 500}


# --------------------------------------------------------------- valmap

def test_valmap_applies_function_to_values():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert valmap(sum, bills) == {'Alice': 65, 'Bob': 45}


def test_valmap_does_not_change_keys():
    assert valmap(inc, {'a': 1, 'b': 2}) == {'a': 2, 'b': 3}


def test_valmap_empty_dict_returns_empty_dict():
    assert valmap(inc, {}) == {}


# --------------------------------------------------------------- keymap

def test_keymap_applies_function_to_keys():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert keymap(str.lower, bills) == {
        'alice': [20, 15, 30],
        'bob': [10, 35],
    }


def test_keymap_does_not_change_values():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_empty_dict_returns_empty_dict():
    assert keymap(str.lower, {}) == {}


# -------------------------------------------------------------- itemmap

def test_itemmap_swaps_key_and_value_items():
    accountids = {"Alice": 10, "Bob": 20}
    assert itemmap(lambda item: (item[1], item[0]), accountids) == {
        10: "Alice",
        20: "Bob",
    }


def test_itemmap_empty_dict_returns_empty_dict():
    assert itemmap(lambda item: item, {}) == {}


# ----------------------------------------------------------- valfilter

def test_valfilter_keeps_items_whose_value_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert valfilter(iseven, d) == {1: 2, 3: 4}


def test_valfilter_no_match_returns_empty_dict():
    assert valfilter(lambda x: x > 100, {1: 2, 3: 4}) == {}


def test_valfilter_all_match_returns_all_items():
    assert valfilter(lambda x: True, {1: 2, 3: 4}) == {1: 2, 3: 4}


# ----------------------------------------------------------- keyfilter

def test_keyfilter_keeps_items_whose_key_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert keyfilter(iseven, d) == {2: 3, 4: 5}


def test_keyfilter_no_match_returns_empty_dict():
    assert keyfilter(lambda x: x > 100, {1: 2, 3: 4}) == {}


# ---------------------------------------------------------- itemfilter

def test_itemfilter_uses_key_and_value_of_each_item():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert itemfilter(isvalid, d) == {2: 3}


def test_itemfilter_no_match_returns_empty_dict():
    assert itemfilter(lambda item: False, {1: 2}) == {}


# --------------------------------------------------------------- assoc

def test_assoc_sets_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_modify_original():
    original = {'x': 1}
    assoc(original, 'x', 2)
    assert original == {'x': 1}


def test_assoc_returns_new_object():
    original = {'x': 1}
    result = assoc(original, 'x', 2)
    assert result is not original


# --------------------------------------------------------------- dissoc

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_multiple_keys():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_does_not_modify_original():
    original = {'x': 1, 'y': 2}
    dissoc(original, 'y')
    assert original == {'x': 1, 'y': 2}


# ----------------------------------------------------------- assoc_in

def test_assoc_in_replaces_nested_value():
    d = {'a': {'b': 1, 'c': 2}}
    assert assoc_in(d, ['a', 'b'], 9) == {'a': {'b': 9, 'c': 2}}


def test_assoc_in_top_level_key_behaves_like_assoc():
    assert assoc_in({'x': 1}, ['x'], 2) == {'x': 2}


def test_assoc_in_list_value_replaced_as_whole():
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


# ---------------------------------------------------------- update_in

def test_update_in_top_level_key_applies_func():
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_nested_key_applies_func():
    d = {'a': {'b': 1}}
    assert update_in(d, ['a', 'b'], inc) == {'a': {'b': 2}}


def test_update_in_does_not_mutate_original():
    d = {'a': {'b': 1}}
    update_in(d, ['a', 'b'], inc)
    assert d == {'a': {'b': 1}}


def test_update_in_missing_path_creates_nested_dicts_with_func_default():
    assert update_in({}, [1, 2, 3], str, default="bar") == {
        1: {2: {3: 'bar'}}
    }


def test_update_in_missing_key_keeps_existing_entries():
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {
        1: 'foo',
        2: {3: {4: 1}},
    }


def test_update_in_accepts_tuple_keys():
    assert update_in({'a': {'b': 1}}, ('a', 'b'), inc) == {'a': {'b': 2}}


# -------------------------------------------------------------- get_in

@pytest.fixture
def transaction():
    return {
        'name': 'Alice',
        'purchase': {
            'items': ['Apple', 'Orange'],
            'costs': [0.50, 1.25],
        },
        'credit card': '5555-1234-1234-1234',
    }


def test_get_in_nested_list_index(transaction):
    assert get_in(['purchase', 'items', 0], transaction) == 'Apple'


def test_get_in_top_level_key(transaction):
    assert get_in(['name'], transaction) == 'Alice'


def test_get_in_missing_key_returns_none_by_default(transaction):
    assert get_in(['purchase', 'total'], transaction) is None


def test_get_in_string_index_on_list_returns_none(transaction):
    assert get_in(['purchase', 'items', 'apple'], transaction) is None


def test_get_in_out_of_range_index_returns_none(transaction):
    assert get_in(['purchase', 'items', 10], transaction) is None


def test_get_in_missing_key_returns_custom_default(transaction):
    assert get_in(['purchase', 'total'], transaction, 0) == 0


def test_get_in_missing_intermediate_key_returns_default(transaction):
    assert get_in(['missing', 'deeper'], transaction, 'dflt') == 'dflt'


def test_get_in_empty_keys_returns_collection_itself(transaction):
    assert get_in([], transaction) is transaction


def test_get_in_no_default_raises_key_error_for_missing_key():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_raises_for_out_of_range_index(transaction):
    with pytest.raises((KeyError, IndexError)):
        get_in(['purchase', 'items', 10], transaction, no_default=True)


def test_get_in_no_default_true_still_returns_found_value(transaction):
    assert get_in(['name'], transaction, no_default=True) == 'Alice'

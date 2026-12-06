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


# ---------------------------------------------------------------- merge

def test_merge_combines_disjoint_dicts():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


# ---------------------------------------------------------------- merge_with

def test_merge_with_sum_combines_values_of_shared_keys():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_to_func_as_list():
    result = merge_with(list, {1: 1, 2: 2}, {1: 10, 2: 20})
    assert result == {1: [1, 10], 2: [2, 20]}


def test_merge_with_passes_all_three_values_as_list():
    assert merge_with(sum, {1: 1}, {1: 2}, {1: 3}) == {1: 6}


# ---------------------------------------------------------------- valmap

def test_valmap_applies_func_to_each_value():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert valmap(sum, bills) == {"Alice": 65, "Bob": 45}


def test_valmap_keeps_keys_unchanged():
    assert valmap(lambda v: v * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


# ---------------------------------------------------------------- keymap

def test_keymap_applies_func_to_keys():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert keymap(str.lower, bills) == {
        'alice': [20, 15, 30],
        'bob': [10, 35],
    }


# ---------------------------------------------------------------- itemmap

def test_itemmap_applies_func_to_items():
    accountids = {"Alice": 10, "Bob": 20}
    assert itemmap(reversed, accountids) == {10: "Alice", 20: "Bob"}


# ---------------------------------------------------------------- valfilter

def test_valfilter_keeps_items_whose_value_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert valfilter(iseven, d) == {1: 2, 3: 4}


def test_valfilter_all_rejected_returns_empty_dict():
    assert valfilter(lambda v: False, {1: 2, 3: 4}) == {}


# ---------------------------------------------------------------- keyfilter

def test_keyfilter_keeps_items_whose_key_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert keyfilter(iseven, d) == {2: 3, 4: 5}


def test_keyfilter_all_rejected_returns_empty_dict():
    assert keyfilter(lambda k: False, {1: 2, 3: 4}) == {}


# ---------------------------------------------------------------- itemfilter

def test_itemfilter_predicate_receives_key_value_pair():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert itemfilter(isvalid, d) == {2: 3}


# ---------------------------------------------------------------- assoc

def test_assoc_replaces_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_modify_input():
    original = {'x': 1}
    assoc(original, 'x', 2)
    assert original == {'x': 1}


# ---------------------------------------------------------------- dissoc

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_multiple_keys():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_does_not_modify_input():
    original = {'x': 1, 'y': 2}
    dissoc(original, 'y')
    assert original == {'x': 1, 'y': 2}


# ---------------------------------------------------------------- get_in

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


def test_get_in_missing_key_returns_default_none(transaction):
    assert get_in(['purchase', 'total'], transaction) is None


def test_get_in_missing_key_returns_given_default(transaction):
    assert get_in(['purchase', 'total'], transaction, 0) == 0


def test_get_in_string_index_on_list_returns_default(transaction):
    assert get_in(['purchase', 'items', 'apple'], transaction) is None


def test_get_in_out_of_range_index_returns_default(transaction):
    assert get_in(['purchase', 'items', 10], transaction) is None


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError, match="y"):
        get_in(['y'], {}, no_default=True)


def test_get_in_no_default_out_of_range_index_raises_index_error(transaction):
    with pytest.raises(IndexError):
        get_in(['purchase', 'items', 10], transaction, no_default=True)


# ---------------------------------------------------------------- update_in

def test_update_in_applies_func_to_existing_value():
    inc = lambda x: x + 1
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_applies_func_to_nested_value():
    d = {'p': {'costs': [0.5, 1.25]}}
    assert update_in(d, ['p', 'costs'], sum) == {'p': {'costs': 1.75}}


def test_update_in_creates_nested_dicts_for_missing_path():
    assert update_in({}, [1, 2, 3], str, default="bar") == {1: {2: {3: 'bar'}}}


def test_update_in_missing_path_keeps_existing_keys():
    inc = lambda x: x + 1
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {
        1: 'foo',
        2: {3: {4: 1}},
    }


def test_update_in_accepts_tuple_keys():
    inc = lambda x: x + 1
    assert update_in({'a': 0}, ('a',), inc) == {'a': 1}


def test_update_in_does_not_modify_input():
    inc = lambda x: x + 1
    original = {'a': 0}
    update_in(original, ['a'], inc)
    assert original == {'a': 0}


# ---------------------------------------------------------------- assoc_in

def test_assoc_in_replaces_nested_value():
    purchase = {
        'name': 'Alice',
        'order': {
            'items': ['Apple', 'Orange'],
            'costs': [0.50, 1.25],
        },
        'credit card': '5555-1234-1234-1234',
    }
    result = assoc_in(purchase, ['order', 'costs'], [0.25, 1.00])
    assert result == {
        'name': 'Alice',
        'order': {
            'items': ['Apple', 'Orange'],
            'costs': [0.25, 1.00],
        },
        'credit card': '5555-1234-1234-1234',
    }


def test_assoc_in_replaces_simple_nested_scalar():
    assert assoc_in({'a': {'b': 1}}, ['a', 'b'], 2) == {'a': {'b': 2}}

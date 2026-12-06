import pytest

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


# ---------------------------------------------------------------- merge

def test_merge_combines_disjoint_dicts():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_has_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_later_dict_overrides_earlier_for_same_key():
    assert merge({'a': 1}, {'a': 2}) == {'a': 2}


def test_merge_returns_dict_type():
    assert isinstance(merge({1: 'one'}, {2: 'two'}), dict)


# ---------------------------------------------------------------- merge_with

def test_merge_with_applies_func_to_combined_values():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_as_list():
    seen = []

    def record(vals):
        seen.append(vals)
        return sum(vals)

    result = merge_with(record, {1: 1}, {1: 2})
    assert result == {1: 3}
    assert len(seen) == 1
    assert isinstance(seen[0], list)
    assert seen[0] == [1, 2]


# ---------------------------------------------------------------- valmap

BILLS = {"Alice": [20, 15, 30], "Bob": [10, 35]}


def test_valmap_applies_func_to_values():
    assert valmap(sum, BILLS) == {'Alice': 65, 'Bob': 45}


def test_valmap_preserves_keys():
    assert set(valmap(sum, BILLS).keys()) == {"Alice", "Bob"}


def test_valmap_empty_dict_returns_empty_dict():
    assert valmap(sum, {}) == {}


def test_valmap_does_not_modify_input():
    d = {"Alice": [20, 15, 30]}
    valmap(sum, d)
    assert d == {"Alice": [20, 15, 30]}


# ---------------------------------------------------------------- keymap

def test_keymap_applies_func_to_keys():
    assert keymap(str.lower, BILLS) == {
        'alice': [20, 15, 30],
        'bob': [10, 35],
    }


def test_keymap_keeps_values_unchanged():
    result = keymap(str.lower, {"Alice": 1})
    assert result == {'alice': 1}


def test_keymap_empty_dict_returns_empty_dict():
    assert keymap(str.lower, {}) == {}


# ---------------------------------------------------------------- itemmap

def test_itemmap_applies_func_to_items_swapping_pairs():
    accountids = {"Alice": 10, "Bob": 20}
    result = itemmap(lambda item: (item[1], item[0]), accountids)
    assert result == {10: "Alice", 20: "Bob"}


def test_itemmap_empty_dict_returns_empty_dict():
    assert itemmap(lambda item: item, {}) == {}


# ---------------------------------------------------------------- valfilter

def test_valfilter_keeps_items_whose_value_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert valfilter(iseven, d) == {1: 2, 3: 4}


def test_valfilter_no_matches_returns_empty_dict():
    assert valfilter(lambda x: x > 100, {1: 2, 3: 4}) == {}


def test_valfilter_does_not_modify_input():
    d = {1: 2, 2: 3}
    valfilter(lambda x: x % 2 == 0, d)
    assert d == {1: 2, 2: 3}


# ---------------------------------------------------------------- keyfilter

def test_keyfilter_keeps_items_whose_key_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert keyfilter(iseven, d) == {2: 3, 4: 5}


def test_keyfilter_no_matches_returns_empty_dict():
    assert keyfilter(lambda x: x > 100, {1: 2, 3: 4}) == {}


def test_keyfilter_does_not_modify_input():
    d = {1: 2, 2: 3}
    keyfilter(lambda x: x % 2 == 0, d)
    assert d == {1: 2, 2: 3}


# ---------------------------------------------------------------- itemfilter

def test_itemfilter_uses_key_and_value_of_item():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert itemfilter(isvalid, d) == {2: 3}


def test_itemfilter_no_matches_returns_empty_dict():
    assert itemfilter(lambda item: False, {1: 2}) == {}


# ---------------------------------------------------------------- assoc

def test_assoc_replaces_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_modify_original():
    d = {'x': 1}
    result = assoc(d, 'x', 2)
    assert d == {'x': 1}
    assert result is not d


# ---------------------------------------------------------------- dissoc

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_multiple_keys():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_does_not_modify_original():
    d = {'x': 1, 'y': 2}
    result = dissoc(d, 'y')
    assert d == {'x': 1, 'y': 2}
    assert result == {'x': 1}


# ---------------------------------------------------------------- assoc_in

def test_assoc_in_replaces_nested_value():
    d = {'name': 'Alice', 'order': {'items': ['Apple'], 'costs': [0.5]}}
    result = assoc_in(d, ['order', 'costs'], [0.25, 1.0])
    assert result == {
        'name': 'Alice',
        'order': {'items': ['Apple'], 'costs': [0.25, 1.0]},
    }


def test_assoc_in_single_level_key():
    assert assoc_in({'x': 1}, ['x'], 2) == {'x': 2}


# ---------------------------------------------------------------- update_in

def test_update_in_applies_func_to_top_level_value():
    inc = lambda x: x + 1
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_applies_func_to_nested_value():
    d = {'name': 'Alice', 'purchase': {'items': ['Apple'], 'costs': [1, 2]}}
    result = update_in(d, ['purchase', 'costs'], sum)
    assert result == {
        'name': 'Alice',
        'purchase': {'items': ['Apple'], 'costs': 3},
    }


def test_update_in_does_not_mutate_original():
    d = {'a': 0}
    update_in(d, ['a'], lambda x: x + 1)
    assert d == {'a': 0}


def test_update_in_creates_nested_dicts_for_missing_path():
    assert update_in({}, [1, 2, 3], str, default="bar") == {
        1: {2: {3: 'bar'}}
    }


def test_update_in_creates_nested_dicts_with_default_applied_func():
    inc = lambda x: x + 1
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {
        1: 'foo',
        2: {3: {4: 1}},
    }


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


def test_get_in_non_integer_index_into_list_returns_none(transaction):
    assert get_in(['purchase', 'items', 'apple'], transaction) is None


def test_get_in_out_of_range_index_returns_none(transaction):
    assert get_in(['purchase', 'items', 10], transaction) is None


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_out_of_range_index_raises_index_error():
    with pytest.raises(IndexError):
        get_in([10], [1, 2, 3], no_default=True)

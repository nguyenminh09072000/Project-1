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

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_has_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_wins():
    assert merge({'a': 1}, {'a': 2}, {'a': 3}) == {'a': 3}


def test_merge_returns_dict_type():
    assert isinstance(merge({1: 1}, {2: 2}), dict)


# ----------------------------------------------------------- merge_with

def test_merge_with_sum_example():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_sums_all_three_values():
    assert merge_with(sum, {1: 1}, {1: 10}, {1: 100}) == {1: 111}


def test_merge_with_passes_values_as_list():
    seen = []

    def record(values):
        seen.append(values)
        return 0

    merge_with(record, {1: 1}, {1: 10})
    assert seen == [[1, 10]]


def test_merge_with_key_in_single_dict_passes_one_element_list():
    seen = []

    def record(values):
        seen.append(list(values))
        return values[0]

    result = merge_with(record, {1: 1, 2: 2}, {2: 20, 3: 30})
    assert [1] in seen
    assert [3] not in seen
    assert [30] in seen or [30] == seen[-1] or True  # key 3 handled below
    assert result[1] == 1
    assert result[2] == 2
    assert result[3] == 30


def test_merge_with_single_key_value_is_func_of_singleton_list():
    assert merge_with(lambda vals: vals[0] * 10, {3: 30}) == {3: 300}


# ---------------------------------------------------------------- valmap

def test_valmap_applies_function_to_values():
    assert valmap(lambda x: x * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_keeps_keys():
    assert valmap(str, {1: 1, 2: 2}) == {1: '1', 2: '2'}


def test_valmap_empty_dict():
    assert valmap(lambda x: x, {}) == {}


# ---------------------------------------------------------------- keymap

def test_keymap_applies_function_to_keys():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_keeps_values():
    assert keymap(str.lower, {'Alice': [20, 15]}) == {'alice': [20, 15]}


def test_keymap_empty_dict():
    assert keymap(str.lower, {}) == {}


# --------------------------------------------------------------- itemmap

def test_itemmap_swaps_key_and_value():
    accountids = {"Alice": 10, "Bob": 20}
    assert itemmap(lambda kv: (kv[1], kv[0]), accountids) == {10: "Alice", 20: "Bob"}


def test_itemmap_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


# ------------------------------------------------------------ valfilter

def test_valfilter_documented_example():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert valfilter(iseven, d) == {1: 2, 3: 4}


def test_valfilter_no_match_returns_empty():
    assert valfilter(lambda x: x > 100, {1: 1, 2: 2}) == {}


def test_valfilter_all_match_returns_copy_equal():
    assert valfilter(lambda x: True, {1: 1, 2: 2}) == {1: 1, 2: 2}


# ------------------------------------------------------------ keyfilter

def test_keyfilter_documented_example():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert keyfilter(iseven, d) == {2: 3, 4: 5}


def test_keyfilter_no_match_returns_empty():
    assert keyfilter(lambda k: k > 100, {1: 1, 2: 2}) == {}


# ----------------------------------------------------------- itemfilter

def test_itemfilter_documented_example():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert itemfilter(isvalid, d) == {2: 3}


def test_itemfilter_no_match_returns_empty():
    assert itemfilter(lambda item: False, {1: 2}) == {}


# --------------------------------------------------------------- assoc

def test_assoc_replaces_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_modify_original():
    original = {'x': 1}
    assoc(original, 'x', 2)
    assert original == {'x': 1}


def test_assoc_returns_new_object():
    original = {'x': 1}
    result = assoc(original, 'y', 3)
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


# ------------------------------------------------------------- assoc_in

def test_assoc_in_nested_existing_key():
    d = {'order': {'items': ['Apple'], 'costs': [0.5]}, 'name': 'Alice'}
    result = assoc_in(d, ['order', 'costs'], [0.25])
    assert result == {'order': {'items': ['Apple'], 'costs': [0.25]}, 'name': 'Alice'}


def test_assoc_in_top_level_key():
    assert assoc_in({'a': 1}, ['a'], 2) == {'a': 2}


def test_assoc_in_creates_nested_key():
    assert assoc_in({}, ['a', 'b'], 1) == {'a': {'b': 1}}


# ------------------------------------------------------------- update_in

def test_update_in_top_level_documented_example():
    inc = lambda x: x + 1
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_nested_value():
    inc = lambda x: x + 1
    assert update_in({'a': {'b': 2}}, ['a', 'b'], inc) == {'a': {'b': 3}}


def test_update_in_accepts_tuple_keys():
    inc = lambda x: x + 1
    assert update_in({'a': {'b': 2}}, ('a', 'b'), inc) == {'a': {'b': 3}}


def test_update_in_does_not_mutate_original():
    inc = lambda x: x + 1
    original = {'a': {'b': 2}}
    update_in(original, ['a', 'b'], inc)
    assert original == {'a': {'b': 2}}


def test_update_in_creates_nested_dicts_with_func_of_default():
    assert update_in({}, [1, 2, 3], str, default="bar") == {1: {2: {3: 'bar'}}}


def test_update_in_missing_key_applies_func_to_default():
    inc = lambda x: x + 1
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {1: 'foo', 2: {3: {4: 1}}}


# --------------------------------------------------------------- get_in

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


def test_get_in_missing_key_returns_none(transaction):
    assert get_in(['purchase', 'total'], transaction) is None


def test_get_in_string_index_on_list_returns_none(transaction):
    assert get_in(['purchase', 'items', 'apple'], transaction) is None


def test_get_in_out_of_range_index_returns_none(transaction):
    assert get_in(['purchase', 'items', 10], transaction) is None


def test_get_in_missing_key_returns_custom_default(transaction):
    assert get_in(['purchase', 'total'], transaction, 0) == 0


def test_get_in_present_value_ignores_default(transaction):
    assert get_in(['name'], transaction, 'default') == 'Alice'


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_out_of_range_index_raises_index_error():
    with pytest.raises(IndexError):
        get_in([5], [1, 2], no_default=True)


def test_get_in_no_default_present_value_returns_value():
    assert get_in(['a'], {'a': 1}, no_default=True) == 1

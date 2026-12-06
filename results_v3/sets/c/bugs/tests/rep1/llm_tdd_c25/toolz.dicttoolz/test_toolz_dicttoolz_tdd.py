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


# ---------------------------------------------------------------- merge

def test_merge_combines_disjoint_dicts():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_later_precedence_across_three_dicts():
    assert merge({'a': 1}, {'a': 2}, {'a': 3}) == {'a': 3}


def test_merge_accepts_keyword_arguments_as_dict():
    assert merge({'a': 1}, b=2) == {'a': 1, 'b': 2}


# ----------------------------------------------------------- merge_with

def test_merge_with_sum_combines_values():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_list_of_values_to_func():
    result = merge_with(lambda vals: vals, {1: 'a'}, {1: 'b'})
    assert result == {1: ['a', 'b']}


def test_merge_with_keeps_keys_from_all_dicts():
    result = merge_with(sum, {1: 1, 2: 2}, {2: 20, 3: 30})
    assert result[1] == 1
    assert result[2] == 22
    assert result[3] == 30
    assert set(result) == {1, 2, 3}


def test_merge_with_applies_func_to_single_occurrence_list():
    assert merge_with(len, {'a': 'x'}, {'b': 'y'}) == {'a': 1, 'b': 1}


# -------------------------------------------------------------- valmap

def test_valmap_applies_function_to_each_value():
    assert valmap(lambda v: v + 1, {'a': 1, 'b': 2}) == {'a': 2, 'b': 3}


def test_valmap_preserves_keys():
    assert valmap(lambda v: v * 10, {1: 1, 2: 2}) == {1: 10, 2: 20}


def test_valmap_empty_dict_returns_empty():
    assert valmap(lambda v: v, {}) == {}


# -------------------------------------------------------------- keymap

def test_keymap_applies_function_to_each_key():
    assert keymap(lambda k: k.upper(), {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_preserves_values():
    assert keymap(lambda k: k + 1, {1: 'x', 2: 'y'}) == {2: 'x', 3: 'y'}


def test_keymap_empty_dict_returns_empty():
    assert keymap(lambda k: k, {}) == {}


# -------------------------------------------------------------- itemmap

def test_itemmap_reverses_key_value_pairs():
    result = itemmap(lambda item: (item[1], item[0]), {'Alice': 10, 'Bob': 20})
    assert result == {10: 'Alice', 20: 'Bob'}


def test_itemmap_empty_dict_returns_empty():
    assert itemmap(lambda item: item, {}) == {}


# ----------------------------------------------------------- valfilter

def test_valfilter_keeps_items_whose_value_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert valfilter(iseven, d) == {1: 2, 3: 4}


def test_valfilter_no_match_returns_empty():
    assert valfilter(lambda v: v > 100, {1: 2, 3: 4}) == {}


def test_valfilter_all_match_returns_all_items():
    assert valfilter(lambda v: v > 0, {1: 2, 3: 4}) == {1: 2, 3: 4}


# ----------------------------------------------------------- keyfilter

def test_keyfilter_keeps_items_whose_key_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert keyfilter(iseven, d) == {2: 3, 4: 5}


def test_keyfilter_no_match_returns_empty():
    assert keyfilter(lambda k: k > 100, {1: 2, 3: 4}) == {}


# ---------------------------------------------------------- itemfilter

def test_itemfilter_keeps_items_matching_predicate_on_pair():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert itemfilter(isvalid, d) == {2: 3}


# --------------------------------------------------------------- assoc

def test_assoc_replaces_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_modify_original():
    original = {'x': 1}
    assoc(original, 'x', 2)
    assert original == {'x': 1}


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


# ------------------------------------------------------------ assoc_in

def test_assoc_in_sets_top_level_key():
    assert assoc_in({'a': 1}, ['a'], 2) == {'a': 2}


def test_assoc_in_sets_nested_key():
    assert assoc_in({'a': {'b': 1}}, ['a', 'b'], 2) == {'a': {'b': 2}}


def test_assoc_in_replaces_nested_list_value():
    purchase = {'name': 'Alice',
                'order': {'items': ['Apple', 'Orange'],
                          'costs': [0.50, 1.25]},
                'credit card': '5555-1234-1234-1234'}
    result = assoc_in(purchase, ['order', 'costs'], [0.25, 1.00])
    assert result == {'credit card': '5555-1234-1234-1234',
                      'name': 'Alice',
                      'order': {'costs': [0.25, 1.00],
                                'items': ['Apple', 'Orange']}}


# ----------------------------------------------------------- update_in

def test_update_in_applies_func_to_top_level_value():
    inc = lambda x: x + 1
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_applies_func_to_nested_value():
    transaction = {'name': 'Alice',
                   'purchase': {'items': ['Apple', 'Orange'],
                                'costs': [0.50, 1.25]},
                   'credit card': '5555-1234-1234-1234'}
    result = update_in(transaction, ['purchase', 'costs'], sum)
    assert result['purchase']['costs'] == 1.75
    assert result['purchase']['items'] == ['Apple', 'Orange']
    assert result['name'] == 'Alice'


def test_update_in_does_not_modify_original():
    original = {'a': 0}
    update_in(original, ['a'], lambda x: x + 1)
    assert original == {'a': 0}


def test_update_in_creates_nested_dicts_for_missing_path():
    assert update_in({}, [1, 2, 3], str, default="bar") == {1: {2: {3: 'bar'}}}


def test_update_in_creates_path_alongside_existing_keys():
    inc = lambda x: x + 1
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {1: 'foo', 2: {3: {4: 1}}}


# --------------------------------------------------------------- get_in

transaction = {'name': 'Alice',
               'purchase': {'items': ['Apple', 'Orange'],
                            'costs': [0.50, 1.25]},
               'credit card': '5555-1234-1234-1234'}


def test_get_in_nested_list_index():
    assert get_in(['purchase', 'items', 0], transaction) == 'Apple'


def test_get_in_top_level_key():
    assert get_in(['name'], transaction) == 'Alice'


def test_get_in_missing_key_returns_none_by_default():
    assert get_in(['purchase', 'total'], transaction) is None


def test_get_in_string_index_on_list_returns_none():
    assert get_in(['purchase', 'items', 'apple'], transaction) is None


def test_get_in_out_of_range_index_returns_none():
    assert get_in(['purchase', 'items', 10], transaction) is None


def test_get_in_missing_key_returns_given_default():
    assert get_in(['purchase', 'total'], transaction, 0) == 0


def test_get_in_no_default_raises_key_error_for_missing_key():
    import pytest
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_raises_for_missing_nested_index():
    import pytest
    with pytest.raises((KeyError, IndexError)):
        get_in(['items', 10], {'items': [1]}, no_default=True)

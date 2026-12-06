import pytest

from toolz.dicttoolz import (
    dissoc,
    itemmap,
    keyfilter,
    merge,
    merge_with,
    valfilter,
    valmap,
)


# merge

def test_merge_combines_disjoint_dicts():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_has_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_precedence_across_three_dicts():
    assert merge({'a': 1}, {'a': 2}, {'a': 3}) == {'a': 3}


def test_merge_empty_dicts_gives_empty_dict():
    assert merge({}, {}) == {}


# merge_with

def test_merge_with_sum_combines_shared_keys():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_all_values_as_list():
    calls = []

    def record(values):
        calls.append(list(values))
        return sum(values)

    result = merge_with(record, {1: 1}, {1: 10})

    assert calls == [[1, 10]]
    assert result == {1: 11}


# valmap

def test_valmap_sum_over_values():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert valmap(sum, bills) == {'Alice': 65, 'Bob': 45}


def test_valmap_applies_function_to_each_value():
    assert valmap(lambda v: v * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_empty_dict_gives_empty_dict():
    assert valmap(sum, {}) == {}


# keyfilter

def test_keyfilter_keeps_items_whose_key_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert keyfilter(iseven, d) == {2: 3, 4: 5}


def test_keyfilter_predicate_rejecting_all_gives_empty_dict():
    d = {1: 2, 2: 3}
    assert keyfilter(lambda k: False, d) == {}


def test_keyfilter_empty_dict_gives_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


# valfilter

def test_valfilter_keeps_items_whose_value_matches():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert valfilter(iseven, d) == {1: 2, 3: 4}


def test_valfilter_predicate_rejecting_all_gives_empty_dict():
    d = {1: 2, 2: 3}
    assert valfilter(lambda v: False, d) == {}


def test_valfilter_empty_dict_gives_empty_dict():
    assert valfilter(lambda v: True, {}) == {}


# itemmap

def test_itemmap_swaps_key_and_value_of_each_item():
    accountids = {"Alice": 10, "Bob": 20}
    result = itemmap(lambda item: (item[1], item[0]), accountids)
    assert result == {10: "Alice", 20: "Bob"}


def test_itemmap_empty_dict_gives_empty_dict():
    assert itemmap(lambda item: item, {}) == {}


# dissoc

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

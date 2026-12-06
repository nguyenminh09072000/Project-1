import pytest

from toolz.dicttoolz import (
    merge,
    merge_with,
    valmap,
    keymap,
    valfilter,
    keyfilter,
    itemfilter,
    assoc,
    dissoc,
    assoc_in,
    update_in,
    get_in,
)


def make_transaction():
    return {
        "name": "Alice",
        "purchase": {
            "items": ["Apple", "Orange"],
            "costs": [0.50, 1.25],
        },
        "credit card": "5555-1234-1234-1234",
    }


# ---------- merge ----------

def test_merge_combines_disjoint_keys():
    assert merge({1: "one"}, {2: "two"}) == {1: "one", 2: "two"}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_last_of_three_wins():
    assert merge({"a": 1}, {"a": 2}, {"a": 3}) == {"a": 3}


# ---------- merge_with ----------

def test_merge_with_sum_combines_values():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_all_values_as_list():
    seen = []

    def record(vals):
        seen.append(list(vals))
        return sum(vals)

    merge_with(record, {1: 1}, {1: 10}, {2: 5})
    assert sorted(seen, key=len) == [[5], [1, 10]]


def test_merge_with_single_occurrence_key_gets_list():
    def first(xs):
        return xs[0]

    result = merge_with(first, {1: 1, 2: 2}, {2: 20, 3: 30})
    assert result == {1: 1, 2: 2, 3: 30}


# ---------- valmap ----------

def test_valmap_sums_values_per_key():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert valmap(sum, bills) == {"Alice": 65, "Bob": 45}


# ---------- keymap ----------

def test_keymap_applies_function_to_keys():
    bills = {"Alice": [20, 15, 30], "Bob": [10, 35]}
    assert keymap(str.lower, bills) == {
        "alice": [20, 15, 30],
        "bob": [10, 35],
    }


# ---------- valfilter ----------

def test_valfilter_keeps_items_with_matching_value():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert valfilter(iseven, d) == {1: 2, 3: 4}


# ---------- keyfilter ----------

def test_keyfilter_keeps_items_with_matching_key():
    iseven = lambda x: x % 2 == 0
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert keyfilter(iseven, d) == {2: 3, 4: 5}


# ---------- itemfilter ----------

def test_itemfilter_predicate_receives_key_value_pair():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert itemfilter(isvalid, d) == {2: 3}


# ---------- assoc ----------

def test_assoc_replaces_existing_key():
    assert assoc({"x": 1}, "x", 2) == {"x": 2}


def test_assoc_adds_missing_key():
    assert assoc({"x": 1}, "y", 3) == {"x": 1, "y": 3}


def test_assoc_does_not_modify_original():
    original = {"x": 1}
    assoc(original, "x", 2)
    assert original == {"x": 1}


# ---------- dissoc ----------

def test_dissoc_removes_single_key():
    assert dissoc({"x": 1, "y": 2}, "y") == {"x": 1}


def test_dissoc_removes_multiple_keys():
    assert dissoc({"x": 1, "y": 2}, "y", "x") == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({"x": 1}, "y") == {"x": 1}


def test_dissoc_does_not_modify_original():
    original = {"x": 1, "y": 2}
    dissoc(original, "y")
    assert original == {"x": 1, "y": 2}


# ---------- assoc_in ----------

def test_assoc_in_sets_nested_value():
    purchase = {
        "name": "Alice",
        "order": {
            "items": ["Apple", "Orange"],
            "costs": [0.50, 1.25],
        },
        "credit card": "5555-1234-1234-1234",
    }
    result = assoc_in(purchase, ["order", "costs"], [0.25, 1.00])
    assert result == {
        "credit card": "5555-1234-1234-1234",
        "name": "Alice",
        "order": {"costs": [0.25, 1.00], "items": ["Apple", "Orange"]},
    }


# ---------- update_in ----------

def test_update_in_applies_function_to_top_level_value():
    inc = lambda x: x + 1
    assert update_in({"a": 0}, ["a"], inc) == {"a": 1}


def test_update_in_applies_function_to_nested_value():
    transaction = make_transaction()
    result = update_in(transaction, ["purchase", "costs"], sum)
    assert result == {
        "credit card": "5555-1234-1234-1234",
        "name": "Alice",
        "purchase": {"costs": 1.75, "items": ["Apple", "Orange"]},
    }


def test_update_in_accepts_tuple_keys():
    inc = lambda x: x + 1
    assert update_in({"a": 0}, ("a",), inc) == {"a": 1}


def test_update_in_creates_nested_dicts_with_default():
    assert update_in({}, [1, 2, 3], str, default="bar") == {1: {2: {3: "bar"}}}


def test_update_in_creates_nested_dicts_keeping_existing_keys():
    inc = lambda x: x + 1
    assert update_in({1: "foo"}, [2, 3, 4], inc, 0) == {
        1: "foo",
        2: {3: {4: 1}},
    }


def test_update_in_does_not_mutate_original():
    inc = lambda x: x + 1
    original = {"a": 0}
    update_in(original, ["a"], inc)
    assert original == {"a": 0}


# ---------- get_in ----------

def test_get_in_nested_list_and_dict_lookup():
    transaction = make_transaction()
    assert get_in(["purchase", "items", 0], transaction) == "Apple"


def test_get_in_single_key_lookup():
    transaction = make_transaction()
    assert get_in(["name"], transaction) == "Alice"


def test_get_in_missing_key_returns_default_none():
    transaction = make_transaction()
    assert get_in(["purchase", "total"], transaction) is None


def test_get_in_missing_key_returns_given_default():
    transaction = make_transaction()
    assert get_in(["purchase", "total"], transaction, 0) == 0


def test_get_in_string_index_into_list_returns_default_none():
    transaction = make_transaction()
    assert get_in(["purchase", "items", "apple"], transaction) is None


def test_get_in_out_of_range_index_returns_default_none():
    transaction = make_transaction()
    assert get_in(["purchase", "items", 10], transaction) is None


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError) as exc_info:
        get_in(["y"], {}, no_default=True)
    assert exc_info.value.args[0] == "y"


def test_get_in_no_default_missing_index_raises_lookup_error():
    transaction = make_transaction()
    with pytest.raises((KeyError, IndexError)):
        get_in(["purchase", "items", 10], transaction, no_default=True)

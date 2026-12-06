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
)
from toolz.dicttoolz import _get_factory


def inc(x):
    return x + 1


def iseven(x):
    return x % 2 == 0


def dummy_func():
    pass


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_all_exports_expected_public_names():
    assert set(toolz.dicttoolz.__all__) == {
        "merge", "merge_with", "valmap", "keymap", "itemmap",
        "valfilter", "keyfilter", "itemfilter",
        "assoc", "dissoc", "assoc_in", "update_in", "get_in",
    }


def test_all_exports_have_no_duplicates():
    assert len(toolz.dicttoolz.__all__) == len(set(toolz.dicttoolz.__all__))


def test_all_exports_are_attributes_of_module():
    for name in toolz.dicttoolz.__all__:
        assert hasattr(toolz.dicttoolz, name)


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict():
    assert _get_factory(dummy_func, {}) is dict


def test_get_factory_returns_supplied_factory():
    kwargs = {"factory": OrderedDict}
    assert _get_factory(dummy_func, kwargs) is OrderedDict


def test_get_factory_removes_factory_key_from_kwargs():
    kwargs = {"factory": OrderedDict}
    _get_factory(dummy_func, kwargs)
    assert kwargs == {}


def test_get_factory_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(dummy_func, {"bogus": 1})
    assert str(excinfo.value) == "dummy_func() got an unexpected keyword argument 'bogus'"


def test_get_factory_factory_plus_unexpected_kwarg_raises():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(dummy_func, {"factory": list, "bogus": 1})
    assert str(excinfo.value) == "dummy_func() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_disjoint_dicts():
    assert merge({1: "one"}, {2: "two"}) == {1: "one", 2: "two"}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_later_wins():
    assert merge({"a": 1}, {"a": 2, "b": 2}, {"b": 3}) == {"a": 2, "b": 3}


def test_merge_single_dict_returns_equal_copy():
    original = {"a": 1}
    result = merge(original)
    assert result == {"a": 1}
    assert result is not original


def test_merge_empty_dicts_gives_empty_dict():
    assert merge({}, {}) == {}


def test_merge_no_arguments_gives_empty_dict():
    assert merge() == {}


def test_merge_does_not_mutate_inputs():
    a = {1: 1}
    b = {2: 2}
    result = merge(a, b)
    assert a == {1: 1}
    assert b == {2: 2}
    assert result is not a and result is not b


def test_merge_preserves_none_values():
    assert merge({"a": None}) == {"a": None}


def test_merge_accepts_single_list_of_dicts():
    assert merge([{1: 2}, {3: 4}]) == {1: 2, 3: 4}


def test_merge_accepts_single_tuple_of_dicts_with_precedence():
    assert merge(({"a": 1}, {"a": 2, "b": 2})) == {"a": 2, "b": 2}


def test_merge_factory_returns_requested_type():
    result = merge({1: 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 2}


def test_merge_factory_preserves_insertion_order():
    result = merge({1: 2}, {3: 4}, factory=OrderedDict)
    assert list(result.items()) == [(1, 2), (3, 4)]


def test_merge_default_factory_is_plain_dict():
    assert type(merge({1: 1})) is dict


def test_merge_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge({}, foo=1)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'foo'"


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values_per_key():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_as_list_in_dict_order():
    assert merge_with(list, {1: "a"}, {1: "b"}, {1: "c"}) == {1: ["a", "b", "c"]}


def test_merge_with_key_in_only_one_dict_still_calls_func_with_list():
    seen = []

    def record(values):
        seen.append(list(values))
        return values

    result = merge_with(record, {1: 5})
    assert result == {1: [5]}
    assert seen == [[5]]


def test_merge_with_keys_only_in_one_dict_each_get_single_element_list():
    assert merge_with(lambda vs: vs, {1: "a"}, {2: "b"}) == {1: ["a"], 2: ["b"]}


def test_merge_with_calls_func_once_per_key():
    calls = []

    def record(values):
        calls.append(tuple(values))
        return sum(values)

    merge_with(record, {1: 1, 2: 2}, {1: 10})
    assert sorted(calls) == [(1, 10), (2,)]


def test_merge_with_empty_single_dict_gives_empty_dict():
    assert merge_with(sum, {}) == {}


def test_merge_with_no_dicts_gives_empty_dict():
    assert merge_with(sum) == {}


def test_merge_with_accepts_single_list_of_dicts():
    assert merge_with(sum, [{1: 1}, {1: 2}]) == {1: 3}


def test_merge_with_none_value_passed_as_list():
    assert merge_with(lambda vs: vs, {"a": None}) == {"a": [None]}


def test_merge_with_does_not_mutate_inputs():
    a = {1: 1}
    b = {1: 2}
    merge_with(sum, a, b)
    assert a == {1: 1}
    assert b == {1: 2}


def test_merge_with_key_order_follows_first_appearance():
    result = merge_with(sum, {2: 1}, {1: 1, 2: 2}, factory=OrderedDict)
    assert list(result.keys()) == [2, 1]


def test_merge_with_factory_returns_requested_type():
    result = merge_with(sum, {1: 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 1}


def test_merge_with_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge_with(sum, {}, bad=1)
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'bad'"


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_values():
    assert valmap(inc, {"a": 1, "b": 2}) == {"a": 2, "b": 3}


def test_valmap_keeps_keys_unchanged():
    assert valmap(str, {("x", 1): 2}) == {("x", 1): "2"}


def test_valmap_empty_dict_gives_empty_dict():
    assert valmap(inc, {}) == {}


def test_valmap_calls_func_once_per_value():
    calls = []

    def record(v):
        calls.append(v)
        return v

    valmap(record, {"a": 1, "b": 2})
    assert sorted(calls) == [1, 2]


def test_valmap_does_not_mutate_input():
    d = {"a": 1}
    valmap(inc, d)
    assert d == {"a": 1}


def test_valmap_can_produce_none_values():
    assert valmap(lambda v: None, {1: 1}) == {1: None}


def test_valmap_factory_returns_requested_type_and_order():
    result = valmap(inc, {"b": 1, "a": 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert list(result.items()) == [("b", 2), ("a", 3)]


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_keys():
    assert keymap(str.upper, {"a": 1, "b": 2}) == {"A": 1, "B": 2}


def test_keymap_keeps_values_unchanged():
    assert keymap(lambda k: k * 2, {"a": [1]}) == {"aa": [1]}


def test_keymap_collision_later_key_wins():
    assert keymap(lambda k: 0, {1: "a", 2: "b"}) == {0: "b"}


def test_keymap_empty_dict_gives_empty_dict():
    assert keymap(str.upper, {}) == {}


def test_keymap_factory_returns_requested_type():
    result = keymap(str.upper, {"a": 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {"A": 1}


def test_keymap_does_not_mutate_input():
    d = {"a": 1}
    keymap(str.upper, d)
    assert d == {"a": 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    assert itemmap(lambda kv: (kv[1], kv[0]), {"a": 1, "b": 2}) == {1: "a", 2: "b"}


def test_itemmap_documented_reversed_example():
    assert itemmap(reversed, {"Alice": 10, "Bob": 20}) == {10: "Alice", 20: "Bob"}


def test_itemmap_func_receives_key_value_tuples_in_order():
    seen = []

    def record(item):
        seen.append(item)
        return item

    itemmap(record, {"a": 1, "b": 2})
    assert seen == [("a", 1), ("b", 2)]


def test_itemmap_empty_dict_gives_empty_dict():
    assert itemmap(reversed, {}) == {}


def test_itemmap_factory_returns_requested_type():
    result = itemmap(reversed, {"a": 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: "a"}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_matches():
    assert valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_predicate_receives_values():
    seen = []

    def record(v):
        seen.append(v)
        return True

    valfilter(record, {1: 2, 2: 3})
    assert seen == [2, 3]


def test_valfilter_no_matches_gives_empty_dict():
    assert valfilter(lambda v: False, {1: 1}) == {}


def test_valfilter_all_matches_gives_equal_new_dict():
    d = {1: 2}
    result = valfilter(lambda v: True, d)
    assert result == {1: 2}
    assert result is not d


def test_valfilter_empty_dict_gives_empty_dict():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_uses_truthiness_of_value():
    assert valfilter(bool, {"a": 0, "b": 1}) == {"b": 1}


def test_valfilter_factory_returns_requested_type():
    result = valfilter(iseven, {1: 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 2}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_matches():
    assert keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys():
    seen = []

    def record(k):
        seen.append(k)
        return True

    keyfilter(record, {1: "x", 2: "y"})
    assert seen == [1, 2]


def test_keyfilter_no_matches_gives_empty_dict():
    assert keyfilter(lambda k: False, {1: 1}) == {}


def test_keyfilter_empty_dict_gives_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_factory_returns_requested_type():
    result = keyfilter(iseven, {2: 3}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {2: 3}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_documented_example():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []

    def record(item):
        seen.append(item)
        return True

    itemfilter(record, {1: 2, 2: 3})
    assert seen == [(1, 2), (2, 3)]


def test_itemfilter_no_matches_gives_empty_dict():
    assert itemfilter(lambda item: False, {1: 1}) == {}


def test_itemfilter_empty_dict_gives_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_returns_requested_type():
    result = itemfilter(lambda item: True, {1: 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 1}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_overwrites_existing_key():
    assert assoc({"x": 1}, "x", 2) == {"x": 2}


def test_assoc_adds_new_key():
    assert assoc({"x": 1}, "y", 3) == {"x": 1, "y": 3}


def test_assoc_does_not_mutate_original():
    d = {"x": 1}
    assoc(d, "y", 3)
    assert d == {"x": 1}


def test_assoc_returns_new_object():
    d = {"x": 1}
    assert assoc(d, "x", 1) is not d


def test_assoc_empty_dict_with_none_value():
    assert assoc({}, "a", None) == {"a": None}


def test_assoc_tuple_key():
    assert assoc({}, (1, 2), "v") == {(1, 2): "v"}


def test_assoc_factory_returns_requested_type_and_order():
    result = assoc({"x": 1}, "y", 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert list(result.keys()) == ["x", "y"]


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({"x": 1, "y": 2}, "y") == {"x": 1}


def test_dissoc_removes_multiple_keys():
    assert dissoc({"x": 1, "y": 2}, "y", "x") == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({"x": 1}, "y") == {"x": 1}


def test_dissoc_no_keys_returns_copy():
    d = {"x": 1, "y": 2}
    result = dissoc(d)
    assert result == {"x": 1, "y": 2}
    assert result is not d


def test_dissoc_empty_dict_with_key():
    assert dissoc({}, "a") == {}


def test_dissoc_empty_dict_no_keys():
    assert dissoc({}) == {}


def test_dissoc_does_not_mutate_original():
    d = {"x": 1, "y": 2}
    dissoc(d, "x")
    assert d == {"x": 1, "y": 2}


def test_dissoc_duplicate_key_argument():
    assert dissoc({"x": 1}, "x", "x") == {}


def test_dissoc_large_dict_few_keys_uses_copy_branch():
    d = {i: i for i in range(10)}
    assert dissoc(d, 0) == {i: i for i in range(1, 10)}


def test_dissoc_large_dict_many_keys_uses_remaining_branch():
    d = {i: i for i in range(10)}
    assert dissoc(d, 0, 1, 2, 3, 4, 5, 6, 7) == {8: 8, 9: 9}


def test_dissoc_boundary_just_below_threshold_removes_keys():
    d = {i: i for i in range(5)}
    assert dissoc(d, 0, 1) == {2: 2, 3: 3, 4: 4}


def test_dissoc_boundary_at_threshold_removes_keys():
    d = {i: i for i in range(5)}
    assert dissoc(d, 0, 1, 2) == {3: 3, 4: 4}


def test_dissoc_copy_branch_with_missing_key_leaves_dict_intact():
    d = {i: i for i in range(10)}
    assert dissoc(d, "nope") == d


def test_dissoc_remaining_branch_with_missing_keys():
    d = {"a": 1, "b": 2}
    assert dissoc(d, "a", "z", "q") == {"b": 2}


def test_dissoc_factory_copy_branch_returns_requested_type():
    result = dissoc({"x": 1, "y": 2}, "y", factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {"x": 1}


def test_dissoc_factory_remaining_branch_returns_requested_type():
    result = dissoc({"x": 1, "y": 2}, "x", "y", factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {}


def test_dissoc_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        dissoc({}, "a", bad=1)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'bad'"


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_top_level_existing_key():
    assert assoc_in({"a": 1}, ["a"], 5) == {"a": 5}


def test_assoc_in_nested_existing_key():
    assert assoc_in({"a": {"b": 1}}, ["a", "b"], 2) == {"a": {"b": 2}}


def test_assoc_in_does_not_mutate_original():
    d = {"a": {"b": 1}}
    assoc_in(d, ["a", "b"], 2)
    assert d == {"a": {"b": 1}}


def test_assoc_in_missing_top_level_key_is_created():
    assert assoc_in({}, ["a"], 5) == {"a": 5}


def test_assoc_in_missing_nested_keys_are_created():
    assert assoc_in({}, ["a", "b"], 5) == {"a": {"b": 5}}


def test_assoc_in_partially_missing_path_is_created():
    assert assoc_in({"a": {}}, ["a", "b", "c"], 1) == {"a": {"b": {"c": 1}}}


def test_assoc_in_value_none():
    assert assoc_in({"a": 1}, ["a"], None) == {"a": None}


def test_assoc_in_documented_purchase_example():
    purchase = {
        "name": "Alice",
        "order": {"items": ["Apple", "Orange"], "costs": [0.50, 1.25]},
        "credit card": "5555-1234-1234-1234",
    }
    result = assoc_in(purchase, ["order", "costs"], [0.25, 1.00])
    assert result == {
        "credit card": "5555-1234-1234-1234",
        "name": "Alice",
        "order": {"costs": [0.25, 1.00], "items": ["Apple", "Orange"]},
    }
    assert purchase["order"]["costs"] == [0.50, 1.25]


def test_assoc_in_factory_returns_requested_type():
    result = assoc_in({"a": {"b": 1}}, ["a", "b"], 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {"a": {"b": 2}}


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_documented_top_level_example():
    assert update_in({"a": 0}, ["a"], inc) == {"a": 1}


def test_update_in_nested_existing_key():
    assert update_in({"a": {"b": 1}}, ["a", "b"], inc) == {"a": {"b": 2}}


def test_update_in_func_receives_current_value_not_default():
    seen = []

    def record(x):
        seen.append(x)
        return x

    update_in({"a": {"b": 10}}, ["a", "b"], record, default=99)
    assert seen == [10]


def test_update_in_single_key_present_uses_current_value():
    assert update_in({"a": 1}, ["a"], lambda x: x * 10, default=99) == {"a": 10}


def test_update_in_missing_nested_keys_use_default():
    assert update_in({}, [1, 2, 3], str, default="bar") == {1: {2: {3: "bar"}}}


def test_update_in_missing_path_under_existing_key():
    assert update_in({1: "foo"}, [2, 3, 4], inc, 0) == {1: "foo", 2: {3: {4: 1}}}


def test_update_in_missing_key_func_receives_default_exactly_once():
    seen = []

    def record(x):
        seen.append(x)
        return x

    update_in({}, ["a"], record, default=7)
    assert seen == [7]


def test_update_in_missing_key_default_none_is_used():
    assert update_in({}, ["a"], lambda x: x) == {"a": None}


def test_update_in_single_missing_key_wraps_result():
    assert update_in({}, ["a"], lambda x: ("got", x), default=5) == {"a": ("got", 5)}


def test_update_in_missing_intermediate_key_with_default():
    assert update_in({"a": 1}, ["b", "c"], inc, default=0) == {"a": 1, "b": {"c": 1}}


def test_update_in_does_not_mutate_original():
    d = {"a": {"b": 1}}
    result = update_in(d, ["a", "b"], lambda x: x * 10)
    assert result == {"a": {"b": 10}}
    assert d == {"a": {"b": 1}}


def test_update_in_keys_as_tuple():
    assert update_in({"a": 1}, ("a",), lambda x: x * 3) == {"a": 3}


def test_update_in_documented_transaction_sum_example():
    transaction = {
        "name": "Alice",
        "purchase": {"items": ["Apple", "Orange"], "costs": [0.50, 1.25]},
        "credit card": "5555-1234-1234-1234",
    }
    result = update_in(transaction, ["purchase", "costs"], sum)
    assert result == {
        "credit card": "5555-1234-1234-1234",
        "name": "Alice",
        "purchase": {"costs": 1.75, "items": ["Apple", "Orange"]},
    }


def test_update_in_factory_returns_requested_type():
    result = update_in({"a": 1}, ["a"], lambda x: x * 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {"a": 2}


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

TRANSACTION = {
    "name": "Alice",
    "purchase": {"items": ["Apple", "Orange"], "costs": [0.50, 1.25]},
    "credit card": "5555-1234-1234-1234",
}


def test_get_in_nested_dict_and_list_index():
    assert get_in(["purchase", "items", 0], TRANSACTION) == "Apple"


def test_get_in_single_top_level_key():
    assert get_in(["name"], TRANSACTION) == "Alice"


def test_get_in_empty_keys_returns_collection_itself():
    coll = {"a": 1}
    assert get_in([], coll) is coll


def test_get_in_missing_key_returns_default_none():
    assert get_in(["purchase", "total"], TRANSACTION) is None


def test_get_in_missing_key_returns_custom_default():
    assert get_in(["purchase", "total"], TRANSACTION, 0) == 0


def test_get_in_default_passed_positionally():
    assert get_in(["x"], {}, "d") == "d"


def test_get_in_default_object_identity_returned():
    sentinel = object()
    assert get_in(["x"], {}, sentinel) is sentinel


def test_get_in_string_index_on_list_returns_default():
    assert get_in(["purchase", "items", "apple"], TRANSACTION) is None


def test_get_in_index_out_of_range_returns_default_none():
    assert get_in(["purchase", "items", 10], TRANSACTION) is None


def test_get_in_index_out_of_range_returns_custom_default():
    assert get_in([5], [1, 2], default="no") == "no"


def test_get_in_type_error_returns_default():
    assert get_in(["a", "b"], {"a": 1}, default="t") == "t"


def test_get_in_falsy_existing_value_is_returned():
    assert get_in(["a"], {"a": 0}, default=5) == 0


def test_get_in_existing_none_value_is_returned_not_default():
    assert get_in(["a"], {"a": None}, default="x") is None


def test_get_in_mid_path_missing_returns_default():
    assert get_in(["a", "b", "c"], {"a": {}}) is None


def test_get_in_no_default_raises_key_error_with_key():
    with pytest.raises(KeyError) as excinfo:
        get_in(["y"], {}, no_default=True)
    assert excinfo.value.args == ("y",)


def test_get_in_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([3], [1], no_default=True)


def test_get_in_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(["a", "b"], {"a": 1}, no_default=True)


def test_get_in_no_default_true_but_found_returns_value():
    assert get_in(["a"], {"a": 1}, no_default=True) == 1


def test_get_in_no_default_false_returns_default_on_miss():
    assert get_in(["z"], {}, no_default=False) is None


def test_get_in_string_collection_indexing():
    assert get_in([1], "abc") == "b"


def test_get_in_tuple_keys():
    assert get_in(("a", "b"), {"a": {"b": 2}}) == 2
</br>

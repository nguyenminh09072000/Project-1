import types

import pytest

from toolz.dicttoolz import (
    _get_factory,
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


class TaggedDict(dict):
    """Dict subclass used to verify that a custom factory is honoured."""


class _Boom:
    def __getitem__(self, key):
        raise ValueError("boom")


def inc(x):
    return x + 1


TRANSACTION = {
    "name": "Alice",
    "purchase": {"items": ["Apple", "Orange"], "costs": [0.50, 1.25]},
    "credit card": "5555-1234-1234-1234",
}


# ---------------------------------------------------------------- _get_factory

def test_get_factory_defaults_to_dict():
    assert _get_factory(merge, {}) is dict


def test_get_factory_returns_supplied_factory():
    assert _get_factory(merge, {"factory": TaggedDict}) is TaggedDict


def test_get_factory_pops_factory_from_kwargs():
    kwargs = {"factory": TaggedDict}
    _get_factory(merge, kwargs)
    assert kwargs == {}


def test_get_factory_rejects_unknown_keyword():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge, {"bogus": 1})
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_get_factory_reports_last_unknown_keyword():
    # kwargs.popitem() removes the most recently inserted item.
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge, {"a": 1, "b": 2})
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'b'"


def test_get_factory_uses_function_name_in_message():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(dissoc, {"x": 0})
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'x'"


# ---------------------------------------------------------------------- merge

def test_merge_two_dicts_combines_keys():
    assert merge({1: "one"}, {2: "two"}) == {1: "one", 2: "two"}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_later_wins():
    assert merge({"a": 1}, {"a": 2, "b": 2}, {"b": 3}) == {"a": 2, "b": 3}


def test_merge_single_dict_returns_new_copy():
    d = {"a": 1}
    result = merge(d)
    assert result == {"a": 1}
    assert result is not d


def test_merge_does_not_mutate_inputs():
    a = {"x": 1}
    b = {"y": 2}
    merge(a, b)
    assert a == {"x": 1}
    assert b == {"y": 2}


def test_merge_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        merge()


def test_merge_empty_dicts_gives_empty_dict():
    assert merge({}, {}) == {}


def test_merge_single_list_of_pairs_argument():
    assert merge([(1, 2), (3, 4)]) == {1: 2, 3: 4}


def test_merge_list_first_argument_unpacks_and_drops_others():
    # A non-Mapping first argument with more than one argument is treated as
    # the collection of dicts; the remaining arguments are silently ignored.
    assert merge([{1: 2}], {3: 4}) == {1: 2}


def test_merge_accepts_non_dict_mapping():
    assert merge(types.MappingProxyType({"a": 1})) == {"a": 1}
    assert merge({"a": 1}, types.MappingProxyType({"a": 2})) == {"a": 2}


def test_merge_factory_keyword_sets_result_type():
    result = merge({"a": 1}, {"b": 2}, factory=TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"a": 1, "b": 2}


def test_merge_unknown_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge({"a": 1}, foo=1)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'foo'"


def test_merge_non_iterable_single_argument_raises_type_error():
    with pytest.raises(TypeError):
        merge(42)


# ----------------------------------------------------------------- merge_with

def test_merge_with_sums_values_across_dicts():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_as_list_in_order():
    result = merge_with(lambda vs: vs, {"k": "a"}, {"k": "b"}, {"k": "c"})
    assert result == {"k": ["a", "b", "c"]}


def test_merge_with_key_in_single_dict_still_passed_as_list():
    assert merge_with(lambda vs: vs, {1: "a"}, {2: "b"}) == {1: ["a"], 2: ["b"]}


def test_merge_with_applies_function_once_per_key():
    calls = []

    def f(vs):
        calls.append(list(vs))
        return len(vs)

    result = merge_with(f, {1: "a", 2: "b"}, {1: "c"})
    assert result == {1: 2, 2: 1}
    assert calls == [["a", "c"], ["b"]]


def test_merge_with_result_key_order_follows_first_appearance():
    result = merge_with(len, {"b": 1}, {"a": 2, "b": 3})
    assert list(result) == ["b", "a"]
    assert result == {"b": 2, "a": 1}


def test_merge_with_empty_dicts_gives_empty_dict():
    assert merge_with(sum, {}, {}) == {}


def test_merge_with_single_list_of_dicts_argument():
    assert merge_with(sum, [{1: 1}, {1: 2}]) == {1: 3}


def test_merge_with_list_first_argument_drops_extra_arguments():
    assert merge_with(sum, [{1: 1}, {1: 2}], {1: 10}) == {1: 3}


def test_merge_with_single_dict_argument_raises_attribute_error():
    # A lone dict is treated as a collection of dicts, so its keys are iterated.
    with pytest.raises(AttributeError):
        merge_with(sum, {1: 1})


def test_merge_with_no_dicts_raises_index_error():
    with pytest.raises(IndexError):
        merge_with(sum)


def test_merge_with_factory_keyword_sets_result_type():
    result = merge_with(sum, {1: 1}, {1: 2}, factory=TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {1: 3}


def test_merge_with_unknown_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge_with(sum, {1: 1}, {1: 2}, bogus=1)
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------- valmap

def test_valmap_applies_function_to_values():
    assert valmap(inc, {"a": 1, "b": 2}) == {"a": 2, "b": 3}


def test_valmap_preserves_keys_and_types():
    assert valmap(str, {1: 2, "x": 3}) == {1: "2", "x": "3"}


def test_valmap_empty_dict():
    assert valmap(inc, {}) == {}


def test_valmap_calls_function_once_per_value_in_order():
    seen = []

    def record(v):
        seen.append(v)
        return v * 10

    assert valmap(record, {"a": 1, "b": 2}) == {"a": 10, "b": 20}
    assert seen == [1, 2]


def test_valmap_does_not_mutate_input():
    d = {"a": 1}
    valmap(inc, d)
    assert d == {"a": 1}


def test_valmap_uses_positional_factory():
    result = valmap(inc, {"a": 1}, TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"a": 2}


# ---------------------------------------------------------------------- keymap

def test_keymap_applies_function_to_keys():
    assert keymap(str.upper, {"a": 1, "b": 2}) == {"A": 1, "B": 2}


def test_keymap_preserves_values():
    assert keymap(str, {1: [1, 2]}) == {"1": [1, 2]}


def test_keymap_collision_last_entry_wins():
    assert keymap(lambda k: 0, {1: "a", 2: "b"}) == {0: "b"}


def test_keymap_empty_dict():
    assert keymap(str, {}) == {}


def test_keymap_uses_positional_factory():
    result = keymap(str, {1: "x"}, TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"1": "x"}


# ---------------------------------------------------------------------- itemmap

def test_itemmap_swaps_key_and_value():
    result = itemmap(lambda kv: (kv[1], kv[0]), {"Alice": 10, "Bob": 20})
    assert result == {10: "Alice", 20: "Bob"}


def test_itemmap_receives_key_value_tuples():
    seen = []

    def f(item):
        seen.append(item)
        return item

    itemmap(f, {1: "a"})
    assert seen == [(1, "a")]


def test_itemmap_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_result_not_a_pair_raises_value_error():
    with pytest.raises(ValueError):
        itemmap(lambda kv: (kv[0],), {"a": 1})


def test_itemmap_uses_factory_keyword():
    result = itemmap(lambda kv: kv, {"a": 1}, factory=TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"a": 1}


# -------------------------------------------------------------------- valfilter

def test_valfilter_keeps_values_satisfying_predicate():
    iseven = lambda x: x % 2 == 0
    assert valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_uses_truthiness_of_predicate_result():
    d = {"a": 0, "b": "x", "c": "", "d": None, "e": [1]}
    assert valfilter(lambda v: v, d) == {"b": "x", "e": [1]}


def test_valfilter_all_rejected_gives_empty_dict():
    assert valfilter(lambda v: False, {"a": 1}) == {}


def test_valfilter_empty_input():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_predicate_receives_values_only():
    seen = []
    valfilter(lambda v: seen.append(v) or True, {"a": 1, "b": 2})
    assert seen == [1, 2]


def test_valfilter_uses_positional_factory():
    result = valfilter(lambda v: True, {"a": 1}, TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"a": 1}


# -------------------------------------------------------------------- keyfilter

def test_keyfilter_keeps_keys_satisfying_predicate():
    iseven = lambda k: k % 2 == 0
    assert keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_only():
    seen = []
    keyfilter(lambda k: seen.append(k) or True, {"a": 1, "b": 2})
    assert seen == ["a", "b"]


def test_keyfilter_empty_input():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_uses_positional_factory():
    result = keyfilter(lambda k: True, {"a": 1}, TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"a": 1}


# -------------------------------------------------------------------- itemfilter

def test_itemfilter_predicate_on_key_value_pairs():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_receives_tuples_in_order():
    seen = []
    itemfilter(lambda item: seen.append(item) or False, {1: "a", 2: "b"})
    assert seen == [(1, "a"), (2, "b")]


def test_itemfilter_empty_input():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_uses_factory_keyword():
    result = itemfilter(lambda item: True, {"a": 1}, factory=TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"a": 1}


# ------------------------------------------------------------------------ assoc

def test_assoc_replaces_existing_key():
    assert assoc({"x": 1}, "x", 2) == {"x": 2}


def test_assoc_adds_new_key():
    assert assoc({"x": 1}, "y", 3) == {"x": 1, "y": 3}


def test_assoc_does_not_mutate_input_and_returns_new_object():
    d = {"x": 1}
    result = assoc(d, "x", 2)
    assert d == {"x": 1}
    assert result is not d


def test_assoc_on_empty_dict_with_none_value():
    assert assoc({}, "a", None) == {"a": None}


def test_assoc_with_tuple_key():
    assert assoc({}, (1, 2), "v") == {(1, 2): "v"}


def test_assoc_uses_factory_keyword():
    result = assoc({"x": 1}, "y", 2, factory=TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"x": 1, "y": 2}


# ------------------------------------------------------------------------ dissoc

def test_dissoc_removes_single_key():
    assert dissoc({"x": 1, "y": 2}, "y") == {"x": 1}


def test_dissoc_removes_multiple_keys():
    assert dissoc({"x": 1, "y": 2}, "y", "x") == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({"x": 1}, "y") == {"x": 1}


def test_dissoc_with_no_keys_returns_copy():
    d = {"x": 1}
    result = dissoc(d)
    assert result == {"x": 1}
    assert result is not d


def test_dissoc_empty_dict():
    assert dissoc({}, "a") == {}


def test_dissoc_few_keys_from_larger_dict():
    d = {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}
    assert dissoc(d, "a") == {"b": 2, "c": 3, "d": 4, "e": 5}


def test_dissoc_many_keys_from_small_dict():
    d = {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}
    assert dissoc(d, "a", "b", "c") == {"d": 4, "e": 5}


def test_dissoc_many_integer_keys_from_larger_dict():
    d = {i: i * i for i in range(10)}
    assert dissoc(d, 0, 1, 2, 3, 4, 5) == {6: 36, 7: 49, 8: 64, 9: 81}


def test_dissoc_mixed_missing_and_present_keys():
    d = {"a": 1, "b": 2}
    assert dissoc(d, "a", "zzz") == {"b": 2}


def test_dissoc_does_not_mutate_input_in_either_branch():
    d = {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}
    dissoc(d, "a")
    dissoc(d, "a", "b", "c")
    assert d == {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}


def test_dissoc_uses_factory_keyword():
    result = dissoc({"x": 1, "y": 2}, "y", factory=TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"x": 1}


def test_dissoc_unknown_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        dissoc({"x": 1}, "x", foo=1)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'foo'"


# ---------------------------------------------------------------------- update_in

def test_update_in_single_key_applies_function():
    assert update_in({"a": 0}, ["a"], inc) == {"a": 1}


def test_update_in_single_missing_key_uses_default():
    assert update_in({"a": 0}, ["b"], inc, default=10) == {"a": 0, "b": 11}


def test_update_in_single_missing_key_default_is_none():
    assert update_in({}, ["k"], lambda x: x) == {"k": None}


def test_update_in_function_receives_existing_value():
    seen = []
    update_in({"a": "v"}, ["a"], lambda x: seen.append(x) or x)
    assert seen == ["v"]


def test_update_in_keys_as_tuple():
    assert update_in({"a": 1}, ("a",), inc) == {"a": 2}


def test_update_in_single_key_preserves_other_top_level_keys():
    assert update_in({"a": 0, "z": 9}, ["a"], inc) == {"a": 1, "z": 9}


def test_update_in_single_key_does_not_mutate_input():
    d = {"a": 0}
    update_in(d, ["a"], inc)
    assert d == {"a": 0}


def test_update_in_two_levels_discards_existing_nested_value():
    # Current behaviour: when the first key exists the intermediate mapping is
    # rebuilt empty, so the existing leaf (1) is ignored and func(default) is
    # stored instead.
    assert update_in({"a": {"b": 1}}, ["a", "b"], inc, default=100) == {"a": {"b": 101}}


def test_update_in_two_levels_scalar_top_value_replaced_by_mapping():
    assert update_in({"a": 0}, ["a", "b"], inc, default=5) == {"a": {"b": 6}}


def test_update_in_two_levels_missing_top_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        update_in({}, ["x", "y"], inc, default=0)
    assert excinfo.value.args == ("x",)


def test_update_in_two_levels_does_not_mutate_input():
    d = {"a": {"b": 1}}
    update_in(d, ["a", "b"], inc, default=100)
    assert d == {"a": {"b": 1}}


def test_update_in_three_levels_raises_key_error_for_second_key():
    # Current behaviour: after the first level the working mapping is an
    # empty dict, so the second key is reported as missing.
    with pytest.raises(KeyError) as excinfo:
        update_in({"a": {"b": {"c": 1}}}, ["a", "b", "c"], inc, default=0)
    assert excinfo.value.args == ("b",)


def test_update_in_three_levels_missing_top_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        update_in({}, ["a", "b", "c"], inc)
    assert excinfo.value.args == ("a",)


def test_update_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        update_in({"a": 1}, [], inc)


def test_update_in_factory_used_for_result():
    result = update_in({"a": 1}, ["a"], inc, factory=TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"a": 2}


def test_update_in_factory_used_for_nested_level():
    result = update_in({"a": 0}, ["a", "b"], inc, default=5, factory=TaggedDict)
    assert isinstance(result, TaggedDict)
    assert isinstance(result["a"], TaggedDict)
    assert result == {"a": {"b": 6}}


# ---------------------------------------------------------------------- assoc_in

def test_assoc_in_single_key_replaces_value():
    assert assoc_in({"a": 1}, ["a"], 5) == {"a": 5}


def test_assoc_in_single_missing_key_adds_value():
    assert assoc_in({"a": 1}, ["b"], 2) == {"a": 1, "b": 2}


def test_assoc_in_empty_dict_single_key_with_none_value():
    assert assoc_in({}, ["a"], None) == {"a": None}


def test_assoc_in_two_levels_rebuilds_nested_mapping():
    # Current behaviour: sibling keys under 'a' are dropped.
    result = assoc_in({"a": {"b": 1, "c": 3}, "z": 0}, ["a", "b"], 2)
    assert result == {"a": {"b": 2}, "z": 0}


def test_assoc_in_two_levels_scalar_top_value_replaced_by_mapping():
    assert assoc_in({"a": 1}, ["a", "b"], 2) == {"a": {"b": 2}}


def test_assoc_in_two_levels_missing_top_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        assoc_in({}, ["x", "y"], 1)
    assert excinfo.value.args == ("x",)


def test_assoc_in_does_not_mutate_input():
    d = {"a": {"b": 1}}
    assoc_in(d, ["a", "b"], 2)
    assert d == {"a": {"b": 1}}


def test_assoc_in_uses_factory_keyword():
    result = assoc_in({"a": 1}, ["b"], 2, factory=TaggedDict)
    assert isinstance(result, TaggedDict)
    assert result == {"a": 1, "b": 2}


def test_assoc_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        assoc_in({}, [], 1)


# ------------------------------------------------------------------------ get_in

def test_get_in_nested_dict_and_list_index():
    assert get_in(["purchase", "items", 0], TRANSACTION) == "Apple"


def test_get_in_top_level_key():
    assert get_in(["name"], TRANSACTION) == "Alice"


def test_get_in_missing_key_returns_default_none():
    assert get_in(["purchase", "total"], TRANSACTION) is None


def test_get_in_missing_key_returns_custom_default():
    assert get_in(["purchase", "total"], TRANSACTION, 0) == 0


def test_get_in_positional_default_argument():
    assert get_in(["x"], {}, "dflt") == "dflt"


def test_get_in_wrong_index_type_returns_default():
    assert get_in(["purchase", "items", "apple"], TRANSACTION) is None


def test_get_in_index_out_of_range_returns_default():
    assert get_in(["purchase", "items", 10], TRANSACTION, "none") == "none"


def test_get_in_empty_keys_returns_collection_itself():
    assert get_in([], TRANSACTION) is TRANSACTION


def test_get_in_found_none_value_is_returned_not_default():
    assert get_in(["a"], {"a": None}, default=5) is None


def test_get_in_found_falsy_value_is_returned_not_default():
    assert get_in(["a"], {"a": 0}, default=5) == 0


def test_get_in_found_value_with_no_default_flag_returns_value():
    assert get_in(["a"], {"a": 1}, no_default=True) == 1


def test_get_in_list_index_lookup():
    assert get_in([1], [10, 20]) == 20


def test_get_in_string_index_lookup():
    assert get_in([0], "abc") == "a"


def test_get_in_keys_as_iterator():
    assert get_in(iter(["a", "b"]), {"a": {"b": 1}}) == 1


def test_get_in_indexing_none_returns_default():
    assert get_in(["a"], None) is None


def test_get_in_type_error_from_scalar_returns_default():
    assert get_in(["a", "b"], {"a": 5}) is None


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(["y"], {}, no_default=True)
    assert excinfo.value.args == ("y",)


def test_get_in_no_default_index_error_is_raised():
    with pytest.raises(IndexError):
        get_in([5], [10, 20], no_default=True)


def test_get_in_no_default_type_error_is_raised():
    with pytest.raises(TypeError):
        get_in(["a", "b"], {"a": 5}, no_default=True)


def test_get_in_unexpected_exception_propagates():
    with pytest.raises(ValueError, match="boom"):
        get_in(["a"], _Boom())

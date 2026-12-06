import re
from collections import OrderedDict

import pytest

import toolz.dicttoolz as dicttoolz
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


class RecordingDict(dict):
    """dict subclass that records which mutating operations were used."""

    def __init__(self):
        super().__init__()
        self.log = []

    def update(self, *args, **kwargs):
        self.log.append("update")
        super().update(*args, **kwargs)

    def __setitem__(self, key, value):
        self.log.append("set")
        super().__setitem__(key, value)

    def __delitem__(self, key):
        self.log.append("del")
        super().__delitem__(key)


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


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_all_exact_contents():
    assert dicttoolz.__all__ == (
        "merge", "merge_with", "valmap", "keymap", "itemmap",
        "valfilter", "keyfilter", "itemfilter",
        "assoc", "dissoc", "assoc_in", "update_in", "get_in",
    )


def test_module_all_names_exist():
    for name in dicttoolz.__all__:
        assert hasattr(dicttoolz, name)


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_default_is_dict():
    assert dicttoolz._get_factory(merge, {}) is dict


def test_get_factory_returns_supplied_factory_and_pops_it():
    kw = {"factory": OrderedDict}
    assert dicttoolz._get_factory(merge, kw) is OrderedDict
    assert kw == {}


def test_get_factory_single_unexpected_kwarg_raises_with_function_name():
    with pytest.raises(TypeError) as exc:
        dicttoolz._get_factory(valmap, {"bad": 1})
    assert str(exc.value) == "valmap() got an unexpected keyword argument 'bad'"


def test_get_factory_reports_last_unexpected_kwarg():
    with pytest.raises(TypeError) as exc:
        dicttoolz._get_factory(merge, {"a": 1, "b": 2})
    assert str(exc.value) == "merge() got an unexpected keyword argument 'b'"


def test_get_factory_factory_plus_unexpected_kwarg_raises():
    with pytest.raises(TypeError) as exc:
        dicttoolz._get_factory(merge, {"factory": dict, "x": 1})
    assert str(exc.value) == "merge() got an unexpected keyword argument 'x'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_no_arguments_returns_empty_dict():
    result = merge()
    assert result == {}
    assert type(result) is dict


def test_merge_single_mapping_is_copied_not_unwrapped():
    assert merge({"a": 1}) == {"a": 1}


def test_merge_two_dicts_combined():
    assert merge({1: "one"}, {2: "two"}) == {1: "one", 2: "two"}


def test_merge_later_dicts_take_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_wins():
    assert merge({"a": 1}, {"a": 2}, {"a": 3}) == {"a": 3}


def test_merge_does_not_mutate_inputs_and_returns_new_object():
    a = {"x": 1}
    b = {"y": 2}
    result = merge(a, b)
    assert a == {"x": 1}
    assert b == {"y": 2}
    assert result is not a and result is not b


def test_merge_single_list_of_dicts_is_unwrapped():
    assert merge([{"a": 1}, {"b": 2}]) == {"a": 1, "b": 2}


def test_merge_single_empty_list_returns_empty_dict():
    assert merge([]) == {}


def test_merge_single_generator_is_unwrapped():
    assert merge(d for d in [{"a": 1}, {"a": 2, "b": 3}]) == {"a": 2, "b": 3}


def test_merge_accepts_sequence_of_pairs_as_element():
    assert merge({"a": 1}, [("b", 2)]) == {"a": 1, "b": 2}


def test_merge_factory_keyword_produces_ordered_dict():
    result = merge({"a": 1}, {"b": 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [("a", 1), ("b", 2)]


def test_merge_factory_applies_when_unwrapped_from_list():
    result = merge([{"a": 1}], factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([("a", 1)])


def test_merge_explicit_dict_factory():
    assert type(merge({"a": 1}, factory=dict)) is dict


def test_merge_unexpected_keyword_raises():
    with pytest.raises(TypeError) as exc:
        merge({}, bogus=1)
    assert str(exc.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_merge_single_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        merge(5)


def test_merge_none_argument_raises_type_error():
    with pytest.raises(TypeError):
        merge(None)


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_no_dicts_returns_empty_dict():
    assert merge_with(sum) == {}


def test_merge_with_empty_list_returns_empty_dict():
    assert merge_with(sum, []) == {}


def test_merge_with_single_mapping_wraps_values_in_list():
    assert merge_with(len, {"a": "xyz"}) == {"a": 1}


def test_merge_with_single_mapping_sum_of_one_value():
    assert merge_with(sum, {"a": 5}) == {"a": 5}


def test_merge_with_sums_values_across_dicts():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_as_list_in_order():
    assert merge_with(list, {"a": 1}, {"a": 2}, {"a": 3}) == {"a": [1, 2, 3]}


def test_merge_with_func_receives_a_list():
    assert merge_with(lambda vs: type(vs).__name__, {"a": 1}) == {"a": "list"}


def test_merge_with_disjoint_keys_each_get_single_value_list():
    assert merge_with(len, {"a": 1}, {"b": 2}) == {"a": 1, "b": 1}


def test_merge_with_key_order_follows_first_occurrence():
    result = merge_with(list, {"a": 1, "b": 2}, {"c": 3, "a": 4})
    assert list(result.items()) == [("a", [1, 4]), ("b", [2]), ("c", [3])]


def test_merge_with_single_list_of_dicts_is_unwrapped():
    assert merge_with(sum, [{"a": 1}, {"a": 2}]) == {"a": 3}


def test_merge_with_generator_of_dicts_is_unwrapped():
    assert merge_with(sum, (d for d in [{"a": 1}, {"a": 4}])) == {"a": 5}


def test_merge_with_func_return_value_used_directly():
    assert merge_with(len, {"a": "xyz"}, {"a": "q"}) == {"a": 2}


def test_merge_with_none_values_preserved():
    assert merge_with(lambda vs: vs[0], {"a": None}) == {"a": None}


def test_merge_with_factory_produces_ordered_dict():
    result = merge_with(sum, {"a": 1}, {"a": 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([("a", 3)])


def test_merge_with_unexpected_keyword_raises():
    with pytest.raises(TypeError) as exc:
        merge_with(sum, {}, bad=1)
    assert str(exc.value) == "merge_with() got an unexpected keyword argument 'bad'"


def test_merge_with_does_not_mutate_inputs():
    a = {"a": 1}
    merge_with(sum, a, {"a": 2})
    assert a == {"a": 1}


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_function_to_values():
    assert valmap(lambda x: x * 2, {"a": 1, "b": 2}) == {"a": 2, "b": 4}


def test_valmap_empty_dict():
    assert valmap(str, {}) == {}


def test_valmap_keys_unchanged():
    assert valmap(lambda v: None, {1: 2, "k": 3}) == {1: None, "k": None}


def test_valmap_calls_function_once_per_value_in_order():
    calls = []

    def record(v):
        calls.append(v)
        return v

    valmap(record, {"a": 1, "b": 2})
    assert calls == [1, 2]


def test_valmap_value_type_conversion():
    assert valmap(str, {1: 2}) == {1: "2"}


def test_valmap_len_on_values():
    assert valmap(len, {"a": "xyz", "b": [1]}) == {"a": 3, "b": 1}


def test_valmap_factory_positional():
    result = valmap(lambda x: x, {"a": 1, "b": 2}, OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [("a", 1), ("b", 2)]


def test_valmap_factory_keyword():
    assert type(valmap(lambda x: x, {"a": 1}, factory=OrderedDict)) is OrderedDict


def test_valmap_does_not_mutate_input():
    d = {"a": 1}
    result = valmap(lambda x: x + 1, d)
    assert d == {"a": 1}
    assert result is not d


def test_valmap_function_exception_propagates():
    with pytest.raises(ZeroDivisionError):
        valmap(lambda x: 1 / x, {"a": 0})


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_function_to_keys():
    assert keymap(str.upper, {"a": 1, "b": 2}) == {"A": 1, "B": 2}


def test_keymap_key_collision_last_wins():
    assert keymap(lambda k: "x", {"a": 1, "b": 2}) == {"x": 2}


def test_keymap_non_string_keys():
    assert keymap(lambda k: k * 2, {1: "a"}) == {2: "a"}


def test_keymap_values_unchanged():
    assert keymap(str, {1: [1, 2]}) == {"1": [1, 2]}


def test_keymap_empty_dict():
    assert keymap(str, {}) == {}


def test_keymap_unhashable_result_raises_type_error():
    with pytest.raises(TypeError):
        keymap(lambda k: [k], {1: 2})


def test_keymap_factory_positional():
    result = keymap(str.lower, {"A": 1}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([("a", 1)])


def test_keymap_factory_keyword():
    assert type(keymap(str.lower, {"A": 1}, factory=OrderedDict)) is OrderedDict


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    assert itemmap(lambda kv: (kv[1], kv[0]), {"a": 1, "b": 2}) == {1: "a", 2: "b"}


def test_itemmap_transforms_both_key_and_value():
    assert itemmap(lambda kv: (kv[0].upper(), kv[1] * 10), {"a": 1}) == {"A": 10}


def test_itemmap_collision_last_wins():
    assert itemmap(lambda kv: ("k", kv[1]), {"a": 1, "b": 2}) == {"k": 2}


def test_itemmap_function_receives_tuple_items():
    seen = []

    def record(kv):
        seen.append(kv)
        return kv

    itemmap(record, {"a": 1, "b": 2})
    assert seen == [("a", 1), ("b", 2)]


def test_itemmap_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_wrong_length_pair_raises_value_error():
    with pytest.raises(ValueError):
        itemmap(lambda kv: (kv[0], kv[1], 0), {"a": 1})


def test_itemmap_factory_positional():
    result = itemmap(lambda kv: kv, {"a": 1}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([("a", 1)])


def test_itemmap_factory_keyword():
    assert type(itemmap(lambda kv: kv, {"a": 1}, factory=OrderedDict)) is OrderedDict


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def _iseven(x):
    return x % 2 == 0


def test_valfilter_keeps_items_whose_value_matches():
    assert valfilter(_iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_predicate_sees_values_not_keys():
    assert valfilter(lambda v: v == "a", {"a": "a"}) == {"a": "a"}
    assert valfilter(lambda v: v == "k", {"k": "x"}) == {}


def test_valfilter_no_matches_returns_empty():
    assert valfilter(lambda v: False, {"a": 1, "b": 2}) == {}


def test_valfilter_all_match_returns_new_equal_dict():
    d = {"a": 2, "b": 4}
    result = valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_truthiness_predicate():
    assert valfilter(bool, {"a": 0, "b": "", "c": None, "d": [1]}) == {"d": [1]}


def test_valfilter_empty_dict():
    assert valfilter(bool, {}) == {}


def test_valfilter_factory_positional():
    result = valfilter(_iseven, {1: 2, 2: 3}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([(1, 2)])


def test_valfilter_factory_keyword():
    assert type(valfilter(_iseven, {1: 2}, factory=OrderedDict)) is OrderedDict


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_matches():
    assert keyfilter(_iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_sees_keys_not_values():
    assert keyfilter(lambda k: k == "a", {"a": "zzz", "b": "a"}) == {"a": "zzz"}


def test_keyfilter_no_matches_returns_empty():
    assert keyfilter(lambda k: False, {"a": 1}) == {}


def test_keyfilter_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_factory_positional():
    result = keyfilter(_iseven, {2: 3, 3: 4}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([(2, 3)])


def test_keyfilter_factory_keyword():
    assert type(keyfilter(_iseven, {2: 3}, factory=OrderedDict)) is OrderedDict


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def _isvalid(item):
    k, v = item
    return k % 2 == 0 and v < 4


def test_itemfilter_documented_example():
    assert itemfilter(_isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuple():
    seen = []

    def record(item):
        seen.append(item)
        return False

    itemfilter(record, {1: 2, 3: 4})
    assert seen == [(1, 2), (3, 4)]


def test_itemfilter_predicate_can_compare_key_and_value():
    assert itemfilter(lambda item: item[0] < item[1], {1: 2, 3: 2}) == {1: 2}


def test_itemfilter_no_matches_returns_empty():
    assert itemfilter(lambda item: False, {1: 2}) == {}


def test_itemfilter_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_positional():
    result = itemfilter(lambda item: True, {1: 2}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([(1, 2)])


def test_itemfilter_factory_keyword():
    assert type(itemfilter(lambda item: True, {1: 2}, factory=OrderedDict)) is OrderedDict


def test_itemfilter_predicate_exception_propagates():
    def bad(item):
        raise RuntimeError("nope")

    with pytest.raises(RuntimeError):
        itemfilter(bad, {1: 2})


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_replaces_existing_key():
    assert assoc({"x": 1}, "x", 2) == {"x": 2}


def test_assoc_adds_new_key():
    assert assoc({"x": 1}, "y", 3) == {"x": 1, "y": 3}


def test_assoc_does_not_mutate_original():
    d = {"x": 1}
    result = assoc(d, "x", 2)
    assert d == {"x": 1}
    assert result is not d


def test_assoc_empty_dict_adds_none_value():
    assert assoc({}, "k", None) == {"k": None}


def test_assoc_tuple_key():
    assert assoc({}, (1, 2), "v") == {(1, 2): "v"}


def test_assoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        assoc({}, [1], "v")


def test_assoc_factory_positional():
    result = assoc({"a": 1}, "b", 2, OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [("a", 1), ("b", 2)]


def test_assoc_factory_keyword():
    assert type(assoc({}, "a", 1, factory=OrderedDict)) is OrderedDict


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({"x": 1, "y": 2}, "y") == {"x": 1}


def test_dissoc_removes_multiple_keys():
    assert dissoc({"x": 1, "y": 2}, "y", "x") == {}


def test_dissoc_ignores_missing_keys():
    assert dissoc({"x": 1}, "y") == {"x": 1}


def test_dissoc_no_keys_returns_copy():
    d = {"a": 1}
    result = dissoc(d)
    assert result == {"a": 1}
    assert result is not d


def test_dissoc_empty_dict_with_key():
    assert dissoc({}, "a") == {}


def test_dissoc_empty_dict_no_keys():
    assert dissoc({}) == {}


def test_dissoc_does_not_mutate_original():
    d = {"x": 1, "y": 2}
    dissoc(d, "x")
    assert d == {"x": 1, "y": 2}


def test_dissoc_branch_update_path_when_few_keys():
    # len(d)=5 -> threshold 3.0; 2 keys is < 3.0 so the update/del path runs
    d = RecordingDict()
    d.update({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5})
    d.log.clear()
    result = dissoc(d, "a", "b", factory=RecordingDict)
    assert result.log == ["update", "del", "del"]
    assert result == {"c": 3, "d": 4, "e": 5}


def test_dissoc_branch_set_path_at_threshold():
    # len(d)=5 -> threshold 3.0; 3 keys is not < 3.0 so the rebuild path runs
    src = {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}
    result = dissoc(src, "a", "b", "c", factory=RecordingDict)
    assert result.log == ["set", "set"]
    assert result == {"d": 4, "e": 5}


def test_dissoc_update_path_missing_key_only_updates():
    result = dissoc({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}, "zz",
                    factory=RecordingDict)
    assert result == {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}


def test_dissoc_rebuild_path_with_missing_key_only():
    # 1 key vs len 1 -> threshold 0.6; rebuild path keeps the existing item
    assert dissoc({"x": 1}, "y") == {"x": 1}


def test_dissoc_rebuild_path_removes_all_keys():
    assert dissoc({"a": 1, "b": 2}, "a", "b") == {}


def test_dissoc_factory_update_path():
    result = dissoc({"a": 1, "b": 2}, "a", factory=OrderedDict)
    assert type(result) is OrderedDict
    assert list(result.items()) == [("b", 2)]


def test_dissoc_factory_rebuild_path():
    result = dissoc({"a": 1}, "a", factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict()


def test_dissoc_unexpected_keyword_raises():
    with pytest.raises(TypeError) as exc:
        dissoc({"a": 1}, "a", bogus=1)
    assert str(exc.value) == "dissoc() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_replaces_top_level_key():
    assert assoc_in({"a": 1}, ["a"], 2) == {"a": 2}


def test_assoc_in_replaces_nested_value():
    assert assoc_in({"a": {"b": 1}}, ["a", "b"], 2) == {"a": {"b": 2}}


def test_assoc_in_does_not_mutate_original():
    d = {"a": {"b": 1}}
    assoc_in(d, ["a", "b"], 2)
    assert d == {"a": {"b": 1}}


def test_assoc_in_creates_missing_nested_levels():
    assert assoc_in({}, ["a", "b", "c"], 1) == {"a": {"b": {"c": 1}}}


def test_assoc_in_replaces_dict_with_value():
    assert assoc_in({"a": {"x": 1}}, ["a"], 5) == {"a": 5}


def test_assoc_in_none_value_on_missing_path():
    assert assoc_in({}, ["a"], None) == {"a": None}


def test_assoc_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        assoc_in({}, [], 5)


def test_assoc_in_non_dict_intermediate_raises_type_error():
    with pytest.raises(TypeError):
        assoc_in({"a": 1}, ["a", "b"], 2)


def test_assoc_in_factory_for_created_levels():
    result = assoc_in({}, ["a", "b"], 1, OrderedDict)
    assert type(result) is OrderedDict
    assert type(result["a"]) is OrderedDict
    assert result["a"] == OrderedDict([("b", 1)])


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_single_existing_key():
    assert update_in({"a": 0}, ["a"], inc) == {"a": 1}


def test_update_in_nested_existing_key_documented_example():
    result = update_in(TRANSACTION, ["purchase", "costs"], sum)
    assert result["purchase"]["costs"] == pytest.approx(1.75)
    assert result["purchase"]["items"] == ["Apple", "Orange"]
    assert result["name"] == "Alice"
    assert result["credit card"] == "5555-1234-1234-1234"


def test_update_in_deep_existing_key():
    assert update_in({"a": {"b": {"c": 1}}}, ["a", "b", "c"], inc) == {
        "a": {"b": {"c": 2}}
    }


def test_update_in_missing_top_level_uses_default():
    assert update_in({}, ["a"], inc, 10) == {"a": 11}


def test_update_in_missing_top_level_default_none_passes_none_to_func():
    assert update_in({}, ["a"], lambda x: x) == {"a": None}


def test_update_in_default_ignored_when_key_present():
    assert update_in({"a": 1}, ["a"], inc, 100) == {"a": 2}


def test_update_in_documented_missing_nested_path():
    assert update_in({}, [1, 2, 3], str, default="bar") == {1: {2: {3: "bar"}}}


def test_update_in_documented_partial_path_with_default():
    assert update_in({1: "foo"}, [2, 3, 4], inc, 0) == {1: "foo", 2: {3: {4: 1}}}


def test_update_in_partially_existing_path_creates_missing_branch():
    assert update_in({"a": {"b": 1}}, ["x", "b"], inc, 0) == {
        "a": {"b": 1},
        "x": {"b": 1},
    }


def test_update_in_does_not_mutate_original_nested():
    d = {"a": {"b": 1, "c": 2}}
    result = update_in(d, ["a", "b"], inc)
    assert d == {"a": {"b": 1, "c": 2}}
    assert result["a"] is not d["a"]
    assert result["a"] == {"b": 2, "c": 2}


def test_update_in_untouched_sibling_is_shared_shallowly():
    d = {"a": {"b": 1}, "z": {"q": 9}}
    result = update_in(d, ["a", "b"], inc)
    assert result["z"] is d["z"]


def test_update_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        update_in({"a": 1}, [], inc)


def test_update_in_func_receives_existing_value():
    seen = []

    def record(v):
        seen.append(v)
        return v

    update_in({"a": {"b": 7}}, ["a", "b"], record)
    assert seen == [7]


def test_update_in_func_receives_default_for_missing_key():
    seen = []

    def record(v):
        seen.append(v)
        return v

    update_in({}, ["a", "b"], record, default=42)
    assert seen == [42]


def test_update_in_tuple_keys():
    assert update_in({"a": 1}, ("a",), inc) == {"a": 2}


def test_update_in_iterator_keys():
    assert update_in({"a": {"b": 1}}, iter(["a", "b"]), inc) == {"a": {"b": 2}}


def test_update_in_factory_for_root_and_existing_nested():
    result = update_in({"a": {"b": 1}}, ["a", "b"], inc, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result["a"]) is OrderedDict
    assert result["a"] == OrderedDict([("b", 2)])


def test_update_in_factory_for_created_nested_levels():
    result = update_in({}, ["a", "b"], lambda x: x, default=0, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result["a"]) is OrderedDict
    assert result["a"] == OrderedDict([("b", 0)])


def test_update_in_non_dict_intermediate_raises_type_error():
    with pytest.raises(TypeError):
        update_in({"a": 5}, ["a", "b"], inc, 0)


def test_update_in_none_intermediate_raises_type_error():
    with pytest.raises(TypeError):
        update_in({"a": None}, ["a", "b"], inc, 0)


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_list_index():
    assert get_in(["purchase", "items", 0], TRANSACTION) == "Apple"


def test_get_in_top_level_key():
    assert get_in(["name"], TRANSACTION) == "Alice"


def test_get_in_missing_key_returns_none_by_default():
    assert get_in(["purchase", "total"], TRANSACTION) is None


def test_get_in_missing_key_returns_supplied_default():
    assert get_in(["purchase", "total"], TRANSACTION, 0) == 0


def test_get_in_string_index_on_list_returns_default():
    assert get_in(["purchase", "items", "apple"], TRANSACTION) is None


def test_get_in_index_out_of_range_returns_default():
    assert get_in(["purchase", "items", 10], TRANSACTION) is None
    assert get_in(["purchase", "items", 10], TRANSACTION, "d") == "d"


def test_get_in_empty_keys_returns_collection_itself():
    assert get_in([], TRANSACTION) is TRANSACTION


def test_get_in_empty_keys_ignores_default():
    coll = {"a": 1}
    assert get_in([], coll, 5) is coll


def test_get_in_empty_keys_with_none_collection_returns_none():
    assert get_in([], None, 5) is None


def test_get_in_missing_key_no_default_raises_key_error():
    with pytest.raises(KeyError) as exc:
        get_in(["y"], {}, no_default=True)
    assert exc.value.args == ("y",)


def test_get_in_missing_index_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([3], [1], no_default=True)


def test_get_in_type_error_no_default_raises():
    with pytest.raises(TypeError):
        get_in(["a", "b"], {"a": 5}, no_default=True)


def test_get_in_type_error_returns_default():
    assert get_in(["a", "b"], {"a": 5}, "x") == "x"


def test_get_in_positional_default_and_no_default_raises():
    with pytest.raises(KeyError):
        get_in(["z"], {}, "dflt", True)


def test_get_in_positional_default_returned_when_missing():
    assert get_in(["z"], {}, "dflt") == "dflt"


def test_get_in_no_default_success_returns_value():
    assert get_in(["a"], {"a": 1}, no_default=True) == 1


def test_get_in_present_none_value_not_replaced_by_default():
    assert get_in(["a"], {"a": None}, "d") is None


def test_get_in_present_zero_value_not_replaced_by_default():
    assert get_in(["a"], {"a": 0}, 9) == 0


def test_get_in_present_empty_string_not_replaced_by_default():
    assert get_in(["a"], {"a": ""}, "d") == ""


def test_get_in_tuple_keys():
    assert get_in(("a", "b"), {"a": {"b": 1}}) == 1


def test_get_in_unhashable_key_returns_default():
    assert get_in([[1]], {}) is None


def test_get_in_string_indexing():
    assert get_in([0, 1], ["xy"]) == "y"


def test_get_in_none_intermediate_returns_default():
    assert get_in(["a", "b"], {"a": None}) is None


def test_get_in_missing_deep_key_returns_default():
    assert get_in(["a", "x"], {"a": {}}, "d") == "d"


def test_get_in_missing_intermediate_no_default_raises_key_error_for_first_missing():
    with pytest.raises(KeyError) as exc:
        get_in(["a", "b"], {}, no_default=True)
    assert exc.value.args == ("a",)


def test_get_in_unlisted_exception_propagates_even_with_default():
    with pytest.raises(ValueError):
        get_in(["x"], _Boom(), "default")

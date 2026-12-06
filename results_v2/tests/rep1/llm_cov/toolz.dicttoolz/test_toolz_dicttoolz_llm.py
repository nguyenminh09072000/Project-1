import collections
import operator
from collections import OrderedDict
from collections.abc import Mapping

import pytest

import toolz.dicttoolz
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


TRANSACTION = {
    'name': 'Alice',
    'purchase': {
        'items': ['Apple', 'Orange'],
        'costs': [0.50, 1.25],
    },
    'credit card': '5555-1234-1234-1234',
}


def _recording_factory(log):
    """dict subclass that records every key deleted through __delitem__."""
    class RecordingDict(dict):
        def __delitem__(self, key):
            log.append(key)
            super().__delitem__(key)
    return RecordingDict


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_api_exactly():
    assert toolz.dicttoolz.__all__ == (
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    )


def test_module_all_names_are_attributes():
    for name in toolz.dicttoolz.__all__:
        assert hasattr(toolz.dicttoolz, name)


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict_when_no_kwargs():
    assert _get_factory(merge, {}) is dict


def test_get_factory_returns_supplied_factory_and_empties_kwargs():
    kwargs = {'factory': OrderedDict}
    assert _get_factory(merge, kwargs) is OrderedDict
    assert kwargs == {}


def test_get_factory_unexpected_single_kwarg_raises_with_exact_message():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge, {'x': 1})
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'x'"


def test_get_factory_reports_last_inserted_unexpected_kwarg():
    # popitem() is LIFO, so the reported name is the last extra kwarg.
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge, {'a': 1, 'b': 2})
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'b'"


def test_get_factory_uses_function_name_in_message():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(dissoc, {'nope': 0})
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'nope'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_union():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_no_arguments_returns_empty_dict():
    result = merge()
    assert result == {}
    assert type(result) is dict


def test_merge_single_dict_is_copied_not_aliased():
    original = {'a': 1}
    result = merge(original)
    assert result == {'a': 1}
    assert result is not original


def test_merge_single_mapping_argument_not_unwrapped_as_iterable():
    # A Mapping as the sole argument is treated as one dict, not as an iterable of dicts.
    assert merge({'a': 1}) == {'a': 1}


def test_merge_single_list_of_dicts_is_unwrapped():
    assert merge([{'a': 1}, {'a': 2, 'b': 3}]) == {'a': 2, 'b': 3}


def test_merge_single_tuple_of_dicts_is_unwrapped():
    assert merge(({'a': 1}, {'b': 2})) == {'a': 1, 'b': 2}


def test_merge_single_empty_list_is_unwrapped_to_empty_dict():
    assert merge([]) == {}


def test_merge_single_generator_of_dicts_is_unwrapped():
    gen = ({'k': i} for i in range(3))
    assert merge(gen) == {'k': 2}


def test_merge_accepts_non_dict_mapping_argument():
    chain = collections.ChainMap({'a': 1}, {'a': 2, 'b': 3})
    assert merge(chain) == {'a': 1, 'b': 3}


def test_merge_non_mapping_with_multiple_args_is_iterated_as_update_source():
    # Not a single non-Mapping arg, so it is passed straight to dict.update.
    assert merge({'a': 1}, [('b', 2)]) == {'a': 1, 'b': 2}


def test_merge_factory_kwarg_controls_result_type():
    result = merge({'a': 1}, {'b': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == OrderedDict([('a', 1), ('b', 2)])


def test_merge_factory_kwarg_with_no_dicts_returns_factory_instance():
    result = merge(factory=OrderedDict)
    assert type(result) is OrderedDict
    assert len(result) == 0


def test_merge_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge({'a': 1}, bogus=1)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_merge_non_iterable_single_argument_raises_type_error():
    with pytest.raises(TypeError):
        merge(1)


def test_merge_none_single_argument_raises_type_error():
    with pytest.raises(TypeError):
        merge(None)


def test_merge_does_not_mutate_inputs():
    a = {'x': 1}
    b = {'y': 2}
    merge(a, b)
    assert a == {'x': 1}
    assert b == {'y': 2}


def test_merge_three_dicts_last_wins_across_all():
    assert merge({'k': 1}, {'k': 2}, {'k': 3}) == {'k': 3}


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_overlapping_values():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_list_of_values_to_func():
    seen = []

    def record(values):
        seen.append(values)
        return len(values)

    result = merge_with(record, {'a': 1, 'b': 2}, {'a': 3})
    assert result == {'a': 2, 'b': 1}
    assert sorted(seen, key=lambda v: (len(v), v)) == [[2], [1, 3]]


def test_merge_with_key_in_only_one_dict_gets_singleton_list():
    seen = {}

    def record(values):
        return values

    result = merge_with(record, {1: 1}, {2: 2})
    assert result == {1: [1], 2: [2]}


def test_merge_with_values_are_gathered_in_dict_order():
    result = merge_with(list, {'a': 'first'}, {'a': 'second'}, {'a': 'third'})
    assert result == {'a': ['first', 'second', 'third']}


def test_merge_with_single_mapping_is_not_unwrapped():
    # A single Mapping is iterated as one dict; each value becomes a one-item list.
    assert merge_with(len, {'a': 1, 'b': 2}) == {'a': 1, 'b': 1}


def test_merge_with_single_list_of_dicts_is_unwrapped():
    assert merge_with(sum, [{'a': 1}, {'a': 2}]) == {'a': 3}


def test_merge_with_no_dicts_returns_empty_dict():
    assert merge_with(sum) == {}


def test_merge_with_empty_list_argument_returns_empty_dict():
    assert merge_with(sum, []) == {}


def test_merge_with_factory_controls_result_type():
    result = merge_with(sum, {'a': 1}, {'a': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 3}


def test_merge_with_default_result_type_is_dict():
    assert type(merge_with(sum, {'a': 1})) is dict


def test_merge_with_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge_with(sum, {'a': 1}, bad=1)
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'bad'"


def test_merge_with_func_exception_propagates():
    def boom(values):
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        merge_with(boom, {'a': 1})


def test_merge_with_does_not_mutate_inputs():
    a = {'x': 1}
    merge_with(sum, a, {'x': 2})
    assert a == {'x': 1}


def test_merge_with_non_iterable_single_argument_raises_type_error():
    with pytest.raises(TypeError):
        merge_with(sum, 5)


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_values():
    assert valmap(lambda x: x * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_does_not_apply_func_to_keys():
    seen = []

    def record(v):
        seen.append(v)
        return v

    valmap(record, {'a': 1, 'b': 2})
    assert seen == [1, 2]


def test_valmap_empty_dict_returns_empty_dict():
    assert valmap(lambda x: x, {}) == {}


def test_valmap_preserves_keys():
    assert valmap(str, {1: 1, 2: 2}) == {1: '1', 2: '2'}


def test_valmap_factory_controls_result_type():
    result = valmap(abs, {'a': -1}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_valmap_default_result_type_is_dict():
    assert type(valmap(abs, {'a': -1})) is dict


def test_valmap_func_exception_propagates():
    with pytest.raises(ZeroDivisionError):
        valmap(lambda x: 1 / x, {'a': 0})


def test_valmap_non_mapping_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        valmap(str, [(1, 2)])


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(lambda x: x + 1, d)
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_keys():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_does_not_apply_func_to_values():
    seen = []

    def record(k):
        seen.append(k)
        return k

    keymap(record, {'a': 1, 'b': 2})
    assert seen == ['a', 'b']


def test_keymap_collision_keeps_last_value():
    # zip yields ('x','a') then ('x','b'); update keeps the last.
    assert keymap(lambda k: 'x', {1: 'a', 2: 'b'}) == {'x': 'b'}


def test_keymap_empty_dict_returns_empty_dict():
    assert keymap(str, {}) == {}


def test_keymap_factory_controls_result_type():
    result = keymap(str, {1: 'a'}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'1': 'a'}


def test_keymap_default_result_type_is_dict():
    assert type(keymap(str, {1: 'a'})) is dict


def test_keymap_func_exception_propagates():
    with pytest.raises(KeyError):
        keymap(lambda k: {}[k], {'a': 1})


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    assert itemmap(lambda kv: (kv[1], kv[0]), {'a': 1, 'b': 2}) == {1: 'a', 2: 'b'}


def test_itemmap_func_receives_tuple_items():
    seen = []

    def record(item):
        seen.append(item)
        return item

    itemmap(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemmap_empty_dict_returns_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_func_returning_non_pair_raises_value_error():
    with pytest.raises(ValueError):
        itemmap(lambda kv: kv[0], {'a': 1})


def test_itemmap_factory_controls_result_type():
    result = itemmap(lambda kv: (kv[0].upper(), kv[1]), {'a': 1}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'A': 1}


def test_itemmap_default_result_type_is_dict():
    assert type(itemmap(lambda kv: kv, {'a': 1})) is dict


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_matches():
    iseven = lambda x: x % 2 == 0
    assert valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_predicate_receives_values_not_keys():
    seen = []

    def record(v):
        seen.append(v)
        return True

    valfilter(record, {'a': 1, 'b': 2})
    assert seen == [1, 2]


def test_valfilter_uses_truthiness_of_predicate_result():
    assert valfilter(lambda v: v, {'a': 0, 'b': 'x', 'c': None}) == {'b': 'x'}


def test_valfilter_no_matches_returns_empty_dict():
    assert valfilter(lambda v: False, {'a': 1}) == {}


def test_valfilter_empty_input_returns_empty_dict():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_factory_controls_result_type():
    result = valfilter(lambda v: True, {'a': 1}, OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_valfilter_default_result_type_is_dict():
    assert type(valfilter(lambda v: True, {'a': 1})) is dict


def test_valfilter_predicate_exception_propagates():
    with pytest.raises(TypeError):
        valfilter(lambda v: v > 0, {'a': 'text'})


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_matches():
    iseven = lambda x: x % 2 == 0
    assert keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_not_values():
    seen = []

    def record(k):
        seen.append(k)
        return True

    keyfilter(record, {'a': 1, 'b': 2})
    assert seen == ['a', 'b']


def test_keyfilter_string_prefix_selection():
    d = {'apple': 1, 'banana': 2, 'avocado': 3}
    assert keyfilter(lambda k: k.startswith('a'), d) == {'apple': 1, 'avocado': 3}


def test_keyfilter_no_matches_returns_empty_dict():
    assert keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_empty_input_returns_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_factory_controls_result_type():
    result = keyfilter(lambda k: True, {'a': 1}, OrderedDict)
    assert type(result) is OrderedDict


def test_keyfilter_default_result_type_is_dict():
    assert type(keyfilter(lambda k: True, {'a': 1})) is dict


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_selects_by_key_and_value_together():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []

    def record(item):
        seen.append(item)
        return True

    itemfilter(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_no_matches_returns_empty_dict():
    assert itemfilter(lambda item: False, {'a': 1}) == {}


def test_itemfilter_empty_input_returns_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_controls_result_type():
    result = itemfilter(lambda item: True, {'a': 1}, OrderedDict)
    assert type(result) is OrderedDict


def test_itemfilter_default_result_type_is_dict():
    assert type(itemfilter(lambda item: True, {'a': 1})) is dict


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_overwrites_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_into_empty_dict():
    assert assoc({}, 'a', 1) == {'a': 1}


def test_assoc_does_not_mutate_original():
    original = {'x': 1}
    result = assoc(original, 'x', 2)
    assert original == {'x': 1}
    assert result is not original


def test_assoc_value_can_be_none():
    assert assoc({}, 'a', None) == {'a': None}


def test_assoc_factory_controls_result_type():
    result = assoc({'x': 1}, 'y', 2, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'x': 1, 'y': 2}


def test_assoc_default_result_type_is_dict():
    assert type(assoc({}, 'a', 1)) is dict


def test_assoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        assoc({}, ['not', 'hashable'], 1)


def test_assoc_unknown_keyword_raises_type_error():
    with pytest.raises(TypeError):
        assoc({}, 'a', 1, bogus=True)


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_all_keys_gives_empty_dict():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key_small_dict():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_copy():
    original = {'x': 1, 'y': 2}
    result = dissoc(original)
    assert result == {'x': 1, 'y': 2}
    assert result is not original


def test_dissoc_empty_dict_no_keys_returns_empty_dict():
    assert dissoc({}) == {}


def test_dissoc_empty_dict_with_key_returns_empty_dict():
    assert dissoc({}, 'a') == {}


def test_dissoc_does_not_mutate_original_copy_branch():
    original = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    dissoc(original, 'a', 'b')
    assert original == {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_does_not_mutate_original_rebuild_branch():
    original = {'a': 1, 'b': 2}
    dissoc(original, 'a', 'b')
    assert original == {'a': 1, 'b': 2}


def test_dissoc_copy_branch_deletes_only_present_keys():
    log = []
    factory = _recording_factory(log)
    # 2 keys on a 5-item dict: 2 < 3.0, so the copy-and-delete branch runs.
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    result = dissoc(d, 'a', 'zz', factory=factory)
    assert log == ['a']
    assert result == {'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_copy_branch_used_when_keys_below_threshold():
    log = []
    factory = _recording_factory(log)
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    result = dissoc(d, 'a', 'b', factory=factory)
    assert log == ['a', 'b']
    assert result == {'c': 3, 'd': 4, 'e': 5}


def test_dissoc_rebuild_branch_used_at_threshold_boundary_five_items():
    log = []
    factory = _recording_factory(log)
    # 3 keys on a 5-item dict: 3 < 3.0 is False, so the rebuild branch runs (no deletes).
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    result = dissoc(d, 'a', 'b', 'c', factory=factory)
    assert log == []
    assert result == {'d': 4, 'e': 5}


def test_dissoc_boundary_ten_items_six_keys_takes_rebuild_branch():
    log = []
    factory = _recording_factory(log)
    # 6 < 6.0 is False, so no deletes; rebuild branch is used.
    d = {str(i): i for i in range(10)}
    result = dissoc(d, '0', '1', '2', '3', '4', '5', factory=factory)
    assert log == []
    assert result == {'6': 6, '7': 7, '8': 8, '9': 9}


def test_dissoc_boundary_ten_items_five_keys_takes_copy_branch():
    log = []
    factory = _recording_factory(log)
    # 5 < 6.0 is True, so copy-and-delete branch runs.
    d = {str(i): i for i in range(10)}
    result = dissoc(d, '0', '1', '2', '3', '4', factory=factory)
    assert log == ['0', '1', '2', '3', '4']
    assert result == {'5': 5, '6': 6, '7': 7, '8': 8, '9': 9}


def test_dissoc_rebuild_branch_for_single_key_on_single_item_dict():
    # 1 < 0.6 is False, so the rebuild branch runs.
    assert dissoc({'x': 1}, 'x') == {}


def test_dissoc_factory_kwarg_controls_result_type_copy_branch():
    result = dissoc({'a': 1, 'b': 2}, 'a', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'b': 2}


def test_dissoc_factory_kwarg_controls_result_type_rebuild_branch():
    result = dissoc({'a': 1}, 'z', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_dissoc_default_result_type_is_dict():
    assert type(dissoc({'a': 1}, 'b')) is dict


def test_dissoc_unexpected_kwarg_raises_type_error_with_message():
    with pytest.raises(TypeError) as excinfo:
        dissoc({'a': 1}, 'a', foo=1)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'foo'"


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_single_key_applies_func():
    inc = lambda x: x + 1
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_nested_key_applies_func_to_leaf():
    inc = lambda x: x + 1
    assert update_in({'a': {'b': 1}}, ['a', 'b'], inc) == {'a': {'b': 2}}


def test_update_in_does_not_mutate_nested_original():
    original = {'a': {'b': 1}}
    result = update_in(original, ['a', 'b'], lambda x: x + 1)
    assert original == {'a': {'b': 1}}
    assert result['a'] is not original['a']


def test_update_in_does_not_mutate_top_level_original():
    original = {'a': 0}
    update_in(original, ['a'], lambda x: x + 1)
    assert original == {'a': 0}


def test_update_in_func_receives_existing_value():
    seen = []

    def record(v):
        seen.append(v)
        return v

    update_in({'a': {'b': 'existing'}}, ['a', 'b'], record)
    assert seen == ['existing']


def test_update_in_missing_top_level_key_uses_default():
    inc = lambda x: x + 1
    assert update_in({}, ['a'], inc, 5) == {'a': 6}


def test_update_in_missing_key_without_default_passes_none():
    seen = []

    def record(v):
        seen.append(v)
        return 'set'

    assert update_in({}, ['a'], record) == {'a': 'set'}
    assert seen == [None]


def test_update_in_doc_example_creates_nested_structure():
    assert update_in({}, [1, 2, 3], str, default="bar") == {1: {2: {3: 'bar'}}}


def test_update_in_creates_path_below_existing_key():
    inc = lambda x: x + 1
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {1: 'foo', 2: {3: {4: 1}}}


def test_update_in_existing_intermediate_missing_leaf_uses_default():
    inc = lambda x: x + 1
    assert update_in({'a': {}}, ['a', 'b'], inc, 5) == {'a': {'b': 6}}


def test_update_in_preserves_sibling_keys_on_path():
    result = update_in({'a': {'b': 1, 'c': 2}}, ['a', 'b'], lambda x: x * 10)
    assert result == {'a': {'b': 10, 'c': 2}}


def test_update_in_tuple_keys_are_accepted():
    assert update_in({'a': {'b': 1}}, ('a', 'b'), lambda x: x + 1) == {'a': {'b': 2}}


def test_update_in_iterator_keys_are_accepted():
    assert update_in({'a': {'b': 1}}, iter(['a', 'b']), lambda x: x + 1) == {'a': {'b': 2}}


def test_update_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        update_in({'a': 1}, [], lambda x: x)


def test_update_in_factory_controls_result_type():
    result = update_in({'a': 1}, ['a'], lambda x: x + 1, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 2}


def test_update_in_factory_controls_type_of_created_intermediate_levels():
    result = update_in({}, ['a', 'b'], lambda x: x, default=0, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result['a']) is OrderedDict
    assert result == {'a': {'b': 0}}


def test_update_in_non_mapping_intermediate_raises_type_error():
    with pytest.raises(TypeError):
        update_in({'a': 1}, ['a', 'b'], lambda x: x)


def test_update_in_func_exception_propagates():
    with pytest.raises(ZeroDivisionError):
        update_in({'a': 0}, ['a'], lambda x: 1 / x)


def test_update_in_doc_transaction_sum_costs():
    result = update_in(TRANSACTION, ['purchase', 'costs'], sum)
    assert result['purchase']['costs'] == 1.75
    assert result['purchase']['items'] == ['Apple', 'Orange']
    assert result['name'] == 'Alice'
    assert result['credit card'] == '5555-1234-1234-1234'


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_single_key_replaces_value():
    assert assoc_in({'a': 1}, ['a'], 2) == {'a': 2}


def test_assoc_in_missing_nested_path_creates_structure():
    assert assoc_in({}, ['a', 'b'], 3) == {'a': {'b': 3}}


def test_assoc_in_replaces_nested_value_and_keeps_siblings():
    assert assoc_in({'a': {'b': 1, 'c': 2}}, ['a', 'b'], 9) == {'a': {'b': 9, 'c': 2}}


def test_assoc_in_does_not_mutate_original():
    original = {'a': {'b': 1}}
    result = assoc_in(original, ['a', 'b'], 2)
    assert original == {'a': {'b': 1}}
    assert result == {'a': {'b': 2}}


def test_assoc_in_value_none_is_stored():
    assert assoc_in({}, ['a'], None) == {'a': None}


def test_assoc_in_replaces_existing_non_dict_intermediate_only_on_missing_path():
    # Existing leaf is ignored by the replacement func; value always wins.
    assert assoc_in({'a': {'b': 'old'}}, ['a', 'b'], 'new') == {'a': {'b': 'new'}}


def test_assoc_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        assoc_in({'a': 1}, [], 2)


def test_assoc_in_factory_controls_result_type():
    result = assoc_in({'a': {'b': 1}}, ['a', 'b'], 2, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': {'b': 2}}


def test_assoc_in_doc_example_replaces_costs():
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
    assert purchase['order']['costs'] == [0.50, 1.25]


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_path_returns_leaf():
    assert get_in(['purchase', 'items', 0], TRANSACTION) == 'Apple'


def test_get_in_top_level_key():
    assert get_in(['name'], TRANSACTION) == 'Alice'


def test_get_in_missing_key_returns_default_none():
    assert get_in(['purchase', 'total'], TRANSACTION) is None


def test_get_in_string_index_on_list_returns_default_none():
    assert get_in(['purchase', 'items', 'apple'], TRANSACTION) is None


def test_get_in_out_of_range_index_returns_default_none():
    assert get_in(['purchase', 'items', 10], TRANSACTION) is None


def test_get_in_missing_key_with_explicit_default():
    assert get_in(['purchase', 'total'], TRANSACTION, 0) == 0


def test_get_in_explicit_default_is_returned_even_if_falsy_string():
    assert get_in(['missing'], {}, '') == ''


def test_get_in_present_none_value_is_returned_not_default():
    assert get_in(['a'], {'a': None}, default=5) is None


def test_get_in_present_falsy_value_is_returned_not_default():
    assert get_in(['a'], {'a': 0}, default=5) == 0


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_index_error_raises():
    with pytest.raises(IndexError):
        get_in([3], [1, 2], no_default=True)


def test_get_in_no_default_type_error_raises():
    with pytest.raises(TypeError):
        get_in(['a', 'b'], {'a': 1}, no_default=True)


def test_get_in_no_default_found_value_returns_normally():
    assert get_in(['name'], TRANSACTION, no_default=True) == 'Alice'


def test_get_in_unhashable_key_falls_back_to_default():
    # operator.getitem({}, [1]) raises TypeError, which is caught.
    assert get_in([[1]], {}, default='fallback') == 'fallback'


def test_get_in_none_collection_falls_back_to_default():
    assert get_in(['a'], None, default=7) == 7


def test_get_in_none_collection_with_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['a'], None, no_default=True)


def test_get_in_empty_keys_returns_collection_itself():
    assert get_in([], {'a': 1}) == {'a': 1}


def test_get_in_empty_keys_with_none_collection_returns_none():
    assert get_in([], None) is None


def test_get_in_empty_keys_with_scalar_returns_scalar():
    assert get_in([], 5) == 5


def test_get_in_tuple_collection_with_integer_index():
    assert get_in([1], (10, 20)) == 20


def test_get_in_string_collection_indexing():
    assert get_in([0], 'abc') == 'a'


def test_get_in_accepts_iterator_keys():
    assert get_in(iter(['a']), {'a': 1}) == 1


def test_get_in_intermediate_none_falls_back_to_default():
    assert get_in(['a', 'b'], {'a': None}) is None


def test_get_in_positional_default_and_no_default_flags():
    assert get_in(['missing'], {}, 'd', False) == 'd'
    with pytest.raises(KeyError):
        get_in(['missing'], {}, 'd', True)


def test_get_in_does_not_mutate_collection():
    coll = {'a': {'b': 1}}
    get_in(['a', 'b'], coll)
    assert coll == {'a': {'b': 1}}

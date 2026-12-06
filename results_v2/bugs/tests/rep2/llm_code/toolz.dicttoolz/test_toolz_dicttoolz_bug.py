"""Regression tests for toolz.dicttoolz.

These tests pin the behaviour of the current implementation. Where the code
looks wrong, the test asserts what it does today and a comment says so.

Suspected defects (pinned, not fixed):
  * update_in / assoc_in test the final key with `if k not in d` and then call
    `d[k]` in that branch, so a missing final key raises KeyError and an
    existing key is set to func(default) instead of func(d[k]). The inverted
    condition makes the doctest examples for update_in fail.
  * merge / merge_with treat a single Mapping argument as an iterable of
    mappings, so merge({...}) and merge_with(f, {...}) fail.
"""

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
    _get_factory,
)


class _RecordingDict(dict):
    """dict subclass that counts calls to update()."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update_calls = 0

    def update(self, *args, **kwargs):
        self.update_calls += 1
        super().update(*args, **kwargs)


def _recording_factory(instances):
    def factory():
        inst = _RecordingDict()
        instances.append(inst)
        return inst
    return factory


def _inc(x):
    return x + 1


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_api():
    assert toolz.dicttoolz.__all__ == (
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    )


# ---------------------------------------------------------------------------
# _get_factory (private helper with real logic)
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict():
    assert _get_factory(merge, {}) is dict


def test_get_factory_returns_supplied_factory_and_pops_it():
    kwargs = {'factory': OrderedDict}
    assert _get_factory(merge, kwargs) is OrderedDict
    assert kwargs == {}


def test_get_factory_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"^merge\(\) got an unexpected keyword argument 'bad'$"):
        _get_factory(merge, {'bad': 1})


def test_get_factory_reports_last_unexpected_kwarg():
    # popitem() removes the most recently inserted item.
    with pytest.raises(TypeError,
                       match=r"unexpected keyword argument 'second'$"):
        _get_factory(merge, {'first': 1, 'second': 2})


def test_get_factory_uses_function_name_in_message():
    def custom():
        pass
    with pytest.raises(TypeError, match=r"^custom\(\) got an unexpected"):
        _get_factory(custom, {'x': 1})


def test_get_factory_factory_plus_unexpected_kwarg_raises():
    with pytest.raises(TypeError, match="'extra'"):
        _get_factory(merge, {'factory': list, 'extra': 1})


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_wins_on_conflict():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_wins():
    assert merge({'a': 1}, {'a': 2}, {'a': 3}) == {'a': 3}


def test_merge_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        merge()


def test_merge_empty_dicts_returns_empty_dict():
    result = merge({}, {})
    assert result == {}
    assert type(result) is dict


def test_merge_single_list_of_dicts_combines_them():
    assert merge([{'a': 1}, {'b': 2}]) == {'a': 1, 'b': 2}


def test_merge_single_tuple_of_dicts_combines_them():
    assert merge(({'a': 1}, {'a': 9})) == {'a': 9}


def test_merge_single_empty_list_returns_empty_dict():
    assert merge([]) == {}


def test_merge_single_mapping_argument_raises_type_error():
    # A single Mapping is iterated as if it were a sequence of dicts; the
    # first key (int 1) is then passed to update().
    with pytest.raises(TypeError):
        merge({1: 2})


def test_merge_first_non_mapping_ignores_remaining_arguments():
    # dicts[0] is a list, so dicts is reassigned to that list and the
    # second argument is silently dropped.
    assert merge([{1: 1}], {2: 2}) == {1: 1}


def test_merge_factory_keyword_builds_result_type():
    result = merge({'a': 1}, {'b': 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert list(result) == ['a', 'b']


def test_merge_factory_keyword_with_single_list_argument():
    result = merge([{'a': 1}], factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


def test_merge_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"merge\(\) got an unexpected keyword argument 'bogus'"):
        merge({}, {}, bogus=1)


def test_merge_does_not_mutate_inputs():
    a = {1: 1}
    b = {2: 2}
    merge(a, b)
    assert a == {1: 1}
    assert b == {2: 2}


def test_merge_returns_new_object():
    a = {1: 1}
    result = merge(a, {})
    assert result is not a
    assert result == {1: 1}


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sum_combines_values():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_single_occurrence_gets_singleton_list():
    # len(['xyz']) == 1 and len(['q']) == 1
    assert merge_with(len, {'a': 'xyz'}, {'b': 'q'}) == {'a': 1, 'b': 1}


def test_merge_with_func_receives_all_values_in_order():
    assert merge_with(list, {'a': 1}, {'a': 2}, {'a': 3}) == {'a': [1, 2, 3]}


def test_merge_with_func_receives_a_list_instance():
    seen = []

    def record(values):
        seen.append(type(values))
        return len(values)

    merge_with(record, {'a': 1}, {'a': 2})
    assert seen == [list]


def test_merge_with_result_key_order_is_first_seen():
    result = merge_with(lambda v: v,
                        {'b': 1, 'a': 2},
                        {'c': 3, 'a': 4})
    assert result == {'b': [1], 'a': [2, 4], 'c': [3]}
    assert list(result) == ['b', 'a', 'c']


def test_merge_with_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        merge_with(sum)


def test_merge_with_single_empty_list_returns_empty_dict():
    assert merge_with(sum, []) == {}


def test_merge_with_empty_mappings_returns_empty_dict():
    assert merge_with(sum, {}, {}) == {}


def test_merge_with_single_list_of_dicts_combines_them():
    assert merge_with(sum, [{'a': 1}, {'a': 2}]) == {'a': 3}


def test_merge_with_single_mapping_raises_attribute_error():
    # The single Mapping is iterated as keys; 'a'.items() fails.
    with pytest.raises(AttributeError):
        merge_with(sum, {'a': 1})


def test_merge_with_first_non_mapping_ignores_remaining_arguments():
    assert merge_with(sum, [{'a': 1}], {'a': 2}) == {'a': 1}


def test_merge_with_factory_keyword_builds_result_type():
    result = merge_with(sum, {'a': 1}, {'a': 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 3}


def test_merge_with_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"merge_with\(\) got an unexpected keyword argument 'nope'"):
        merge_with(sum, {}, nope=1)


def test_merge_with_exception_from_func_propagates():
    def boom(values):
        raise ValueError('boom')

    with pytest.raises(ValueError, match='boom'):
        merge_with(boom, {'a': 1})


def test_merge_with_does_not_mutate_inputs():
    a = {'k': 1}
    b = {'k': 2}
    merge_with(sum, a, b)
    assert a == {'k': 1}
    assert b == {'k': 2}


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_each_value():
    assert valmap(lambda x: x * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_preserves_key_order():
    assert list(valmap(str, {'b': 1, 'a': 2})) == ['b', 'a']


def test_valmap_empty_dict_returns_empty_dict():
    assert valmap(str, {}) == {}


def test_valmap_calls_func_once_per_value_in_order():
    calls = []

    def record(x):
        calls.append(x)
        return x

    valmap(record, {'a': 1, 'b': 2})
    assert calls == [1, 2]


def test_valmap_none_results_are_kept():
    assert valmap(lambda x: None, {'a': 1}) == {'a': None}


def test_valmap_factory_builds_result_type():
    result = valmap(lambda x: x, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)


def test_valmap_non_mapping_raises_attribute_error():
    with pytest.raises(AttributeError):
        valmap(str, [1])


def test_valmap_func_exception_propagates():
    with pytest.raises(ZeroDivisionError):
        valmap(lambda x: 1 / x, {'a': 0})


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(lambda x: x + 1, d)
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_keys():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_values_are_kept_by_identity():
    obj = object()
    result = keymap(str.upper, {'a': obj})
    assert result['A'] is obj


def test_keymap_colliding_keys_last_wins():
    assert keymap(lambda k: 'x', {'a': 1, 'b': 2}) == {'x': 2}


def test_keymap_empty_dict_returns_empty_dict():
    assert keymap(str.upper, {}) == {}


def test_keymap_preserves_key_order():
    assert list(keymap(str, {2: 'a', 1: 'b'})) == ['2', '1']


def test_keymap_factory_builds_result_type():
    result = keymap(str.upper, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)


def test_keymap_func_type_error_propagates():
    # str.upper applied to an int key raises TypeError.
    with pytest.raises(TypeError):
        keymap(str.upper, {1: 'a'})


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'Alice': 10, 'Bob': 20})
    assert result == {10: 'Alice', 20: 'Bob'}


def test_itemmap_func_receives_key_value_tuples():
    seen = []

    def record(item):
        seen.append(item)
        return item

    itemmap(record, {'a': 1})
    assert seen == [('a', 1)]
    assert type(seen[0]) is tuple


def test_itemmap_can_change_key_and_value():
    result = itemmap(lambda kv: (kv[0].upper(), kv[1] * 10), {'a': 1})
    assert result == {'A': 10}


def test_itemmap_empty_dict_returns_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_factory_builds_result_type():
    result = itemmap(lambda kv: kv, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)


def test_itemmap_non_pair_result_raises_value_error():
    # Returning a bare key gives a 1-element sequence for dict.update.
    with pytest.raises(ValueError):
        itemmap(lambda kv: kv[0], {'a': 1})


def test_itemmap_triple_result_raises_value_error():
    with pytest.raises(ValueError):
        itemmap(lambda kv: (1, 2, 3), {'a': 1})


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_matching_values():
    assert valfilter(lambda x: x % 2 == 0,
                     {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_no_matches_returns_empty_dict():
    assert valfilter(lambda x: False, {'a': 1}) == {}


def test_valfilter_all_matches_returns_copy():
    d = {'a': 1, 'b': 2}
    result = valfilter(lambda x: True, d)
    assert result == d
    assert result is not d


def test_valfilter_preserves_key_order():
    assert list(valfilter(lambda x: True, {'b': 1, 'a': 2})) == ['b', 'a']


def test_valfilter_empty_dict_returns_empty_dict():
    assert valfilter(lambda x: True, {}) == {}


def test_valfilter_predicate_receives_values_only():
    seen = []

    def record(v):
        seen.append(v)
        return True

    valfilter(record, {'k': 'v'})
    assert seen == ['v']


def test_valfilter_uses_truthiness_of_predicate_result():
    assert valfilter(lambda x: x, {'a': 0, 'b': 'x', 'c': []}) == {'b': 'x'}


def test_valfilter_factory_builds_result_type():
    result = valfilter(lambda x: True, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)


def test_valfilter_predicate_exception_propagates():
    with pytest.raises(ZeroDivisionError):
        valfilter(lambda x: 1 / x, {'a': 0})


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_matching_keys():
    assert keyfilter(lambda k: k % 2 == 0,
                     {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_only():
    seen = []

    def record(k):
        seen.append(k)
        return True

    keyfilter(record, {'k': 'v'})
    assert seen == ['k']


def test_keyfilter_no_matches_returns_empty_dict():
    assert keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_empty_dict_returns_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_factory_builds_result_type():
    result = keyfilter(lambda k: True, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_filters_on_key_and_value():
    def is_valid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(is_valid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []

    def record(item):
        seen.append(item)
        return False

    itemfilter(record, {'a': 1})
    assert seen == [('a', 1)]


def test_itemfilter_no_matches_returns_empty_dict():
    assert itemfilter(lambda item: False, {'a': 1}) == {}


def test_itemfilter_empty_dict_returns_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_builds_result_type():
    result = itemfilter(lambda item: True, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_replaces_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_mutate_original():
    d = {'x': 1}
    assoc(d, 'x', 2)
    assert d == {'x': 1}


def test_assoc_returns_new_object():
    d = {'x': 1}
    result = assoc(d, 'x', 1)
    assert result is not d
    assert result == {'x': 1}


def test_assoc_empty_dict_adds_key():
    assert assoc({}, 'a', 1) == {'a': 1}


def test_assoc_stores_value_by_identity():
    v = []
    result = assoc({}, 'a', v)
    assert result['a'] is v


def test_assoc_none_value_is_stored():
    result = assoc({}, 'a', None)
    assert 'a' in result
    assert result['a'] is None


def test_assoc_factory_builds_result_type():
    result = assoc({'x': 1}, 'y', 2, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'x': 1, 'y': 2}


def test_assoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        assoc({}, [1], 2)


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_all_keys_when_all_listed():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_missing_key_is_ignored():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_copy():
    d = {'a': 1}
    result = dissoc(d)
    assert result == {'a': 1}
    assert result is not d


def test_dissoc_empty_dict_no_keys_returns_empty_dict():
    assert dissoc({}) == {}


def test_dissoc_empty_dict_with_key_returns_empty_dict():
    assert dissoc({}, 'a') == {}


def test_dissoc_does_not_mutate_original():
    d = {'x': 1, 'y': 2}
    dissoc(d, 'y')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_duplicate_keys_are_handled():
    assert dissoc({'x': 1, 'y': 2, 'z': 3}, 'x', 'x') == {'y': 2, 'z': 3}


def test_dissoc_small_removal_uses_update_then_deletes():
    # 1 < 2 * 0.6 is False for len 2? 1 < 1.2 is True -> branch one.
    instances = []
    result = dissoc({'x': 1, 'y': 2}, 'y',
                    factory=_recording_factory(instances))
    assert result == {'x': 1}
    assert len(instances) == 1
    assert instances[0].update_calls == 1


def test_dissoc_large_removal_builds_from_remaining_keys():
    # 2 < 1.2 is False -> branch two, no update() call.
    instances = []
    result = dissoc({'x': 1, 'y': 2}, 'x', 'y',
                    factory=_recording_factory(instances))
    assert result == {}
    assert instances[0].update_calls == 0


def test_dissoc_threshold_exact_equality_uses_branch_two():
    # len(d) * .6 == 3.0 and 3 < 3.0 is False.
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    instances = []
    result = dissoc(d, 'a', 'b', 'c', factory=_recording_factory(instances))
    assert result == {'d': 4, 'e': 5}
    assert instances[0].update_calls == 0


def test_dissoc_just_below_threshold_uses_branch_one():
    # 2 < 3.0 is True.
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
    instances = []
    result = dissoc(d, 'a', 'b', factory=_recording_factory(instances))
    assert result == {'c': 3, 'd': 4, 'e': 5}
    assert instances[0].update_calls == 1


def test_dissoc_ten_items_threshold_boundaries():
    d = {i: i for i in range(10)}  # 10 * .6 == 6.0

    instances = []
    result = dissoc(d, *range(5), factory=_recording_factory(instances))
    assert result == {5: 5, 6: 6, 7: 7, 8: 8, 9: 9}
    assert instances[0].update_calls == 1  # 5 < 6.0

    instances = []
    result = dissoc(d, *range(6), factory=_recording_factory(instances))
    assert result == {6: 6, 7: 7, 8: 8, 9: 9}
    assert instances[0].update_calls == 0  # 6 < 6.0 is False


def test_dissoc_branch_one_preserves_original_order():
    result = dissoc({'b': 1, 'a': 2, 'c': 3}, 'a')
    assert list(result) == ['b', 'c']


def test_dissoc_factory_branch_one_builds_result_type():
    result = dissoc({'a': 1, 'b': 2}, 'a', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'b': 2}


def test_dissoc_factory_branch_two_builds_result_type():
    result = dissoc({'x': 1}, 'y', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'x': 1}


def test_dissoc_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"dissoc\(\) got an unexpected keyword argument 'bogus'"):
        dissoc({}, 'a', bogus=1)


def test_dissoc_unhashable_key_in_branch_two_raises_type_error():
    # 1 < 0.6 is False -> branch two, set.difference_update hashes the list.
    with pytest.raises(TypeError):
        dissoc({'a': 1}, ['x'])


# ---------------------------------------------------------------------------
# update_in
# NOTE: current code tests `if k not in d` and then reads d[k]; see module
# docstring. The assertions below reflect that behaviour.
# ---------------------------------------------------------------------------

def test_update_in_existing_single_key_applies_func_to_default():
    # Current behaviour: func(default) is written, not func(old value).
    assert update_in({'a': 0}, ['a'], _inc, 5) == {'a': 6}


def test_update_in_existing_single_key_default_none_raises_type_error():
    # func(None) with _inc -> None + 1
    with pytest.raises(TypeError):
        update_in({'a': 0}, ['a'], _inc)


def test_update_in_existing_single_key_with_falsy_default():
    assert update_in({'a': 1}, ['a'], lambda x: x, 0) == {'a': 0}


def test_update_in_existing_single_key_with_string_default():
    assert update_in({'a': 10}, ['a'], lambda x: x, 'D') == {'a': 'D'}


def test_update_in_nested_existing_key_applies_func_to_default():
    result = update_in({'a': {'b': 1}}, ['a', 'b'], lambda x: x * 10, 5)
    assert result == {'a': {'b': 50}}


def test_update_in_three_levels_existing_keys():
    result = update_in({'a': {'b': {'c': 1}}}, ['a', 'b', 'c'], _inc, 1)
    assert result == {'a': {'b': {'c': 2}}}


def test_update_in_does_not_mutate_original():
    d = {'a': {'b': 1}}
    update_in(d, ['a', 'b'], lambda x: x, 5)
    assert d == {'a': {'b': 1}}


def test_update_in_accepts_tuple_keys():
    result = update_in({'a': {'b': 1}}, ('a', 'b'), lambda x: x, 5)
    assert result == {'a': {'b': 5}}


def test_update_in_factory_builds_top_and_nested_types():
    result = update_in({'a': {'b': 1}}, ['a', 'b'], lambda x: x, 9,
                       factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 9}}


def test_update_in_missing_final_key_raises_key_error():
    with pytest.raises(KeyError):
        update_in({}, ['a'], _inc, 5)


def test_update_in_missing_intermediate_key_raises_key_error():
    with pytest.raises(KeyError):
        update_in({}, ['a', 'b'], _inc, 5)


def test_update_in_intermediate_value_not_mapping_raises_type_error():
    # dtemp.update(5) fails.
    with pytest.raises(TypeError):
        update_in({'a': 5}, ['a', 'b'], _inc, 1)


def test_update_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        update_in({'a': 1}, [], _inc)


# ---------------------------------------------------------------------------
# assoc_in
# Built on update_in, so it inherits the same key-presence behaviour.
# ---------------------------------------------------------------------------

def test_assoc_in_existing_top_level_key_replaces_value():
    assert assoc_in({'x': 1}, ['x'], 2) == {'x': 2}


def test_assoc_in_existing_nested_key_keeps_siblings():
    d = {'order': {'items': ['A'], 'costs': [1]}}
    result = assoc_in(d, ['order', 'costs'], [2])
    assert result == {'order': {'items': ['A'], 'costs': [2]}}


def test_assoc_in_does_not_mutate_original():
    d = {'a': {'b': 0}}
    assoc_in(d, ['a', 'b'], 1)
    assert d == {'a': {'b': 0}}


def test_assoc_in_stores_value_by_identity():
    v = object()
    result = assoc_in({'a': {'b': 0}}, ['a', 'b'], v)
    assert result['a']['b'] is v


def test_assoc_in_none_value_on_existing_key():
    assert assoc_in({'a': 1}, ['a'], None) == {'a': None}


def test_assoc_in_missing_top_level_key_raises_key_error():
    with pytest.raises(KeyError):
        assoc_in({'x': 1}, ['y'], 2)


def test_assoc_in_missing_nested_key_raises_key_error():
    with pytest.raises(KeyError):
        assoc_in({'a': {}}, ['a', 'b'], 1)


def test_assoc_in_missing_intermediate_key_raises_key_error():
    with pytest.raises(KeyError):
        assoc_in({}, ['a', 'b'], 1)


def test_assoc_in_factory_builds_nested_type():
    result = assoc_in({'a': {'b': 0}}, ['a', 'b'], 1, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 1}}


def test_assoc_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        assoc_in({'a': 1}, [], 2)


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

_TRANSACTION = {
    'name': 'Alice',
    'purchase': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
    'credit card': '5555-1234-1234-1234',
}


def test_get_in_nested_dict_and_list_path():
    assert get_in(['purchase', 'items', 0], _TRANSACTION) == 'Apple'


def test_get_in_top_level_key():
    assert get_in(['name'], _TRANSACTION) == 'Alice'


def test_get_in_missing_key_returns_none_by_default():
    assert get_in(['purchase', 'total'], _TRANSACTION) is None


def test_get_in_missing_key_returns_supplied_default():
    assert get_in(['purchase', 'total'], _TRANSACTION, 0) == 0


def test_get_in_string_index_on_list_returns_default():
    assert get_in(['purchase', 'items', 'apple'], _TRANSACTION) is None


def test_get_in_out_of_range_index_returns_default():
    assert get_in(['purchase', 'items', 10], _TRANSACTION) is None


def test_get_in_missing_key_no_default_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['missing'], {}, no_default=True)
    assert excinfo.value.args == ('missing',)


def test_get_in_out_of_range_index_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([5], [1, 2], no_default=True)


def test_get_in_type_error_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['a', 'b'], {'a': 5}, no_default=True)


def test_get_in_type_error_returns_default():
    # int is not subscriptable -> TypeError caught.
    assert get_in(['a', 'b'], {'a': 5}) is None


def test_get_in_empty_keys_returns_collection_itself():
    d = {'a': 1}
    assert get_in([], d) is d


def test_get_in_empty_keys_on_scalar_returns_scalar():
    assert get_in([], 5) == 5


def test_get_in_none_collection_returns_default():
    assert get_in(['a'], None, 'd') == 'd'


def test_get_in_none_collection_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['a'], None, no_default=True)


def test_get_in_falsy_stored_value_is_returned_not_default():
    assert get_in(['a'], {'a': 0}, default=9) == 0


def test_get_in_none_stored_value_is_returned_not_default():
    assert get_in(['a'], {'a': None}, default=9) is None


def test_get_in_found_value_with_no_default_flag_returns_value():
    assert get_in(['a'], {'a': 1}, no_default=True) == 1


def test_get_in_explicit_no_default_false_returns_default():
    assert get_in(['x'], {}, 'd', no_default=False) == 'd'


def test_get_in_default_object_returned_by_identity():
    marker = []
    assert get_in(['x'], {}, default=marker) is marker


def test_get_in_negative_index_on_list():
    assert get_in([-1], [1, 2]) == 2


def test_get_in_tuple_keys_accepted():
    assert get_in(('a', 'b'), {'a': {'b': 1}}) == 1


def test_get_in_string_collection_by_integer_index():
    assert get_in([0], 'ab') == 'a'


def test_get_in_string_collection_by_string_index_returns_default():
    assert get_in(['x'], 'ab') is None


def test_get_in_empty_list_index_returns_default():
    assert get_in([0], [], default='d') == 'd'


def test_get_in_unrelated_exception_propagates():
    class Exploding:
        def __getitem__(self, key):
            raise RuntimeError('nope')

    with pytest.raises(RuntimeError, match='nope'):
        get_in(['x'], Exploding())

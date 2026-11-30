import collections
from collections import ChainMap, OrderedDict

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


class RecordingDict(dict):
    """dict subclass that counts calls to update() so branch choice is observable."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update_calls = 0

    def update(self, *args, **kwargs):
        self.update_calls += 1
        super().update(*args, **kwargs)


def inc(x):
    return x + 1


def iseven(x):
    return x % 2 == 0


@pytest.fixture
def transaction():
    return {
        'name': 'Alice',
        'purchase': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
        'credit card': '5555-1234-1234-1234',
    }


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_exact_public_names():
    assert set(toolz.dicttoolz.__all__) == {
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    }


def test_module_all_names_are_attributes():
    for name in toolz.dicttoolz.__all__:
        assert hasattr(toolz.dicttoolz, name)


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict():
    assert _get_factory(merge, {}) is dict


def test_get_factory_returns_supplied_factory():
    assert _get_factory(merge, {'factory': OrderedDict}) is OrderedDict


def test_get_factory_pops_factory_key_from_kwargs():
    kwargs = {'factory': OrderedDict}
    _get_factory(merge, kwargs)
    assert kwargs == {}


def test_get_factory_rejects_unknown_keyword():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge, {'bogus': 1})
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_get_factory_reports_last_unknown_keyword_when_several_given():
    kwargs = {'first': 1, 'second': 2}
    with pytest.raises(TypeError) as excinfo:
        _get_factory(dissoc, kwargs)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'second'"


def test_get_factory_rejects_unknown_keyword_alongside_factory():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge_with, {'factory': dict, 'bogus': 1})
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_wins_on_conflict():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_wins():
    assert merge({'a': 1}, {'a': 2}, {'a': 3, 'b': 4}) == {'a': 3, 'b': 4}


def test_merge_no_arguments_returns_plain_empty_dict():
    result = merge()
    assert result == {}
    assert type(result) is dict


def test_merge_single_dict_returns_new_equal_dict():
    original = {'a': 1}
    result = merge(original)
    assert result == {'a': 1}
    assert result is not original


def test_merge_single_list_of_dicts_is_unpacked():
    assert merge([{'a': 1}, {'b': 2}]) == {'a': 1, 'b': 2}


def test_merge_single_tuple_of_dicts_is_unpacked_with_precedence():
    assert merge(({'a': 1}, {'a': 2})) == {'a': 2}


def test_merge_single_iterator_of_dicts_is_unpacked():
    assert merge(iter([{'a': 1}, {'b': 2}])) == {'a': 1, 'b': 2}


def test_merge_single_empty_list_returns_empty_dict():
    assert merge([]) == {}


def test_merge_single_non_iterable_argument_raises_type_error():
    with pytest.raises(TypeError):
        merge(5)


def test_merge_single_chainmap_mapping_is_merged_as_mapping():
    assert merge(ChainMap({'a': 1}, {'b': 2})) == {'a': 1, 'b': 2}


def test_merge_accepts_pair_iterables_as_later_arguments():
    assert merge({'a': 1}, [('b', 2)]) == {'a': 1, 'b': 2}


def test_merge_factory_keyword_builds_factory_instance():
    result = merge({'a': 1}, {'b': 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert list(result.items()) == [('a', 1), ('b', 2)]


def test_merge_factory_with_no_dicts_returns_factory_instance():
    result = merge(factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert len(result) == 0


def test_merge_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge({'a': 1}, bogus=1)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_merge_unexpected_keywords_reports_last_one():
    with pytest.raises(TypeError) as excinfo:
        merge({}, x=1, y=2)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'y'"


def test_merge_does_not_mutate_inputs():
    a = {'x': 1}
    b = {'x': 2}
    merge(a, b)
    assert a == {'x': 1}
    assert b == {'x': 2}


def test_merge_is_shallow_for_nested_values():
    a = {'k': {'x': 1}}
    b = {'k': {'y': 2}}
    result = merge(a, b)
    assert result == {'k': {'y': 2}}
    assert result['k'] is b['k']


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values_by_key():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_grouped_values_to_func_in_order():
    calls = []

    def record(values):
        calls.append(list(values))
        return len(values)

    result = merge_with(record, {'a': 1}, {'a': 2}, {'b': 3})
    assert calls == [[1, 2], [3]]
    assert result == {'a': 2, 'b': 1}


def test_merge_with_passes_list_even_for_single_occurrence():
    assert merge_with(lambda vs: vs, {'a': 1}) == {'a': [1]}


def test_merge_with_func_receives_a_list_type():
    assert merge_with(lambda vs: type(vs).__name__, {'a': 1}, {'a': 2}) == {'a': 'list'}


def test_merge_with_single_list_argument_is_unpacked():
    assert merge_with(sum, [{'a': 1}, {'a': 2}]) == {'a': 3}


def test_merge_with_single_mapping_argument_is_not_unpacked():
    # the single mapping's value is a list of length 2, grouped into one list of length 1
    assert merge_with(len, {'a': [1, 2]}) == {'a': 1}


def test_merge_with_no_dicts_returns_empty_dict():
    assert merge_with(sum) == {}


def test_merge_with_keys_keep_first_seen_order():
    result = merge_with(sum, {'b': 1}, {'a': 2}, {'b': 3})
    assert result == {'b': 4, 'a': 2}
    assert list(result) == ['b', 'a']


def test_merge_with_factory_keyword_builds_factory_instance():
    result = merge_with(sum, {'a': 1}, {'a': 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 3}


def test_merge_with_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge_with(sum, {}, bad=1)
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'bad'"


def test_merge_with_does_not_mutate_inputs():
    a = {'a': [1]}
    b = {'a': 2}
    merge_with(lambda vs: vs, a, b)
    assert a == {'a': [1]}
    assert b == {'a': 2}


def test_merge_with_propagates_func_exception():
    with pytest.raises(ZeroDivisionError):
        merge_with(lambda vs: 1 / 0, {'a': 1})


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_function_to_each_value():
    assert valmap(lambda x: x * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_preserves_keys():
    assert valmap(str, {1: 10, 2: 20}) == {1: '10', 2: '20'}


def test_valmap_empty_dict_returns_empty_dict():
    result = valmap(str, {})
    assert result == {}
    assert type(result) is dict


def test_valmap_does_not_call_func_on_empty_input():
    calls = []
    valmap(lambda x: calls.append(x), {})
    assert calls == []


def test_valmap_factory_builds_factory_instance():
    result = valmap(str, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': '1'}


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(lambda x: x + 1, d)
    assert d == {'a': 1}


def test_valmap_propagates_func_exception():
    with pytest.raises(ZeroDivisionError):
        valmap(lambda x: 1 / x, {'a': 0})


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_function_to_each_key():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_keeps_values_unchanged():
    assert keymap(lambda k: k + 1, {1: 'a', 2: [9]}) == {2: 'a', 3: [9]}


def test_keymap_key_collision_later_value_wins():
    assert keymap(lambda k: 'same', {'a': 1, 'b': 2}) == {'same': 2}


def test_keymap_empty_dict_returns_empty_dict():
    assert keymap(str.upper, {}) == {}


def test_keymap_factory_builds_factory_instance():
    result = keymap(str.upper, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'A': 1}


def test_keymap_does_not_mutate_input():
    d = {'a': 1}
    keymap(str.upper, d)
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'Alice': 10, 'Bob': 20})
    assert result == {10: 'Alice', 20: 'Bob'}


def test_itemmap_can_change_key_and_value_together():
    assert itemmap(lambda kv: (kv[0].lower(), kv[1] * 2), {'A': 1}) == {'a': 2}


def test_itemmap_empty_dict_returns_empty_dict():
    result = itemmap(lambda kv: kv, {})
    assert result == {}
    assert type(result) is dict


def test_itemmap_func_returning_three_items_raises_value_error():
    with pytest.raises(ValueError):
        itemmap(lambda kv: (kv[0], kv[1], 0), {'a': 1})


def test_itemmap_func_returning_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        itemmap(lambda kv: 5, {'a': 1})


def test_itemmap_factory_builds_factory_instance():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 'a'}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_matches():
    assert valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_no_matches_returns_empty_dict():
    assert valfilter(lambda v: False, {'a': 1}) == {}


def test_valfilter_all_matching_returns_new_equal_dict():
    d = {'a': 1, 'b': 2}
    result = valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_uses_truthiness_of_predicate_result():
    assert valfilter(bool, {'a': 0, 'b': 1, 'c': ''}) == {'b': 1}


def test_valfilter_empty_input_returns_empty_dict():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_predicate_receives_values_in_order():
    seen = []
    valfilter(lambda v: seen.append(v) or True, {'a': 1, 'b': 2})
    assert seen == [1, 2]


def test_valfilter_factory_builds_factory_instance():
    result = valfilter(iseven, {'a': 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 2}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_matches():
    assert keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_in_order():
    seen = []
    result = keyfilter(lambda k: seen.append(k) or False, {'a': 1, 'b': 2})
    assert result == {}
    assert seen == ['a', 'b']


def test_keyfilter_with_string_keys():
    assert keyfilter(lambda k: k.startswith('x'), {'xa': 1, 'yb': 2}) == {'xa': 1}


def test_keyfilter_factory_builds_factory_instance():
    result = keyfilter(lambda k: True, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_doctest_example_keeps_only_valid_pairs():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []
    itemfilter(lambda item: seen.append(item) or True, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_keeps_pair_only_when_predicate_true():
    assert itemfilter(lambda item: item[0] == 'a', {'a': 1, 'b': 2}) == {'a': 1}


def test_itemfilter_empty_input_returns_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_builds_factory_instance():
    result = itemfilter(lambda item: True, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_sets_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_overwrites_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_does_not_mutate_input():
    d = {'x': 1}
    assoc(d, 'x', 2)
    assert d == {'x': 1}


def test_assoc_returns_new_object():
    d = {'x': 1}
    assert assoc(d, 'x', 1) is not d


def test_assoc_into_empty_dict():
    assert assoc({}, 'k', 'v') == {'k': 'v'}


def test_assoc_stores_none_value_as_present_key():
    result = assoc({}, 'k', None)
    assert 'k' in result
    assert result['k'] is None


def test_assoc_with_tuple_key():
    assert assoc({}, (1, 2), 'v') == {(1, 2): 'v'}


def test_assoc_factory_builds_ordered_result():
    result = assoc({'x': 1}, 'y', 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert list(result.keys()) == ['x', 'y']


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removing_all_keys_gives_empty_dict():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_missing_key_is_ignored():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_missing_key_in_rebuild_path_is_ignored():
    assert dissoc({'x': 1, 'y': 2}, 'x', 'z') == {'y': 2}


def test_dissoc_no_keys_returns_new_equal_dict():
    d = {'x': 1}
    result = dissoc(d)
    assert result == {'x': 1}
    assert result is not d


def test_dissoc_empty_dict_returns_empty_dict():
    assert dissoc({}, 'a') == {}


def test_dissoc_duplicate_keys_are_harmless():
    assert dissoc({'x': 1, 'y': 2}, 'x', 'x') == {'y': 2}


def test_dissoc_does_not_mutate_input_update_path():
    d = {'x': 1, 'y': 2}
    dissoc(d, 'x')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_does_not_mutate_input_rebuild_path():
    d = {'x': 1, 'y': 2}
    dissoc(d, 'x', 'y')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_update_path_used_when_few_keys_removed():
    d = {i: i for i in range(10)}
    result = dissoc(d, 5, factory=RecordingDict)
    assert isinstance(result, RecordingDict)
    assert result.update_calls == 1
    assert result == {i: i for i in range(10) if i != 5}


def test_dissoc_rebuild_path_used_at_threshold_six_of_ten():
    d = {i: i for i in range(10)}
    result = dissoc(d, 0, 1, 2, 3, 4, 5, factory=RecordingDict)
    assert result.update_calls == 0
    assert result == {6: 6, 7: 7, 8: 8, 9: 9}


def test_dissoc_update_path_just_below_threshold_five_of_ten():
    d = {i: i for i in range(10)}
    result = dissoc(d, 0, 1, 2, 3, 4, factory=RecordingDict)
    assert result.update_calls == 1
    assert result == {5: 5, 6: 6, 7: 7, 8: 8, 9: 9}


def test_dissoc_boundary_five_items_two_keys_uses_update_path():
    d = {i: i for i in range(5)}
    result = dissoc(d, 0, 1, factory=RecordingDict)
    assert result.update_calls == 1
    assert result == {2: 2, 3: 3, 4: 4}


def test_dissoc_boundary_five_items_three_keys_uses_rebuild_path():
    d = {i: i for i in range(5)}
    result = dissoc(d, 0, 1, 2, factory=RecordingDict)
    assert result.update_calls == 0
    assert result == {3: 3, 4: 4}


def test_dissoc_no_keys_on_nonempty_dict_uses_update_path():
    result = dissoc({'a': 1}, factory=RecordingDict)
    assert result.update_calls == 1
    assert result == {'a': 1}


def test_dissoc_no_keys_on_empty_dict_uses_rebuild_path():
    result = dissoc({}, factory=RecordingDict)
    assert result.update_calls == 0
    assert result == {}


def test_dissoc_factory_builds_factory_instance():
    result = dissoc({'x': 1, 'y': 2}, 'y', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert list(result.keys()) == ['x']


def test_dissoc_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        dissoc({'x': 1}, 'x', bogus=1)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'bogus'"


def test_dissoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        dissoc({'x': 1}, ['x'])


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_sets_new_top_level_key():
    assert assoc_in({'a': 1}, ['b'], 2) == {'a': 1, 'b': 2}


def test_assoc_in_replaces_existing_top_level_value():
    assert assoc_in({'a': 1}, ['a'], 9) == {'a': 9}


def test_assoc_in_creates_missing_nested_dicts():
    assert assoc_in({}, ['a', 'b', 'c'], 1) == {'a': {'b': {'c': 1}}}


def test_assoc_in_replaces_nested_value_keeping_siblings():
    assert assoc_in({'a': {'b': 1, 'z': 0}}, ['a', 'b'], 2) == {'a': {'b': 2, 'z': 0}}


def test_assoc_in_does_not_mutate_input():
    d = {'a': {'b': 1}}
    assoc_in(d, ['a', 'b'], 2)
    assert d == {'a': {'b': 1}}


def test_assoc_in_nested_level_is_new_object():
    d = {'a': {'b': 1}}
    result = assoc_in(d, ['a', 'b'], 2)
    assert result['a'] is not d['a']


def test_assoc_in_doctest_example_replaces_costs_list():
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


def test_assoc_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        assoc_in({}, [], 1)


def test_assoc_in_factory_used_for_created_levels():
    result = assoc_in({}, ['a', 'b'], 1, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 1}}


def test_assoc_in_none_value_is_stored():
    assert assoc_in({}, ['a'], None) == {'a': None}


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_applies_func_to_top_level_value():
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_applies_func_to_nested_value():
    assert update_in({'a': {'b': 1}}, ['a', 'b'], inc) == {'a': {'b': 2}}


def test_update_in_applies_func_three_levels_deep():
    assert update_in({'a': {'b': {'c': 1}}}, ['a', 'b', 'c'], inc) == {'a': {'b': {'c': 2}}}


def test_update_in_accepts_tuple_keys():
    assert update_in({'a': 0}, ('a',), inc) == {'a': 1}


def test_update_in_does_not_mutate_input_at_any_depth():
    d = {'a': {'b': 1}}
    update_in(d, ['a', 'b'], inc)
    assert d == {'a': {'b': 1}}


def test_update_in_nested_container_on_path_is_new_object():
    d = {'a': {'b': 1}}
    result = update_in(d, ['a', 'b'], inc)
    assert result['a'] is not d['a']


def test_update_in_untouched_branches_are_shared():
    d = {'a': {'b': 1}, 'c': {'d': 2}}
    result = update_in(d, ['a', 'b'], inc)
    assert result == {'a': {'b': 2}, 'c': {'d': 2}}
    assert result['c'] is d['c']


def test_update_in_missing_top_level_key_uses_default():
    assert update_in({}, ['a'], inc, 10) == {'a': 11}


def test_update_in_missing_key_with_default_none_passes_none_to_func():
    assert update_in({}, ['a'], lambda x: ('got', x)) == {'a': ('got', None)}


def test_update_in_creates_missing_intermediate_levels_doctest():
    assert update_in({}, [1, 2, 3], str, default='bar') == {1: {2: {3: 'bar'}}}


def test_update_in_missing_intermediate_keeps_existing_siblings_doctest():
    assert update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {1: 'foo', 2: {3: {4: 1}}}


def test_update_in_existing_intermediate_missing_leaf_uses_default():
    assert update_in({'a': {}}, ['a', 'b'], inc, 0) == {'a': {'b': 1}}


def test_update_in_missing_branch_beside_existing_key():
    assert update_in({'a': {'x': 5}}, ['z', 'y'], inc, 0) == {'a': {'x': 5}, 'z': {'y': 1}}


def test_update_in_single_key_missing_uses_default():
    assert update_in({'b': 1}, ['a'], inc, 5) == {'b': 1, 'a': 6}


def test_update_in_func_receives_existing_value():
    received = []

    def record(value):
        received.append(value)
        return value

    update_in({'a': [1]}, ['a'], record)
    assert received == [[1]]


def test_update_in_func_receives_default_for_missing_path():
    received = []

    def record(value):
        received.append(value)
        return 'done'

    result = update_in({}, ['x', 'y'], record, default=42)
    assert received == [42]
    assert result == {'x': {'y': 'done'}}


def test_update_in_func_can_return_new_container():
    assert update_in({'a': [1]}, ['a'], lambda v: v + [2]) == {'a': [1, 2]}


def test_update_in_factory_used_for_copied_levels():
    result = update_in({'a': {'b': 1}}, ['a', 'b'], inc, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 2}}


def test_update_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        update_in({'a': 1}, [], inc)


def test_update_in_intermediate_int_raises_type_error():
    with pytest.raises(TypeError):
        update_in({'a': 1}, ['a', 'b'], inc)


def test_update_in_intermediate_none_raises_type_error():
    with pytest.raises(TypeError):
        update_in({'a': None}, ['a', 'b'], inc)


def test_update_in_func_exception_propagates():
    with pytest.raises(ZeroDivisionError):
        update_in({'a': 0}, ['a'], lambda x: 1 / x)


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_list_index(transaction):
    assert get_in(['purchase', 'items', 0], transaction) == 'Apple'


def test_get_in_top_level_key(transaction):
    assert get_in(['name'], transaction) == 'Alice'


def test_get_in_float_inside_nested_list(transaction):
    assert get_in(['purchase', 'costs', 1], transaction) == 1.25


def test_get_in_missing_key_returns_default_none(transaction):
    assert get_in(['purchase', 'total'], transaction) is None


def test_get_in_missing_key_returns_custom_default(transaction):
    assert get_in(['purchase', 'total'], transaction, 0) == 0


def test_get_in_string_index_into_list_returns_default(transaction):
    assert get_in(['purchase', 'items', 'apple'], transaction, 'x') == 'x'


def test_get_in_out_of_range_index_returns_default(transaction):
    assert get_in(['purchase', 'items', 10], transaction, 'x') == 'x'


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert get_in([], coll) is coll


def test_get_in_present_none_value_is_returned_not_default():
    assert get_in(['a'], {'a': None}, 'd') is None


def test_get_in_present_falsy_value_is_returned_not_default():
    assert get_in(['a'], {'a': 0}, 'd') == 0


def test_get_in_missing_key_no_default_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_out_of_range_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([5], [1, 2], no_default=True)


def test_get_in_type_error_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['a', 'b'], {'a': 1}, no_default=True)


def test_get_in_intermediate_missing_no_default_raises_key_error():
    with pytest.raises(KeyError):
        get_in(['a', 'b'], {}, no_default=True)


def test_get_in_no_default_takes_precedence_over_default_argument():
    with pytest.raises(KeyError):
        get_in(['y'], {}, 'd', no_default=True)


def test_get_in_present_value_with_no_default_flag_is_returned():
    assert get_in(['a'], {'a': 1}, no_default=True) == 1


def test_get_in_none_collection_returns_default():
    assert get_in(['a'], None) is None
    assert get_in(['a'], None, 'd') == 'd'


def test_get_in_intermediate_missing_returns_default():
    assert get_in(['a', 'b', 'c'], {'a': {}}, 'd') == 'd'


def test_get_in_tuple_keys():
    assert get_in(('a', 'b'), {'a': {'b': 2}}) == 2


def test_get_in_negative_index():
    assert get_in([-1], [1, 2]) == 2


def test_get_in_nested_lists():
    assert get_in([1, 0], [[1], [2]]) == 2


def test_get_in_default_passed_positionally():
    assert get_in(['missing'], {}, 'fallback') == 'fallback'


def test_get_in_propagates_unrelated_exceptions():
    class Boom:
        def __getitem__(self, key):
            raise ValueError('boom')

    with pytest.raises(ValueError):
        get_in(['x'], Boom(), 'd')

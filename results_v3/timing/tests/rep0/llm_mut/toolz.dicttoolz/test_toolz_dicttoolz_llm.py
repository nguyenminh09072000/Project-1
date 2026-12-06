import collections
import types

import pytest

import toolz.dicttoolz

dt = toolz.dicttoolz

OD = collections.OrderedDict


def inc(x):
    return x + 1


def make_five():
    return {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}


def make_transaction():
    return {
        'name': 'Alice',
        'purchase': {'items': ['Apple', 'Orange'], 'costs': [0.5, 1.25]},
    }


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_default_is_dict():
    kwargs = {}
    assert dt._get_factory(dt.merge, kwargs) is dict
    assert kwargs == {}


def test_get_factory_returns_supplied_factory_and_removes_it_from_kwargs():
    kwargs = {'factory': OD}
    assert dt._get_factory(dt.merge, kwargs) is OD
    assert kwargs == {}


def test_get_factory_single_unexpected_kwarg_raises():
    with pytest.raises(TypeError) as excinfo:
        dt._get_factory(dt.merge, {'foo': 1})
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'foo'"


def test_get_factory_reports_last_unexpected_kwarg():
    with pytest.raises(TypeError) as excinfo:
        dt._get_factory(dt.dissoc, {'foo': 1, 'bar': 2})
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'bar'"


def test_get_factory_factory_plus_unexpected_kwarg_raises():
    with pytest.raises(TypeError) as excinfo:
        dt._get_factory(dt.merge_with, {'factory': dict, 'x': 0})
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'x'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_no_arguments_returns_empty_dict():
    result = dt.merge()
    assert result == {}
    assert type(result) is dict


def test_merge_single_mapping_returns_equal_copy():
    src = {'a': 1}
    result = dt.merge(src)
    assert result == {'a': 1}
    assert result is not src


def test_merge_two_dicts_combines_keys():
    assert dt.merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert dt.merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_value_wins():
    assert dt.merge({'a': 1}, {'a': 2}, {'a': 3}) == {'a': 3}


def test_merge_keys_in_first_insertion_order():
    assert list(dt.merge({1: 2, 3: 4}, {3: 3, 4: 4})) == [1, 3, 4]


def test_merge_single_list_of_dicts_is_unpacked():
    assert dt.merge([{'a': 1}, {'b': 2}]) == {'a': 1, 'b': 2}


def test_merge_single_empty_list_returns_empty_dict():
    assert dt.merge([]) == {}


def test_merge_single_generator_of_dicts_is_unpacked():
    assert dt.merge(iter([{'a': 1}, {'a': 2}])) == {'a': 2}


def test_merge_single_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        dt.merge(5)


def test_merge_accepts_non_dict_mapping():
    proxy = types.MappingProxyType({'a': 1})
    assert dt.merge(proxy) == {'a': 1}
    assert dt.merge({'b': 2}, proxy) == {'a': 1, 'b': 2}


def test_merge_factory_keyword_selects_result_type():
    result = dt.merge({'a': 1}, {'b': 2}, factory=OD)
    assert type(result) is OD
    assert result == {'a': 1, 'b': 2}


def test_merge_factory_with_no_dicts_returns_empty_factory_instance():
    result = dt.merge(factory=OD)
    assert type(result) is OD
    assert len(result) == 0


def test_merge_factory_with_single_mapping_is_not_unpacked():
    result = dt.merge({'a': 1}, factory=OD)
    assert type(result) is OD
    assert result == {'a': 1}


def test_merge_unexpected_keyword_raises():
    with pytest.raises(TypeError) as excinfo:
        dt.merge({'a': 1}, bogus=1)
    assert str(excinfo.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_merge_does_not_mutate_inputs():
    a = {'x': 1}
    b = {'x': 2}
    dt.merge(a, b)
    assert a == {'x': 1}
    assert b == {'x': 2}


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values_for_shared_keys():
    assert dt.merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_key_in_one_dict_gets_single_element_list():
    seen = []

    def f(vals):
        seen.append(vals)
        return len(vals)

    result = dt.merge_with(f, {'a': 5}, {'b': 6})
    assert result == {'a': 1, 'b': 1}
    assert seen == [[5], [6]]


def test_merge_with_collects_values_in_argument_order():
    result = dt.merge_with(lambda vs: vs, {'a': 1}, {'a': 2}, {'a': 3})
    assert result == {'a': [1, 2, 3]}


def test_merge_with_result_keys_in_first_seen_order():
    result = dt.merge_with(list, {'b': 1}, {'a': 2}, {'b': 3})
    assert list(result) == ['b', 'a']
    assert result == {'b': [1, 3], 'a': [2]}


def test_merge_with_func_receives_a_list():
    result = dt.merge_with(lambda vs: type(vs).__name__, {'a': 1})
    assert result == {'a': 'list'}


def test_merge_with_no_dicts_returns_empty_dict():
    assert dt.merge_with(sum) == {}


def test_merge_with_single_list_of_dicts_is_unpacked():
    assert dt.merge_with(sum, [{'a': 1}, {'a': 2}]) == {'a': 3}


def test_merge_with_factory_keyword_selects_result_type():
    result = dt.merge_with(sum, {'a': 1}, factory=OD)
    assert type(result) is OD
    assert result == {'a': 1}


def test_merge_with_unexpected_keyword_raises():
    with pytest.raises(TypeError) as excinfo:
        dt.merge_with(sum, {'a': 1}, bogus=2)
    assert str(excinfo.value) == "merge_with() got an unexpected keyword argument 'bogus'"


def test_merge_with_single_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        dt.merge_with(sum, 5)


def test_merge_with_does_not_mutate_inputs():
    a = {'x': 1}
    b = {'x': 2}
    dt.merge_with(sum, a, b)
    assert a == {'x': 1}
    assert b == {'x': 2}


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_function_to_values():
    assert dt.valmap(lambda v: v * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_keeps_keys_unchanged():
    assert dt.valmap(str, {1: 1, 'x': 2.5}) == {1: '1', 'x': '2.5'}


def test_valmap_empty_dict_returns_empty_dict_without_calling_func():
    assert dt.valmap(lambda v: 1 / 0, {}) == {}


def test_valmap_calls_function_once_per_value_in_order():
    calls = []
    dt.valmap(lambda v: calls.append(v), {'a': 1, 'b': 2})
    assert calls == [1, 2]


def test_valmap_default_factory_is_dict():
    assert type(dt.valmap(lambda v: v, {'a': 1})) is dict


def test_valmap_factory_keyword():
    result = dt.valmap(lambda v: v, {'a': 1}, factory=OD)
    assert type(result) is OD
    assert result == {'a': 1}


def test_valmap_factory_positional():
    result = dt.valmap(lambda v: v, {'a': 1}, OD)
    assert type(result) is OD


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    result = dt.valmap(lambda v: v + 1, d)
    assert d == {'a': 1}
    assert result is not d


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_function_to_keys():
    assert dt.keymap(str.upper, {'a': 1, 'b': [2]}) == {'A': 1, 'B': [2]}


def test_keymap_keeps_values_unchanged():
    value = [1, 2]
    result = dt.keymap(str.upper, {'a': value})
    assert result['A'] is value


def test_keymap_collision_last_key_wins():
    assert dt.keymap(lambda k: 'same', {'a': 1, 'b': 2}) == {'same': 2}


def test_keymap_empty_dict():
    assert dt.keymap(str.upper, {}) == {}


def test_keymap_factory_keyword():
    result = dt.keymap(str.upper, {'a': 1}, factory=OD)
    assert type(result) is OD
    assert result == {'A': 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_function_receives_key_value_tuples():
    seen = []

    def f(item):
        seen.append(item)
        return item

    dt.itemmap(f, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemmap_swaps_key_and_value():
    assert dt.itemmap(lambda kv: (kv[1], kv[0]), {'a': 1, 'b': 2}) == {1: 'a', 2: 'b'}


def test_itemmap_can_change_key_and_value_independently():
    assert dt.itemmap(lambda kv: (kv[0] * 10, kv[1] + 1), {1: 1}) == {10: 2}


def test_itemmap_empty_dict():
    assert dt.itemmap(lambda kv: kv, {}) == {}


def test_itemmap_factory_keyword():
    result = dt.itemmap(lambda kv: kv, {'a': 1}, factory=OD)
    assert type(result) is OD
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_passes_predicate():
    iseven = lambda x: x % 2 == 0
    assert dt.valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_uses_truthiness_of_predicate_result():
    result = dt.valfilter(bool, {'a': 0, 'b': 1, 'c': None, 'd': [], 'e': 'x'})
    assert result == {'b': 1, 'e': 'x'}


def test_valfilter_predicate_receives_values_only():
    seen = []
    dt.valfilter(lambda v: seen.append(v) or True, {'a': 1, 'b': 2})
    assert seen == [1, 2]


def test_valfilter_no_matches_returns_empty_dict():
    assert dt.valfilter(lambda v: False, {'a': 1}) == {}


def test_valfilter_empty_input_returns_empty_dict():
    assert dt.valfilter(lambda v: True, {}) == {}


def test_valfilter_factory_keyword():
    result = dt.valfilter(lambda v: True, {'a': 1}, factory=OD)
    assert type(result) is OD
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_passes_predicate():
    iseven = lambda x: x % 2 == 0
    assert dt.keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_only():
    seen = []
    dt.keyfilter(lambda k: seen.append(k) or True, {'a': 1, 'b': 2})
    assert seen == ['a', 'b']


def test_keyfilter_values_are_unchanged():
    value = [1]
    result = dt.keyfilter(lambda k: k == 'a', {'a': value})
    assert result['a'] is value


def test_keyfilter_no_matches_returns_empty_dict():
    assert dt.keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_factory_keyword():
    result = dt.keyfilter(lambda k: True, {'a': 1}, factory=OD)
    assert type(result) is OD
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []
    dt.itemfilter(lambda item: seen.append(item) or True, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_selects_by_key_and_value_together():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert dt.itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_key_less_than_value():
    assert dt.itemfilter(lambda item: item[0] < item[1], {1: 2, 3: 2}) == {1: 2}


def test_itemfilter_all_rejected_returns_empty_dict():
    assert dt.itemfilter(lambda item: False, {'a': 1}) == {}


def test_itemfilter_factory_keyword():
    result = dt.itemfilter(lambda item: True, {'a': 1}, factory=OD)
    assert type(result) is OD
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_replaces_existing_key():
    assert dt.assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert dt.assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_into_empty_dict():
    assert dt.assoc({}, 'a', 1) == {'a': 1}


def test_assoc_does_not_mutate_input():
    d = {'x': 1}
    result = dt.assoc(d, 'x', 2)
    assert d == {'x': 1}
    assert result is not d


def test_assoc_none_value_is_stored():
    result = dt.assoc({}, 'k', None)
    assert 'k' in result
    assert result['k'] is None


def test_assoc_replacing_key_keeps_position():
    assert list(dt.assoc({'a': 1, 'b': 2}, 'a', 9)) == ['a', 'b']


def test_assoc_new_key_appended_at_end():
    assert list(dt.assoc({'a': 1, 'b': 2}, 'c', 3)) == ['a', 'b', 'c']


def test_assoc_factory_keyword():
    result = dt.assoc({'x': 1}, 'x', 2, factory=OD)
    assert type(result) is OD
    assert result == {'x': 2}


def test_assoc_factory_positional():
    result = dt.assoc({'x': 1}, 'y', 2, OD)
    assert type(result) is OD
    assert result == {'x': 1, 'y': 2}


def test_assoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        dt.assoc({}, [1], 2)


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dt.dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_all_keys_gives_empty_dict():
    assert dt.dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_missing_key_is_ignored():
    assert dt.dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_equal_copy():
    d = make_five()
    result = dt.dissoc(d)
    assert result == make_five()
    assert result is not d


def test_dissoc_empty_dict_returns_empty_dict():
    assert dt.dissoc({}) == {}
    assert dt.dissoc({}, 'a') == {}


def test_dissoc_single_key_dict_removing_it_gives_empty_dict():
    assert dt.dissoc({'x': 1}, 'x') == {}


def test_dissoc_copy_branch_removes_one_key():
    # 1 key vs 5-item dict: 1 < 5 * 0.6, takes the copy-and-delete branch.
    assert dt.dissoc(make_five(), 'a') == {'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_copy_branch_removes_two_keys():
    assert dt.dissoc(make_five(), 'a', 'b') == {'c': 3, 'd': 4, 'e': 5}


def test_dissoc_copy_branch_missing_key_leaves_dict_unchanged():
    assert dt.dissoc(make_five(), 'z') == make_five()


def test_dissoc_copy_branch_duplicate_key_is_harmless():
    assert dt.dissoc(make_five(), 'a', 'a') == {'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_threshold_boundary_uses_remaining_set_branch():
    # 3 keys vs 5-item dict: 3 < 5 * 0.6 is False, so the set-based branch runs.
    assert dt.dissoc(make_five(), 'a', 'b', 'c') == {'d': 4, 'e': 5}


def test_dissoc_remaining_set_branch_removes_most_keys():
    assert dt.dissoc(make_five(), 'a', 'b', 'c', 'd') == {'e': 5}


def test_dissoc_remaining_set_branch_removes_everything():
    assert dt.dissoc(make_five(), 'a', 'b', 'c', 'd', 'e') == {}


def test_dissoc_remaining_set_branch_missing_keys_ignored():
    assert dt.dissoc(make_five(), 'z', 'y', 'x') == make_five()


def test_dissoc_remaining_set_branch_duplicate_keys_harmless():
    assert dt.dissoc(make_five(), 'a', 'a', 'b', 'c') == {'d': 4, 'e': 5}


def test_dissoc_does_not_mutate_input_copy_branch():
    d = make_five()
    dt.dissoc(d, 'a')
    assert d == make_five()


def test_dissoc_does_not_mutate_input_set_branch():
    d = make_five()
    dt.dissoc(d, 'a', 'b', 'c')
    assert d == make_five()


def test_dissoc_factory_keyword_copy_branch():
    result = dt.dissoc(make_five(), 'a', factory=OD)
    assert type(result) is OD
    assert result == {'b': 2, 'c': 3, 'd': 4, 'e': 5}


def test_dissoc_factory_keyword_set_branch():
    result = dt.dissoc(make_five(), 'a', 'b', 'c', factory=OD)
    assert type(result) is OD
    assert sorted(result.items()) == [('d', 4), ('e', 5)]


def test_dissoc_unexpected_keyword_raises():
    with pytest.raises(TypeError) as excinfo:
        dt.dissoc({'a': 1}, 'a', bogus=1)
    assert str(excinfo.value) == "dissoc() got an unexpected keyword argument 'bogus'"


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_single_key_applies_function():
    assert dt.update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_does_not_mutate_top_level_input():
    d = {'a': 0}
    dt.update_in(d, ['a'], inc)
    assert d == {'a': 0}


def test_update_in_nested_key_updates_only_target():
    assert dt.update_in({'a': {'b': 1, 'c': 2}}, ['a', 'b'], inc) == {'a': {'b': 2, 'c': 2}}


def test_update_in_does_not_mutate_nested_input():
    d = {'a': {'b': 1}}
    result = dt.update_in(d, ['a', 'b'], inc)
    assert d == {'a': {'b': 1}}
    assert result['a'] is not d['a']


def test_update_in_three_levels_deep():
    assert dt.update_in({'a': {'b': {'c': 1}}}, ['a', 'b', 'c'], inc) == {'a': {'b': {'c': 2}}}


def test_update_in_keys_as_tuple():
    assert dt.update_in({'a': 1}, ('a',), inc) == {'a': 2}


def test_update_in_existing_key_ignores_default():
    assert dt.update_in({'a': 1}, ['a'], inc, 100) == {'a': 2}


def test_update_in_missing_top_key_uses_default():
    assert dt.update_in({'x': 1}, ['y'], inc, 10) == {'x': 1, 'y': 11}


def test_update_in_missing_key_default_none_passed_to_func():
    assert dt.update_in({}, ['a'], lambda v: v) == {'a': None}


def test_update_in_missing_key_func_receives_default():
    seen = []

    def f(v):
        seen.append(v)
        return v

    dt.update_in({}, ['a'], f, default='dflt')
    assert seen == ['dflt']


def test_update_in_creates_nested_path_when_missing():
    assert dt.update_in({}, [1, 2, 3], str, default='bar') == {1: {2: {3: 'bar'}}}


def test_update_in_creates_missing_path_under_existing_key():
    assert dt.update_in({1: 'foo'}, [2, 3, 4], inc, 0) == {1: 'foo', 2: {3: {4: 1}}}


def test_update_in_missing_intermediate_keeps_existing_siblings():
    result = dt.update_in({'a': {'x': 1}}, ['a', 'b', 'c'], lambda v: v, 'D')
    assert result == {'a': {'x': 1, 'b': {'c': 'D'}}}


def test_update_in_func_called_exactly_once():
    calls = []

    def f(v):
        calls.append(v)
        return v

    dt.update_in({'a': {'b': 5}}, ['a', 'b'], f)
    assert calls == [5]


def test_update_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        dt.update_in({'a': 1}, [], inc)


def test_update_in_non_mapping_intermediate_raises_type_error():
    with pytest.raises(TypeError):
        dt.update_in({'a': 1}, ['a', 'b'], inc)


def test_update_in_factory_used_at_every_level():
    result = dt.update_in({'a': {'b': 1}}, ['a', 'b'], inc, factory=OD)
    assert type(result) is OD
    assert type(result['a']) is OD
    assert result == {'a': {'b': 2}}


def test_update_in_factory_used_for_created_path():
    result = dt.update_in({}, ['a', 'b'], lambda v: v, factory=OD)
    assert type(result) is OD
    assert type(result['a']) is OD
    assert result == {'a': {'b': None}}


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_replaces_nested_value():
    assert dt.assoc_in({'a': {'b': 1}}, ['a', 'b'], 2) == {'a': {'b': 2}}


def test_assoc_in_does_not_mutate_input():
    d = {'a': {'b': 1}}
    dt.assoc_in(d, ['a', 'b'], 2)
    assert d == {'a': {'b': 1}}


def test_assoc_in_creates_full_missing_path():
    assert dt.assoc_in({}, ['a', 'b', 'c'], 1) == {'a': {'b': {'c': 1}}}


def test_assoc_in_adds_top_level_key():
    assert dt.assoc_in({'x': 1}, ['y'], 5) == {'x': 1, 'y': 5}


def test_assoc_in_replaces_whole_subtree_rather_than_merging():
    assert dt.assoc_in({'a': {'b': 1}}, ['a'], {'c': 2}) == {'a': {'c': 2}}


def test_assoc_in_none_value_is_stored():
    result = dt.assoc_in({'a': 1}, ['a'], None)
    assert 'a' in result
    assert result['a'] is None


def test_assoc_in_factory_used_for_created_path():
    result = dt.assoc_in({}, ['a', 'b'], 1, factory=OD)
    assert type(result) is OD
    assert type(result['a']) is OD
    assert result == {'a': {'b': 1}}


def test_assoc_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        dt.assoc_in({'a': 1}, [], 2)


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_list_and_dict_path():
    assert dt.get_in(['purchase', 'items', 0], make_transaction()) == 'Apple'


def test_get_in_single_key():
    assert dt.get_in(['name'], make_transaction()) == 'Alice'


def test_get_in_keys_as_tuple():
    assert dt.get_in(('purchase', 'items', 1), make_transaction()) == 'Orange'


def test_get_in_missing_key_returns_default_none():
    assert dt.get_in(['purchase', 'total'], make_transaction()) is None


def test_get_in_missing_key_returns_supplied_default():
    assert dt.get_in(['purchase', 'total'], make_transaction(), 0) == 0


def test_get_in_default_keyword_is_used():
    assert dt.get_in(['z'], {}, default=7) == 7


def test_get_in_string_index_into_list_returns_default():
    assert dt.get_in(['purchase', 'items', 'apple'], make_transaction()) is None


def test_get_in_index_out_of_range_returns_default():
    assert dt.get_in(['purchase', 'items', 10], make_transaction()) is None


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert dt.get_in([], coll) is coll


def test_get_in_present_falsy_value_is_returned_not_default():
    assert dt.get_in(['a'], {'a': 0}, 'dflt') == 0
    assert dt.get_in(['a'], {'a': False}, 'dflt') is False


def test_get_in_present_none_value_is_returned_not_default():
    assert dt.get_in(['a'], {'a': None}, 'dflt') is None


def test_get_in_list_index_zero():
    assert dt.get_in([0], [10, 20]) == 10


def test_get_in_mixed_dict_and_list_path():
    assert dt.get_in(['a', 0], {'a': [1, 2]}) == 1


def test_get_in_intermediate_value_is_not_subscriptable_returns_default():
    assert dt.get_in(['a', 'b'], {'a': 5}) is None


def test_get_in_none_collection_returns_default():
    assert dt.get_in(['a'], None, 'd') == 'd'


def test_get_in_unhashable_key_returns_default():
    assert dt.get_in([[1]], {}) is None


def test_get_in_missing_deep_key_with_explicit_default():
    assert dt.get_in(['a', 'x'], {'a': {}}, 'missing') == 'missing'


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        dt.get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_no_default_index_error_raised():
    with pytest.raises(IndexError):
        dt.get_in(['purchase', 'items', 10], make_transaction(), no_default=True)


def test_get_in_no_default_type_error_raised_for_string_index():
    with pytest.raises(TypeError):
        dt.get_in(['name', 'x'], make_transaction(), no_default=True)


def test_get_in_no_default_flag_false_returns_default():
    assert dt.get_in(['z'], {}, 7, False) == 7


def test_get_in_no_default_true_ignores_supplied_default():
    with pytest.raises(KeyError):
        dt.get_in(['z'], {}, 7, no_default=True)


def test_get_in_no_default_present_value_returned():
    assert dt.get_in(['name'], make_transaction(), no_default=True) == 'Alice'


def test_get_in_does_not_mutate_collection():
    t = make_transaction()
    dt.get_in(['purchase', 'items', 0], t)
    assert t == make_transaction()

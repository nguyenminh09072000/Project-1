import collections
from collections import OrderedDict

import pytest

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
import toolz.dicttoolz


def inc(x):
    return x + 1


def _recording_factory(log):
    """Return a dict subclass that records every key passed to __delitem__."""

    class RecordingDict(dict):
        def __delitem__(self, key):
            log.append(key)
            dict.__delitem__(self, key)

    return RecordingDict


# ---------------------------------------------------------------------------
# Module surface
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
    kwargs = {}
    assert toolz.dicttoolz._get_factory(merge, kwargs) is dict
    assert kwargs == {}


def test_get_factory_returns_supplied_factory_and_pops_it():
    kwargs = {'factory': OrderedDict}
    assert toolz.dicttoolz._get_factory(merge, kwargs) is OrderedDict
    assert kwargs == {}


def test_get_factory_unexpected_kwarg_raises_typeerror():
    with pytest.raises(TypeError) as exc:
        toolz.dicttoolz._get_factory(merge, {'bogus': 1})
    assert str(exc.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_get_factory_reports_last_unexpected_kwarg():
    with pytest.raises(TypeError) as exc:
        toolz.dicttoolz._get_factory(merge, {'a': 1, 'b': 2})
    assert str(exc.value) == "merge() got an unexpected keyword argument 'b'"


def test_get_factory_unexpected_kwarg_alongside_factory():
    with pytest.raises(TypeError) as exc:
        toolz.dicttoolz._get_factory(merge_with, {'factory': dict, 'x': 1})
    assert str(exc.value) == "merge_with() got an unexpected keyword argument 'x'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_wins():
    assert merge({'a': 1}, {'a': 2, 'b': 2}, {'a': 3}) == {'a': 3, 'b': 2}


def test_merge_single_dict_returns_equal_copy():
    d = {'a': 1}
    result = merge(d)
    assert result == {'a': 1}
    assert result is not d


def test_merge_empty_dicts_returns_empty_dict():
    assert merge({}, {}) == {}


def test_merge_no_arguments_raises_indexerror():
    with pytest.raises(IndexError):
        merge()


def test_merge_does_not_mutate_inputs():
    a = {'x': 1}
    b = {'y': 2}
    merge(a, b)
    assert a == {'x': 1}
    assert b == {'y': 2}


def test_merge_is_shallow_nested_values_replaced():
    assert merge({'a': {'x': 1}}, {'a': {'y': 2}}) == {'a': {'y': 2}}


def test_merge_factory_kwarg_selects_result_type():
    result = merge({1: 2}, {3: 4}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 2, 3: 4}


def test_merge_unexpected_kwarg_raises_typeerror():
    with pytest.raises(TypeError) as exc:
        merge({}, foo=1)
    assert str(exc.value) == "merge() got an unexpected keyword argument 'foo'"


def test_merge_multiple_unexpected_kwargs_reports_last():
    with pytest.raises(TypeError) as exc:
        merge({}, a=1, b=2)
    assert str(exc.value) == "merge() got an unexpected keyword argument 'b'"


def test_merge_non_mapping_first_arg_unwraps_iterable_and_drops_rest():
    # When the first positional arg is not a Mapping and there are several
    # args, the first arg is treated as the collection of dicts and the
    # remaining positional args are silently discarded.
    assert merge([{1: 'a'}, {2: 'b'}], {3: 'c'}) == {1: 'a', 2: 'b'}


def test_merge_single_non_mapping_arg_is_not_unwrapped():
    # With exactly one positional arg there is no unwrapping, so the list is
    # passed straight to dict.update, whose element {1: 2} has length 1.
    with pytest.raises(ValueError):
        merge([{1: 2}])


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sum_combines_values():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_as_list_in_order():
    assert merge_with(list, {'a': 1}, {'a': 2}, {'a': 3}) == {'a': [1, 2, 3]}


def test_merge_with_func_receives_plain_list():
    result = merge_with(lambda v: type(v).__name__, {'a': 1}, {'a': 2})
    assert result == {'a': 'list'}


def test_merge_with_key_in_only_one_dict_gets_single_element_list():
    assert merge_with(list, {'a': 1}, {'b': 2}) == {'a': [1], 'b': [2]}


def test_merge_with_len_func_counts_occurrences():
    assert merge_with(len, {'a': 1}, {'a': 2}, {'b': 3}) == {'a': 2, 'b': 1}


def test_merge_with_single_dict_applies_func():
    assert merge_with(sum, {'a': 5}) == {'a': 5}


def test_merge_with_empty_dicts_returns_empty():
    assert merge_with(sum, {}, {}) == {}


def test_merge_with_result_key_order_follows_first_appearance():
    result = merge_with(list, {'b': 1}, {'a': 2})
    assert list(result) == ['b', 'a']


def test_merge_with_no_dicts_raises_indexerror():
    with pytest.raises(IndexError):
        merge_with(sum)


def test_merge_with_factory_kwarg_selects_result_type():
    result = merge_with(sum, {1: 1}, {1: 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 3}


def test_merge_with_unexpected_kwarg_raises_typeerror():
    with pytest.raises(TypeError) as exc:
        merge_with(sum, {}, bogus=1)
    assert str(exc.value) == "merge_with() got an unexpected keyword argument 'bogus'"


def test_merge_with_non_mapping_first_arg_unwraps_iterable():
    assert merge_with(sum, [{1: 1}, {1: 2}], {1: 5}) == {1: 3}


def test_merge_with_does_not_mutate_inputs():
    a = {1: 1}
    b = {1: 2}
    merge_with(sum, a, b)
    assert a == {1: 1}
    assert b == {1: 2}


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_values():
    assert valmap(lambda v: v * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_preserves_keys_and_order():
    result = valmap(str, {'b': 1, 'a': 2})
    assert list(result.keys()) == ['b', 'a']
    assert result == {'b': '1', 'a': '2'}


def test_valmap_empty_dict():
    assert valmap(str, {}) == {}


def test_valmap_factory_kwarg_selects_result_type():
    result = valmap(str, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': '1'}


def test_valmap_func_exception_propagates():
    with pytest.raises(ZeroDivisionError):
        valmap(lambda v: 1 / v, {'a': 0})


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(inc, d)
    assert d == {'a': 1}


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_keys():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_collision_last_value_wins():
    assert keymap(lambda k: 'x', {'a': 1, 'b': 2}) == {'x': 2}


def test_keymap_empty_dict():
    assert keymap(str.upper, {}) == {}


def test_keymap_factory_kwarg_selects_result_type():
    result = keymap(str.upper, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'A': 1}


def test_keymap_does_not_change_values():
    assert keymap(lambda k: k + 1, {1: 'one'}) == {2: 'one'}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    assert itemmap(lambda kv: (kv[1], kv[0]), {'a': 1, 'b': 2}) == {1: 'a', 2: 'b'}


def test_itemmap_can_transform_both_key_and_value():
    assert itemmap(lambda kv: (kv[0].upper(), kv[1] + 1), {'a': 1}) == {'A': 2}


def test_itemmap_pair_of_wrong_length_raises_valueerror():
    with pytest.raises(ValueError):
        itemmap(lambda kv: (kv[0],), {'a': 1})


def test_itemmap_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_factory_kwarg_selects_result_type():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 'a'}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_matches():
    assert valfilter(lambda v: v > 1, {'a': 1, 'b': 2, 'c': 3}) == {'b': 2, 'c': 3}


def test_valfilter_no_matches_returns_empty():
    assert valfilter(lambda v: v > 100, {'a': 1}) == {}


def test_valfilter_uses_truthiness_of_predicate_result():
    assert valfilter(bool, {'a': 0, 'b': 1, 'c': '', 'd': 'x'}) == {'b': 1, 'd': 'x'}


def test_valfilter_empty_dict():
    assert valfilter(bool, {}) == {}


def test_valfilter_factory_kwarg_selects_result_type():
    result = valfilter(bool, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_predicate_applied_to_keys():
    d = {'apple': 1, 'banana': 2, 'avocado': 3}
    assert keyfilter(lambda k: k.startswith('a'), d) == {'apple': 1, 'avocado': 3}


def test_keyfilter_ignores_values():
    assert keyfilter(lambda k: k == 'a', {'a': 0, 'b': 0}) == {'a': 0}


def test_keyfilter_no_matches_returns_empty():
    assert keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_factory_kwarg_selects_result_type():
    result = keyfilter(lambda k: True, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_doc_example():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_key_value_tuple():
    result = itemfilter(
        lambda item: isinstance(item, tuple) and len(item) == 2, {'a': 1}
    )
    assert result == {'a': 1}


def test_itemfilter_can_filter_on_value():
    assert itemfilter(lambda item: item[1] > 1, {'a': 1, 'b': 2}) == {'b': 2}


def test_itemfilter_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_kwarg_selects_result_type():
    result = itemfilter(lambda item: True, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_overwrites_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_into_empty_dict():
    assert assoc({}, 'a', 1) == {'a': 1}


def test_assoc_none_value_is_stored():
    assert assoc({}, 'a', None) == {'a': None}
    assert 'a' in assoc({}, 'a', None)


def test_assoc_does_not_mutate_input():
    d = {'x': 1}
    result = assoc(d, 'x', 2)
    assert d == {'x': 1}
    assert result is not d


def test_assoc_factory_kwarg_selects_result_type():
    result = assoc({'x': 1}, 'y', 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'x': 1, 'y': 2}


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_all_keys_gives_empty():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_missing_key_is_ignored():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_missing_key_ignored_in_delete_branch():
    log = []
    result = dissoc({'a': 1, 'b': 2, 'c': 3}, 'zz', factory=_recording_factory(log))
    assert result == {'a': 1, 'b': 2, 'c': 3}
    assert log == []


def test_dissoc_missing_keys_ignored_in_rebuild_branch():
    assert dissoc({'x': 1}, 'y', 'z') == {'x': 1}


def test_dissoc_no_keys_returns_copy():
    d = {'a': 1}
    result = dissoc(d)
    assert result == {'a': 1}
    assert result is not d


def test_dissoc_empty_dict_no_keys():
    assert dissoc({}) == {}


def test_dissoc_small_removal_uses_delete_branch():
    # 1 key < 3 * 0.6 -> copy then delete
    log = []
    result = dissoc({'a': 1, 'b': 2, 'c': 3}, 'a', factory=_recording_factory(log))
    assert result == {'b': 2, 'c': 3}
    assert log == ['a']


def test_dissoc_large_removal_uses_rebuild_branch():
    # 2 keys is not < 3 * 0.6 (1.8) -> rebuild from remaining keys, no deletes
    log = []
    result = dissoc({'a': 1, 'b': 2, 'c': 3}, 'a', 'b', factory=_recording_factory(log))
    assert result == {'c': 3}
    assert log == []


def test_dissoc_threshold_boundary_five_items():
    # threshold is 5 * 0.6 == 3.0
    d = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}

    log_two = []
    result_two = dissoc(d, 'a', 'b', factory=_recording_factory(log_two))
    assert result_two == {'c': 3, 'd': 4, 'e': 5}
    assert log_two == ['a', 'b']

    log_three = []
    result_three = dissoc(d, 'a', 'b', 'c', factory=_recording_factory(log_three))
    assert result_three == {'d': 4, 'e': 5}
    assert log_three == []


def test_dissoc_does_not_mutate_input():
    d = {'a': 1, 'b': 2}
    dissoc(d, 'a')
    assert d == {'a': 1, 'b': 2}


def test_dissoc_factory_kwarg_selects_result_type():
    result = dissoc({'a': 1, 'b': 2}, 'a', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'b': 2}


def test_dissoc_unexpected_kwarg_raises_typeerror():
    with pytest.raises(TypeError) as exc:
        dissoc({}, 'a', nope=1)
    assert str(exc.value) == "dissoc() got an unexpected keyword argument 'nope'"


# ---------------------------------------------------------------------------
# update_in
#
# NOTE: the current implementation tests ``if k not in d`` where the
# intended logic is ``if k in d``. The tests below pin the actual behaviour:
# func is applied to ``default`` when the leaf key exists, and a missing leaf
# key raises KeyError.
# ---------------------------------------------------------------------------

def test_update_in_existing_key_applies_func_to_default():
    assert update_in({'a': 0}, ['a'], lambda x: x + 1, 5) == {'a': 6}


def test_update_in_existing_key_without_default_applies_func_to_none():
    with pytest.raises(TypeError):
        update_in({'a': 0}, ['a'], inc)


def test_update_in_existing_key_func_receives_default_not_stored_value():
    assert update_in({'a': 100}, ['a'], lambda x: x * 10, 3) == {'a': 30}


def test_update_in_missing_single_key_raises_keyerror():
    with pytest.raises(KeyError):
        update_in({'a': 0}, ['b'], inc, 5)


def test_update_in_nested_existing_key():
    assert update_in({'a': {'b': 1}}, ['a', 'b'], lambda x: x * 10, 3) == {'a': {'b': 30}}


def test_update_in_nested_missing_leaf_raises_keyerror():
    with pytest.raises(KeyError):
        update_in({'a': {'b': 1}}, ['a', 'c'], inc, 0)


def test_update_in_missing_intermediate_raises_keyerror():
    with pytest.raises(KeyError):
        update_in({'x': 1}, ['a', 'b'], inc, 5)


def test_update_in_doc_missing_path_raises_keyerror_for_last_key():
    with pytest.raises(KeyError) as exc:
        update_in({}, [1, 2, 3], str, default='bar')
    assert exc.value.args == (3,)


def test_update_in_doc_missing_intermediate_path_raises_keyerror():
    with pytest.raises(KeyError) as exc:
        update_in({1: 'foo'}, [2, 3, 4], inc, 0)
    assert exc.value.args == (4,)


def test_update_in_default_none_is_passed_to_func():
    result = update_in({'a': 1}, ['a'], lambda x: 'got:' + str(x))
    assert result == {'a': 'got:None'}


def test_update_in_empty_keys_raises_stopiteration():
    with pytest.raises(StopIteration):
        update_in({'a': 1}, [], inc)


def test_update_in_does_not_mutate_input():
    d = {'a': {'b': 1}}
    result = update_in(d, ['a', 'b'], inc, 5)
    assert d == {'a': {'b': 1}}
    assert result == {'a': {'b': 6}}


def test_update_in_factory_kwarg_selects_result_and_nested_type():
    result = update_in({'a': {'b': 1}}, ['a', 'b'], inc, 5, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 6}}


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_replaces_existing_top_level_key():
    assert assoc_in({'a': 1, 'b': 2}, ['a'], 9) == {'a': 9, 'b': 2}


def test_assoc_in_replaces_existing_nested_key():
    assert assoc_in({'a': {'b': 1, 'c': 2}}, ['a', 'b'], 9) == {'a': {'b': 9, 'c': 2}}


def test_assoc_in_does_not_mutate_input():
    d = {'a': {'b': 1}}
    result = assoc_in(d, ['a', 'b'], 2)
    assert d == {'a': {'b': 1}}
    assert result == {'a': {'b': 2}}


def test_assoc_in_missing_top_level_key_raises_keyerror():
    with pytest.raises(KeyError):
        assoc_in({}, ['a'], 1)


def test_assoc_in_missing_nested_leaf_raises_keyerror():
    with pytest.raises(KeyError):
        assoc_in({'a': {}}, ['a', 'b'], 1)


def test_assoc_in_missing_intermediate_raises_keyerror():
    with pytest.raises(KeyError):
        assoc_in({}, ['a', 'b'], 1)


def test_assoc_in_factory_kwarg_selects_result_type():
    result = assoc_in({'a': {'b': 1}}, ['a', 'b'], 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 2}}


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

TRANSACTION = {
    'name': 'Alice',
    'purchase': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
    'credit card': '5555-1234-1234-1234',
}


def test_get_in_nested_dict_and_list_path():
    assert get_in(['purchase', 'items', 0], TRANSACTION) == 'Apple'


def test_get_in_top_level_key():
    assert get_in(['name'], TRANSACTION) == 'Alice'


def test_get_in_missing_key_returns_none_by_default():
    assert get_in(['purchase', 'total'], TRANSACTION) is None


def test_get_in_missing_key_returns_custom_default():
    assert get_in(['purchase', 'total'], TRANSACTION, 0) == 0


def test_get_in_wrong_key_type_for_list_returns_default():
    assert get_in(['purchase', 'items', 'apple'], TRANSACTION) is None


def test_get_in_index_out_of_range_returns_default():
    assert get_in(['purchase', 'items', 10], TRANSACTION) is None


def test_get_in_non_subscriptable_intermediate_returns_default():
    assert get_in(['a', 'b'], {'a': 5}, 'dflt') == 'dflt'


def test_get_in_none_collection_returns_default():
    assert get_in(['a'], None, 'd') == 'd'


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert get_in([], coll) is coll


def test_get_in_falsy_found_value_is_not_replaced_by_default():
    assert get_in(['a'], {'a': 0}, 'd') == 0


def test_get_in_none_found_value_is_not_replaced_by_default():
    assert get_in(['a'], {'a': None}, 'd') is None


def test_get_in_positional_default():
    assert get_in(['x'], {}, 'dflt') == 'dflt'


def test_get_in_negative_list_index():
    assert get_in([-1], [1, 2, 3]) == 3


def test_get_in_tuple_keys():
    assert get_in(('a', 'b'), {'a': {'b': 2}}) == 2


def test_get_in_string_collection_index():
    assert get_in([1], 'abc') == 'b'


def test_get_in_no_default_missing_key_raises_keyerror():
    with pytest.raises(KeyError) as exc:
        get_in(['y'], {}, no_default=True)
    assert exc.value.args == ('y',)


def test_get_in_no_default_index_error_is_raised():
    with pytest.raises(IndexError):
        get_in([5], [1, 2], no_default=True)


def test_get_in_no_default_type_error_is_raised():
    with pytest.raises(TypeError):
        get_in(['a'], None, no_default=True)


def test_get_in_no_default_still_returns_found_value():
    assert get_in(['a'], {'a': 1}, no_default=True) == 1

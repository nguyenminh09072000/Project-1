"""Regression tests for toolz.dicttoolz.

The assertions describe what the current implementation returns or raises.

NOTE: update_in does not match its docstring. Its final check is inverted:
`if k not in d: inner[k] = func(d[k])` raises KeyError for a missing key, and
`else: inner[k] = func(default)` passes `default` (not the stored value) to
func when the key exists. The update_in and assoc_in tests below pin this
current behaviour, so they will fail if the logic is later corrected.
"""

from collections import OrderedDict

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


class RecordingDict(dict):
    """dict that records every key passed to __getitem__."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.getitem_calls = []

    def __getitem__(self, key):
        self.getitem_calls.append(key)
        return super().__getitem__(key)


class Raiser:
    """Mapping-like object whose item access raises an uncaught exception."""

    def __getitem__(self, key):
        raise ValueError("boom")


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_api():
    expected = {
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    }
    assert set(toolz.dicttoolz.__all__) == expected
    assert len(toolz.dicttoolz.__all__) == 13
    for name in toolz.dicttoolz.__all__:
        assert callable(getattr(toolz.dicttoolz, name))


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict_and_leaves_kwargs_empty():
    kwargs = {}
    assert _get_factory(merge, kwargs) is dict
    assert kwargs == {}


def test_get_factory_returns_supplied_factory_and_pops_it():
    kwargs = {'factory': OrderedDict}
    assert _get_factory(merge, kwargs) is OrderedDict
    assert kwargs == {}


def test_get_factory_rejects_unknown_keyword():
    with pytest.raises(TypeError) as exc:
        _get_factory(merge, {'bogus': 1})
    assert str(exc.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_get_factory_reports_last_unknown_keyword():
    with pytest.raises(TypeError) as exc:
        _get_factory(merge_with, {'a': 1, 'b': 2})
    assert str(exc.value) == "merge_with() got an unexpected keyword argument 'b'"


def test_get_factory_pops_factory_before_reporting_unknown_keyword():
    kwargs = {'factory': OrderedDict, 'x': 1}
    with pytest.raises(TypeError) as exc:
        _get_factory(merge, kwargs)
    assert str(exc.value) == "merge() got an unexpected keyword argument 'x'"


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_single_mapping_returns_new_equal_dict():
    src = {1: 'one'}
    result = merge(src)
    assert result == {1: 'one'}
    assert result is not src


def test_merge_two_mappings_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_mapping_wins_on_conflict():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_mappings_last_wins():
    assert merge({'a': 1}, {'a': 2, 'b': 2}, {'a': 3}) == {'a': 3, 'b': 2}


def test_merge_empty_mappings_give_empty_dict():
    assert merge({}, {}) == {}
    assert merge({}) == {}


def test_merge_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        merge()


def test_merge_does_not_mutate_inputs():
    a = {1: 1}
    b = {2: 2}
    merge(a, b)
    assert a == {1: 1}
    assert b == {2: 2}


def test_merge_non_mapping_first_arg_is_used_as_collection_and_extra_dict_dropped():
    # Current behaviour: when the first argument is not a Mapping and there is
    # more than one argument, the first argument is treated as the collection
    # and the remaining arguments are ignored.
    assert merge([{1: 2}, {3: 4}], {5: 6}) == {1: 2, 3: 4}


def test_merge_single_non_mapping_argument_of_pairs():
    assert merge([(1, 2), (3, 4)]) == {1: 2, 3: 4}


def test_merge_single_list_of_dicts_raises_value_error():
    # A lone list of dicts is not unpacked; dict.update sees 1-length items.
    with pytest.raises(ValueError):
        merge([{1: 2}, {3: 4}])


def test_merge_factory_keyword_controls_result_type():
    result = merge({'a': 1}, {'b': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1, 'b': 2}
    assert list(result) == ['a', 'b']


def test_merge_factory_applies_to_single_argument():
    result = merge({'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_merge_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as exc:
        merge({1: 2}, bogus=3)
    assert str(exc.value) == "merge() got an unexpected keyword argument 'bogus'"


def test_merge_unexpected_keyword_reports_last_one():
    with pytest.raises(TypeError) as exc:
        merge({}, a=1, b=2)
    assert str(exc.value) == "merge() got an unexpected keyword argument 'b'"


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sum_combines_values_per_key():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_func_receives_values_as_list_in_order():
    assert merge_with(lambda vs: vs, {'a': 1}, {'a': 2}, {'a': 3}) == {'a': [1, 2, 3]}


def test_merge_with_single_occurrence_still_passed_as_list():
    assert merge_with(lambda vs: vs, {1: 'a'}, {2: 'b'}) == {1: ['a'], 2: ['b']}


def test_merge_with_single_dict_wraps_each_value():
    assert merge_with(lambda vs: vs, {1: 'x'}) == {1: ['x']}


def test_merge_with_keys_ordered_by_first_appearance():
    result = merge_with(len, {2: 'a'}, {1: 'bb', 2: 'c'})
    assert result == {2: 2, 1: 1}
    assert list(result) == [2, 1]


def test_merge_with_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        merge_with(sum)


def test_merge_with_empty_dicts_give_empty_result():
    assert merge_with(sum, {}, {}) == {}
    assert merge_with(sum, {}) == {}


def test_merge_with_non_mapping_first_arg_is_used_as_collection():
    # Extra trailing dict is ignored, as in merge.
    assert merge_with(sum, [{1: 1}, {1: 2}], {1: 5}) == {1: 3}


def test_merge_with_single_list_argument_drops_second_dict():
    assert merge_with(sum, [{1: 1}], {1: 2}) == {1: 1}


def test_merge_with_single_non_mapping_argument_raises_attribute_error():
    with pytest.raises(AttributeError):
        merge_with(sum, [(1, 1)])


def test_merge_with_factory_controls_result_type():
    result = merge_with(sum, {'a': 1}, {'a': 2}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 3}


def test_merge_with_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as exc:
        merge_with(sum, {1: 1}, bogus=1)
    assert str(exc.value) == "merge_with() got an unexpected keyword argument 'bogus'"


def test_merge_with_propagates_func_exception():
    with pytest.raises(ZeroDivisionError):
        merge_with(lambda vs: 1 / 0, {1: 1})


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_each_value():
    assert valmap(lambda x: x * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_preserves_key_order():
    result = valmap(lambda x: x, {'b': 1, 'a': 2})
    assert list(result) == ['b', 'a']


def test_valmap_empty_dict():
    assert valmap(lambda x: x, {}) == {}


def test_valmap_calls_func_once_per_value_in_order():
    calls = []

    def record(v):
        calls.append(v)
        return v

    valmap(record, {'a': 1, 'b': 2})
    assert calls == [1, 2]


def test_valmap_does_not_mutate_input():
    src = {'a': 1}
    valmap(lambda x: x + 1, src)
    assert src == {'a': 1}


def test_valmap_factory_keyword():
    result = valmap(str, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': '1'}


def test_valmap_factory_positional():
    result = valmap(str, {'a': 1}, OrderedDict)
    assert type(result) is OrderedDict


def test_valmap_propagates_func_exception():
    with pytest.raises(ZeroDivisionError):
        valmap(lambda v: 1 / v, {'a': 0})


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_each_key():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_numeric_transform():
    assert keymap(lambda k: k + 1, {1: 'x'}) == {2: 'x'}


def test_keymap_collision_last_value_wins():
    assert keymap(lambda k: 0, {1: 'a', 2: 'b'}) == {0: 'b'}


def test_keymap_empty_dict():
    assert keymap(str.upper, {}) == {}


def test_keymap_factory_keyword():
    result = keymap(str.upper, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'A': 1}


def test_keymap_unhashable_result_raises_type_error():
    with pytest.raises(TypeError):
        keymap(lambda k: [k], {1: 2})


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    assert itemmap(lambda kv: (kv[1], kv[0]), {'a': 1, 'b': 2}) == {1: 'a', 2: 'b'}


def test_itemmap_reversed_builtin_swaps_pairs():
    assert itemmap(reversed, {'Alice': 10, 'Bob': 20}) == {10: 'Alice', 20: 'Bob'}


def test_itemmap_transforms_both_key_and_value():
    assert itemmap(lambda kv: (kv[0] * 2, kv[1] + 1), {1: 1}) == {2: 2}


def test_itemmap_func_receives_key_value_tuples():
    seen = []

    def record(item):
        seen.append(item)
        return item

    itemmap(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemmap_empty_dict():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_factory_keyword():
    result = itemmap(lambda kv: kv, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


def test_itemmap_non_pair_result_raises_value_error():
    # 'a' has length 1, so it cannot be unpacked as a (key, value) pair.
    with pytest.raises(ValueError):
        itemmap(lambda kv: kv[0], {'a': 1})


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_matches():
    assert valfilter(lambda v: v % 2 == 0, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_all_rejected_gives_empty():
    assert valfilter(lambda v: False, {'a': 1}) == {}


def test_valfilter_all_accepted_gives_equal_new_dict():
    src = {'a': 1, 'b': 2}
    result = valfilter(lambda v: True, src)
    assert result == src
    assert result is not src


def test_valfilter_empty_dict():
    assert valfilter(lambda v: True, {}) == {}


def test_valfilter_uses_truthiness_of_predicate_result():
    assert valfilter(lambda v: v, {'a': 0, 'b': 1, 'c': ''}) == {'b': 1}


def test_valfilter_predicate_receives_values():
    seen = []

    def record(v):
        seen.append(v)
        return True

    valfilter(record, {'a': 1, 'b': 2})
    assert seen == [1, 2]


def test_valfilter_factory_keyword():
    result = valfilter(lambda v: True, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_matches():
    assert keyfilter(lambda k: k % 2 == 0, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_not_values():
    assert keyfilter(lambda k: k == 'a', {'a': None}) == {'a': None}


def test_keyfilter_predicate_receives_keys_in_order():
    seen = []

    def record(k):
        seen.append(k)
        return False

    keyfilter(record, {'x': 1, 'y': 2})
    assert seen == ['x', 'y']


def test_keyfilter_empty_dict():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_factory_keyword():
    result = keyfilter(lambda k: True, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_uses_key_and_value_together():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_tuples_in_order():
    seen = []

    def record(item):
        seen.append(item)
        return True

    itemfilter(record, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_empty_dict():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_keyword():
    result = itemfilter(lambda item: True, {'a': 1}, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_overwrites_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_does_not_mutate_original_and_returns_new_object():
    src = {'x': 1}
    result = assoc(src, 'x', 2)
    assert src == {'x': 1}
    assert result is not src


def test_assoc_into_empty_dict():
    assert assoc({}, 'k', None) == {'k': None}


def test_assoc_factory_controls_result_type():
    result = assoc({'a': 1}, 'b', 2, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'a': 1, 'b': 2}


def test_assoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        assoc({}, [1], 2)


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_all_keys_gives_empty():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_copy():
    src = {'x': 1}
    result = dissoc(src)
    assert result == {'x': 1}
    assert result is not src


def test_dissoc_empty_dict_with_key():
    assert dissoc({}, 'a') == {}


def test_dissoc_duplicate_keys_removed_once():
    assert dissoc({'a': 1, 'b': 2}, 'a', 'a') == {'b': 2}


def test_dissoc_does_not_mutate_original():
    src = {'x': 1, 'y': 2}
    dissoc(src, 'y')
    assert src == {'x': 1, 'y': 2}


def test_dissoc_factory_controls_result_type():
    result = dissoc({'x': 1, 'y': 2}, 'y', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert result == {'x': 1}


def test_dissoc_unexpected_keyword_raises_type_error():
    with pytest.raises(TypeError) as exc:
        dissoc({'x': 1}, 'x', zz=1)
    assert str(exc.value) == "dissoc() got an unexpected keyword argument 'zz'"


@pytest.mark.parametrize("removed, fast_path", [(5, True), (6, False)])
def test_dissoc_threshold_selects_copy_or_rebuild_branch(removed, fast_path):
    # With len(d) == 10 the cutoff is len(keys) < 6.0.
    d = RecordingDict({'k%d' % i: i for i in range(10)})
    keys = ['k%d' % i for i in range(removed)]
    result = dissoc(d, *keys)

    assert result == {'k%d' % i: i for i in range(removed, 10)}
    assert len(d) == 10
    if fast_path:
        # copy-then-delete branch never indexes the source mapping
        assert d.getitem_calls == []
    else:
        # rebuild branch indexes the source once per remaining key
        assert sorted(d.getitem_calls) == sorted('k%d' % i for i in range(removed, 10))


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_single_key_present_passes_default_to_func():
    # Current behaviour: func receives `default`, not the stored value.
    result = update_in({'a': 0}, ['a'], lambda x: ('got', x), default='D')
    assert result == {'a': ('got', 'D')}


def test_update_in_single_key_present_default_none_is_passed():
    assert update_in({'a': 1}, ['a'], lambda x: x) == {'a': None}


def test_update_in_docstring_example_raises_type_error():
    # Docstring says {'a': 1}; actual code calls inc(None).
    def inc(x):
        return x + 1

    with pytest.raises(TypeError):
        update_in({'a': 0}, ['a'], inc)


def test_update_in_single_key_missing_raises_key_error():
    with pytest.raises(KeyError) as exc:
        update_in({}, ['a'], str, default='bar')
    assert exc.value.args == ('a',)


def test_update_in_nested_existing_path_copies_and_updates_leaf():
    src = {'a': {'b': 1}, 'c': 3}
    result = update_in(src, ['a', 'b'], lambda x: ('got', x), default='D')
    assert result == {'a': {'b': ('got', 'D')}, 'c': 3}
    assert src == {'a': {'b': 1}, 'c': 3}
    assert result['a'] is not src['a']


def test_update_in_accepts_tuple_keys():
    result = update_in({'a': {'b': 1}}, ('a', 'b'), lambda x: x, default='D')
    assert result == {'a': {'b': 'D'}}


def test_update_in_missing_leaf_raises_key_error():
    with pytest.raises(KeyError) as exc:
        update_in({'a': {}}, ['a', 'b'], str, default='x')
    assert exc.value.args == ('b',)


def test_update_in_missing_intermediate_raises_key_error_for_innermost_key():
    # Docstring example: update_in({}, [1, 2, 3], str, default="bar")
    with pytest.raises(KeyError) as exc:
        update_in({}, [1, 2, 3], str, default='bar')
    assert exc.value.args == (3,)


def test_update_in_missing_intermediate_on_nonempty_top_level():
    with pytest.raises(KeyError) as exc:
        update_in({1: 'foo'}, [2, 3, 4], lambda x: x + 1, 0)
    assert exc.value.args == (4,)


def test_update_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        update_in({'a': 1}, [], str)


def test_update_in_non_mapping_intermediate_raises_type_error():
    with pytest.raises(TypeError):
        update_in({'a': 5}, ['a', 'b'], str, 'D')


def test_update_in_factory_controls_result_and_nested_types():
    result = update_in({'a': {'b': 1}}, ['a', 'b'], lambda x: x, 'D', factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result['a']) is OrderedDict
    assert result == {'a': {'b': 'D'}}


def test_update_in_top_level_copy_is_independent_of_source():
    src = {'a': 1, 'b': 2}
    result = update_in(src, ['a'], lambda x: 'v')
    assert result == {'a': 'v', 'b': 2}
    assert src == {'a': 1, 'b': 2}


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_single_key_existing_replaces_value():
    assert assoc_in({'a': 1, 'b': 2}, ['a'], 9) == {'a': 9, 'b': 2}


def test_assoc_in_nested_existing_key_replaces_value_without_mutation():
    src = {'a': {'b': 1}}
    result = assoc_in(src, ['a', 'b'], 2)
    assert result == {'a': {'b': 2}}
    assert src == {'a': {'b': 1}}


def test_assoc_in_value_none_is_stored():
    assert assoc_in({'a': 1}, ['a'], None) == {'a': None}


def test_assoc_in_missing_top_level_key_raises_key_error():
    with pytest.raises(KeyError) as exc:
        assoc_in({}, ['a'], 1)
    assert exc.value.args == ('a',)


def test_assoc_in_missing_nested_key_raises_key_error():
    with pytest.raises(KeyError) as exc:
        assoc_in({'a': {}}, ['a', 'b'], 1)
    assert exc.value.args == ('b',)


def test_assoc_in_empty_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        assoc_in({'a': 1}, [], 5)


def test_assoc_in_factory_controls_result_type():
    result = assoc_in({'a': {'b': 1}}, ['a', 'b'], 2, factory=OrderedDict)
    assert type(result) is OrderedDict
    assert type(result['a']) is OrderedDict
    assert result == {'a': {'b': 2}}


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_dict_value():
    assert get_in(['a', 'b'], {'a': {'b': 1}}) == 1


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert get_in([], coll) is coll


def test_get_in_missing_key_returns_none_by_default():
    assert get_in(['x'], {}) is None


def test_get_in_missing_key_returns_custom_default():
    assert get_in(['x'], {}, default='D') == 'D'


def test_get_in_falsy_default_returned_positionally_and_by_keyword():
    assert get_in(['x'], {}, 0) == 0
    assert get_in(['x'], {}, default=0) == 0


def test_get_in_stored_none_is_returned_not_default():
    assert get_in(['a'], {'a': None}, default='D') is None


def test_get_in_list_indexing():
    assert get_in([0, 1], [[1, 2], [3, 4]]) == 2


def test_get_in_negative_list_index():
    assert get_in([-1], [1, 2, 3]) == 3


def test_get_in_string_indexing():
    assert get_in([0], 'abc') == 'a'


def test_get_in_index_out_of_range_returns_default():
    assert get_in([5], [1, 2], default='D') == 'D'


def test_get_in_non_integer_list_index_returns_default():
    assert get_in(['apple'], ['x']) is None


def test_get_in_unhashable_key_returns_default():
    assert get_in([[1]], {}, default='D') == 'D'


def test_get_in_traversing_non_container_returns_default():
    assert get_in(['a', 'b'], {'a': 5}) is None


def test_get_in_none_collection_returns_default():
    assert get_in(['a'], None) is None
    assert get_in(['a'], None, default='D') == 'D'


def test_get_in_missing_deep_key_returns_default():
    assert get_in(['a', 'b', 'c'], {'a': {}}, default='D') == 'D'


def test_get_in_accepts_iterator_of_keys():
    assert get_in(iter(['a', 'b']), {'a': {'b': 2}}) == 2


def test_get_in_no_default_raises_key_error():
    with pytest.raises(KeyError) as exc:
        get_in(['y'], {}, no_default=True)
    assert exc.value.args == ('y',)


def test_get_in_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([3], [1], no_default=True)


def test_get_in_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['a', 'b'], {'a': 5}, no_default=True)


def test_get_in_no_default_still_returns_found_value():
    assert get_in(['a'], {'a': 1}, no_default=True) == 1


def test_get_in_no_default_raises_even_when_default_given():
    with pytest.raises(KeyError):
        get_in(['x'], {}, default='D', no_default=True)


def test_get_in_uncaught_exception_propagates():
    with pytest.raises(ValueError):
        get_in(['x'], Raiser())

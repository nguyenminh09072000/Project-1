"""Regression tests for toolz.dicttoolz.

These tests pin the behaviour of the current implementation. Where the
implementation differs from the docstrings, the test asserts the actual
behaviour and says so in a comment. In particular, the update_in loop
tests document that the current code does not match the docstring examples.
"""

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
    _get_factory,
)


def inc(x):
    return x + 1


def _transaction():
    return {
        'name': 'Alice',
        'purchase': {
            'items': ['Apple', 'Orange'],
            'costs': [0.50, 1.25],
        },
        'credit card': '5555-1234-1234-1234',
    }


class _Raiser:
    def __getitem__(self, key):
        raise ValueError('boom')


# ---------------------------------------------------------------------------
# _get_factory
# ---------------------------------------------------------------------------

def test_get_factory_defaults_to_dict():
    assert _get_factory(merge, {}) is dict


def test_get_factory_returns_supplied_factory():
    assert _get_factory(merge, {'factory': OrderedDict}) is OrderedDict


def test_get_factory_pops_factory_from_kwargs():
    kwargs = {'factory': OrderedDict}
    _get_factory(merge, kwargs)
    assert kwargs == {}


def test_get_factory_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge, {'bogus': 1})
    assert str(excinfo.value) == (
        "merge() got an unexpected keyword argument 'bogus'")


def test_get_factory_reports_last_unexpected_kwarg():
    kwargs = {'a': 1, 'b': 2}
    with pytest.raises(TypeError) as excinfo:
        _get_factory(dissoc, kwargs)
    assert str(excinfo.value) == (
        "dissoc() got an unexpected keyword argument 'b'")


def test_get_factory_factory_plus_unexpected_kwarg_raises():
    kwargs = {'factory': OrderedDict, 'bad': 1}
    with pytest.raises(TypeError) as excinfo:
        _get_factory(merge_with, kwargs)
    assert str(excinfo.value) == (
        "merge_with() got an unexpected keyword argument 'bad'")


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dict_takes_precedence():
    assert merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_later_wins():
    assert merge({'a': 1}, {'b': 2}, {'a': 3, 'c': 4}) == {
        'a': 3, 'b': 2, 'c': 4}


def test_merge_single_dict_returns_copy():
    d = {'a': 1}
    result = merge(d)
    assert result == {'a': 1}
    assert result is not d
    assert type(result) is dict


def test_merge_single_empty_dict_returns_empty():
    assert merge({}) == {}


def test_merge_empty_dicts_return_empty():
    assert merge({}, {}) == {}


def test_merge_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        merge()


def test_merge_does_not_mutate_inputs():
    a = {'a': 1}
    b = {'b': 2}
    merge(a, b)
    assert a == {'a': 1}
    assert b == {'b': 2}


def test_merge_factory_keyword_returns_factory_type():
    result = merge({'a': 1}, {'b': 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert list(result.keys()) == ['a', 'b']
    assert result == {'a': 1, 'b': 2}


def test_merge_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge({'a': 1}, bogus=1)
    assert str(excinfo.value) == (
        "merge() got an unexpected keyword argument 'bogus'")


def test_merge_reports_last_unexpected_kwarg():
    with pytest.raises(TypeError) as excinfo:
        merge({}, a=1, b=2)
    assert str(excinfo.value) == (
        "merge() got an unexpected keyword argument 'b'")


def test_merge_first_arg_list_ignores_remaining_args():
    # Non-Mapping first argument with more than one argument: only the
    # contents of the first argument are merged; the second dict is dropped.
    result = merge([{'a': 1}, {'b': 2}], {'c': 3})
    assert result == {'a': 1, 'b': 2}


def test_merge_single_list_of_dicts_raises_value_error():
    # A single non-Mapping argument is not unpacked, so dict.update receives
    # the list itself and fails on its single-key dict elements.
    with pytest.raises(ValueError):
        merge([{'a': 1}, {'b': 2}])


def test_merge_single_list_of_pairs_builds_dict():
    assert merge([('a', 1), ('b', 2)]) == {'a': 1, 'b': 2}


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values():
    assert merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_values_in_dict_order():
    assert merge_with(list, {'a': 1}, {'a': 2}, {'a': 3}) == {'a': [1, 2, 3]}


def test_merge_with_key_in_one_dict_gets_singleton_list():
    assert merge_with(list, {'a': 1}, {'b': 2}) == {'a': [1], 'b': [2]}


def test_merge_with_result_key_order_is_first_seen():
    result = merge_with(list, {'b': 1}, {'a': 2, 'b': 3})
    assert list(result.keys()) == ['b', 'a']
    assert result == {'b': [1, 3], 'a': [2]}


def test_merge_with_func_receives_list_of_values():
    assert merge_with(len, {'k': 'xy'}, {'k': 'z'}) == {'k': 2}


def test_merge_with_three_dicts_sum():
    assert merge_with(sum, {'a': 1}, {'a': 2}, {'a': 3, 'b': 4}) == {
        'a': 6, 'b': 4}


def test_merge_with_empty_dicts_return_empty():
    assert merge_with(sum, {}, {}) == {}


def test_merge_with_single_empty_dict_returns_empty():
    assert merge_with(sum, {}) == {}


def test_merge_with_single_nonempty_dict_raises_attribute_error():
    # A single dict argument is unpacked to the dict itself, so iteration
    # yields its keys and d.items() fails on an int key.
    with pytest.raises(AttributeError):
        merge_with(sum, {1: 1})


def test_merge_with_single_list_of_dicts_works():
    assert merge_with(sum, [{1: 1}, {1: 2}]) == {1: 3}


def test_merge_with_first_arg_list_ignores_remaining_args():
    assert merge_with(sum, [{1: 1}], {1: 2}) == {1: 1}


def test_merge_with_no_arguments_raises_index_error():
    with pytest.raises(IndexError):
        merge_with(sum)


def test_merge_with_factory_keyword_returns_factory_type():
    result = merge_with(sum, {1: 1}, {1: 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 3}


def test_merge_with_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        merge_with(sum, {1: 1}, {1: 2}, bogus=1)
    assert str(excinfo.value) == (
        "merge_with() got an unexpected keyword argument 'bogus'")


def test_merge_with_kwarg_error_raised_before_single_dict_attribute_error():
    with pytest.raises(TypeError):
        merge_with(sum, {1: 1}, bogus=1)


def test_merge_with_does_not_mutate_inputs():
    a = {'a': 1}
    b = {'a': 2}
    merge_with(sum, a, b)
    assert a == {'a': 1}
    assert b == {'a': 2}


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_values():
    assert valmap(lambda v: v * 2, {'a': 1, 'b': 2}) == {'a': 2, 'b': 4}


def test_valmap_keeps_keys_unchanged():
    result = valmap(str, {'x': 1, 'y': 2})
    assert list(result.keys()) == ['x', 'y']
    assert result == {'x': '1', 'y': '2'}


def test_valmap_empty_dict_returns_empty():
    assert valmap(sum, {}) == {}


def test_valmap_factory_positional_argument():
    result = valmap(str, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': '1'}


def test_valmap_does_not_mutate_input():
    d = {'a': 1}
    valmap(inc, d)
    assert d == {'a': 1}


def test_valmap_none_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        valmap(str, None)


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_keys():
    assert keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_key_collision_later_value_wins():
    assert keymap(lambda k: 'same', {'a': 1, 'b': 2}) == {'same': 2}


def test_keymap_empty_dict_returns_empty():
    assert keymap(str.upper, {}) == {}


def test_keymap_factory_positional_argument():
    result = keymap(str.upper, {'a': 1}, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'A': 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_swaps_key_and_value():
    assert itemmap(lambda kv: (kv[1], kv[0]), {'a': 1, 'b': 2}) == {
        1: 'a', 2: 'b'}


def test_itemmap_transforms_key_and_value():
    assert itemmap(lambda kv: (kv[0].upper(), kv[1] * 10),
                   {'a': 1, 'b': 2}) == {'A': 10, 'B': 20}


def test_itemmap_empty_dict_returns_empty():
    assert itemmap(lambda kv: kv, {}) == {}


def test_itemmap_collision_later_item_wins():
    assert itemmap(lambda kv: ('k', kv[1]), {'a': 1, 'b': 2}) == {'k': 2}


def test_itemmap_pair_of_wrong_length_raises_value_error():
    with pytest.raises(ValueError):
        itemmap(lambda kv: (kv[0],), {'a': 1})


def test_itemmap_factory_keyword():
    result = itemmap(lambda kv: (kv[1], kv[0]), {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 'a'}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_matching_values():
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert valfilter(lambda x: x % 2 == 0, d) == {1: 2, 3: 4}


def test_valfilter_uses_truthiness_of_predicate_result():
    # Predicate returns a non-bool truthy/falsy value; only truthiness matters.
    assert valfilter(lambda v: v, {'a': 0, 'b': 1, 'c': ''}) == {'b': 1}


def test_valfilter_empty_dict_returns_empty():
    assert valfilter(bool, {}) == {}


def test_valfilter_no_match_returns_empty():
    assert valfilter(lambda v: False, {'a': 1}) == {}


def test_valfilter_all_match_returns_copy():
    d = {'a': 1, 'b': 2}
    result = valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_preserves_insertion_order():
    result = valfilter(lambda v: v > 0, {'c': 1, 'a': -1, 'b': 2})
    assert list(result.keys()) == ['c', 'b']


def test_valfilter_factory_positional_argument():
    result = valfilter(lambda v: v > 1, {'a': 1, 'b': 2}, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'b': 2}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_matching_keys():
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert keyfilter(lambda k: k % 2 == 0, d) == {2: 3, 4: 5}


def test_keyfilter_predicate_receives_keys_only():
    seen = []
    keyfilter(lambda k: seen.append(k) or True, {'a': 1, 'b': 2})
    assert seen == ['a', 'b']


def test_keyfilter_empty_dict_returns_empty():
    assert keyfilter(lambda k: True, {}) == {}


def test_keyfilter_no_match_returns_empty():
    assert keyfilter(lambda k: False, {'a': 1}) == {}


def test_keyfilter_factory_keyword():
    result = keyfilter(lambda k: k == 'a', {'a': 1, 'b': 2},
                       factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_keeps_matching_items():
    d = {1: 2, 2: 3, 3: 4, 4: 5}
    assert itemfilter(lambda item: item[0] % 2 == 0 and item[1] < 4, d) == {
        2: 3}


def test_itemfilter_predicate_receives_key_value_tuples():
    seen = []
    itemfilter(lambda item: seen.append(item) or True, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_empty_dict_returns_empty():
    assert itemfilter(lambda item: True, {}) == {}


def test_itemfilter_no_match_returns_empty():
    assert itemfilter(lambda item: False, {'a': 1}) == {}


def test_itemfilter_factory_positional_argument():
    result = itemfilter(lambda item: item[1] > 1, {'a': 1, 'b': 2},
                        OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'b': 2}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_overwrites_existing_key():
    assert assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key():
    assert assoc({'x': 1}, 'y', 3) == {'x': 1, 'y': 3}


def test_assoc_into_empty_dict():
    assert assoc({}, 'a', 1) == {'a': 1}


def test_assoc_does_not_mutate_input():
    d = {'x': 1}
    result = assoc(d, 'x', 2)
    assert d == {'x': 1}
    assert result is not d


def test_assoc_none_value_is_stored():
    result = assoc({}, 'a', None)
    assert 'a' in result
    assert result['a'] is None


def test_assoc_factory_positional_argument():
    result = assoc({'a': 1}, 'b', 2, OrderedDict)
    assert isinstance(result, OrderedDict)
    assert list(result.keys()) == ['a', 'b']


def test_assoc_factory_keyword_argument():
    result = assoc({'a': 1}, 'b', 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1, 'b': 2}


def test_assoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        assoc({}, ['k'], 1)


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_multiple_keys():
    assert dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_missing_key_is_ignored():
    assert dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_no_keys_returns_copy():
    d = {'a': 1}
    result = dissoc(d)
    assert result == {'a': 1}
    assert result is not d


def test_dissoc_key_from_empty_dict_returns_empty():
    assert dissoc({}, 'a') == {}


def test_dissoc_does_not_mutate_input():
    d = {'x': 1, 'y': 2}
    dissoc(d, 'y')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_duplicate_keys_removed_once():
    assert dissoc({'a': 1, 'b': 2}, 'a', 'a') == {'b': 2}


def test_dissoc_missing_keys_on_small_dict_are_ignored():
    # Takes the set-difference branch because 2 >= 1 * 0.6.
    assert dissoc({'a': 1}, 'x', 'y') == {'a': 1}


def test_dissoc_small_dict_uses_set_branch_boundary():
    # len(keys)=3, len(d)*0.6=3.0 -> 3 < 3.0 is False (set-difference branch).
    d = {1: 'a', 2: 'b', 3: 'c', 4: 'd', 5: 'e'}
    assert dissoc(d, 1, 2, 3) == {4: 'd', 5: 'e'}


def test_dissoc_small_dict_copy_branch_boundary():
    # len(keys)=2, len(d)*0.6=3.0 -> 2 < 3.0 is True (copy-and-delete branch).
    d = {1: 'a', 2: 'b', 3: 'c', 4: 'd', 5: 'e'}
    assert dissoc(d, 1, 2) == {3: 'c', 4: 'd', 5: 'e'}


def test_dissoc_removing_all_keys_returns_empty():
    d = {1: 'a', 2: 'b', 3: 'c', 4: 'd', 5: 'e'}
    assert dissoc(d, 1, 2, 3, 4, 5) == {}


def test_dissoc_copy_branch_preserves_original_order():
    d = {i: str(i) for i in range(10)}
    assert list(dissoc(d, 0).keys()) == list(range(1, 10))


def test_dissoc_copy_branch_multiple_keys_preserves_order():
    d = {i: str(i) for i in range(10)}
    assert list(dissoc(d, 0, 1).keys()) == list(range(2, 10))


def test_dissoc_unhashable_key_raises_type_error():
    with pytest.raises(TypeError):
        dissoc({'a': 1}, ['a'])


def test_dissoc_factory_keyword_argument():
    result = dissoc({'a': 1, 'b': 2}, 'a', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'b': 2}


def test_dissoc_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        dissoc({'a': 1}, 'a', bogus=1)
    assert str(excinfo.value) == (
        "dissoc() got an unexpected keyword argument 'bogus'")


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_single_key_replaces_existing_value():
    assert assoc_in({'a': 1}, ['a'], 2) == {'a': 2}


def test_assoc_in_single_key_missing_adds_value():
    assert assoc_in({}, ['a'], 2) == {'a': 2}


def test_assoc_in_single_key_other_keys_kept():
    assert assoc_in({'a': 1}, ['b'], 2) == {'a': 1, 'b': 2}


def test_assoc_in_two_keys_existing_intermediate():
    assert assoc_in({'a': {'b': 1}}, ['a', 'b'], 9) == {'a': {'b': 9}}


def test_assoc_in_two_keys_drops_sibling_values():
    # Current behaviour: the intermediate dict is rebuilt empty, so sibling
    # keys under 'a' are lost.
    assert assoc_in({'a': {'b': 1, 'c': 3}}, ['a', 'b'], 9) == {
        'a': {'b': 9}}


def test_assoc_in_missing_intermediate_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        assoc_in({}, ['a', 'b'], 9)
    assert excinfo.value.args == ('a',)


def test_assoc_in_no_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        assoc_in({'x': 1}, [], 5)


def test_assoc_in_does_not_mutate_input():
    d = {'a': 1}
    assoc_in(d, ['a'], 2)
    assert d == {'a': 1}


def test_assoc_in_none_value_is_stored():
    assert assoc_in({}, ['x'], None) == {'x': None}


def test_assoc_in_factory_keyword_argument():
    result = assoc_in({'a': 1}, ['a'], 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 2}


# ---------------------------------------------------------------------------
# update_in
#
# NOTE: The two-or-more-key paths below assert the current implementation's
# behaviour. The loop checks `k not in d` and then indexes `d[k]`, so a
# missing intermediate key raises KeyError, and an existing intermediate
# value is replaced by an empty dict. The docstring examples
# `update_in({}, [1, 2, 3], ...)` and `update_in({1: 'foo'}, [2, 3, 4], ...)`
# therefore currently raise KeyError rather than returning the documented
# nested dicts.
# ---------------------------------------------------------------------------

def test_update_in_single_key_applies_func():
    assert update_in({'a': 0}, ['a'], inc) == {'a': 1}


def test_update_in_single_key_leaves_other_keys():
    assert update_in({'a': 5, 'z': 9}, ['a'], lambda x: x * 2) == {
        'a': 10, 'z': 9}


def test_update_in_single_missing_key_uses_default():
    assert update_in({}, ['x'], str, default='bar') == {'x': 'bar'}


def test_update_in_single_missing_key_adds_func_of_default():
    assert update_in({'a': 1}, ['b'], inc, 0) == {'a': 1, 'b': 1}


def test_update_in_single_missing_key_default_none_passed_to_func():
    assert update_in({}, ['a'], lambda v: v) == {'a': None}


def test_update_in_single_missing_key_func_receives_default_object():
    result = update_in({}, ['x'], lambda v: ('got', v))
    assert result == {'x': ('got', None)}


def test_update_in_falsy_existing_value_is_used_not_default():
    assert update_in({'a': 0}, ['a'], lambda v: v + 5, 100) == {'a': 5}


def test_update_in_tuple_keys_accepted():
    assert update_in({'a': 1}, ('a',), inc) == {'a': 2}


def test_update_in_no_keys_raises_stop_iteration():
    with pytest.raises(StopIteration):
        update_in({}, [], inc)


def test_update_in_does_not_mutate_input():
    d = {'a': 0}
    update_in(d, ['a'], inc)
    assert d == {'a': 0}


def test_update_in_single_key_factory_keyword():
    result = update_in({'a': 1}, ['a'], inc, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 2}


def test_update_in_two_keys_existing_first_key_builds_nested_dict():
    assert update_in({'a': 1}, ['a', 'b'], inc, 0) == {'a': {'b': 1}}


def test_update_in_two_keys_func_gets_default_not_old_value():
    calls = []

    def record(x):
        calls.append(x)
        return x + 1

    update_in({'a': {'b': 5}}, ['a', 'b'], record, 0)
    assert calls == [0]


def test_update_in_two_keys_existing_nested_value_is_replaced():
    assert update_in({'a': {'b': 5}}, ['a', 'b'], inc, 0) == {'a': {'b': 1}}


def test_update_in_two_keys_drops_sibling_values():
    assert update_in({'a': {'b': 5, 'c': 7}}, ['a', 'b'], inc, 0) == {
        'a': {'b': 1}}


def test_update_in_two_keys_missing_first_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        update_in({'x': 1}, ['a', 'b'], inc, 0)
    assert excinfo.value.args == ('a',)


def test_update_in_empty_input_with_three_keys_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        update_in({}, [1, 2, 3], str, default='bar')
    assert excinfo.value.args == (1,)


def test_update_in_docstring_example_with_missing_k0_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        update_in({1: 'foo'}, [2, 3, 4], inc, 0)
    assert excinfo.value.args == (2,)


def test_update_in_three_keys_existing_first_key_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        update_in({'a': {'b': {'c': 1}}}, ['a', 'b', 'c'], inc, 0)
    assert excinfo.value.args == ('b',)


def test_update_in_two_keys_factory_used_for_nested_dict():
    result = update_in({'a': 1}, ['a', 'b'], inc, 0, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 1}}


def test_update_in_missing_single_key_factory_keyword():
    result = update_in({}, ['x'], inc, 0, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'x': 1}


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_dict_value():
    assert get_in(['a', 'b'], {'a': {'b': 1}}) == 1


def test_get_in_mixed_dict_and_list_path():
    assert get_in(['purchase', 'items', 0], _transaction()) == 'Apple'


def test_get_in_top_level_key():
    assert get_in(['name'], _transaction()) == 'Alice'


def test_get_in_empty_keys_returns_collection_itself():
    coll = {'a': 1}
    assert get_in([], coll) is coll


def test_get_in_missing_key_returns_none():
    assert get_in(['x'], {'a': 1}) is None


def test_get_in_missing_key_returns_given_default():
    sentinel = object()
    assert get_in(['x'], {'a': 1}, sentinel) is sentinel


def test_get_in_default_keyword_argument():
    assert get_in(['purchase', 'total'], _transaction(), default=0) == 0


def test_get_in_missing_key_no_default_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        get_in(['y'], {}, no_default=True)
    assert excinfo.value.args == ('y',)


def test_get_in_positional_no_default_raises_key_error():
    with pytest.raises(KeyError):
        get_in(['x'], {}, None, True)


def test_get_in_list_index_found():
    assert get_in([1], [10, 20]) == 20


def test_get_in_list_index_out_of_range_returns_none():
    assert get_in([5], [10, 20]) is None


def test_get_in_list_index_out_of_range_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([5], [10, 20], no_default=True)


def test_get_in_string_key_on_list_returns_none():
    assert get_in(['purchase', 'items', 'apple'], _transaction()) is None


def test_get_in_non_subscriptable_returns_none():
    assert get_in(['a'], 5) is None


def test_get_in_non_subscriptable_no_default_raises_type_error():
    with pytest.raises(TypeError):
        get_in(['a'], 5, no_default=True)


def test_get_in_non_subscriptable_intermediate_returns_none():
    assert get_in(['a', 'b'], {'a': 5}) is None


def test_get_in_unhashable_key_returns_none():
    assert get_in([['x']], {}) is None


def test_get_in_falsy_found_value_not_replaced_by_default():
    assert get_in(['a'], {'a': 0}, 'D') == 0


def test_get_in_none_found_value_not_replaced_by_default():
    assert get_in(['a'], {'a': None}, 'D') is None


def test_get_in_none_found_value_with_no_default_flag():
    assert get_in(['a'], {'a': None}, 'D', no_default=True) is None


def test_get_in_string_indexing_into_strings():
    assert get_in([0, 1], ['ab', 'cd']) == 'b'


def test_get_in_unexpected_exception_propagates():
    with pytest.raises(ValueError) as excinfo:
        get_in(['a'], _Raiser())
    assert str(excinfo.value) == 'boom'


def test_get_in_empty_collection_returns_default():
    assert get_in(['a'], {}, 'D') == 'D'

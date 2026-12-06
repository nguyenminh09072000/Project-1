import pytest
from collections import OrderedDict

import toolz.dicttoolz as dt


def _transaction():
    return {
        'name': 'Alice',
        'purchase': {'items': ['Apple', 'Orange'], 'costs': [0.50, 1.25]},
        'credit card': '5555-1234-1234-1234',
    }


def _inc(x):
    return x + 1


# ---------------------------------------------------------------------------
# module surface and private helper
# ---------------------------------------------------------------------------

def test_all_exports_exact_public_api():
    assert sorted(dt.__all__) == sorted([
        'merge', 'merge_with', 'valmap', 'keymap', 'itemmap',
        'valfilter', 'keyfilter', 'itemfilter',
        'assoc', 'dissoc', 'assoc_in', 'update_in', 'get_in',
    ])


def test_all_names_are_defined_and_callable():
    for name in dt.__all__:
        assert callable(getattr(dt, name))


def test_get_factory_defaults_to_dict_and_leaves_kwargs_empty():
    kwargs = {}
    assert dt._get_factory(dt.merge, kwargs) is dict
    assert kwargs == {}


def test_get_factory_returns_given_factory_and_consumes_it():
    kwargs = {'factory': OrderedDict}
    assert dt._get_factory(dt.merge, kwargs) is OrderedDict
    assert kwargs == {}


def test_get_factory_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"merge\(\) got an unexpected keyword argument 'bogus'"):
        dt._get_factory(dt.merge, {'bogus': 1})


def test_get_factory_unexpected_kwarg_alongside_factory_raises():
    kwargs = {'factory': OrderedDict, 'bogus': 1}
    with pytest.raises(TypeError,
                       match=r"dissoc\(\) got an unexpected keyword argument 'bogus'"):
        dt._get_factory(dt.dissoc, kwargs)


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge_two_dicts_combines_keys():
    assert dt.merge({1: 'one'}, {2: 'two'}) == {1: 'one', 2: 'two'}


def test_merge_later_dicts_take_precedence():
    assert dt.merge({1: 2, 3: 4}, {3: 3, 4: 4}) == {1: 2, 3: 3, 4: 4}


def test_merge_three_dicts_last_value_wins():
    assert dt.merge({'a': 1}, {'a': 2}, {'a': 3}) == {'a': 3}


def test_merge_returns_new_dict_and_leaves_inputs_unchanged():
    a = {1: 1}
    b = {2: 2}
    result = dt.merge(a, b)
    assert result == {1: 1, 2: 2}
    assert result is not a
    assert result is not b
    assert a == {1: 1}
    assert b == {2: 2}


def test_merge_empty_dicts_gives_empty_dict():
    assert dt.merge({}, {}) == {}


def test_merge_accepts_single_list_of_dicts():
    assert dt.merge([{1: 'one'}, {2: 'two'}]) == {1: 'one', 2: 'two'}


def test_merge_single_item_list_of_dicts_returns_copy():
    d = {1: 'one'}
    result = dt.merge([d])
    assert result == {1: 'one'}
    assert result is not d


def test_merge_single_dict_argument_returns_copy():
    d = {1: 'one'}
    result = dt.merge(d)
    assert result == {1: 'one'}
    assert result is not d


def test_merge_factory_controls_result_type():
    result = dt.merge({1: 2}, {3: 4}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 2, 3: 4}


def test_merge_factory_with_single_list_argument():
    result = dt.merge([{1: 2}], factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 2}


def test_merge_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"merge\(\) got an unexpected keyword argument 'bogus'"):
        dt.merge({1: 2}, {3: 4}, bogus=1)


# ---------------------------------------------------------------------------
# merge_with
# ---------------------------------------------------------------------------

def test_merge_with_sums_values_of_shared_keys():
    assert dt.merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20}) == {1: 11, 2: 22}


def test_merge_with_passes_all_values_in_argument_order():
    result = dt.merge_with(list, {1: 'a'}, {1: 'b'}, {1: 'c'})
    assert result == {1: ['a', 'b', 'c']}


def test_merge_with_calls_func_once_per_key_with_values_list():
    calls = []

    def f(vals):
        calls.append(list(vals))
        return sum(vals)

    result = dt.merge_with(f, {1: 1, 2: 2}, {1: 3})
    assert result == {1: 4, 2: 2}
    assert calls == [[1, 3], [2]]


def test_merge_with_keys_present_in_one_dict_get_single_element_list():
    seen = []

    def f(vals):
        seen.append(list(vals))
        return vals[0]

    result = dt.merge_with(f, {'a': 1}, {'b': 2})
    assert result == {'a': 1, 'b': 2}
    assert seen == [[1], [2]]


def test_merge_with_single_list_of_dicts_combines_values():
    assert dt.merge_with(sum, [{1: 1}, {1: 2}]) == {1: 3}


def test_merge_with_single_dict_applies_func_to_single_element_list():
    assert dt.merge_with(sum, {1: 5}) == {1: 5}


def test_merge_with_empty_dicts_gives_empty_dict():
    assert dt.merge_with(sum, {}, {}) == {}


def test_merge_with_does_not_mutate_inputs():
    a = {1: 1}
    result = dt.merge_with(sum, a, a)
    assert result == {1: 2}
    assert a == {1: 1}


def test_merge_with_factory_controls_result_type():
    result = dt.merge_with(sum, {1: 1}, {1: 2}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 3}


def test_merge_with_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"merge_with\(\) got an unexpected keyword argument 'bogus'"):
        dt.merge_with(sum, {1: 1}, {1: 2}, bogus=1)


# ---------------------------------------------------------------------------
# valmap
# ---------------------------------------------------------------------------

def test_valmap_applies_func_to_each_value():
    assert dt.valmap(lambda x: x + 1, {'a': 1, 'b': 2}) == {'a': 2, 'b': 3}


def test_valmap_keeps_keys_unchanged():
    assert dt.valmap(str, {1: 1, 2: 2}) == {1: '1', 2: '2'}


def test_valmap_empty_dict_gives_empty_dict():
    assert dt.valmap(str, {}) == {}


def test_valmap_returns_new_dict_and_leaves_input_unchanged():
    d = {'a': 1}
    result = dt.valmap(lambda x: x * 2, d)
    assert result == {'a': 2}
    assert result is not d
    assert d == {'a': 1}


def test_valmap_factory_controls_result_type():
    result = dt.valmap(str, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': '1'}


# ---------------------------------------------------------------------------
# keymap
# ---------------------------------------------------------------------------

def test_keymap_applies_func_to_each_key():
    assert dt.keymap(str.upper, {'a': 1, 'b': 2}) == {'A': 1, 'B': 2}


def test_keymap_keeps_values_unchanged_by_identity():
    v = [1, 2]
    result = dt.keymap(str.upper, {'a': v})
    assert result['A'] is v


def test_keymap_colliding_new_keys_keep_last_value():
    assert dt.keymap(lambda k: 'x', {'a': 1, 'b': 2}) == {'x': 2}


def test_keymap_empty_dict_gives_empty_dict():
    assert dt.keymap(str.upper, {}) == {}


def test_keymap_factory_controls_result_type():
    result = dt.keymap(str.upper, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'A': 1}


# ---------------------------------------------------------------------------
# itemmap
# ---------------------------------------------------------------------------

def test_itemmap_func_returns_swapped_pairs():
    result = dt.itemmap(lambda kv: (kv[1], kv[0]), {'Alice': 10, 'Bob': 20})
    assert result == {10: 'Alice', 20: 'Bob'}


def test_itemmap_func_receives_key_value_tuples():
    seen = []

    def f(item):
        seen.append(item)
        return item

    dt.itemmap(f, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemmap_can_transform_key_and_value_independently():
    assert dt.itemmap(lambda kv: (kv[0] * 2, kv[1] + 1), {1: 1}) == {2: 2}


def test_itemmap_empty_dict_gives_empty_dict():
    assert dt.itemmap(lambda kv: kv, {}) == {}


def test_itemmap_factory_controls_result_type():
    result = dt.itemmap(lambda kv: kv, {'a': 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


# ---------------------------------------------------------------------------
# valfilter
# ---------------------------------------------------------------------------

def test_valfilter_keeps_items_whose_value_satisfies_predicate():
    iseven = lambda x: x % 2 == 0
    assert dt.valfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {1: 2, 3: 4}


def test_valfilter_uses_truthiness_of_predicate_result():
    assert dt.valfilter(bool, {1: 0, 2: 'x', 3: None, 4: []}) == {2: 'x'}


def test_valfilter_no_match_gives_empty_dict():
    assert dt.valfilter(lambda v: v > 100, {1: 1, 2: 2}) == {}


def test_valfilter_all_match_gives_copy():
    d = {1: 1, 2: 2}
    result = dt.valfilter(lambda v: True, d)
    assert result == d
    assert result is not d


def test_valfilter_empty_dict_gives_empty_dict():
    assert dt.valfilter(lambda v: True, {}) == {}


def test_valfilter_factory_controls_result_type():
    result = dt.valfilter(lambda v: v > 0, {1: 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 1}


# ---------------------------------------------------------------------------
# keyfilter
# ---------------------------------------------------------------------------

def test_keyfilter_keeps_items_whose_key_satisfies_predicate():
    iseven = lambda x: x % 2 == 0
    assert dt.keyfilter(iseven, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3, 4: 5}


def test_keyfilter_falsy_key_is_tested_by_truthiness():
    assert dt.keyfilter(bool, {0: 'a', 1: 'b'}) == {1: 'b'}


def test_keyfilter_no_match_gives_empty_dict():
    assert dt.keyfilter(lambda k: False, {1: 1}) == {}


def test_keyfilter_empty_dict_gives_empty_dict():
    assert dt.keyfilter(lambda k: True, {}) == {}


def test_keyfilter_factory_controls_result_type():
    result = dt.keyfilter(lambda k: True, {1: 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 1}


# ---------------------------------------------------------------------------
# itemfilter
# ---------------------------------------------------------------------------

def test_itemfilter_predicate_on_key_and_value_pair():
    def isvalid(item):
        k, v = item
        return k % 2 == 0 and v < 4

    assert dt.itemfilter(isvalid, {1: 2, 2: 3, 3: 4, 4: 5}) == {2: 3}


def test_itemfilter_predicate_receives_tuples():
    seen = []

    def f(item):
        seen.append(item)
        return False

    dt.itemfilter(f, {'a': 1, 'b': 2})
    assert seen == [('a', 1), ('b', 2)]


def test_itemfilter_compares_key_against_value():
    result = dt.itemfilter(lambda item: item[0] > item[1], {1: 0, 3: 2, 2: 5})
    assert result == {1: 0, 3: 2}


def test_itemfilter_empty_dict_gives_empty_dict():
    assert dt.itemfilter(lambda item: True, {}) == {}


def test_itemfilter_factory_controls_result_type():
    result = dt.itemfilter(lambda item: True, {1: 1}, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {1: 1}


# ---------------------------------------------------------------------------
# assoc
# ---------------------------------------------------------------------------

def test_assoc_overwrites_existing_key():
    assert dt.assoc({'x': 1}, 'x', 2) == {'x': 2}


def test_assoc_adds_new_key_and_does_not_mutate_original():
    original = {'x': 1}
    result = dt.assoc(original, 'y', 3)
    assert result == {'x': 1, 'y': 3}
    assert original == {'x': 1}


def test_assoc_returns_new_object():
    d = {'x': 1}
    result = dt.assoc(d, 'x', 1)
    assert result is not d


def test_assoc_into_empty_dict():
    assert dt.assoc({}, 'a', 1) == {'a': 1}


def test_assoc_value_none_is_stored():
    result = dt.assoc({}, 'k', None)
    assert 'k' in result
    assert result['k'] is None


def test_assoc_factory_controls_result_type():
    result = dt.assoc({'x': 1}, 'y', 2, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'x': 1, 'y': 2}


# ---------------------------------------------------------------------------
# dissoc
# ---------------------------------------------------------------------------

def test_dissoc_removes_single_key():
    assert dt.dissoc({'x': 1, 'y': 2}, 'y') == {'x': 1}


def test_dissoc_removes_multiple_keys():
    assert dt.dissoc({'x': 1, 'y': 2}, 'y', 'x') == {}


def test_dissoc_ignores_missing_key():
    assert dt.dissoc({'x': 1}, 'y') == {'x': 1}


def test_dissoc_missing_key_on_empty_dict():
    assert dt.dissoc({}, 'a') == {}


def test_dissoc_no_keys_returns_copy():
    d = {'a': 1}
    result = dt.dissoc(d)
    assert result == {'a': 1}
    assert result is not d


def test_dissoc_does_not_mutate_original():
    d = {'x': 1, 'y': 2}
    dt.dissoc(d, 'x')
    assert d == {'x': 1, 'y': 2}


def test_dissoc_small_key_count_relative_to_size():
    d = {i: i for i in range(10)}
    assert dt.dissoc(d, 0, 1, 2, 3, 4) == {i: i for i in range(5, 10)}


def test_dissoc_large_key_count_relative_to_size():
    d = {i: i for i in range(10)}
    assert dt.dissoc(d, 0, 1, 2, 3, 4, 5) == {i: i for i in range(6, 10)}


def test_dissoc_mixed_present_and_missing_keys_small_count():
    d = {i: i for i in range(10)}
    assert dt.dissoc(d, 0, 'missing') == {i: i for i in range(1, 10)}


def test_dissoc_mixed_present_and_missing_keys_large_count():
    d = {i: i for i in range(10)}
    assert dt.dissoc(d, 0, 1, 2, 3, 4, 'missing') == {i: i for i in range(5, 10)}


def test_dissoc_factory_controls_result_type_first_branch():
    result = dt.dissoc({'a': 1, 'b': 2}, 'a', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'b': 2}


def test_dissoc_factory_controls_result_type_second_branch():
    result = dt.dissoc({'a': 1}, 'b', factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert result == {'a': 1}


def test_dissoc_unexpected_kwarg_raises_type_error():
    with pytest.raises(TypeError,
                       match=r"dissoc\(\) got an unexpected keyword argument 'bogus'"):
        dt.dissoc({'a': 1}, 'a', bogus=1)


# ---------------------------------------------------------------------------
# update_in
# ---------------------------------------------------------------------------

def test_update_in_top_level_key_applies_func():
    assert dt.update_in({'a': 0}, ['a'], _inc) == {'a': 1}


def test_update_in_nested_key_applies_func_to_leaf_only():
    d = {'a': {'b': 1, 'c': 2}}
    assert dt.update_in(d, ['a', 'b'], lambda x: x + 10) == {'a': {'b': 11, 'c': 2}}


def test_update_in_does_not_mutate_original():
    d = {'a': {'b': 1}}
    dt.update_in(d, ['a', 'b'], lambda x: x + 10)
    assert d == {'a': {'b': 1}}


def test_update_in_returned_nested_dict_is_a_copy():
    d = {'a': {'b': 1}}
    result = dt.update_in(d, ['a', 'b'], _inc)
    assert result['a'] is not d['a']


def test_update_in_existing_key_ignores_default():
    assert dt.update_in({'a': 5}, ['a'], lambda x: x * 2, default=100) == {'a': 10}


def test_update_in_missing_top_level_key_uses_default():
    assert dt.update_in({'a': 1}, ['b'], _inc, default=10) == {'a': 1, 'b': 11}


def test_update_in_missing_key_with_default_none_passes_none():
    assert dt.update_in({'a': 1}, ['b'], lambda x: x) == {'a': 1, 'b': None}


def test_update_in_creates_nested_dicts_for_missing_path():
    assert dt.update_in({}, [1, 2, 3], str, default='bar') == {1: {2: {3: 'bar'}}}


def test_update_in_creates_only_missing_tail_of_path():
    assert dt.update_in({1: 'foo'}, [2, 3, 4], _inc, 0) == {1: 'foo', 2: {3: {4: 1}}}


def test_update_in_sums_nested_list_value():
    expected = {
        'name': 'Alice',
        'purchase': {'items': ['Apple', 'Orange'], 'costs': 1.75},
        'credit card': '5555-1234-1234-1234',
    }
    assert dt.update_in(_transaction(), ['purchase', 'costs'], sum) == expected


def test_update_in_accepts_tuple_keys():
    assert dt.update_in({'a': {'b': 1}}, ('a', 'b'), _inc) == {'a': {'b': 2}}


def test_update_in_factory_used_for_existing_levels():
    result = dt.update_in({'a': {'b': 1}}, ['a', 'b'], _inc, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result['a']['b'] == 2


def test_update_in_factory_used_for_created_levels():
    result = dt.update_in({}, ['a', 'b'], lambda x: x, default=1, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 1}}


# ---------------------------------------------------------------------------
# assoc_in
# ---------------------------------------------------------------------------

def test_assoc_in_replaces_existing_top_level_value():
    assert dt.assoc_in({'a': 1}, ['a'], 2) == {'a': 2}


def test_assoc_in_replaces_existing_nested_value():
    d = {'a': {'b': 1, 'c': 2}}
    assert dt.assoc_in(d, ['a', 'b'], 5) == {'a': {'b': 5, 'c': 2}}


def test_assoc_in_adds_new_top_level_key():
    assert dt.assoc_in({'a': 1}, ['b'], 2) == {'a': 1, 'b': 2}


def test_assoc_in_creates_nested_path_in_empty_dict():
    assert dt.assoc_in({}, ['x', 'y'], 3) == {'x': {'y': 3}}


def test_assoc_in_creates_deeper_path_under_existing_key():
    assert dt.assoc_in({'x': {}}, ['x', 'y', 'z'], 1) == {'x': {'y': {'z': 1}}}


def test_assoc_in_does_not_mutate_original():
    d = {'a': {'b': 1}}
    dt.assoc_in(d, ['a', 'b'], 2)
    assert d == {'a': {'b': 1}}


def test_assoc_in_value_none_is_stored():
    assert dt.assoc_in({'a': 1}, ['a'], None) == {'a': None}


def test_assoc_in_factory_controls_result_type():
    result = dt.assoc_in({'a': {}}, ['a', 'b'], 1, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert isinstance(result['a'], OrderedDict)
    assert result == {'a': {'b': 1}}


# ---------------------------------------------------------------------------
# get_in
# ---------------------------------------------------------------------------

def test_get_in_nested_dict_and_list_path():
    assert dt.get_in(['purchase', 'items', 0], _transaction()) == 'Apple'


def test_get_in_top_level_key():
    assert dt.get_in(['name'], _transaction()) == 'Alice'


def test_get_in_missing_key_returns_default_none():
    assert dt.get_in(['purchase', 'total'], _transaction()) is None


def test_get_in_missing_key_returns_custom_default():
    assert dt.get_in(['purchase', 'total'], _transaction(), 0) == 0


def test_get_in_string_index_on_list_returns_default():
    assert dt.get_in(['purchase', 'items', 'apple'], _transaction()) is None


def test_get_in_out_of_range_index_returns_default():
    assert dt.get_in(['purchase', 'items', 10], _transaction()) is None


def test_get_in_empty_keys_returns_collection_itself():
    t = _transaction()
    assert dt.get_in([], t) is t


def test_get_in_falsy_found_value_is_not_replaced_by_default():
    assert dt.get_in(['a'], {'a': 0}, default=5) == 0


def test_get_in_found_none_value_is_returned():
    assert dt.get_in(['a'], {'a': None}, default=5) is None


def test_get_in_none_collection_returns_default():
    assert dt.get_in(['a'], None, default=3) == 3


def test_get_in_accepts_tuple_keys():
    assert dt.get_in(('purchase', 'items', 1), _transaction()) == 'Orange'


def test_get_in_accepts_iterator_keys():
    assert dt.get_in(iter(['a', 'b']), {'a': {'b': 2}}) == 2


def test_get_in_no_default_found_value_is_returned():
    assert dt.get_in(['a'], {'a': 1}, no_default=True) == 1


def test_get_in_no_default_missing_key_raises_key_error():
    with pytest.raises(KeyError) as exc:
        dt.get_in(['y'], {}, no_default=True)
    assert exc.value.args == ('y',)


def test_get_in_no_default_ignores_default_and_raises():
    with pytest.raises(KeyError):
        dt.get_in(['y'], {}, default=7, no_default=True)


def test_get_in_no_default_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        dt.get_in([0, 5], [[1]], no_default=True)


def test_get_in_no_default_type_error_raises():
    with pytest.raises(TypeError):
        dt.get_in(['a', 'b'], {'a': 1}, no_default=True)


def test_get_in_positional_default_is_returned_when_missing():
    assert dt.get_in(['x'], {}, 'd') == 'd'

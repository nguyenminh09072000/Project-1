import collections
import types

import pytest

from flutils.namedtupleutils import to_namedtuple


def _is_namedtuple(value):
    return isinstance(value, tuple) and hasattr(value, '_fields')


# --- dict conversion ---

def test_to_namedtuple_dict_returns_namedtuple():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert _is_namedtuple(result)


def test_to_namedtuple_dict_attributes_accessible():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_dict_repr_matches_documented_example():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert repr(result) == 'NamedTuple(a=1, b=2)'


def test_to_namedtuple_dict_fields_sorted_alphabetically():
    result = to_namedtuple({'b': 2, 'c': 3, 'a': 1})
    assert result._fields == ('a', 'b', 'c')


def test_to_namedtuple_dict_fields_sorted_regardless_of_insertion_order():
    result = to_namedtuple({'z': 26, 'a': 1, 'm': 13})
    assert result._fields == ('a', 'm', 'z')


def test_to_namedtuple_dict_empty_returns_empty_namedtuple():
    result = to_namedtuple({})
    assert _is_namedtuple(result)
    assert result._fields == ()
    assert len(result) == 0


def test_to_namedtuple_dict_single_key():
    result = to_namedtuple({'only': 'value'})
    assert result._fields == ('only',)
    assert result.only == 'value'


def test_to_namedtuple_dict_nested_dict_value_converted():
    result = to_namedtuple({'a': {'b': 1}})
    assert _is_namedtuple(result.a)
    assert result.a.b == 1


def test_to_namedtuple_dict_deeply_nested_dicts_converted():
    result = to_namedtuple({'a': {'b': {'c': 3}}})
    assert _is_namedtuple(result.a.b)
    assert result.a.b.c == 3


def test_to_namedtuple_dict_does_not_modify_input():
    source = {'b': {'x': 1}, 'a': 2}
    to_namedtuple(source)
    assert source == {'b': {'x': 1}, 'a': 2}
    assert isinstance(source['b'], dict)


def test_to_namedtuple_dict_list_value_contents_converted():
    result = to_namedtuple({'a': [{'b': 1}]})
    assert isinstance(result.a, list)
    assert _is_namedtuple(result.a[0])
    assert result.a[0].b == 1


# --- OrderedDict conversion ---

def test_to_namedtuple_ordereddict_keeps_insertion_order():
    od = collections.OrderedDict([('b', 2), ('a', 1)])
    result = to_namedtuple(od)
    assert _is_namedtuple(result)
    assert result._fields == ('b', 'a')


def test_to_namedtuple_ordereddict_values_accessible():
    od = collections.OrderedDict([('z', 26), ('m', 13), ('a', 1)])
    result = to_namedtuple(od)
    assert result._fields == ('z', 'm', 'a')
    assert result.z == 26
    assert result.m == 13
    assert result.a == 1


def test_to_namedtuple_ordereddict_nested_dict_converted():
    od = collections.OrderedDict([('outer', {'inner': 5})])
    result = to_namedtuple(od)
    assert _is_namedtuple(result.outer)
    assert result.outer.inner == 5


# --- SimpleNamespace conversion ---

def test_to_namedtuple_simplenamespace_returns_namedtuple():
    ns = types.SimpleNamespace(a=1, b=2)
    result = to_namedtuple(ns)
    assert _is_namedtuple(result)
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_simplenamespace_fields_sorted_alphabetically():
    ns = types.SimpleNamespace(c=3, a=1, b=2)
    result = to_namedtuple(ns)
    assert result._fields == ('a', 'b', 'c')


# --- underscore identifiers ---

def test_to_namedtuple_dict_underscore_key_not_a_field():
    # Keys starting with an underscore cannot be namedtuple attributes.
    result = to_namedtuple({'a': 1, '_hidden': 2})
    assert '_hidden' not in result._fields
    assert result.a == 1


# --- list conversion ---

def test_to_namedtuple_list_returns_list():
    result = to_namedtuple([{'a': 1}])
    assert isinstance(result, list)


def test_to_namedtuple_list_items_converted():
    result = to_namedtuple([{'a': 1}, {'b': 2}])
    assert len(result) == 2
    assert _is_namedtuple(result[0])
    assert _is_namedtuple(result[1])
    assert result[0].a == 1
    assert result[1].b == 2


def test_to_namedtuple_list_returns_new_list_object():
    source = [{'a': 1}]
    result = to_namedtuple(source)
    assert result is not source


def test_to_namedtuple_list_does_not_modify_input():
    source = [{'a': 1}, 5]
    to_namedtuple(source)
    assert source == [{'a': 1}, 5]
    assert isinstance(source[0], dict)


def test_to_namedtuple_list_unconvertible_items_kept():
    result = to_namedtuple([1, 'two', 3.0])
    assert result == [1, 'two', 3.0]


def test_to_namedtuple_list_mixed_items():
    result = to_namedtuple([{'a': 1}, 5])
    assert _is_namedtuple(result[0])
    assert result[0].a == 1
    assert result[1] == 5


def test_to_namedtuple_list_empty_returns_empty_list():
    result = to_namedtuple([])
    assert result == []
    assert isinstance(result, list)


def test_to_namedtuple_list_nested_list_items_converted():
    result = to_namedtuple([[{'a': 1}]])
    assert isinstance(result, list)
    assert isinstance(result[0], list)
    assert _is_namedtuple(result[0][0])
    assert result[0][0].a == 1


# --- tuple conversion ---

def test_to_namedtuple_tuple_returns_tuple():
    result = to_namedtuple(({'a': 1},))
    assert isinstance(result, tuple)
    assert not _is_namedtuple(result)


def test_to_namedtuple_tuple_items_converted():
    result = to_namedtuple(({'a': 1}, {'b': 2}))
    assert len(result) == 2
    assert _is_namedtuple(result[0])
    assert _is_namedtuple(result[1])
    assert result[0].a == 1
    assert result[1].b == 2


def test_to_namedtuple_tuple_unconvertible_items_kept():
    result = to_namedtuple((1, 'two'))
    assert result == (1, 'two')


def test_to_namedtuple_tuple_empty_returns_empty_tuple():
    result = to_namedtuple(())
    assert result == ()
    assert isinstance(result, tuple)


def test_to_namedtuple_tuple_does_not_modify_input():
    source = ({'a': 1},)
    to_namedtuple(source)
    assert isinstance(source[0], dict)


# --- combined structures ---

def test_to_namedtuple_list_of_dicts_with_nested_dicts():
    result = to_namedtuple([{'outer': {'inner': 'x'}}])
    assert _is_namedtuple(result[0])
    assert _is_namedtuple(result[0].outer)
    assert result[0].outer.inner == 'x'

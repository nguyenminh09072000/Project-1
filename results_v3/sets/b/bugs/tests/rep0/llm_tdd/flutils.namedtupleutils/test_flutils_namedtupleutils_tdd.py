import collections
import types

import pytest

from flutils.namedtupleutils import to_namedtuple


def is_namedtuple(value):
    return isinstance(value, tuple) and hasattr(value, "_fields")


# ---------- dict conversion ----------

def test_to_namedtuple_dict_returns_namedtuple():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert is_namedtuple(result)


def test_to_namedtuple_dict_values_become_attributes():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_dict_example_from_docs():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert result == (1, 2)
    assert result._fields == ('a', 'b')


def test_to_namedtuple_dict_fields_sorted_alphabetically():
    result = to_namedtuple({'b': 1, 'c': 2, 'a': 3})
    assert result._fields == ('a', 'b', 'c')


def test_to_namedtuple_dict_nested_dict_is_converted():
    result = to_namedtuple({'outer': {'inner': 5}})
    assert is_namedtuple(result.outer)
    assert result.outer.inner == 5


def test_to_namedtuple_dict_nested_dict_in_list_value_is_converted():
    result = to_namedtuple({'items': [{'x': 1}, {'x': 2}]})
    assert isinstance(result.items, list)
    assert all(is_namedtuple(item) for item in result.items)
    assert [item.x for item in result.items] == [1, 2]


def test_to_namedtuple_dict_does_not_mutate_input():
    original = {'b': {'z': 1}, 'a': 2}
    to_namedtuple(original)
    assert original == {'b': {'z': 1}, 'a': 2}
    assert isinstance(original['b'], dict)


# ---------- OrderedDict conversion ----------

def test_to_namedtuple_ordereddict_keeps_key_order():
    od = collections.OrderedDict([('z', 1), ('a', 2), ('m', 3)])
    result = to_namedtuple(od)
    assert is_namedtuple(result)
    assert result._fields == ('z', 'a', 'm')


def test_to_namedtuple_ordereddict_values_accessible():
    od = collections.OrderedDict([('z', 1), ('a', 2)])
    result = to_namedtuple(od)
    assert result.z == 1
    assert result.a == 2


# ---------- SimpleNamespace conversion ----------

def test_to_namedtuple_simplenamespace_returns_namedtuple():
    ns = types.SimpleNamespace(b=2, a=1)
    result = to_namedtuple(ns)
    assert is_namedtuple(result)


def test_to_namedtuple_simplenamespace_fields_sorted_alphabetically():
    ns = types.SimpleNamespace(c=3, a=1, b=2)
    result = to_namedtuple(ns)
    assert result._fields == ('a', 'b', 'c')
    assert result.a == 1
    assert result.b == 2
    assert result.c == 3


# ---------- list conversion ----------

def test_to_namedtuple_list_returns_list():
    result = to_namedtuple([{'a': 1}])
    assert isinstance(result, list)


def test_to_namedtuple_list_items_converted():
    result = to_namedtuple([{'a': 1}, {'b': 2}])
    assert len(result) == 2
    assert is_namedtuple(result[0])
    assert is_namedtuple(result[1])
    assert result[0].a == 1
    assert result[1].b == 2


def test_to_namedtuple_list_unconvertible_items_remain():
    result = to_namedtuple([{'a': 1}, 42, 'text'])
    assert is_namedtuple(result[0])
    assert result[1] == 42
    assert result[2] == 'text'


def test_to_namedtuple_list_does_not_mutate_input():
    original = [{'a': 1}, {'b': 2}]
    result = to_namedtuple(original)
    assert result is not original
    assert original == [{'a': 1}, {'b': 2}]
    assert isinstance(original[0], dict)


def test_to_namedtuple_empty_list_returns_empty_list():
    result = to_namedtuple([])
    assert result == []
    assert isinstance(result, list)


# ---------- tuple conversion ----------

def test_to_namedtuple_tuple_returns_tuple():
    result = to_namedtuple(({'a': 1},))
    assert type(result) is tuple


def test_to_namedtuple_tuple_items_converted():
    result = to_namedtuple(({'a': 1}, {'b': 2}))
    assert len(result) == 2
    assert is_namedtuple(result[0])
    assert is_namedtuple(result[1])
    assert result[0].a == 1
    assert result[1].b == 2


def test_to_namedtuple_tuple_unconvertible_items_remain():
    result = to_namedtuple(({'a': 1}, 7))
    assert is_namedtuple(result[0])
    assert result[1] == 7


# ---------- nested containers ----------

def test_to_namedtuple_list_of_lists_converts_inner_dicts():
    result = to_namedtuple([[{'a': 1}], [{'b': 2}]])
    assert isinstance(result, list)
    assert isinstance(result[0], list)
    assert is_namedtuple(result[0][0])
    assert result[1][0].b == 2

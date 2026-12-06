import collections
import types

import pytest

from flutils.namedtupleutils import to_namedtuple


# --- dict ---------------------------------------------------------------

def test_to_namedtuple_dict_example_returns_attributes():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_dict_returns_tuple_instance():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert isinstance(result, tuple)


def test_to_namedtuple_dict_fields_sorted_alphabetically():
    result = to_namedtuple({'b': 2, 'c': 3, 'a': 1})
    assert result._fields == ('a', 'b', 'c')


def test_to_namedtuple_dict_fields_sorted_regardless_of_insertion_order():
    result = to_namedtuple({'z': 26, 'm': 13, 'a': 1})
    assert result._fields == ('a', 'm', 'z')


def test_to_namedtuple_dict_values_preserved():
    result = to_namedtuple({'x': 'hello', 'y': 3.5})
    assert result.x == 'hello'
    assert result.y == 3.5


def test_to_namedtuple_dict_nested_dict_becomes_namedtuple():
    result = to_namedtuple({'outer': {'inner': 5}})
    assert isinstance(result.outer, tuple)
    assert result.outer.inner == 5


def test_to_namedtuple_dict_nested_dict_fields_sorted():
    result = to_namedtuple({'outer': {'z': 1, 'a': 2}})
    assert result.outer._fields == ('a', 'z')


def test_to_namedtuple_dict_deeply_nested_dicts_converted():
    result = to_namedtuple({'a': {'b': {'c': 'deep'}}})
    assert result.a.b.c == 'deep'
    assert isinstance(result.a, tuple)
    assert isinstance(result.a.b, tuple)


def test_to_namedtuple_dict_list_value_items_converted():
    result = to_namedtuple({'items': [{'x': 1}, {'x': 2}]})
    assert isinstance(result.items, list)
    assert result.items[0].x == 1
    assert result.items[1].x == 2


# --- OrderedDict --------------------------------------------------------

def test_to_namedtuple_ordereddict_keeps_key_order():
    od = collections.OrderedDict([('b', 2), ('a', 1)])
    result = to_namedtuple(od)
    assert result._fields == ('b', 'a')


def test_to_namedtuple_ordereddict_values_accessible():
    od = collections.OrderedDict([('b', 2), ('a', 1)])
    result = to_namedtuple(od)
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_ordereddict_keeps_order_for_longer_sequence():
    od = collections.OrderedDict([('z', 1), ('m', 2), ('a', 3)])
    result = to_namedtuple(od)
    assert result._fields == ('z', 'm', 'a')


# --- SimpleNamespace ----------------------------------------------------

def test_to_namedtuple_simplenamespace_fields_sorted_alphabetically():
    ns = types.SimpleNamespace(b=2, a=1)
    result = to_namedtuple(ns)
    assert result._fields == ('a', 'b')


def test_to_namedtuple_simplenamespace_values_accessible():
    ns = types.SimpleNamespace(b=2, a=1)
    result = to_namedtuple(ns)
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_simplenamespace_returns_tuple_instance():
    ns = types.SimpleNamespace(x=1)
    result = to_namedtuple(ns)
    assert isinstance(result, tuple)


# --- list ---------------------------------------------------------------

def test_to_namedtuple_list_returns_list():
    result = to_namedtuple([1, 2, 3])
    assert isinstance(result, list)


def test_to_namedtuple_list_empty_returns_empty_list():
    result = to_namedtuple([])
    assert result == []
    assert isinstance(result, list)


def test_to_namedtuple_list_dict_items_converted():
    result = to_namedtuple([{'a': 1}, {'a': 2}])
    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0].a == 1
    assert result[1].a == 2
    assert isinstance(result[0], tuple)


def test_to_namedtuple_list_unconvertible_items_kept():
    result = to_namedtuple([1, 'x', {'a': 1}])
    assert result[0] == 1
    assert result[1] == 'x'
    assert result[2].a == 1


def test_to_namedtuple_list_nested_list_items_converted():
    result = to_namedtuple([[{'a': 1}], [{'a': 2}]])
    assert isinstance(result, list)
    assert isinstance(result[0], list)
    assert result[0][0].a == 1
    assert result[1][0].a == 2


def test_to_namedtuple_list_original_not_modified():
    original = [{'a': 1}, {'a': 2}]
    to_namedtuple(original)
    assert original == [{'a': 1}, {'a': 2}]
    assert isinstance(original[0], dict)


def test_to_namedtuple_list_returns_new_list_object():
    original = [1, 2, 3]
    result = to_namedtuple(original)
    assert result is not original


# --- tuple --------------------------------------------------------------

def test_to_namedtuple_tuple_returns_tuple():
    result = to_namedtuple((1, 2, 3))
    assert type(result) is tuple


def test_to_namedtuple_tuple_empty_returns_empty_tuple():
    result = to_namedtuple(())
    assert result == ()
    assert type(result) is tuple


def test_to_namedtuple_tuple_dict_items_converted():
    result = to_namedtuple(({'a': 1}, {'a': 2}))
    assert type(result) is tuple
    assert result[0].a == 1
    assert result[1].a == 2


def test_to_namedtuple_tuple_unconvertible_items_kept():
    result = to_namedtuple((1, 'x', {'a': 1}))
    assert result[0] == 1
    assert result[1] == 'x'
    assert result[2].a == 1


def test_to_namedtuple_tuple_original_not_modified():
    original = ({'a': 1},)
    to_namedtuple(original)
    assert isinstance(original[0], dict)


# --- mixed / recursion --------------------------------------------------

def test_to_namedtuple_dict_containing_tuple_items_converted():
    result = to_namedtuple({'pts': ({'x': 1}, {'x': 2})})
    assert result.pts[0].x == 1
    assert result.pts[1].x == 2


def test_to_namedtuple_dict_scalar_values_unchanged():
    result = to_namedtuple({'n': 10, 's': 'text', 'f': 1.5})
    assert result.n == 10
    assert result.s == 'text'
    assert result.f == 1.5

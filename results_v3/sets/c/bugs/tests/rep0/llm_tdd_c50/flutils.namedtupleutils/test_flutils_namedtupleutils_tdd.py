import collections
import types

import pytest

from flutils.namedtupleutils import to_namedtuple


def _is_namedtuple(value):
    return isinstance(value, tuple) and hasattr(value, "_fields")


def test_to_namedtuple_dict_returns_namedtuple():
    result = to_namedtuple({"a": 1, "b": 2})
    assert _is_namedtuple(result)


def test_to_namedtuple_dict_attributes_and_values():
    result = to_namedtuple({"a": 1, "b": 2})
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_dict_fields_sorted_alphabetically():
    result = to_namedtuple({"b": 1, "a": 2, "c": 3})
    assert result._fields == ("a", "b", "c")
    assert result.a == 2
    assert result.b == 1
    assert result.c == 3


def test_to_namedtuple_ordereddict_keeps_key_order():
    od = collections.OrderedDict([("b", 1), ("a", 2)])
    result = to_namedtuple(od)
    assert _is_namedtuple(result)
    assert result._fields == ("b", "a")
    assert result.b == 1
    assert result.a == 2


def test_to_namedtuple_ordereddict_keeps_order_when_sorted_differs():
    od = collections.OrderedDict([("z", 0), ("m", 1), ("a", 2)])
    result = to_namedtuple(od)
    assert result._fields == ("z", "m", "a")


def test_to_namedtuple_simplenamespace_returns_namedtuple():
    ns = types.SimpleNamespace(b=1, a=2)
    result = to_namedtuple(ns)
    assert _is_namedtuple(result)


def test_to_namedtuple_simplenamespace_fields_sorted_alphabetically():
    ns = types.SimpleNamespace(b=1, a=2)
    result = to_namedtuple(ns)
    assert result._fields == ("a", "b")
    assert result.a == 2
    assert result.b == 1


def test_to_namedtuple_list_returns_list():
    result = to_namedtuple([1, 2, 3])
    assert isinstance(result, list)
    assert result == [1, 2, 3]


def test_to_namedtuple_list_of_dicts_converts_items():
    result = to_namedtuple([{"a": 1}, {"b": 2}])
    assert isinstance(result, list)
    assert len(result) == 2
    assert _is_namedtuple(result[0])
    assert _is_namedtuple(result[1])
    assert result[0].a == 1
    assert result[1].b == 2


def test_to_namedtuple_list_returns_new_object():
    original = [{"a": 1}]
    result = to_namedtuple(original)
    assert result is not original


def test_to_namedtuple_list_does_not_change_given_items():
    original = [{"a": 1}]
    to_namedtuple(original)
    assert original == [{"a": 1}]
    assert isinstance(original[0], dict)


def test_to_namedtuple_list_keeps_non_convertible_items():
    result = to_namedtuple([1, "x", {"a": 1}])
    assert isinstance(result, list)
    assert result[0] == 1
    assert result[1] == "x"
    assert _is_namedtuple(result[2])
    assert result[2].a == 1


def test_to_namedtuple_empty_list_returns_empty_list():
    result = to_namedtuple([])
    assert isinstance(result, list)
    assert result == []


def test_to_namedtuple_nested_list_converts_recursively():
    result = to_namedtuple([[{"a": 1}]])
    assert isinstance(result, list)
    assert isinstance(result[0], list)
    assert _is_namedtuple(result[0][0])
    assert result[0][0].a == 1


def test_to_namedtuple_tuple_returns_tuple():
    result = to_namedtuple((1, 2, 3))
    assert type(result) is tuple
    assert result == (1, 2, 3)


def test_to_namedtuple_tuple_of_dicts_converts_items():
    result = to_namedtuple(({"a": 1}, {"b": 2}))
    assert type(result) is tuple
    assert len(result) == 2
    assert _is_namedtuple(result[0])
    assert _is_namedtuple(result[1])
    assert result[0].a == 1
    assert result[1].b == 2


def test_to_namedtuple_tuple_keeps_non_convertible_items():
    result = to_namedtuple((1, "x", {"a": 1}))
    assert type(result) is tuple
    assert result[0] == 1
    assert result[1] == "x"
    assert _is_namedtuple(result[2])
    assert result[2].a == 1


def test_to_namedtuple_dict_nested_dict_converted_recursively():
    result = to_namedtuple({"a": {"b": 1}})
    assert _is_namedtuple(result)
    assert _is_namedtuple(result.a)
    assert result.a.b == 1


def test_to_namedtuple_dict_value_list_converted_recursively():
    result = to_namedtuple({"a": [1, {"b": 2}]})
    assert _is_namedtuple(result)
    assert isinstance(result.a, list)
    assert result.a[0] == 1
    assert _is_namedtuple(result.a[1])
    assert result.a[1].b == 2


def test_to_namedtuple_simplenamespace_nested_value_converted():
    ns = types.SimpleNamespace(a=types.SimpleNamespace(b=1))
    result = to_namedtuple(ns)
    assert _is_namedtuple(result)
    assert _is_namedtuple(result.a)
    assert result.a.b == 1


def test_to_namedtuple_dict_does_not_change_given_dict():
    original = {"a": {"b": 1}}
    to_namedtuple(original)
    assert original == {"a": {"b": 1}}
    assert isinstance(original["a"], dict)

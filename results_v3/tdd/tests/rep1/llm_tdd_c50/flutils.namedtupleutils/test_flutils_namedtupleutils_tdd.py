import collections
import types

import pytest

from flutils.namedtupleutils import to_namedtuple


def is_namedtuple(value):
    return isinstance(value, tuple) and hasattr(value, "_fields")


# ---------------------------------------------------------------------------
# dict input
# ---------------------------------------------------------------------------

def test_to_namedtuple_dict_returns_namedtuple():
    result = to_namedtuple({"a": 1, "b": 2})
    assert is_namedtuple(result)


def test_to_namedtuple_dict_keys_become_attributes():
    result = to_namedtuple({"a": 1, "b": 2})
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_dict_fields_are_sorted_alphabetically():
    result = to_namedtuple({"b": 1, "c": 3, "a": 2})
    assert result._fields == ("a", "b", "c")


def test_to_namedtuple_dict_sorted_values_follow_field_names():
    result = to_namedtuple({"b": 1, "a": 2})
    assert result.a == 2
    assert result.b == 1


def test_to_namedtuple_dict_repr_matches_documented_example():
    result = to_namedtuple({"a": 1, "b": 2})
    assert repr(result) == "NamedTuple(a=1, b=2)"


def test_to_namedtuple_dict_empty_returns_empty_namedtuple():
    result = to_namedtuple({})
    assert is_namedtuple(result)
    assert len(result) == 0
    assert result._fields == ()


def test_to_namedtuple_dict_nested_dict_value_is_converted():
    result = to_namedtuple({"a": {"b": 1}})
    assert is_namedtuple(result)
    assert is_namedtuple(result.a)
    assert result.a.b == 1


def test_to_namedtuple_dict_nested_dict_inside_list_value_is_converted():
    result = to_namedtuple({"a": [{"b": 1}]})
    assert isinstance(result.a, list)
    assert is_namedtuple(result.a[0])
    assert result.a[0].b == 1


# ---------------------------------------------------------------------------
# OrderedDict input
# ---------------------------------------------------------------------------

def test_to_namedtuple_ordereddict_keeps_key_order():
    od = collections.OrderedDict([("b", 1), ("a", 2)])
    result = to_namedtuple(od)
    assert is_namedtuple(result)
    assert result._fields == ("b", "a")


def test_to_namedtuple_ordereddict_values_are_correct():
    od = collections.OrderedDict([("b", 1), ("a", 2)])
    result = to_namedtuple(od)
    assert result.b == 1
    assert result.a == 2


def test_to_namedtuple_ordereddict_nested_dict_is_converted():
    od = collections.OrderedDict([("x", {"y": 5})])
    result = to_namedtuple(od)
    assert is_namedtuple(result.x)
    assert result.x.y == 5


# ---------------------------------------------------------------------------
# SimpleNamespace input
# ---------------------------------------------------------------------------

def test_to_namedtuple_simplenamespace_returns_namedtuple():
    result = to_namedtuple(types.SimpleNamespace(a=1, b=2))
    assert is_namedtuple(result)
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_simplenamespace_fields_are_sorted_alphabetically():
    result = to_namedtuple(types.SimpleNamespace(b=1, a=2))
    assert result._fields == ("a", "b")


def test_to_namedtuple_simplenamespace_nested_value_is_converted():
    ns = types.SimpleNamespace(inner={"z": 9})
    result = to_namedtuple(ns)
    assert is_namedtuple(result.inner)
    assert result.inner.z == 9


# ---------------------------------------------------------------------------
# list input
# ---------------------------------------------------------------------------

def test_to_namedtuple_list_returns_list():
    result = to_namedtuple([1, 2, 3])
    assert isinstance(result, list)


def test_to_namedtuple_list_returns_new_object():
    original = [{"a": 1}]
    result = to_namedtuple(original)
    assert result is not original


def test_to_namedtuple_list_does_not_mutate_original_items():
    original = [{"a": 1}]
    to_namedtuple(original)
    assert original == [{"a": 1}]
    assert isinstance(original[0], dict)


def test_to_namedtuple_list_of_dicts_items_converted():
    result = to_namedtuple([{"a": 1}, {"b": 2}])
    assert isinstance(result, list)
    assert is_namedtuple(result[0])
    assert is_namedtuple(result[1])
    assert result[0].a == 1
    assert result[1].b == 2


def test_to_namedtuple_list_unconvertible_items_are_kept():
    result = to_namedtuple([1, "text", {"a": 1}])
    assert result[0] == 1
    assert result[1] == "text"
    assert is_namedtuple(result[2])


def test_to_namedtuple_empty_list_returns_empty_list():
    result = to_namedtuple([])
    assert result == []
    assert isinstance(result, list)


def test_to_namedtuple_nested_list_of_lists_converts_inner_dicts():
    result = to_namedtuple([[{"a": 1}]])
    assert isinstance(result, list)
    assert isinstance(result[0], list)
    assert is_namedtuple(result[0][0])
    assert result[0][0].a == 1


# ---------------------------------------------------------------------------
# tuple input
# ---------------------------------------------------------------------------

def test_to_namedtuple_tuple_returns_tuple():
    result = to_namedtuple((1, 2, 3))
    assert isinstance(result, tuple)
    assert not is_namedtuple(result)


def test_to_namedtuple_tuple_of_dicts_items_converted():
    result = to_namedtuple(({"a": 1}, {"b": 2}))
    assert isinstance(result, tuple)
    assert is_namedtuple(result[0])
    assert is_namedtuple(result[1])
    assert result[0].a == 1
    assert result[1].b == 2


def test_to_namedtuple_tuple_unconvertible_items_are_kept():
    result = to_namedtuple((1, "text", {"a": 1}))
    assert result[0] == 1
    assert result[1] == "text"
    assert is_namedtuple(result[2])


def test_to_namedtuple_empty_tuple_returns_empty_tuple():
    result = to_namedtuple(())
    assert result == ()
    assert isinstance(result, tuple)


def test_to_namedtuple_tuple_does_not_mutate_original_items():
    original = ({"a": 1},)
    to_namedtuple(original)
    assert isinstance(original[0], dict)


# ---------------------------------------------------------------------------
# mixed / deep structures
# ---------------------------------------------------------------------------

def test_to_namedtuple_dict_containing_tuple_value_converts_items():
    result = to_namedtuple({"a": ({"b": 1},)})
    assert isinstance(result.a, tuple)
    assert is_namedtuple(result.a[0])
    assert result.a[0].b == 1


def test_to_namedtuple_deeply_nested_dicts_all_converted():
    result = to_namedtuple({"a": {"b": {"c": {"d": 4}}}})
    assert result.a.b.c.d == 4
    assert is_namedtuple(result.a)
    assert is_namedtuple(result.a.b)
    assert is_namedtuple(result.a.b.c)

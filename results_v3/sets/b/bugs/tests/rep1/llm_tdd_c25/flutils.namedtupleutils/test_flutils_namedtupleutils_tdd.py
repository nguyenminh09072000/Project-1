import collections
import types

import pytest

from flutils.namedtupleutils import to_namedtuple


def test_to_namedtuple_dict_example_attributes():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_dict_example_values_as_tuple():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert tuple(result) == (1, 2)


def test_to_namedtuple_dict_returns_tuple_instance():
    result = to_namedtuple({'a': 1})
    assert isinstance(result, tuple)


def test_to_namedtuple_dict_fields_sorted_alphabetically():
    result = to_namedtuple({'b': 2, 'a': 1})
    assert result._fields == ('a', 'b')


def test_to_namedtuple_dict_fields_sorted_with_many_keys():
    result = to_namedtuple({'delta': 4, 'alpha': 1, 'charlie': 3, 'bravo': 2})
    assert result._fields == ('alpha', 'bravo', 'charlie', 'delta')
    assert result.alpha == 1
    assert result.delta == 4


def test_to_namedtuple_dict_empty():
    result = to_namedtuple({})
    assert isinstance(result, tuple)
    assert len(result) == 0


def test_to_namedtuple_dict_nested_dict_converted():
    result = to_namedtuple({'a': {'b': 1}})
    assert isinstance(result.a, tuple)
    assert result.a.b == 1


def test_to_namedtuple_dict_nested_dict_multiple_levels():
    result = to_namedtuple({'x': {'y': {'z': 5}}})
    assert result.x.y.z == 5
    assert isinstance(result.x.y, tuple)


def test_to_namedtuple_dict_does_not_mutate_input():
    original = {'b': 2, 'a': 1}
    to_namedtuple(original)
    assert original == {'b': 2, 'a': 1}


def test_to_namedtuple_ordereddict_keeps_key_order():
    obj = collections.OrderedDict([('z', 1), ('a', 2)])
    result = to_namedtuple(obj)
    assert result._fields == ('z', 'a')
    assert result.z == 1
    assert result.a == 2


def test_to_namedtuple_ordereddict_order_not_sorted():
    obj = collections.OrderedDict([('c', 3), ('a', 1), ('b', 2)])
    result = to_namedtuple(obj)
    assert result._fields == ('c', 'a', 'b')


def test_to_namedtuple_simplenamespace_fields_sorted():
    obj = types.SimpleNamespace(b=2, a=1)
    result = to_namedtuple(obj)
    assert result._fields == ('a', 'b')
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_simplenamespace_returns_tuple_instance():
    result = to_namedtuple(types.SimpleNamespace(x=1))
    assert isinstance(result, tuple)
    assert result.x == 1


def test_to_namedtuple_list_returns_list():
    result = to_namedtuple([1, 2])
    assert isinstance(result, list)


def test_to_namedtuple_list_is_new_object():
    original = [{'a': 1}]
    result = to_namedtuple(original)
    assert result is not original


def test_to_namedtuple_list_items_converted():
    result = to_namedtuple([{'a': 1}, {'b': 2}])
    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0].a == 1
    assert result[1].b == 2
    assert isinstance(result[0], tuple)
    assert isinstance(result[1], tuple)


def test_to_namedtuple_list_original_not_mutated():
    original = [{'b': 2, 'a': 1}]
    to_namedtuple(original)
    assert original == [{'b': 2, 'a': 1}]
    assert isinstance(original[0], dict)


def test_to_namedtuple_list_empty():
    result = to_namedtuple([])
    assert result == []
    assert isinstance(result, list)


def test_to_namedtuple_list_unconvertible_items_remain():
    result = to_namedtuple([1, 'text', {'a': 1}])
    assert isinstance(result, list)
    assert result[0] == 1
    assert result[1] == 'text'
    assert result[2].a == 1


def test_to_namedtuple_list_nested_list_items():
    result = to_namedtuple([[{'a': 1}]])
    assert isinstance(result, list)
    assert isinstance(result[0], list)
    assert result[0][0].a == 1


def test_to_namedtuple_tuple_returns_tuple():
    result = to_namedtuple((1, 2))
    assert type(result) is tuple
    assert result == (1, 2)


def test_to_namedtuple_tuple_items_converted():
    result = to_namedtuple(({'a': 1}, {'b': 2}))
    assert type(result) is tuple
    assert len(result) == 2
    assert result[0].a == 1
    assert result[1].b == 2
    assert isinstance(result[0], tuple)


def test_to_namedtuple_tuple_unconvertible_items_remain():
    result = to_namedtuple(('abc', {'a': 1}))
    assert type(result) is tuple
    assert result[0] == 'abc'
    assert result[1].a == 1


def test_to_namedtuple_tuple_empty():
    result = to_namedtuple(())
    assert type(result) is tuple
    assert result == ()


def test_to_namedtuple_dict_value_list_converted():
    result = to_namedtuple({'a': [{'b': 1}]})
    assert isinstance(result.a, list)
    assert result.a[0].b == 1


def test_to_namedtuple_dict_value_tuple_converted():
    result = to_namedtuple({'a': ({'b': 1},)})
    assert isinstance(result.a, tuple)
    assert result.a[0].b == 1


def test_to_namedtuple_dict_value_unconvertible_kept():
    result = to_namedtuple({'a': 'hello', 'b': 3})
    assert result.a == 'hello'
    assert result.b == 3

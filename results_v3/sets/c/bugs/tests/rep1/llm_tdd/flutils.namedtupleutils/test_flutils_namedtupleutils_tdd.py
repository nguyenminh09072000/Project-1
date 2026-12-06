import collections
import types

import pytest

from flutils.namedtupleutils import to_namedtuple


def test_to_namedtuple_dict_returns_namedtuple_with_values():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert isinstance(result, tuple)
    assert result._fields == ('a', 'b')
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_dict_attributes_sorted_alphabetically():
    result = to_namedtuple({'b': 2, 'c': 3, 'a': 1})
    assert result._fields == ('a', 'b', 'c')
    assert tuple(result) == (1, 2, 3)


def test_to_namedtuple_dict_empty_returns_empty_namedtuple():
    result = to_namedtuple({})
    assert isinstance(result, tuple)
    assert result._fields == ()
    assert len(result) == 0


def test_to_namedtuple_dict_does_not_modify_input():
    source = {'b': 2, 'a': 1}
    to_namedtuple(source)
    assert source == {'b': 2, 'a': 1}
    assert list(source.keys()) == ['b', 'a']


def test_to_namedtuple_dict_nested_dict_value_converted():
    result = to_namedtuple({'a': {'b': 1}})
    assert result._fields == ('a',)
    assert hasattr(result.a, '_fields')
    assert result.a._fields == ('b',)
    assert result.a.b == 1


def test_to_namedtuple_dict_nested_dict_in_list_value_converted():
    result = to_namedtuple({'a': [{'b': 1}]})
    assert isinstance(result.a, list)
    assert len(result.a) == 1
    assert result.a[0]._fields == ('b',)
    assert result.a[0].b == 1


def test_to_namedtuple_dict_non_convertible_value_kept():
    result = to_namedtuple({'a': 'text', 'b': 3})
    assert result.a == 'text'
    assert result.b == 3


def test_to_namedtuple_ordereddict_keeps_key_order():
    od = collections.OrderedDict([('b', 2), ('a', 1)])
    result = to_namedtuple(od)
    assert result._fields == ('b', 'a')
    assert result.b == 2
    assert result.a == 1


def test_to_namedtuple_ordereddict_nested_value_converted():
    od = collections.OrderedDict([('z', collections.OrderedDict([('y', 1), ('x', 2)]))])
    result = to_namedtuple(od)
    assert result._fields == ('z',)
    assert result.z._fields == ('y', 'x')
    assert result.z.y == 1
    assert result.z.x == 2


def test_to_namedtuple_simplenamespace_attributes_sorted():
    ns = types.SimpleNamespace(b=2, a=1)
    result = to_namedtuple(ns)
    assert isinstance(result, tuple)
    assert result._fields == ('a', 'b')
    assert result.a == 1
    assert result.b == 2


def test_to_namedtuple_simplenamespace_nested_value_converted():
    ns = types.SimpleNamespace(a=types.SimpleNamespace(z=1, y=2))
    result = to_namedtuple(ns)
    assert result._fields == ('a',)
    assert result.a._fields == ('y', 'z')
    assert result.a.y == 2
    assert result.a.z == 1


def test_to_namedtuple_list_returns_new_list():
    source = [1, 2, 3]
    result = to_namedtuple(source)
    assert isinstance(result, list)
    assert result == [1, 2, 3]
    assert result is not source


def test_to_namedtuple_list_empty_returns_empty_list():
    result = to_namedtuple([])
    assert isinstance(result, list)
    assert result == []


def test_to_namedtuple_list_dict_items_converted():
    result = to_namedtuple([{'a': 1}, {'b': 2}])
    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0]._fields == ('a',)
    assert result[0].a == 1
    assert result[1]._fields == ('b',)
    assert result[1].b == 2


def test_to_namedtuple_list_does_not_modify_input():
    inner = {'a': 1}
    source = [inner]
    result = to_namedtuple(source)
    assert source[0] is inner
    assert isinstance(source[0], dict)
    assert isinstance(result[0], tuple)


def test_to_namedtuple_list_mixed_items_non_convertible_kept():
    result = to_namedtuple([1, {'a': 2}, 'x'])
    assert isinstance(result, list)
    assert result[0] == 1
    assert result[1]._fields == ('a',)
    assert result[1].a == 2
    assert result[2] == 'x'


def test_to_namedtuple_list_nested_list_converted():
    result = to_namedtuple([[{'a': 1}]])
    assert isinstance(result, list)
    assert isinstance(result[0], list)
    assert result[0][0]._fields == ('a',)
    assert result[0][0].a == 1


def test_to_namedtuple_tuple_returns_tuple():
    result = to_namedtuple(({'a': 1}, 2))
    assert type(result) is tuple
    assert len(result) == 2
    assert result[0]._fields == ('a',)
    assert result[0].a == 1
    assert result[1] == 2


def test_to_namedtuple_tuple_empty_returns_empty_tuple():
    result = to_namedtuple(())
    assert type(result) is tuple
    assert result == ()


def test_to_namedtuple_tuple_does_not_modify_input():
    inner = {'a': 1}
    source = (inner,)
    to_namedtuple(source)
    assert source[0] is inner
    assert isinstance(source[0], dict)


def test_to_namedtuple_tuple_nested_list_converted():
    result = to_namedtuple(([{'a': 1}],))
    assert type(result) is tuple
    assert isinstance(result[0], list)
    assert result[0][0].a == 1


def test_to_namedtuple_dict_list_value_items_non_convertible_kept():
    result = to_namedtuple({'a': [1, {'b': 2}]})
    assert isinstance(result.a, list)
    assert result.a[0] == 1
    assert result.a[1].b == 2

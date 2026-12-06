import flutils.namedtupleutils
from collections import OrderedDict, namedtuple
from types import MappingProxyType, SimpleNamespace

import pytest

from flutils.namedtupleutils import to_namedtuple, _to_namedtuple

PREFIX = "Can convert only 'list', 'tuple', 'dict' to a NamedTuple; got: "

Point = namedtuple('Point', ['x', 'y'])
Outer = namedtuple('Outer', ['p', 'q'])
Empty = namedtuple('Empty', [])


class Thing:
    pass


# --------------------------------------------------------------------------
# Module surface
# --------------------------------------------------------------------------

def test_module_all_exports_only_to_namedtuple():
    assert flutils.namedtupleutils.__all__ == ['to_namedtuple']


# --------------------------------------------------------------------------
# Mapping (dict) conversion
# --------------------------------------------------------------------------

def test_dict_simple_returns_namedtuple():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert type(result).__name__ == 'NamedTuple'
    assert isinstance(result, tuple)
    assert result._fields == ('a', 'b')
    assert result == (1, 2)
    assert result.a == 1
    assert result.b == 2


def test_dict_keys_are_sorted_alphabetically():
    result = to_namedtuple({'c': 3, 'a': 1, 'b': 2})
    assert result._fields == ('a', 'b', 'c')
    assert result == (1, 2, 3)


def test_dict_uppercase_sorts_before_lowercase_by_codepoint():
    result = to_namedtuple({'b': 2, 'a': 1, 'C': 3})
    assert result._fields == ('C', 'a', 'b')
    assert result == (3, 1, 2)


def test_ordered_dict_preserves_insertion_order():
    result = to_namedtuple(OrderedDict([('z', 1), ('a', 2), ('m', 3)]))
    assert result._fields == ('z', 'a', 'm')
    assert result == (1, 2, 3)


def test_ordered_dict_skips_invalid_keys_and_keeps_order():
    od = OrderedDict([('z', 1), ('_bad', 2), ('a', 3), ('1x', 4), ('b-c', 5)])
    result = to_namedtuple(od)
    assert result._fields == ('z', 'a')
    assert result == (1, 3)


@pytest.mark.parametrize('key', ['_private', '__dunder__', '_'])
def test_dict_skips_keys_starting_with_underscore(key):
    result = to_namedtuple({key: 1, 'public': 2})
    assert result._fields == ('public',)
    assert result == (2,)


@pytest.mark.parametrize('key', ['a-b', '1abc', 'has space', 'a.b'])
def test_dict_skips_keys_that_are_not_identifiers(key):
    result = to_namedtuple({key: 1, 'ok': 2})
    assert result._fields == ('ok',)
    assert result == (2,)


def test_dict_skips_non_string_keys():
    result = to_namedtuple({1: 'x', ('t',): 'y', 'a': 1})
    assert result._fields == ('a',)
    assert result == (1,)


def test_dict_with_only_invalid_keys_returns_empty_namedtuple():
    result = to_namedtuple({'_a': 1, 2: 3})
    assert type(result).__name__ == 'NamedTuple'
    assert isinstance(result, tuple)
    assert result._fields == ()
    assert len(result) == 0
    assert result == ()


def test_empty_dict_returns_empty_namedtuple():
    result = to_namedtuple({})
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ()
    assert result == ()


def test_empty_ordered_dict_returns_empty_namedtuple():
    result = to_namedtuple(OrderedDict())
    assert result._fields == ()
    assert result == ()


def test_dict_value_none_is_kept():
    result = to_namedtuple({'a': None})
    assert result._fields == ('a',)
    assert result.a is None


def test_dict_value_str_is_kept_unchanged():
    result = to_namedtuple({'s': 'hi'})
    assert result.s == 'hi'
    assert type(result.s) is str


def test_dict_value_set_is_kept_unchanged():
    result = to_namedtuple({'s': {1, 2}})
    assert type(result.s) is set
    assert result.s == {1, 2}


def test_dict_value_unregistered_object_is_kept_by_identity():
    obj = Thing()
    result = to_namedtuple({'t': obj})
    assert result.t is obj


def test_dict_nested_dict_is_converted_recursively():
    result = to_namedtuple({'outer': {'inner': 1}})
    assert result._fields == ('outer',)
    assert type(result.outer).__name__ == 'NamedTuple'
    assert result.outer._fields == ('inner',)
    assert result.outer.inner == 1


def test_dict_nested_empty_dict_becomes_empty_namedtuple():
    result = to_namedtuple({'a': {}})
    assert type(result.a).__name__ == 'NamedTuple'
    assert result.a._fields == ()
    assert result.a == ()


def test_dict_nested_list_of_dicts_is_converted():
    result = to_namedtuple({'items': [{'x': 1}, {'x': 2}]})
    assert type(result.items) is list
    assert len(result.items) == 2
    assert [item.x for item in result.items] == [1, 2]


def test_dict_nested_tuple_stays_plain_tuple():
    result = to_namedtuple({'t': (1, 'a')})
    assert type(result.t) is tuple
    assert result.t == (1, 'a')


def test_dict_nested_ordered_dict_keeps_its_order():
    result = to_namedtuple({'o': OrderedDict([('b', 1), ('a', 2)])})
    assert result.o._fields == ('b', 'a')
    assert result.o == (1, 2)


def test_dict_nested_namedtuple_value_is_converted():
    result = to_namedtuple({'p': Point(1, 2)})
    assert type(result.p).__name__ == 'NamedTuple'
    assert result.p._fields == ('x', 'y')
    assert result.p == (1, 2)


def test_dict_input_is_not_mutated():
    data = {'b': {'x': 1}, 'a': 2}
    to_namedtuple(data)
    assert data == {'b': {'x': 1}, 'a': 2}
    assert type(data['b']) is dict


def test_mapping_proxy_is_converted_as_mapping():
    result = to_namedtuple(MappingProxyType({'a': 1}))
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ('a',)
    assert result.a == 1


# --------------------------------------------------------------------------
# Sequence (list / tuple / other) conversion
# --------------------------------------------------------------------------

def test_list_returns_new_list():
    data = [1, 2, 3]
    result = to_namedtuple(data)
    assert type(result) is list
    assert result == [1, 2, 3]
    assert result is not data


def test_empty_list_returns_empty_list():
    result = to_namedtuple([])
    assert type(result) is list
    assert result == []


def test_tuple_returns_tuple():
    result = to_namedtuple((1, 2))
    assert type(result) is tuple
    assert result == (1, 2)


def test_empty_tuple_returns_empty_tuple():
    result = to_namedtuple(())
    assert type(result) is tuple
    assert result == ()


def test_range_is_returned_as_tuple():
    result = to_namedtuple(range(3))
    assert type(result) is tuple
    assert result == (0, 1, 2)


def test_list_of_dicts_items_are_converted():
    result = to_namedtuple([{'a': 1}])
    assert type(result) is list
    assert type(result[0]).__name__ == 'NamedTuple'
    assert result[0]._fields == ('a',)
    assert result[0].a == 1


def test_tuple_of_dicts_items_are_converted_and_type_kept():
    result = to_namedtuple(({'a': 1},))
    assert type(result) is tuple
    assert type(result[0]).__name__ == 'NamedTuple'
    assert result[0].a == 1


def test_nested_lists_stay_lists():
    result = to_namedtuple([1, [2, [3]]])
    assert result == [1, [2, [3]]]
    assert type(result[1]) is list
    assert type(result[1][1]) is list


def test_nested_tuple_in_list_stays_tuple():
    result = to_namedtuple([(1,)])
    assert type(result[0]) is tuple
    assert result[0] == (1,)


def test_list_of_unconvertible_items_is_kept():
    s = {1}
    result = to_namedtuple([1, None, s])
    assert result == [1, None, {1}]
    assert result[2] is s


def test_list_containing_custom_object_keeps_identity():
    obj = Thing()
    result = to_namedtuple([obj])
    assert result[0] is obj


def test_list_of_strings_is_kept():
    result = to_namedtuple(['ab', 'cd'])
    assert result == ['ab', 'cd']
    assert all(type(item) is str for item in result)


def test_list_of_bytes_is_kept():
    result = to_namedtuple([b'x'])
    assert result == [b'x']
    assert type(result[0]) is bytes


def test_list_of_namedtuples_is_converted():
    result = to_namedtuple([Point(1, 2)])
    assert type(result[0]).__name__ == 'NamedTuple'
    assert result[0]._fields == ('x', 'y')
    assert result[0] == (1, 2)


def test_list_containing_empty_namedtuple_keeps_identity():
    e = Empty()
    result = to_namedtuple([e])
    assert result[0] is e


def test_tuple_of_str_stays_tuple_of_str():
    result = to_namedtuple(('a', 'b'))
    assert type(result) is tuple
    assert result == ('a', 'b')


# --------------------------------------------------------------------------
# namedtuple input
# --------------------------------------------------------------------------

def test_namedtuple_is_rebuilt_as_namedtuple_named_NamedTuple():
    result = to_namedtuple(Point(1, 2))
    assert type(result).__name__ == 'NamedTuple'
    assert type(result) is not Point
    assert result._fields == ('x', 'y')
    assert result == (1, 2)
    assert result.x == 1
    assert result.y == 2


def test_empty_namedtuple_is_returned_same_object():
    e = Empty()
    result = to_namedtuple(e)
    assert result is e


def test_namedtuple_with_nested_values_converts_them():
    value = Outer(Point(1, 2), {'k': 3})
    result = to_namedtuple(value)
    assert result._fields == ('p', 'q')
    assert result.p._fields == ('x', 'y')
    assert result.q._fields == ('k',)
    assert result.q.k == 3


def test_namedtuple_with_list_field_converts_items():
    NT = namedtuple('NT', ['items'])
    result = to_namedtuple(NT([{'a': 1}]))
    assert type(result.items) is list
    assert result.items[0].a == 1


# --------------------------------------------------------------------------
# SimpleNamespace input
# --------------------------------------------------------------------------

def test_simplenamespace_attributes_sorted_alphabetically():
    result = to_namedtuple(SimpleNamespace(c=3, a=1, b=2))
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ('a', 'b', 'c')
    assert result == (1, 2, 3)


def test_empty_simplenamespace_returns_empty_namedtuple():
    result = to_namedtuple(SimpleNamespace())
    assert result._fields == ()
    assert result == ()


def test_simplenamespace_skips_invalid_attribute_names():
    ns = SimpleNamespace(**{'a-b': 1, '_x': 2, 'ok': 3})
    result = to_namedtuple(ns)
    assert result._fields == ('ok',)
    assert result == (3,)


def test_simplenamespace_nested_values_are_converted():
    ns = SimpleNamespace(inner=SimpleNamespace(z=1), vals=[{'k': 2}])
    result = to_namedtuple(ns)
    assert result.inner._fields == ('z',)
    assert result.inner.z == 1
    assert result.vals[0].k == 2


def test_simplenamespace_inside_list_is_converted():
    result = to_namedtuple([SimpleNamespace(a=1)])
    assert type(result) is list
    assert type(result[0]).__name__ == 'NamedTuple'
    assert result[0].a == 1


def test_simplenamespace_input_is_not_mutated():
    ns = SimpleNamespace(a=1)
    to_namedtuple(ns)
    assert type(ns) is SimpleNamespace
    assert ns.a == 1


# --------------------------------------------------------------------------
# Strings and bytes
# --------------------------------------------------------------------------

def test_str_top_level_raises_type_error_with_exact_message():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple('abc')
    assert str(excinfo.value) == PREFIX + "('str') abc"


def test_bytes_top_level_raises_type_error_with_exact_message():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(b'ab')
    assert str(excinfo.value) == PREFIX + "('bytes') b'ab'"


def test_empty_str_top_level_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple('')
    assert str(excinfo.value) == PREFIX + "('str') "


# --------------------------------------------------------------------------
# Unsupported top-level types
# --------------------------------------------------------------------------

def test_int_top_level_raises_type_error_with_exact_message():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(5)
    assert str(excinfo.value) == PREFIX + "('int') 5"


def test_none_top_level_raises_type_error_with_exact_message():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(None)
    assert str(excinfo.value) == PREFIX + "('NoneType') None"


def test_float_top_level_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(1.5)
    assert str(excinfo.value) == PREFIX + "('float') 1.5"


def test_set_top_level_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple({1})
    assert str(excinfo.value) == PREFIX + "('set') {1}"


def test_iterator_top_level_raises_type_error():
    with pytest.raises(TypeError, match=r"got: \('list_iterator'\)"):
        to_namedtuple(iter([1]))


def test_custom_object_top_level_raises_type_error():
    with pytest.raises(TypeError, match=r"got: \('Thing'\)"):
        to_namedtuple(Thing())


# --------------------------------------------------------------------------
# Deep / mixed structures
# --------------------------------------------------------------------------

def test_deeply_nested_structure_is_fully_converted():
    data = {
        'users': [
            {
                'name': 'a',
                'tags': ('x', 'y'),
                'meta': OrderedDict([('z', 1), ('y', 2)]),
            }
        ]
    }
    result = to_namedtuple(data)
    user = result.users[0]
    assert type(result.users) is list
    assert type(user).__name__ == 'NamedTuple'
    assert user._fields == ('meta', 'name', 'tags')
    assert user.name == 'a'
    assert type(user.tags) is tuple
    assert user.tags == ('x', 'y')
    assert user.meta._fields == ('z', 'y')
    assert user.meta == (1, 2)


# --------------------------------------------------------------------------
# Private helper _to_namedtuple
# --------------------------------------------------------------------------

def test_private_base_unregistered_started_true_returns_object():
    obj = Thing()
    assert _to_namedtuple(obj, _started=True) is obj


def test_private_base_int_started_true_returns_value():
    assert _to_namedtuple(5, _started=True) == 5


def test_private_base_none_started_true_returns_none():
    assert _to_namedtuple(None, _started=True) is None


def test_private_base_not_started_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        _to_namedtuple(5)
    assert str(excinfo.value) == PREFIX + "('int') 5"


def test_private_base_explicit_not_started_raises_type_error():
    with pytest.raises(TypeError):
        _to_namedtuple(5, _started=False)


def test_private_str_started_true_returns_str_unchanged():
    assert _to_namedtuple('abc', _started=True) == 'abc'


def test_private_str_not_started_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        _to_namedtuple('abc', _started=False)
    assert str(excinfo.value) == PREFIX + "('str') abc"


def test_private_bytes_started_true_returns_bytes_unchanged():
    assert _to_namedtuple(b'ab', _started=True) == b'ab'


def test_private_list_started_true_converts_items():
    result = _to_namedtuple([{'a': 1}], _started=True)
    assert type(result) is list
    assert result[0]._fields == ('a',)


def test_private_mapping_started_true_still_converts():
    result = _to_namedtuple({'a': 1}, _started=True)
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ('a',)


def test_private_simplenamespace_handler_converts():
    result = _to_namedtuple(SimpleNamespace(a=1), _started=True)
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ('a',)
    assert result.a == 1


def test_private_sequence_not_started_converts_list():
    result = _to_namedtuple([1, 2])
    assert result == [1, 2]
    assert type(result) is list

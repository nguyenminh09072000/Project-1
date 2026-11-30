from collections import OrderedDict, namedtuple
from types import MappingProxyType, SimpleNamespace

import pytest

import flutils.namedtupleutils
from flutils.namedtupleutils import to_namedtuple, _to_namedtuple


TOP_LEVEL_MSG = "Can convert only 'list', 'tuple', 'dict' to a NamedTuple; got: "


def _is_nt(value):
    """True if value is a NamedTuple produced by the module (not a plain tuple)."""
    return isinstance(value, tuple) and type(value).__name__ == 'NamedTuple'


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_exports_only_to_namedtuple():
    assert flutils.namedtupleutils.__all__ == ['to_namedtuple']


# ---------------------------------------------------------------------------
# Mapping (dict) conversion
# ---------------------------------------------------------------------------

def test_dict_simple_returns_namedtuple():
    result = to_namedtuple({'a': 1, 'b': 2})
    assert _is_nt(result)
    assert result._fields == ('a', 'b')
    assert tuple(result) == (1, 2)
    assert repr(result) == 'NamedTuple(a=1, b=2)'


def test_dict_keys_are_sorted_alphabetically():
    result = to_namedtuple({'c': 3, 'a': 1, 'b': 2})
    assert result._fields == ('a', 'b', 'c')
    assert result.a == 1
    assert result.b == 2
    assert result.c == 3


def test_dict_uppercase_key_sorts_before_lowercase():
    # Sorting is by code point: 'B' (66) sorts before 'a' (97).
    result = to_namedtuple({'a': 1, 'B': 2})
    assert result._fields == ('B', 'a')
    assert result.B == 2
    assert result.a == 1


def test_dict_empty_returns_empty_namedtuple():
    result = to_namedtuple({})
    assert _is_nt(result)
    assert result._fields == ()
    assert len(result) == 0
    assert repr(result) == 'NamedTuple()'


def test_dict_single_key():
    result = to_namedtuple({'only': 'x'})
    assert result._fields == ('only',)
    assert result.only == 'x'


def test_dict_leading_underscore_key_is_skipped():
    result = to_namedtuple({'_a': 1, 'b': 2})
    assert result._fields == ('b',)
    assert tuple(result) == (2,)


def test_dict_only_underscore_keys_gives_empty_namedtuple():
    result = to_namedtuple({'_a': 1, '__b': 2})
    assert _is_nt(result)
    assert repr(result) == 'NamedTuple()'


def test_dict_non_identifier_string_keys_are_skipped():
    result = to_namedtuple({'a b': 1, 'c': 2, '1x': 3})
    assert result._fields == ('c',)
    assert tuple(result) == (2,)


def test_dict_non_string_keys_are_skipped():
    result = to_namedtuple({1: 'x', (2, 3): 'y', None: 'z', 'a': 'kept'})
    assert result._fields == ('a',)
    assert result.a == 'kept'


def test_dict_values_nonconvertible_are_kept_as_is():
    sentinel = object()
    the_set = {1}
    result = to_namedtuple({'a': sentinel, 'b': 'text', 'c': None, 'd': the_set})
    assert result.a is sentinel
    assert result.b == 'text'
    assert result.c is None
    assert result.d is the_set


def test_dict_value_nested_dict_is_converted():
    result = to_namedtuple({'outer': {'inner': 1}})
    assert _is_nt(result)
    assert result._fields == ('outer',)
    assert _is_nt(result.outer)
    assert result.outer._fields == ('inner',)
    assert result.outer.inner == 1


def test_dict_value_list_of_dicts_is_converted():
    result = to_namedtuple({'items': [{'x': 1}, {'x': 2}]})
    assert type(result.items) is list
    assert len(result.items) == 2
    assert _is_nt(result.items[0])
    assert _is_nt(result.items[1])
    assert result.items[0].x == 1
    assert result.items[1].x == 2


def test_dict_value_tuple_stays_tuple_and_items_converted():
    result = to_namedtuple({'t': ({'a': 1},)})
    assert type(result.t) is tuple
    assert len(result.t) == 1
    assert _is_nt(result.t[0])
    assert result.t[0].a == 1


def test_dict_value_namedtuple_is_converted():
    Point = namedtuple('Point', 'x y')
    result = to_namedtuple({'p': Point(1, 2)})
    assert _is_nt(result.p)
    assert result.p._fields == ('x', 'y')
    assert tuple(result.p) == (1, 2)


def test_dict_input_is_not_mutated():
    original = {'b': {'a': 1}, 'a': [{'z': 2}]}
    to_namedtuple(original)
    assert original == {'b': {'a': 1}, 'a': [{'z': 2}]}
    assert type(original['b']) is dict
    assert type(original['a'][0]) is dict


def test_mapping_proxy_is_converted_and_sorted():
    result = to_namedtuple(MappingProxyType({'b': 1, 'a': 2}))
    assert _is_nt(result)
    assert result._fields == ('a', 'b')
    assert result.a == 2
    assert result.b == 1


def test_ordereddict_preserves_insertion_order():
    result = to_namedtuple(OrderedDict([('z', 1), ('a', 2), ('m', 3)]))
    assert result._fields == ('z', 'a', 'm')
    assert tuple(result) == (1, 2, 3)


def test_ordereddict_skips_invalid_keys_and_keeps_order():
    result = to_namedtuple(OrderedDict([('b', 1), ('_x', 2), ('a', 3)]))
    assert result._fields == ('b', 'a')
    assert tuple(result) == (1, 3)


def test_ordereddict_nested_in_dict_keeps_order():
    result = to_namedtuple({'o': OrderedDict([('b', 1), ('a', 2)])})
    assert _is_nt(result.o)
    assert result.o._fields == ('b', 'a')
    assert tuple(result.o) == (1, 2)


# ---------------------------------------------------------------------------
# Sequence (list / tuple / other sequences) conversion
# ---------------------------------------------------------------------------

def test_list_of_scalars_returns_new_list():
    original = [1, 'a', None]
    result = to_namedtuple(original)
    assert type(result) is list
    assert result == [1, 'a', None]
    assert result is not original


def test_list_empty_returns_empty_list():
    result = to_namedtuple([])
    assert type(result) is list
    assert result == []


def test_list_of_dicts_converts_each_item():
    result = to_namedtuple([{'a': 1}, {'b': 2}])
    assert type(result) is list
    assert len(result) == 2
    assert _is_nt(result[0])
    assert result[0]._fields == ('a',)
    assert result[0].a == 1
    assert _is_nt(result[1])
    assert result[1].b == 2


def test_tuple_returns_tuple():
    result = to_namedtuple((1, 2))
    assert type(result) is tuple
    assert result == (1, 2)


def test_tuple_empty_returns_empty_tuple():
    result = to_namedtuple(())
    assert type(result) is tuple
    assert result == ()


def test_tuple_of_dicts_converts_each_item():
    result = to_namedtuple(({'a': 1},))
    assert type(result) is tuple
    assert len(result) == 1
    assert _is_nt(result[0])
    assert result[0].a == 1


def test_range_becomes_tuple():
    result = to_namedtuple(range(3))
    assert type(result) is tuple
    assert result == (0, 1, 2)


def test_nested_list_and_tuple_types_are_preserved():
    result = to_namedtuple([[{'a': 1}], (2,)])
    assert type(result) is list
    assert type(result[0]) is list
    assert _is_nt(result[0][0])
    assert type(result[1]) is tuple
    assert result[1] == (2,)


def test_list_string_and_bytes_items_are_left_unchanged():
    result = to_namedtuple(['abc', b'xy'])
    assert result == ['abc', b'xy']
    assert type(result[0]) is str
    assert type(result[1]) is bytes


def test_list_unconvertible_items_are_kept_by_identity():
    the_set = {1}
    obj = object()
    result = to_namedtuple([None, 3.5, the_set, obj])
    assert result[0] is None
    assert result[1] == 3.5
    assert result[2] is the_set
    assert result[3] is obj


def test_list_value_inside_dict_with_mixed_items():
    result = to_namedtuple({'a': [1, {'b': 2}]})
    assert type(result.a) is list
    assert result.a[0] == 1
    assert _is_nt(result.a[1])
    assert result.a[1].b == 2


def test_tuple_value_nested_in_tuple_becomes_tuple_with_namedtuple():
    result = to_namedtuple({'a': [({'b': 2},)]})
    assert type(result.a[0]) is tuple
    assert _is_nt(result.a[0][0])
    assert result.a[0][0].b == 2


# ---------------------------------------------------------------------------
# Top-level rejections
# ---------------------------------------------------------------------------

def test_top_level_int_raises_typeerror_with_message():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(5)
    assert str(excinfo.value) == TOP_LEVEL_MSG + "('int') 5"


def test_top_level_none_raises_typeerror_with_message():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(None)
    assert str(excinfo.value) == TOP_LEVEL_MSG + "('NoneType') None"


def test_top_level_float_raises_typeerror():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(1.5)
    assert str(excinfo.value) == TOP_LEVEL_MSG + "('float') 1.5"


def test_top_level_set_raises_typeerror():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple({1})
    assert str(excinfo.value) == TOP_LEVEL_MSG + "('set') {1}"


def test_top_level_plain_object_raises_typeerror():
    with pytest.raises(TypeError, match="Can convert only"):
        to_namedtuple(object())


def test_top_level_str_raises_typeerror_with_message():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple('abc')
    assert str(excinfo.value) == TOP_LEVEL_MSG + "('str') abc"


def test_top_level_empty_str_raises_typeerror():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple('')
    assert str(excinfo.value) == TOP_LEVEL_MSG + "('str') "


def test_top_level_bytes_raises_typeerror():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(b'xy')
    assert str(excinfo.value).startswith(TOP_LEVEL_MSG + "('bytes')")


# ---------------------------------------------------------------------------
# SimpleNamespace conversion
# ---------------------------------------------------------------------------

def test_simplenamespace_converted_with_sorted_fields():
    result = to_namedtuple(SimpleNamespace(b=2, a=1))
    assert _is_nt(result)
    assert result._fields == ('a', 'b')
    assert tuple(result) == (1, 2)
    assert repr(result) == 'NamedTuple(a=1, b=2)'


def test_simplenamespace_empty_gives_empty_namedtuple():
    result = to_namedtuple(SimpleNamespace())
    assert _is_nt(result)
    assert repr(result) == 'NamedTuple()'


def test_simplenamespace_invalid_attribute_names_are_skipped():
    result = to_namedtuple(SimpleNamespace(**{'a b': 1, '_p': 2, 'ok': 3}))
    assert result._fields == ('ok',)
    assert tuple(result) == (3,)


def test_simplenamespace_nested_values_are_converted():
    obj = SimpleNamespace(inner=SimpleNamespace(x=1), vals=[SimpleNamespace(y=2)])
    result = to_namedtuple(obj)
    assert result._fields == ('inner', 'vals')
    assert _is_nt(result.inner)
    assert result.inner._fields == ('x',)
    assert result.inner.x == 1
    assert type(result.vals) is list
    assert _is_nt(result.vals[0])
    assert result.vals[0].y == 2


def test_simplenamespace_inside_list_is_converted():
    result = to_namedtuple([SimpleNamespace(a=1)])
    assert type(result) is list
    assert _is_nt(result[0])
    assert result[0].a == 1


def test_simplenamespace_input_is_not_mutated():
    obj = SimpleNamespace(b=2, a=1)
    to_namedtuple(obj)
    assert obj.a == 1
    assert obj.b == 2
    assert vars(obj) == {'b': 2, 'a': 1}


# ---------------------------------------------------------------------------
# Existing NamedTuple conversion
# ---------------------------------------------------------------------------

def test_namedtuple_is_converted_to_new_namedtuple_class_name():
    Point = namedtuple('Point', 'x y')
    p = Point(1, 2)
    result = to_namedtuple(p)
    assert _is_nt(result)
    assert result is not p
    assert result._fields == ('x', 'y')
    assert tuple(result) == (1, 2)


def test_namedtuple_field_order_is_preserved_not_sorted():
    Rev = namedtuple('Rev', 'z a')
    result = to_namedtuple(Rev(z=1, a=2))
    assert result._fields == ('z', 'a')
    assert result.z == 1
    assert result.a == 2


def test_namedtuple_field_values_are_recursively_converted():
    Holder = namedtuple('Holder', 'data items')
    h = Holder({'k': 1}, [{'z': 2}])
    result = to_namedtuple(h)
    assert _is_nt(result.data)
    assert result.data.k == 1
    assert type(result.items) is list
    assert _is_nt(result.items[0])
    assert result.items[0].z == 2


def test_empty_namedtuple_is_returned_as_same_object():
    Empty = namedtuple('Empty', '')
    e = Empty()
    assert to_namedtuple(e) is e


def test_empty_namedtuple_nested_in_dict_is_returned_as_same_object():
    Empty = namedtuple('Empty', '')
    e = Empty()
    result = to_namedtuple({'e': e})
    assert result.e is e


# ---------------------------------------------------------------------------
# Private dispatch helper behaviour
# ---------------------------------------------------------------------------

def test_private_base_returns_unsupported_object_when_started():
    assert _to_namedtuple(5, _started=True) == 5
    assert _to_namedtuple(None, _started=True) is None
    sentinel = object()
    assert _to_namedtuple(sentinel, _started=True) is sentinel
    the_set = {1}
    assert _to_namedtuple(the_set, _started=True) is the_set


def test_private_base_raises_when_not_started_explicit_false():
    with pytest.raises(TypeError, match="Can convert only"):
        _to_namedtuple(5, _started=False)


def test_private_base_raises_when_not_started_default():
    with pytest.raises(TypeError, match="Can convert only"):
        _to_namedtuple(5)


def test_private_sequence_str_when_started_returns_same_object():
    s = 'abc'
    assert _to_namedtuple(s, _started=True) is s


def test_private_sequence_str_when_not_started_raises():
    with pytest.raises(TypeError, match="Can convert only"):
        _to_namedtuple('abc', _started=False)


def test_private_sequence_empty_str_when_started_returns_same_object():
    s = ''
    assert _to_namedtuple(s, _started=True) is s

import re
from collections import OrderedDict, namedtuple
from types import MappingProxyType, SimpleNamespace

import pytest

import flutils.namedtupleutils
from flutils.namedtupleutils import _to_namedtuple, to_namedtuple


# ---------------------------------------------------------------------------
# Dict / Mapping handling
# ---------------------------------------------------------------------------

def test_to_namedtuple_dict_fields_are_sorted():
    result = to_namedtuple({'b': 2, 'c': 3, 'a': 1})
    assert result._fields == ('a', 'b', 'c')
    assert result == (1, 2, 3)
    assert result.a == 1
    assert result.b == 2
    assert result.c == 3


def test_to_namedtuple_dict_returns_tuple_named_NamedTuple():
    result = to_namedtuple({'a': 1})
    assert isinstance(result, tuple)
    assert type(result).__name__ == 'NamedTuple'


def test_to_namedtuple_empty_dict_returns_empty_namedtuple():
    result = to_namedtuple({})
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ()
    assert len(result) == 0
    assert result == ()


def test_to_namedtuple_dict_sorts_uppercase_before_lowercase():
    # ASCII ordering: 'B' (66) < 'a' (97) < 'b' (98)
    result = to_namedtuple({'b': 1, 'B': 2, 'a': 3})
    assert result._fields == ('B', 'a', 'b')
    assert result == (2, 3, 1)


def test_to_namedtuple_dict_skips_underscore_keys():
    result = to_namedtuple({'_p': 1, 'a': 2, '__q': 3})
    assert result._fields == ('a',)
    assert result == (2,)


@pytest.mark.parametrize('bad_key', ['b c', '1x', 'a-b'])
def test_to_namedtuple_dict_skips_non_identifier_string_keys(bad_key):
    result = to_namedtuple({bad_key: 99, 'a': 2})
    assert result._fields == ('a',)
    assert result == (2,)


def test_to_namedtuple_dict_skips_non_string_keys():
    result = to_namedtuple({1: 'x', (2, 3): 'y', None: 'z', 'a': 2})
    assert result._fields == ('a',)
    assert result == (2,)


def test_to_namedtuple_dict_all_keys_invalid_returns_empty_namedtuple():
    result = to_namedtuple({'_a': 1, '1': 2, 3: 4})
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ()
    assert result == ()


def test_to_namedtuple_dict_nested_mapping_is_converted():
    result = to_namedtuple({'outer': {'inner': 1}})
    assert result._fields == ('outer',)
    assert isinstance(result.outer, tuple)
    assert type(result.outer).__name__ == 'NamedTuple'
    assert result.outer._fields == ('inner',)
    assert result.outer.inner == 1


def test_to_namedtuple_dict_value_list_is_converted_to_list():
    result = to_namedtuple({'a': [1, {'b': 2}]})
    assert isinstance(result.a, list)
    assert result.a[0] == 1
    assert result.a[1]._fields == ('b',)
    assert result.a[1].b == 2


def test_to_namedtuple_dict_value_tuple_is_converted_to_tuple():
    result = to_namedtuple({'t': (1, {'c': 3})})
    assert type(result.t) is tuple
    assert result.t[0] == 1
    assert result.t[1]._fields == ('c',)
    assert result.t[1].c == 3


def test_to_namedtuple_dict_value_string_is_unchanged():
    result = to_namedtuple({'s': 'text'})
    assert result.s == 'text'
    assert isinstance(result.s, str)


def test_to_namedtuple_dict_value_none_and_set_are_unchanged():
    s = {1, 2}
    result = to_namedtuple({'n': None, 'x': s})
    assert result.n is None
    assert result.x is s


def test_to_namedtuple_dict_value_existing_namedtuple_fields_converted():
    P = namedtuple('P', ['x', 'y'])
    result = to_namedtuple({'p': P(1, 2)})
    assert result.p._fields == ('x', 'y')
    assert result.p == (1, 2)
    assert type(result.p).__name__ == 'NamedTuple'


def test_to_namedtuple_dict_value_empty_namedtuple_kept_as_is():
    E = namedtuple('E', [])
    e = E()
    result = to_namedtuple({'e': e})
    assert result.e is e


def test_to_namedtuple_dict_does_not_mutate_input():
    source = {'b': {'a': 1}, 'c': [1, 2]}
    to_namedtuple(source)
    assert source == {'b': {'a': 1}, 'c': [1, 2]}
    assert type(source['b']) is dict
    assert type(source['c']) is list


def test_to_namedtuple_mappingproxy_fields_are_sorted():
    proxy = MappingProxyType({'b': 1, 'a': 2})
    result = to_namedtuple(proxy)
    assert result._fields == ('a', 'b')
    assert result == (2, 1)


# ---------------------------------------------------------------------------
# OrderedDict handling
# ---------------------------------------------------------------------------

def test_to_namedtuple_ordereddict_preserves_insertion_order():
    result = to_namedtuple(OrderedDict([('b', 2), ('a', 1)]))
    assert result._fields == ('b', 'a')
    assert result == (2, 1)


def test_to_namedtuple_ordereddict_skips_invalid_keys_and_keeps_order():
    od = OrderedDict([('z', 1), ('_y', 2), ('x', 3), ('1', 4)])
    result = to_namedtuple(od)
    assert result._fields == ('z', 'x')
    assert result == (1, 3)


def test_to_namedtuple_plain_dict_sorts_while_ordereddict_does_not():
    plain = to_namedtuple({'b': 2, 'a': 1})
    ordered = to_namedtuple(OrderedDict([('b', 2), ('a', 1)]))
    assert plain._fields == ('a', 'b')
    assert ordered._fields == ('b', 'a')


# ---------------------------------------------------------------------------
# Sequence handling (list / tuple / other sequences)
# ---------------------------------------------------------------------------

def test_to_namedtuple_empty_list_returns_empty_list():
    result = to_namedtuple([])
    assert result == []
    assert type(result) is list


def test_to_namedtuple_empty_tuple_returns_empty_tuple():
    result = to_namedtuple(())
    assert result == ()
    assert type(result) is tuple


def test_to_namedtuple_list_of_scalars_returns_equal_list():
    result = to_namedtuple([1, 2, 3])
    assert result == [1, 2, 3]
    assert type(result) is list


def test_to_namedtuple_list_returns_new_object():
    source = [1]
    result = to_namedtuple(source)
    assert result is not source
    assert result == source


def test_to_namedtuple_tuple_of_scalars_returns_tuple():
    result = to_namedtuple((1, 2))
    assert result == (1, 2)
    assert type(result) is tuple


def test_to_namedtuple_range_returns_tuple_of_items():
    result = to_namedtuple(range(3))
    assert result == (0, 1, 2)
    assert type(result) is tuple


def test_to_namedtuple_list_of_dicts_converts_each_item():
    result = to_namedtuple([{'a': 1}, {'b': 2}])
    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0]._fields == ('a',)
    assert result[0].a == 1
    assert result[1]._fields == ('b',)
    assert result[1].b == 2


def test_to_namedtuple_tuple_of_dicts_converts_each_item():
    result = to_namedtuple(({'a': 1},))
    assert type(result) is tuple
    assert result[0]._fields == ('a',)


def test_to_namedtuple_nested_lists_and_tuples_keep_their_types():
    result = to_namedtuple([[1, [2]], (3,)])
    assert result == [[1, [2]], (3,)]
    assert type(result) is list
    assert type(result[0]) is list
    assert type(result[0][1]) is list
    assert type(result[1]) is tuple


def test_to_namedtuple_list_of_strings_is_unchanged():
    result = to_namedtuple(['ab', 'cd'])
    assert result == ['ab', 'cd']
    assert all(type(item) is str for item in result)


def test_to_namedtuple_list_with_unconvertible_items_keeps_them():
    s = {5}
    result = to_namedtuple([1, None, 'x', {'k': 0}, s])
    assert result[0] == 1
    assert result[1] is None
    assert result[2] == 'x'
    assert result[3]._fields == ('k',)
    assert result[3].k == 0
    assert result[4] is s


def test_to_namedtuple_list_containing_namedtuple_is_converted():
    P = namedtuple('P', ['y', 'x'])
    result = to_namedtuple([P(2, 1)])
    assert result[0]._fields == ('y', 'x')
    assert result[0] == (2, 1)


def test_to_namedtuple_list_containing_namespace_is_converted():
    result = to_namedtuple([SimpleNamespace(z=1)])
    assert result[0]._fields == ('z',)
    assert result[0].z == 1


def test_to_namedtuple_list_of_lists_of_dicts():
    result = to_namedtuple([[{'a': 1}]])
    assert type(result[0]) is list
    assert result[0][0]._fields == ('a',)


# ---------------------------------------------------------------------------
# namedtuple handling
# ---------------------------------------------------------------------------

def test_to_namedtuple_namedtuple_preserves_field_order_and_values():
    P = namedtuple('P', ['y', 'x'])
    result = to_namedtuple(P(2, 1))
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ('y', 'x')
    assert result == (2, 1)


def test_to_namedtuple_namedtuple_with_no_fields_returns_same_object():
    E = namedtuple('E', [])
    e = E()
    result = to_namedtuple(e)
    assert result is e


def test_to_namedtuple_namedtuple_with_dict_value_is_converted():
    Q = namedtuple('Q', ['x'])
    result = to_namedtuple(Q({'a': 1}))
    assert result._fields == ('x',)
    assert result.x._fields == ('a',)
    assert result.x.a == 1


# ---------------------------------------------------------------------------
# SimpleNamespace handling
# ---------------------------------------------------------------------------

def test_to_namedtuple_namespace_fields_are_sorted():
    result = to_namedtuple(SimpleNamespace(b=2, a=1))
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ('a', 'b')
    assert result == (1, 2)


def test_to_namedtuple_empty_namespace_returns_empty_namedtuple():
    result = to_namedtuple(SimpleNamespace())
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ()
    assert result == ()


def test_to_namedtuple_namespace_skips_underscore_attributes():
    result = to_namedtuple(SimpleNamespace(_p=1, a=2))
    assert result._fields == ('a',)
    assert result == (2,)


def test_to_namedtuple_namespace_skips_non_identifier_attributes():
    result = to_namedtuple(SimpleNamespace(**{'a b': 1, 'c': 2}))
    assert result._fields == ('c',)
    assert result == (2,)


def test_to_namedtuple_namespace_nested_in_dict_is_converted():
    result = to_namedtuple({'ns': SimpleNamespace(x=1)})
    assert result.ns._fields == ('x',)
    assert result.ns.x == 1


# ---------------------------------------------------------------------------
# Strings and unsupported top-level types
# ---------------------------------------------------------------------------

def test_to_namedtuple_str_raises_typeerror_with_details():
    with pytest.raises(TypeError, match=re.escape("got: ('str') abc")):
        to_namedtuple('abc')


def test_to_namedtuple_empty_str_raises_typeerror():
    with pytest.raises(TypeError, match="Can convert only"):
        to_namedtuple('')


@pytest.mark.parametrize(
    'obj',
    [0, True, 1.5, None, {1, 2}, frozenset({1}), object()],
    ids=['int', 'bool', 'float', 'none', 'set', 'frozenset', 'object'],
)
def test_to_namedtuple_unsupported_types_raise_typeerror(obj):
    with pytest.raises(TypeError, match="Can convert only"):
        to_namedtuple(obj)


def test_to_namedtuple_unsupported_type_message_contains_type_name():
    with pytest.raises(TypeError, match=re.escape("got: ('int') 5")):
        to_namedtuple(5)


# ---------------------------------------------------------------------------
# Private helper _to_namedtuple (_started flag behaviour)
# ---------------------------------------------------------------------------

def test_private_default_returns_object_unchanged_when_started():
    assert _to_namedtuple(5, _started=True) == 5


def test_private_none_returned_unchanged_when_started():
    assert _to_namedtuple(None, _started=True) is None


def test_private_unknown_object_returned_identically_when_started():
    obj = object()
    assert _to_namedtuple(obj, _started=True) is obj


def test_private_unknown_object_raises_when_not_started():
    with pytest.raises(TypeError, match="Can convert only"):
        _to_namedtuple(object())


def test_private_str_returned_when_started():
    assert _to_namedtuple('ab', _started=True) == 'ab'


def test_private_str_raises_when_not_started():
    with pytest.raises(TypeError, match="Can convert only"):
        _to_namedtuple('ab', _started=False)


def test_private_mapping_converted_regardless_of_started():
    result = _to_namedtuple({'a': 1}, _started=True)
    assert result._fields == ('a',)
    assert result.a == 1


def test_private_list_converted_when_started():
    result = _to_namedtuple([{'a': 1}], _started=True)
    assert type(result) is list
    assert result[0]._fields == ('a',)

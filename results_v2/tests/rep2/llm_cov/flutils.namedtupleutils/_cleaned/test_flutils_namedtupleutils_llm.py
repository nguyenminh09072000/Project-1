import pytest
from collections import OrderedDict, deque, namedtuple
from types import MappingProxyType, SimpleNamespace

import flutils.namedtupleutils
from flutils.namedtupleutils import to_namedtuple

MODULE = flutils.namedtupleutils
PRIVATE = MODULE._to_namedtuple


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_exports_only_to_namedtuple():
    assert MODULE.__all__ == ['to_namedtuple']


# ---------------------------------------------------------------------------
# Unsupported top-level types raise TypeError
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'value',
    [0, 1.5, True, None, {1}, frozenset(), object()],
    ids=['int', 'float', 'bool', 'none', 'set', 'frozenset', 'object'],
)
def test_to_namedtuple_unsupported_type_raises_type_error(value):
    with pytest.raises(TypeError):
        to_namedtuple(value)


def test_to_namedtuple_generator_raises_type_error():
    gen = (x for x in [1, 2])
    with pytest.raises(TypeError):
        to_namedtuple(gen)


def test_to_namedtuple_int_error_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(5)
    assert str(excinfo.value) == (
        "Can convert only 'list', 'tuple', 'dict' to a NamedTuple; "
        "got: ('int') 5"
    )


def test_to_namedtuple_none_error_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(None)
    assert str(excinfo.value) == (
        "Can convert only 'list', 'tuple', 'dict' to a NamedTuple; "
        "got: ('NoneType') None"
    )


def test_to_namedtuple_top_level_str_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple('abc')
    assert str(excinfo.value) == (
        "Can convert only 'list', 'tuple', 'dict' to a NamedTuple; "
        "got: ('str') abc"
    )


def test_to_namedtuple_empty_str_raises_type_error():
    with pytest.raises(TypeError):
        to_namedtuple('')


def test_to_namedtuple_top_level_bytes_raises_type_error():
    with pytest.raises(TypeError):
        to_namedtuple(b'ab')


# ---------------------------------------------------------------------------
# Lists
# ---------------------------------------------------------------------------

def test_list_of_scalars_returns_list_unchanged_values():
    result = to_namedtuple([1, 'a', None])
    assert result == [1, 'a', None]
    assert type(result) is list


def test_list_empty_returns_empty_list():
    result = to_namedtuple([])
    assert result == []
    assert type(result) is list


def test_list_returns_new_object_and_leaves_input_unchanged():
    source = [{'a': 1}, 2]
    result = to_namedtuple(source)
    assert result is not source
    assert source == [{'a': 1}, 2]
    assert type(source[0]) is dict


def test_list_nested_lists_stay_lists():
    result = to_namedtuple([[1, 2], [3]])
    assert result == [[1, 2], [3]]
    assert type(result) is list
    assert type(result[0]) is list
    assert type(result[1]) is list


def test_list_of_dicts_converted_to_namedtuples():
    result = to_namedtuple([{'a': 1}, {'b': 2}])
    assert type(result) is list
    assert repr(result[0]) == 'NamedTuple(a=1)'
    assert repr(result[1]) == 'NamedTuple(b=2)'


def test_list_of_strings_kept_as_strings():
    result = to_namedtuple(['x', 'y'])
    assert result == ['x', 'y']
    assert all(type(item) is str for item in result)


def test_list_of_bytes_kept_as_bytes():
    result = to_namedtuple([b'x'])
    assert result == [b'x']
    assert type(result[0]) is bytes


def test_list_of_set_item_kept_as_set():
    result = to_namedtuple([{1, 2}])
    assert type(result[0]) is set
    assert result[0] == {1, 2}


def test_list_unconvertible_object_identity_preserved():
    sentinel = object()
    result = to_namedtuple([sentinel])
    assert result[0] is sentinel


def test_list_of_empty_dict_becomes_empty_namedtuple():
    result = to_namedtuple([{}])
    assert type(result) is list
    assert len(result[0]) == 0
    assert result[0]._fields == ()
    assert type(result[0]).__name__ == 'NamedTuple'


# ---------------------------------------------------------------------------
# Tuples and other sequences
# ---------------------------------------------------------------------------

def test_tuple_of_scalars_returns_tuple():
    result = to_namedtuple((1, 2))
    assert result == (1, 2)
    assert type(result) is tuple


def test_tuple_empty_returns_empty_tuple():
    result = to_namedtuple(())
    assert result == ()
    assert type(result) is tuple


def test_tuple_items_converted_and_container_stays_tuple():
    result = to_namedtuple(({'a': 1},))
    assert type(result) is tuple
    assert repr(result[0]) == 'NamedTuple(a=1)'


def test_tuple_unconvertible_object_identity_preserved():
    sentinel = object()
    result = to_namedtuple((1, sentinel))
    assert result[1] is sentinel


def test_tuple_subclass_without_fields_returns_plain_tuple():
    class MyTuple(tuple):
        pass

    result = to_namedtuple(MyTuple((1, 2)))
    assert result == (1, 2)
    assert type(result) is tuple


def test_list_subclass_returns_plain_list():
    class MyList(list):
        pass

    result = to_namedtuple(MyList([1, 2]))
    assert result == [1, 2]
    assert type(result) is list


def test_range_returns_tuple():
    result = to_namedtuple(range(3))
    assert result == (0, 1, 2)
    assert type(result) is tuple


def test_deque_has_append_so_returns_list():
    result = to_namedtuple(deque([1, 2]))
    assert result == [1, 2]
    assert type(result) is list


# ---------------------------------------------------------------------------
# Mappings
# ---------------------------------------------------------------------------

def test_dict_simple_keys_sorted_alphabetically():
    result = to_namedtuple({'b': 2, 'a': 1})
    assert repr(result) == 'NamedTuple(a=1, b=2)'
    assert result._fields == ('a', 'b')
    assert result.a == 1
    assert result.b == 2


def test_dict_result_is_namedtuple_instance():
    result = to_namedtuple({'a': 1})
    assert isinstance(result, tuple)
    assert type(result).__name__ == 'NamedTuple'


def test_dict_sorting_is_by_codepoint():
    result = to_namedtuple({'a': 1, 'B': 2})
    assert result._fields == ('B', 'a')


def test_dict_empty_returns_empty_namedtuple():
    result = to_namedtuple({})
    assert len(result) == 0
    assert result._fields == ()
    assert type(result).__name__ == 'NamedTuple'
    assert repr(result) == 'NamedTuple()'


def test_dict_non_string_keys_are_skipped():
    result = to_namedtuple({1: 'x', None: 'y', ('t',): 'z', 'a': 2})
    assert result._fields == ('a',)
    assert result.a == 2


def test_dict_only_non_string_keys_gives_empty_namedtuple():
    result = to_namedtuple({1: 2})
    assert len(result) == 0
    assert result._fields == ()


def test_dict_invalid_identifier_keys_are_skipped():
    result = to_namedtuple({'a-b': 1, '1x': 2, 'a b': 3, 'ok': 4})
    assert result._fields == ('ok',)
    assert result.ok == 4


def test_dict_underscore_prefixed_keys_are_skipped():
    result = to_namedtuple({'_private': 1, 'public': 2})
    assert result._fields == ('public',)
    assert result.public == 2


def test_dict_all_keys_invalid_gives_empty_namedtuple():
    result = to_namedtuple({'a-b': 1, '_x': 2})
    assert len(result) == 0
    assert result._fields == ()


def test_ordered_dict_keeps_insertion_order():
    result = to_namedtuple(OrderedDict([('b', 1), ('a', 2)]))
    assert result._fields == ('b', 'a')
    assert repr(result) == 'NamedTuple(b=1, a=2)'


def test_ordered_dict_skips_invalid_keys_and_keeps_order():
    result = to_namedtuple(OrderedDict([('z', 1), ('-', 2), ('y', 3)]))
    assert result._fields == ('z', 'y')
    assert result.z == 1
    assert result.y == 3


def test_mapping_proxy_is_sorted_like_dict():
    result = to_namedtuple(MappingProxyType({'b': 1, 'a': 2}))
    assert result._fields == ('a', 'b')
    assert result.a == 2
    assert result.b == 1


def test_dict_nested_dict_value_converted():
    result = to_namedtuple({'a': {'b': 1}})
    assert type(result.a).__name__ == 'NamedTuple'
    assert result.a._fields == ('b',)
    assert result.a.b == 1


def test_dict_list_value_converted_and_stays_list():
    result = to_namedtuple({'a': [1, {'b': 2}]})
    assert type(result.a) is list
    assert result.a[0] == 1
    assert result.a[1].b == 2
    assert type(result.a[1]).__name__ == 'NamedTuple'


def test_dict_tuple_value_stays_tuple():
    result = to_namedtuple({'a': (1, {'b': 2})})
    assert type(result.a) is tuple
    assert result.a[0] == 1
    assert result.a[1].b == 2


def test_dict_str_value_untouched():
    result = to_namedtuple({'a': 'xyz'})
    assert result.a == 'xyz'
    assert type(result.a) is str


def test_dict_none_value_untouched():
    result = to_namedtuple({'a': None})
    assert result.a is None


def test_dict_set_value_untouched():
    result = to_namedtuple({'a': {1}})
    assert type(result.a) is set
    assert result.a == {1}


def test_dict_empty_dict_value_becomes_empty_namedtuple():
    result = to_namedtuple({'a': {}})
    assert type(result.a).__name__ == 'NamedTuple'
    assert len(result.a) == 0


def test_dict_value_with_only_invalid_keys_becomes_empty_namedtuple():
    result = to_namedtuple({'a': {'-': 1}})
    assert len(result.a) == 0
    assert result.a._fields == ()


def test_dict_deeply_nested_structure_converted():
    result = to_namedtuple({'a': [{'b': (1, {'c': 2})}]})
    assert type(result.a) is list
    assert type(result.a[0].b) is tuple
    assert result.a[0].b[0] == 1
    assert result.a[0].b[1].c == 2


def test_dict_namedtuple_value_converted():
    Point = namedtuple('Point', ['x', 'y'])
    result = to_namedtuple({'p': Point(1, 2)})
    assert repr(result) == 'NamedTuple(p=NamedTuple(x=1, y=2))'


def test_dict_input_is_not_mutated():
    source = {'b': {'a': 1}, 'c': [1]}
    to_namedtuple(source)
    assert source == {'b': {'a': 1}, 'c': [1]}
    assert type(source['b']) is dict


def test_dict_unconvertible_value_object_identity_preserved():
    sentinel = object()
    result = to_namedtuple({'a': sentinel})
    assert result.a is sentinel


# ---------------------------------------------------------------------------
# Namedtuple inputs (Sequence path with _fields)
# ---------------------------------------------------------------------------

def test_namedtuple_input_converted_to_namedtuple_named_namedtuple():
    Point = namedtuple('Point', ['x', 'y'])
    result = to_namedtuple(Point(1, 2))
    assert repr(result) == 'NamedTuple(x=1, y=2)'
    assert result._fields == ('x', 'y')
    assert type(result).__name__ == 'NamedTuple'


def test_namedtuple_input_field_values_converted():
    Wrap = namedtuple('Wrap', ['inner', 'n'])
    result = to_namedtuple(Wrap({'a': 1}, 2))
    assert result._fields == ('inner', 'n')
    assert result.inner._fields == ('a',)
    assert result.inner.a == 1
    assert result.n == 2


def test_namedtuple_in_list_converted():
    Point = namedtuple('Point', ['x', 'y'])
    result = to_namedtuple([Point(1, 2)])
    assert type(result) is list
    assert repr(result[0]) == 'NamedTuple(x=1, y=2)'


def test_empty_namedtuple_returned_as_same_object():
    Empty = namedtuple('Empty', [])
    obj = Empty()
    result = to_namedtuple(obj)
    assert result is obj


# ---------------------------------------------------------------------------
# SimpleNamespace
# ---------------------------------------------------------------------------

def test_simple_namespace_attributes_sorted():
    result = to_namedtuple(SimpleNamespace(b=2, a=1))
    assert repr(result) == 'NamedTuple(a=1, b=2)'
    assert result._fields == ('a', 'b')


def test_simple_namespace_empty_returns_empty_namedtuple():
    result = to_namedtuple(SimpleNamespace())
    assert len(result) == 0
    assert result._fields == ()
    assert type(result).__name__ == 'NamedTuple'


def test_simple_namespace_invalid_attribute_names_skipped():
    obj = SimpleNamespace(**{'a-b': 1, 'c': 2})
    result = to_namedtuple(obj)
    assert result._fields == ('c',)
    assert result.c == 2


def test_simple_namespace_nested_namespace_converted():
    result = to_namedtuple(SimpleNamespace(a=SimpleNamespace(b=1)))
    assert type(result.a).__name__ == 'NamedTuple'
    assert result.a.b == 1


def test_simple_namespace_list_value_converted_and_stays_list():
    result = to_namedtuple(SimpleNamespace(vals=[{'k': 1}]))
    assert type(result.vals) is list
    assert result.vals[0].k == 1


def test_simple_namespace_in_list_converted():
    result = to_namedtuple([SimpleNamespace(a=1)])
    assert type(result) is list
    assert repr(result[0]) == 'NamedTuple(a=1)'


# ---------------------------------------------------------------------------
# Input validator interaction (monkeypatched)
# ---------------------------------------------------------------------------

def test_dict_validator_called_with_allow_underscore_false(monkeypatch):
    calls = []

    def fake_validate(value, allow_underscore=True):
        calls.append((value, allow_underscore))

    monkeypatch.setattr(MODULE, 'validate_identifier', fake_validate)
    result = to_namedtuple({'a': 1})
    assert calls == [('a', False)]
    assert result._fields == ('a',)


def test_dict_key_rejected_by_isidentifier_when_validator_passes(monkeypatch):
    monkeypatch.setattr(
        MODULE, 'validate_identifier',
        lambda value, allow_underscore=True: None,
    )
    result = to_namedtuple({'a-b': 1, 'ok': 2})
    assert result._fields == ('ok',)
    assert result.ok == 2


# ---------------------------------------------------------------------------
# Private helper _to_namedtuple
# ---------------------------------------------------------------------------

def test_private_default_unsupported_started_returns_obj():
    assert PRIVATE(5, _started=True) == 5


def test_private_default_unsupported_not_started_raises():
    with pytest.raises(TypeError):
        PRIVATE(5)


def test_private_default_explicit_false_raises():
    with pytest.raises(TypeError):
        PRIVATE(5, _started=False)


def test_private_str_started_returns_str():
    assert PRIVATE('abc', _started=True) == 'abc'


def test_private_str_not_started_raises():
    with pytest.raises(TypeError):
        PRIVATE('abc')


def test_private_mapping_converts_regardless_of_started():
    result = PRIVATE({'a': 1})
    assert repr(result) == 'NamedTuple(a=1)'


def test_private_simple_namespace_started_converts():
    result = PRIVATE(SimpleNamespace(a=1), _started=True)
    assert repr(result) == 'NamedTuple(a=1)'

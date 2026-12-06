import inspect
from collections.abc import Mapping
from types import SimpleNamespace
from typing import List, NamedTuple, Tuple, Union, get_args, get_origin

import flutils.namedtupleutils
from flutils.namedtupleutils import to_namedtuple

MODULE = flutils.namedtupleutils


def _started_default(func):
    return inspect.signature(func).parameters['_started'].default


def test_allowed_types_alias_is_union_of_expected_types():
    alias = MODULE._AllowedTypes
    assert get_origin(alias) is Union
    assert get_args(alias) == (List, Mapping, NamedTuple, SimpleNamespace, Tuple)


def test_allowed_types_alias_is_not_none():
    assert MODULE._AllowedTypes is not None


def test_allowed_types_alias_contains_simple_namespace():
    assert SimpleNamespace in get_args(MODULE._AllowedTypes)


def test_mapping_implementation_started_default_is_false():
    impl = MODULE._to_namedtuple.dispatch(dict)
    default = _started_default(impl)
    assert default is False


def test_mapping_implementation_selected_for_mapping_proxy_has_started_default_false():
    from types import MappingProxyType
    impl = MODULE._to_namedtuple.dispatch(MappingProxyType)
    assert _started_default(impl) is False


def test_simple_namespace_implementation_started_default_is_false():
    impl = MODULE._to_namedtuple.dispatch(SimpleNamespace)
    default = _started_default(impl)
    assert default is False


def test_simple_namespace_implementation_registered_directly_has_started_default_false():
    impl = MODULE._to_namedtuple.registry[SimpleNamespace]
    assert _started_default(impl) is False


def test_mapping_registered_implementation_started_default_is_false():
    impl = MODULE._to_namedtuple.registry[Mapping]
    assert _started_default(impl) is False

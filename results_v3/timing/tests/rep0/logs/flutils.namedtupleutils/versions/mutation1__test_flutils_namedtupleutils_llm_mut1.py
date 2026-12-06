"""Regression tests targeting surviving mutants in flutils.namedtupleutils.

Mutants 9 (Mapping handler ``_started`` default) and 53 (SimpleNamespace
handler ``_started`` default) are behaviourally equivalent to the original:
neither handler reads its ``_started`` parameter, and the only call sites
either pass ``_started`` explicitly or rely on the default in a way that
does not reach the handler's body differently. They are therefore not
tested here.

Mutant 0 replaces the ``_AllowedTypes`` Union alias with ``None``. That
changes the runtime type hint of ``to_namedtuple``'s ``obj`` parameter, which
is observable through the public signature, so it is tested here.
"""
import collections.abc
import types
import typing

import flutils.namedtupleutils
from flutils.namedtupleutils import to_namedtuple


def test_allowed_types_alias_is_a_union():
    alias = flutils.namedtupleutils._AllowedTypes
    assert typing.get_origin(alias) is typing.Union


def test_allowed_types_alias_contains_exactly_the_documented_types():
    alias = flutils.namedtupleutils._AllowedTypes
    args = typing.get_args(alias)
    assert len(args) == 5
    assert typing.List in args
    assert collections.abc.Mapping in args
    assert typing.NamedTuple in args
    assert types.SimpleNamespace in args
    assert typing.Tuple in args


def test_to_namedtuple_obj_type_hint_is_allowed_types_alias():
    hints = typing.get_type_hints(to_namedtuple)
    assert hints['obj'] == flutils.namedtupleutils._AllowedTypes
    assert typing.get_origin(hints['obj']) is typing.Union

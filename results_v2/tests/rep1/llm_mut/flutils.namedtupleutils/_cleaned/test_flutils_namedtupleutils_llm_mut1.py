from collections.abc import Mapping
from types import SimpleNamespace
from typing import List, NamedTuple, Tuple, Union, get_args, get_origin

import pytest

import flutils.namedtupleutils
from flutils.namedtupleutils import _to_namedtuple, to_namedtuple

_EXPECTED_PREFIX = "Can convert only 'list', 'tuple', 'dict' to a NamedTuple; "


# ---------------------------------------------------------------------------
# Module-level type alias _AllowedTypes
# ---------------------------------------------------------------------------

def test_allowed_types_is_a_union():
    alias = flutils.namedtupleutils._AllowedTypes
    assert get_origin(alias) is Union


def test_allowed_types_members_are_exact_and_ordered():
    alias = flutils.namedtupleutils._AllowedTypes
    assert get_args(alias) == (
        List,
        Mapping,
        NamedTuple,
        SimpleNamespace,
        Tuple,
    )


def test_to_namedtuple_annotation_uses_allowed_types():
    annotation = to_namedtuple.__annotations__['obj']
    assert annotation is flutils.namedtupleutils._AllowedTypes
    assert get_args(annotation) != ()


# ---------------------------------------------------------------------------
# Exact TypeError messages from the default (unsupported type) handler
# ---------------------------------------------------------------------------

def test_to_namedtuple_int_error_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(5)
    assert str(excinfo.value) == _EXPECTED_PREFIX + "got: ('int') 5"


def test_to_namedtuple_float_error_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple(1.5)
    assert str(excinfo.value) == _EXPECTED_PREFIX + "got: ('float') 1.5"


def test_private_default_error_message_is_exact_when_not_started():
    with pytest.raises(TypeError) as excinfo:
        _to_namedtuple(None)
    assert str(excinfo.value) == _EXPECTED_PREFIX + "got: ('NoneType') None"


# ---------------------------------------------------------------------------
# Exact TypeError messages from the Sequence handler (string branch)
# ---------------------------------------------------------------------------

def test_to_namedtuple_str_error_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple('abc')
    assert str(excinfo.value) == _EXPECTED_PREFIX + "got: ('str') abc"


def test_to_namedtuple_empty_str_error_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        to_namedtuple('')
    assert str(excinfo.value) == _EXPECTED_PREFIX + "got: ('str') "


def test_private_str_error_message_is_exact_when_not_started():
    with pytest.raises(TypeError) as excinfo:
        _to_namedtuple('xy', _started=False)
    assert str(excinfo.value) == _EXPECTED_PREFIX + "got: ('str') xy"

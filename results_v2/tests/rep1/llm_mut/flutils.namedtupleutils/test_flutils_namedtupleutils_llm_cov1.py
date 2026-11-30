import re
from collections import namedtuple

import pytest

import flutils.namedtupleutils
from flutils.namedtupleutils import _to_namedtuple, to_namedtuple


def _make_shrinking_fields_tuple(values):
    """Return a tuple subclass whose ``_fields`` is non-empty for the first
    two accesses and empty afterwards.

    The Sequence handler reads ``_fields`` once in ``hasattr``, once in
    ``list(obj._fields)`` and once more in the ``for attr in obj._fields``
    loop. Returning an empty tuple on the third access makes ``args`` stay
    empty while ``fields`` is non-empty, which is the only way to reach the
    ``if args:`` false branch through the public API.
    """
    calls = {'n': 0}

    class ShrinkingFields(tuple):
        @property
        def _fields(self):
            calls['n'] += 1
            return ('x',) if calls['n'] <= 2 else ()

    return ShrinkingFields(values)


# ---------------------------------------------------------------------------
# Mapping handler: key passes validate_identifier but fails isidentifier()
# ---------------------------------------------------------------------------

def test_to_namedtuple_dict_key_failing_isidentifier_is_skipped(monkeypatch):
    # Replace the validator with a no-op so that a key which is not a valid
    # identifier reaches the ``key.isidentifier()`` check.
    monkeypatch.setattr(
        flutils.namedtupleutils,
        'validate_identifier',
        lambda value, **kwargs: None,
    )
    result = to_namedtuple({'b c': 1, 'a': 2})
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ('a',)
    assert result == (2,)


def test_to_namedtuple_dict_only_non_identifier_keys_yields_empty(monkeypatch):
    monkeypatch.setattr(
        flutils.namedtupleutils,
        'validate_identifier',
        lambda value, **kwargs: None,
    )
    result = to_namedtuple({'1x': 1, 'a-b': 2})
    assert result._fields == ()
    assert result == ()


def test_to_namedtuple_dict_identifier_key_still_kept_with_noop_validator(monkeypatch):
    # With the validator disabled, a genuine identifier must still be kept,
    # confirming the isidentifier() check is what drops the invalid key.
    monkeypatch.setattr(
        flutils.namedtupleutils,
        'validate_identifier',
        lambda value, **kwargs: None,
    )
    result = to_namedtuple({'ok': 7, 'not ok': 8})
    assert result._fields == ('ok',)
    assert result == (7,)


def test_private_mapping_key_failing_isidentifier_is_skipped(monkeypatch):
    monkeypatch.setattr(
        flutils.namedtupleutils,
        'validate_identifier',
        lambda value, **kwargs: None,
    )
    result = _to_namedtuple({'x y': 1, 'z': 3}, _started=True)
    assert result._fields == ('z',)
    assert result == (3,)


# ---------------------------------------------------------------------------
# Sequence handler: namedtuple-like object whose fields vanish mid-loop
# ---------------------------------------------------------------------------

def test_to_namedtuple_fields_empty_in_loop_returns_original_object():
    obj = _make_shrinking_fields_tuple((1, 2))
    result = to_namedtuple(obj)
    assert result is obj


def test_private_fields_empty_in_loop_returns_original_object_when_started():
    obj = _make_shrinking_fields_tuple((5,))
    result = _to_namedtuple(obj, _started=True)
    assert result is obj


def test_to_namedtuple_fields_empty_in_loop_does_not_build_namedtuple():
    obj = _make_shrinking_fields_tuple(())
    result = to_namedtuple(obj)
    assert result is obj
    assert type(result) is type(obj)
    assert type(result).__name__ != 'NamedTuple'

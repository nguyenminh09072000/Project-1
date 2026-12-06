import pytest
from collections import namedtuple

import flutils.namedtupleutils
from flutils.namedtupleutils import to_namedtuple

MODULE = flutils.namedtupleutils


def _make_shrinking_fields_tuple_class():
    """Tuple subclass whose ``_fields`` is non-empty for the first two reads
    (the ``hasattr`` check and ``list(obj._fields)``) and empty afterwards
    (the ``for attr in obj._fields`` loop)."""
    state = {'reads': 0}

    class ShrinkingFields(tuple):
        @property
        def _fields(self):
            state['reads'] += 1
            return ('x',) if state['reads'] <= 2 else ()

    return ShrinkingFields, state


def test_namedtuple_fields_nonempty_but_loop_yields_no_args_returns_obj():
    cls, state = _make_shrinking_fields_tuple_class()
    obj = cls((1, 2))
    result = to_namedtuple(obj)
    # The branch `if args:` was false, so the original object is returned.
    assert result is obj
    assert type(result) is cls
    assert tuple(result) == (1, 2)
    # Confirm the fields were read exactly three times along this path.
    assert state['reads'] == 3


def test_namedtuple_fields_nonempty_but_loop_yields_no_args_does_not_build_namedtuple():
    cls, _ = _make_shrinking_fields_tuple_class()
    obj = cls((5,))
    result = to_namedtuple(obj)
    # No 'NamedTuple' class was built, so the result keeps the original type.
    assert type(result) is not type(namedtuple('NamedTuple', ['x'])(5))
    assert type(result).__name__ == 'ShrinkingFields'

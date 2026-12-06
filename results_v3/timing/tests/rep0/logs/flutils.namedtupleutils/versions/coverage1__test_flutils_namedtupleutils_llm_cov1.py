import flutils.namedtupleutils
from collections import OrderedDict

import pytest

from flutils.namedtupleutils import to_namedtuple


class _ReadCountingFields(tuple):
    """A tuple whose ``_fields`` looks non-empty for the first two reads
    (the ``hasattr`` check and ``list(obj._fields)``) and empty afterwards
    (the iteration loop), so the namedtuple branch builds no arguments."""

    @property
    def _fields(self):
        reads = self.__dict__.get('_reads', 0)
        self.__dict__['_reads'] = reads + 1
        return ('a',) if reads < 2 else ()


def test_mapping_key_rejected_by_isidentifier_is_skipped(monkeypatch):
    # Force validate_identifier to accept everything so that the only
    # remaining filter is key.isidentifier(), which must then reject 'a-b'.
    monkeypatch.setattr(
        flutils.namedtupleutils,
        'validate_identifier',
        lambda *args, **kwargs: None,
    )
    result = to_namedtuple({'a-b': 1, 'ok': 2})
    assert type(result).__name__ == 'NamedTuple'
    assert result._fields == ('ok',)
    assert result == (2,)


def test_ordered_dict_key_rejected_by_isidentifier_is_skipped_and_loop_continues(
        monkeypatch):
    monkeypatch.setattr(
        flutils.namedtupleutils,
        'validate_identifier',
        lambda *args, **kwargs: None,
    )
    od = OrderedDict([('a-b', 1), ('z', 2), ('c d', 3)])
    result = to_namedtuple(od)
    assert result._fields == ('z',)
    assert result == (2,)
    assert result.z == 2


def test_namedtuple_branch_with_no_built_args_returns_original_object():
    obj = _ReadCountingFields((1,))
    result = to_namedtuple(obj)
    assert result is obj
    # Exactly three reads of _fields: hasattr, list(...), and the for-loop.
    assert obj.__dict__['_reads'] == 3


def test_namedtuple_branch_with_no_built_args_keeps_contents():
    obj = _ReadCountingFields((1, 'two'))
    result = to_namedtuple(obj)
    assert tuple(result) == (1, 'two')
    assert type(result) is _ReadCountingFields

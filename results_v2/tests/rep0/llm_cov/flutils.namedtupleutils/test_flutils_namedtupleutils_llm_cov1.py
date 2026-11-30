import flutils.namedtupleutils
from flutils.namedtupleutils import to_namedtuple


def _is_nt(value):
    """True if value is a NamedTuple produced by the module (not a plain tuple)."""
    return isinstance(value, tuple) and type(value).__name__ == 'NamedTuple'


class _TupleWithOneShotFields(tuple):
    """A tuple subclass whose ``_fields`` is a one-shot iterator.

    The namedtuple branch calls ``list(obj._fields)`` first, which consumes the
    iterator. The later ``for attr in obj._fields`` loop then sees nothing, so
    ``args`` stays empty even though ``fields`` is non-empty.
    """


def test_dict_key_failing_isidentifier_after_validation_is_skipped(monkeypatch):
    # validate_identifier is patched to accept everything so that the
    # `key.isidentifier()` check is the only thing rejecting 'a b'.
    calls = []

    def permissive_validate(key, allow_underscore):
        calls.append((key, allow_underscore))

    monkeypatch.setattr(
        flutils.namedtupleutils, 'validate_identifier', permissive_validate
    )

    result = to_namedtuple({'a b': 1, 'c': 2})

    assert calls == [('a b', False), ('c', False)]
    assert result._fields == ('c',)
    assert tuple(result) == (2,)


def test_dict_all_keys_failing_isidentifier_gives_empty_namedtuple(monkeypatch):
    monkeypatch.setattr(
        flutils.namedtupleutils,
        'validate_identifier',
        lambda key, allow_underscore: None,
    )

    result = to_namedtuple({'a b': 1, '1x': 2})

    assert _is_nt(result)
    assert result._fields == ()
    assert repr(result) == 'NamedTuple()'


def test_namedtuple_branch_with_consumed_fields_returns_original_object():
    obj = _TupleWithOneShotFields((1,))
    obj._fields = iter(['a'])

    result = to_namedtuple(obj)

    # fields was non-empty, but args stayed empty, so the original is returned.
    assert result is obj
    assert not _is_nt(result)
    assert tuple(result) == (1,)


def test_namedtuple_branch_with_consumed_fields_nested_in_list():
    obj = _TupleWithOneShotFields((7,))
    obj._fields = iter(['v'])

    result = to_namedtuple([obj])

    assert type(result) is list
    assert len(result) == 1
    assert result[0] is obj

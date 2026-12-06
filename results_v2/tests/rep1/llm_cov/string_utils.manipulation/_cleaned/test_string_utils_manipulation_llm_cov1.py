import pytest

import string_utils.manipulation as manipulation
from string_utils.manipulation import prettify


class _StubMatch:
    """Minimal stand-in for re.Match exposing only group(n)."""

    def __init__(self, captured):
        self._captured = captured

    def group(self, index=0):
        assert index == 1, 'helper must only read group(1)'
        return self._captured


def _formatter():
    formatter_cls = getattr(manipulation, '__StringFormatter')
    return formatter_cls('placeholder text')


def _ensure_spaces_around(captured):
    helper = getattr(_formatter(), '_StringFormatter__ensure_spaces_around')
    return helper(_StubMatch(captured))


# ---------------------------------------------------------------- __ensure_spaces_around (direct)

def test_ensure_spaces_around_wraps_operator_with_single_spaces():
    assert _ensure_spaces_around('+') == ' + '


def test_ensure_spaces_around_strips_existing_surrounding_whitespace():
    assert _ensure_spaces_around('   =   ') == ' = '


def test_ensure_spaces_around_strips_tabs_and_newlines():
    assert _ensure_spaces_around('\t*\n') == ' * '


def test_ensure_spaces_around_empty_capture_yields_two_spaces():
    assert _ensure_spaces_around('') == '  '


def test_ensure_spaces_around_keeps_inner_text_of_capture():
    assert _ensure_spaces_around(' ab ') == ' ab '


def test_ensure_spaces_around_result_is_always_length_plus_two_for_stripped_capture():
    result = _ensure_spaces_around('/')
    assert result == ' / '
    assert len(result) == 3


# ---------------------------------------------------------------- SPACES_AROUND via prettify()

def test_prettify_spaces_around_plus_operator():
    assert prettify('1+2') == '1 + 2'


def test_prettify_spaces_around_equals_operator_with_uppercase_first():
    assert prettify('a=b') == 'A = b'


def test_prettify_spaces_around_operator_collapses_existing_spaces():
    assert prettify('1  +  2') == '1 + 2'


def test_prettify_leading_operator_gets_no_added_spaces():
    # The SPACES_AROUND pattern only applies when the operator follows other text,
    # so a leading "+" is left attached to the following digit.
    assert prettify('+5') == '+5'

import re

import pytest

import string_utils.manipulation
from string_utils.manipulation import prettify


# Private helper access. Module-level class names are not name-mangled, so the
# formatter class can be fetched by its literal name. Inside the class, the
# method "__ensure_spaces_around" is stored as "_StringFormatter__ensure_spaces_around".
_StringFormatter = getattr(string_utils.manipulation, '__StringFormatter')


def _formatter(text='unused'):
    return _StringFormatter(text)


def test_ensure_spaces_around_wraps_stripped_group_with_single_spaces():
    match = re.compile(r'(.*)').match('  ab  ')
    result = _formatter()._StringFormatter__ensure_spaces_around(match)
    assert result == ' ab '


def test_ensure_spaces_around_strips_only_inner_padding_then_adds_one_space_each_side():
    match = re.compile(r'(.*)').match('\t x y \t')
    result = _formatter()._StringFormatter__ensure_spaces_around(match)
    assert result == ' x y '


def test_ensure_spaces_around_empty_group_yields_two_spaces():
    match = re.compile(r'(.*)').match('   ')
    result = _formatter()._StringFormatter__ensure_spaces_around(match)
    assert result == '  '


def test_ensure_spaces_around_no_padding_still_adds_spaces():
    match = re.compile(r'(.*)').match('+')
    result = _formatter()._StringFormatter__ensure_spaces_around(match)
    assert result == ' + '


def test_prettify_adds_spaces_around_plus_operator():
    assert prettify('2+2') == '2 + 2'


def test_prettify_keeps_already_spaced_operator_unchanged():
    assert prettify('5 = 5') == '5 = 5'


def test_prettify_adds_spaces_around_slash_operator():
    assert prettify('10/2') == '10 / 2'

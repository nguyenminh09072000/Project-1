import re

import pytest

import string_utils.manipulation


def _ensure_spaces_around_method():
    """Return the private __ensure_spaces_around bound method of __StringFormatter."""
    formatter_cls = getattr(string_utils.manipulation, '__StringFormatter')
    formatter = formatter_cls('text')
    return getattr(formatter, '_StringFormatter__ensure_spaces_around')


def _group1_match(text):
    """Build a regex match whose group(1) is the full given text."""
    return re.search(r'(.*)', text)


def test_ensure_spaces_around_wraps_word_with_single_spaces():
    method = _ensure_spaces_around_method()
    assert method(_group1_match('foo')) == ' foo '


def test_ensure_spaces_around_strips_surrounding_whitespace_before_wrapping():
    method = _ensure_spaces_around_method()
    assert method(_group1_match('  foo  ')) == ' foo '


def test_ensure_spaces_around_strips_tabs_and_newlines():
    method = _ensure_spaces_around_method()
    assert method(_group1_match('\tbar\t')) == ' bar '


def test_ensure_spaces_around_keeps_inner_content_untouched():
    method = _ensure_spaces_around_method()
    assert method(_group1_match(' a + b ')) == ' a + b '


def test_ensure_spaces_around_whitespace_only_group_gives_two_spaces():
    method = _ensure_spaces_around_method()
    assert method(_group1_match('   ')) == '  '


def test_ensure_spaces_around_empty_group_gives_two_spaces():
    method = _ensure_spaces_around_method()
    assert method(_group1_match('')) == '  '


def test_ensure_spaces_around_result_has_exactly_one_space_each_side():
    method = _ensure_spaces_around_method()
    result = method(_group1_match('   x   '))
    assert result == ' x '
    assert result[0] == ' ' and result[1] != ' '
    assert result[-1] == ' ' and result[-2] != ' '


@pytest.mark.parametrize('text, expected', [
    ('+', ' + '),
    ('  -  ', ' - '),
    ('x=y', ' x=y '),
])
def test_ensure_spaces_around_parametrized_values(text, expected):
    method = _ensure_spaces_around_method()
    assert method(_group1_match(text)) == expected

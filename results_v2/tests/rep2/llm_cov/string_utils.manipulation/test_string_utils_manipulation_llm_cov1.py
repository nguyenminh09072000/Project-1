"""Additional coverage for the __StringFormatter regex callbacks in string_utils.manipulation.

These private callbacks only run when specific PRETTIFY_RE patterns match, so they are
exercised directly with a minimal stand-in for re.Match. Each stub only answers
group(1), so any callback that reads a different group fails loudly.
"""

import pytest

import string_utils.manipulation as manipulation
from string_utils.errors import InvalidInputError


class _FakeMatch:
    """Minimal stand-in for re.Match exposing only the groups supplied."""

    def __init__(self, groups):
        self._groups = groups
        self.requested = []

    def group(self, index=0):
        self.requested.append(index)
        return self._groups[index]


def _formatter(text='unused'):
    formatter_cls = getattr(manipulation, '__StringFormatter')
    return formatter_cls(text)


def _callback(name):
    return getattr(_formatter(), '_StringFormatter__' + name)


def _match_group1(value):
    return _FakeMatch({1: value})


# ---------------------------------------------------------------------------
# __ensure_left_space_only: returns a single leading space + stripped group(1)
# ---------------------------------------------------------------------------

def test_ensure_left_space_only_strips_and_prefixes_single_space():
    callback = _callback('ensure_left_space_only')
    match = _match_group1('  abc  ')
    assert callback(match) == ' abc'
    assert match.requested == [1]


def test_ensure_left_space_only_collapses_tabs_and_newlines():
    callback = _callback('ensure_left_space_only')
    assert callback(_match_group1('\t\nword\n')) == ' word'


def test_ensure_left_space_only_without_surrounding_spaces_still_prefixes():
    callback = _callback('ensure_left_space_only')
    assert callback(_match_group1('word')) == ' word'


def test_ensure_left_space_only_empty_group_returns_single_space():
    callback = _callback('ensure_left_space_only')
    assert callback(_match_group1('   ')) == ' '


# ---------------------------------------------------------------------------
# __ensure_spaces_around: one space on each side of stripped group(1)
# ---------------------------------------------------------------------------

def test_ensure_spaces_around_wraps_stripped_group_with_single_spaces():
    callback = _callback('ensure_spaces_around')
    match = _match_group1('  abc  ')
    assert callback(match) == ' abc '
    assert match.requested == [1]


def test_ensure_spaces_around_strips_mixed_whitespace():
    callback = _callback('ensure_spaces_around')
    assert callback(_match_group1(' \tabc\n ')) == ' abc '


def test_ensure_spaces_around_already_clean_group_gets_both_spaces():
    callback = _callback('ensure_spaces_around')
    assert callback(_match_group1('+')) == ' + '


def test_ensure_spaces_around_empty_group_returns_two_spaces():
    callback = _callback('ensure_spaces_around')
    assert callback(_match_group1('   ')) == '  '


# ---------------------------------------------------------------------------
# __remove_internal_spaces: returns stripped group(1) with no added spaces
# ---------------------------------------------------------------------------

def test_remove_internal_spaces_strips_outer_whitespace_only():
    callback = _callback('remove_internal_spaces')
    match = _match_group1('  x  ')
    assert callback(match) == 'x'
    assert match.requested == [1]


def test_remove_internal_spaces_keeps_inner_content_intact():
    callback = _callback('remove_internal_spaces')
    assert callback(_match_group1('\t a b \n')) == 'a b'


def test_remove_internal_spaces_already_clean_group_unchanged():
    callback = _callback('remove_internal_spaces')
    assert callback(_match_group1('word')) == 'word'


def test_remove_internal_spaces_whitespace_only_group_returns_empty_string():
    callback = _callback('remove_internal_spaces')
    assert callback(_match_group1(' \t ')) == ''


# ---------------------------------------------------------------------------
# __fix_saxon_genitive: removes all spaces in group(1) and appends one space
# ---------------------------------------------------------------------------

def test_fix_saxon_genitive_removes_spaces_and_appends_single_space():
    callback = _callback('fix_saxon_genitive')
    match = _match_group1("Dave' s")
    assert callback(match) == "Dave's "
    assert match.requested == [1]


def test_fix_saxon_genitive_removes_every_space_in_group():
    callback = _callback('fix_saxon_genitive')
    assert callback(_match_group1("the  dog' s  ")) == "thedog's "


def test_fix_saxon_genitive_group_without_spaces_only_gets_trailing_space():
    callback = _callback('fix_saxon_genitive')
    assert callback(_match_group1("Dave's")) == "Dave's "


def test_fix_saxon_genitive_does_not_strip_tabs():
    callback = _callback('fix_saxon_genitive')
    # only the literal space character is removed by this callback
    assert callback(_match_group1("a\tb ")) == "a\tb "


# ---------------------------------------------------------------------------
# Constructor guard on the formatter, reached through these callbacks' owner
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [None, 0, b'bytes'])
def test_string_formatter_constructor_rejects_non_string_for_callback_owner(value):
    with pytest.raises(InvalidInputError):
        _formatter(value)

"""Additional regression tests for boltons.strutils covering previously
unexecuted lines and branches: the asciify decode fallback, the
DeaccenterDict.__missing__ early return, and the iter_splitlines branch
where a match starts before the previous match ended.
"""

import pytest

import boltons.strutils
from boltons.strutils import DeaccenterDict, asciify, iter_splitlines


# ----------------------------------------------------- asciify decode fallback

class _EncodeRaisesDecodeErrorStr(str):
    """A str whose encode() raises UnicodeDecodeError, mimicking a
    non-unicode input that reaches the inner except clause. decode()
    returns a plain str with the value given by ``decoded``."""

    decoded = 'abc'

    def encode(self, *args, **kwargs):
        raise UnicodeDecodeError('ascii', b'\xff', 0, 1, 'forced')

    def decode(self, encoding='utf-8', errors='strict'):
        return self.decoded


def test_asciify_decode_fallback_returns_ascii_bytes():
    text = _EncodeRaisesDecodeErrorStr('ignored')
    text.decoded = 'abc'
    result = asciify(text)
    assert result == b'abc'
    assert type(result) is bytes


def test_asciify_decode_fallback_non_ascii_goes_to_deaccent_path():
    # decode() yields 'é', so the second encode raises UnicodeEncodeError,
    # which the outer handler deaccents to 'e'.
    text = _EncodeRaisesDecodeErrorStr('ignored')
    text.decoded = 'é'
    assert asciify(text) == b'e'


def test_asciify_decode_fallback_unmappable_uses_replace():
    text = _EncodeRaisesDecodeErrorStr('ignored')
    text.decoded = '日'
    assert asciify(text) == b'?'


def test_asciify_decode_fallback_unmappable_ignore_drops_char():
    text = _EncodeRaisesDecodeErrorStr('ignored')
    text.decoded = '日'
    assert asciify(text, ignore=True) == b''


# ----------------------------------------------- DeaccenterDict.__missing__

def test_deaccenter_dict_missing_with_present_key_returns_stored_value():
    d = DeaccenterDict({0x41: 'X'})
    assert d.__missing__(0x41) == 'X'
    assert len(d) == 1


def test_deaccenter_dict_missing_with_present_none_value_recomputes():
    # A stored None is treated as absent, so __missing__ computes the
    # value and stores it back.
    d = DeaccenterDict({0x11B: None})
    assert d.__missing__(0x11B) == 0x65
    assert dict.__getitem__(d, 0x11B) == 0x65


# ----------------------------------------------- iter_splitlines overlap branch

class _FakeMatch:
    def __init__(self, start, end):
        self._start = start
        self._end = end

    def start(self, group=0):
        assert group == 1
        return self._start

    def end(self, group=0):
        assert group == 1
        return self._end


class _FakePattern:
    """Stands in for the line-ending regex so that overlapping matches,
    which the real pattern cannot produce, can be fed to iter_splitlines."""

    def __init__(self, matches):
        self._matches = matches

    def finditer(self, text):
        return iter(self._matches)


def test_iter_splitlines_overlapping_match_skips_yield(monkeypatch):
    # Second match starts (2) before the first one ends (3), so the
    # "prev_end <= start" test is false and no slice is yielded for it.
    fake = _FakePattern([_FakeMatch(1, 3), _FakeMatch(2, 4)])
    monkeypatch.setattr(boltons.strutils, '_line_ending_re', fake)
    assert list(iter_splitlines('abcdef')) == ['a', 'ef']


def test_iter_splitlines_overlapping_match_at_end_yields_empty(monkeypatch):
    # Overlapping second match also ends at len(text), so the trailing
    # empty line is yielded even though the slice before it was skipped.
    fake = _FakePattern([_FakeMatch(1, 3), _FakeMatch(2, 6)])
    monkeypatch.setattr(boltons.strutils, '_line_ending_re', fake)
    assert list(iter_splitlines('abcdef')) == ['a', '']

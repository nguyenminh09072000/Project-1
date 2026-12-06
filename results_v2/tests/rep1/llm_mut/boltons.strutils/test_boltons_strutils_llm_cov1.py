import pytest

import boltons.strutils
from boltons.strutils import DeaccenterDict, asciify, iter_splitlines


class _DecodeOnlyText:
    """Stand-in for a non-unicode object: encode() fails with UnicodeDecodeError,
    decode() returns a real str, which is then encoded normally."""

    def __init__(self, decoded):
        self.decoded = decoded
        self.decode_codecs = []

    def encode(self, codec):
        raise UnicodeDecodeError('ascii', b'\xff', 0, 1, 'invalid start byte')

    def decode(self, codec):
        self.decode_codecs.append(codec)
        return self.decoded


def test_asciify_decode_fallback_returns_encoded_ascii():
    text = _DecodeOnlyText('abc')
    assert asciify(text) == b'abc'


def test_asciify_decode_fallback_uses_utf8_codec():
    text = _DecodeOnlyText('abc')
    asciify(text)
    assert text.decode_codecs == ['utf-8']


def test_asciify_decode_fallback_non_ascii_result_is_replaced():
    # After decoding, the str still contains non-ASCII, so the outer
    # UnicodeEncodeError handler deaccents and replaces it.
    text = _DecodeOnlyText('Beyoncé')
    assert asciify(text) == b'Beyonce'


def test_asciify_decode_fallback_non_ascii_result_ignored_when_requested():
    text = _DecodeOnlyText('中')
    assert asciify(text, ignore=True) == b''


def test_deaccenter_missing_returns_existing_value_without_recomputing():
    # __missing__ is normally only reached for absent keys; calling it directly
    # with a key already present hits the early-return branch.
    d = DeaccenterDict({0xe9: 'X'})
    assert d.__missing__(0xe9) == 'X'


def test_deaccenter_missing_early_return_leaves_dict_unchanged():
    d = DeaccenterDict({0xe9: 'X'})
    d.__missing__(0xe9)
    assert dict(d) == {0xe9: 'X'}


class _FakeMatch:
    def __init__(self, start, end):
        self._start = start
        self._end = end

    def start(self, group=0):
        return self._start

    def end(self, group=0):
        return self._end


class _FakeLineEndingPattern:
    """Yields overlapping matches, which the real non-overlapping regex never
    produces, so the 'prev_end <= start' false branch can be exercised."""

    def __init__(self, matches):
        self._matches = matches

    def finditer(self, text):
        return iter(self._matches)


def test_iter_splitlines_overlapping_match_skips_empty_slice(monkeypatch):
    fake = _FakeLineEndingPattern([_FakeMatch(0, 2), _FakeMatch(1, 3)])
    monkeypatch.setattr(boltons.strutils, '_line_ending_re', fake)
    # First match yields the empty prefix; the second match starts before the
    # previous end, so nothing is yielded for it. The tail is 'def'.
    assert list(iter_splitlines('abcdef')) == ['', 'def']


def test_iter_splitlines_overlapping_match_updates_prev_end(monkeypatch):
    fake = _FakeLineEndingPattern([_FakeMatch(0, 2), _FakeMatch(1, 4)])
    monkeypatch.setattr(boltons.strutils, '_line_ending_re', fake)
    # prev_end becomes 4 after the second match, so the tail is text[4:].
    assert list(iter_splitlines('abcdef')) == ['', 'ef']

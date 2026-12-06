"""Additional coverage tests for boltons.strutils.

Targets lines/branches not exercised by the primary test file:
  - asciify decode/re-encode fallback
  - DeaccenterDict.__missing__ cached-value branch
  - bytes2human loop completing without a break
  - iter_splitlines overlapping-match branch
  - format_int_list repeated value inside an open range
"""

import boltons.strutils
from boltons.strutils import (
    DeaccenterDict,
    asciify,
    bytes2human,
    format_int_list,
    iter_splitlines,
)


# ---------------------------------------------------------------- asciify fallback path

class _EncodeFailsOnce:
    """Stand-in whose first encode() raises UnicodeDecodeError.

    asciify() then takes its decode-and-retry branch. decode() returns a
    plain str, whose encode('ascii') succeeds.
    """

    def __init__(self):
        self.encode_calls = 0
        self.decode_calls = 0

    def encode(self, encoding):
        self.encode_calls += 1
        if self.encode_calls == 1:
            raise UnicodeDecodeError('ascii', b'\xff', 0, 1, 'forced')
        return b'never reached'

    def decode(self, encoding):
        self.decode_calls += 1
        return 'abc'


def test_asciify_decode_fallback_returns_ascii_bytes():
    obj = _EncodeFailsOnce()
    assert asciify(obj) == b'abc'


def test_asciify_decode_fallback_calls_decode_once_and_encode_once():
    obj = _EncodeFailsOnce()
    asciify(obj)
    assert obj.encode_calls == 1
    assert obj.decode_calls == 1


# ---------------------------------------------------------------- DeaccenterDict.__missing__

def test_deaccenter_dict_missing_returns_cached_value_directly():
    # __missing__ is normally only reached for absent keys; calling it
    # directly with a present key exercises the `ch is not None` branch.
    d = DeaccenterDict({0x41: 'Z'})
    assert d.__missing__(0x41) == 'Z'


def test_deaccenter_dict_missing_direct_call_does_not_store_value():
    d = DeaccenterDict({0x41: 'Z'})
    d.__missing__(0x41)
    assert d[0x41] == 'Z'
    assert len(d) == 1


# ---------------------------------------------------------------- bytes2human beyond the largest unit

@pytest_free_param_placeholder if False else (lambda f: f)
def _unused():  # pragma: no cover - keeps module-level structure simple
    pass


def test_bytes2human_beyond_largest_unit_uses_last_symbol():
    # 1024**8 + 1 exceeds every bound, so the loop finishes without break
    # and the last range (Z -> Y) supplies size and symbol.
    assert bytes2human(1024 ** 8 + 1) == '1024Z'


def test_bytes2human_beyond_largest_unit_with_digits():
    assert bytes2human(1024 ** 8 + 1, 2) == '1024.00Z'


def test_bytes2human_beyond_largest_unit_negative():
    assert bytes2human(-(1024 ** 8 + 1)) == '-1024Z'


# ---------------------------------------------------------------- iter_splitlines overlapping match

class _FakeMatch:
    def __init__(self, start, end):
        self._start = start
        self._end = end

    def start(self, group=0):
        return self._start

    def end(self, group=0):
        return self._end


class _FakeLineEndingPattern:
    def __init__(self, matches):
        self._matches = matches

    def finditer(self, text):
        return iter(self._matches)


def test_iter_splitlines_overlapping_match_does_not_yield_empty_slice(monkeypatch):
    # The real regex never produces overlapping matches, so inject a pattern
    # whose second match starts before the first one ends. The
    # `prev_end <= start` check is then False and no slice is yielded for it.
    fake = _FakeLineEndingPattern([_FakeMatch(2, 4), _FakeMatch(3, 5)])
    monkeypatch.setattr(boltons.strutils, '_line_ending_re', fake)
    assert list(iter_splitlines('abcdef')) == ['ab', 'f']


def test_iter_splitlines_overlapping_match_tail_follows_last_end(monkeypatch):
    fake = _FakeLineEndingPattern([_FakeMatch(1, 2), _FakeMatch(1, 3)])
    monkeypatch.setattr(boltons.strutils, '_line_ending_re', fake)
    assert list(iter_splitlines('abcd')) == ['a', 'd']


# ---------------------------------------------------------------- format_int_list repeated value in open range

def test_format_int_list_repeat_inside_open_range():
    # Second 2 arrives while [1, 2] is an open range: delta == 0 hits the
    # `else: continue` branch.
    assert format_int_list([1, 2, 2]) == '1-2'


def test_format_int_list_repeat_inside_range_then_gap():
    assert format_int_list([1, 2, 2, 3]) == '1-3'


def test_format_int_list_repeats_then_separate_value():
    assert format_int_list([1, 2, 3, 3, 5]) == '1-3,5'


def test_format_int_list_many_repeats_of_single_value():
    assert format_int_list([1, 1, 1]) == '1'

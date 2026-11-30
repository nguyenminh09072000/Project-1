import boltons.strutils
import pytest

from boltons.strutils import args2cmd, format_int_list, iter_splitlines, singularize


# ---------------------------------------------------------------------------
# singularize: two-letter plural-looking words not in the irregular tables
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("word, expected", [
    ("as", "a"),   # len == 2 branch: word[:-1]
    ("is", "i"),
    ("As", "A"),   # case pattern preserved via _match_case (title)
    ("AS", "A"),   # case pattern preserved via _match_case (upper)
])
def test_singularize_two_letter_word_ending_in_s(word, expected):
    assert singularize(word) == expected


# ---------------------------------------------------------------------------
# iter_splitlines: overlapping matches (defensive branch)
#
# finditer() never yields overlapping matches, so the `prev_end <= start`
# guard is only reachable if the module-level regex misbehaves. We replace
# the compiled pattern with a fake one that yields an overlapping match to
# exercise the false side of that guard.
# ---------------------------------------------------------------------------

class _FakeMatch:
    def __init__(self, start, end):
        self._start = start
        self._end = end

    def start(self, group=0):
        return self._start

    def end(self, group=0):
        return self._end


class _FakePattern:
    def __init__(self, matches):
        self._matches = matches

    def finditer(self, text):
        return iter(self._matches)


def test_iter_splitlines_overlapping_match_skips_yield(monkeypatch):
    fake = _FakePattern([_FakeMatch(2, 5), _FakeMatch(3, 4)])
    monkeypatch.setattr(boltons.strutils, "_line_ending_re", fake)
    # First match: yields 'ab' (prev_end 0 <= start 2), prev_end -> 5.
    # Second match starts at 3 < prev_end 5, so no segment is yielded.
    # prev_end -> 4; the tail 'efgh' is then yielded.
    assert list(iter_splitlines("abcdefgh")) == ["ab", "efgh"]


def test_iter_splitlines_overlapping_match_at_end_still_flags_end(monkeypatch):
    fake = _FakePattern([_FakeMatch(1, 3), _FakeMatch(2, 8)])
    monkeypatch.setattr(boltons.strutils, "_line_ending_re", fake)
    # text len 8. First match: yields 'a' (0..1), end 3 != 8, prev_end=3.
    # Second match start 2 < 3: no yield; end == 8 so '' is yielded; prev_end=8.
    # Tail is empty, so nothing else.
    assert list(iter_splitlines("abcdefgh")) == ["a", ""]


# ---------------------------------------------------------------------------
# args2cmd: backslash run followed by an ordinary character
# ---------------------------------------------------------------------------

def test_args2cmd_backslash_before_ordinary_char_is_literal():
    # The buffered backslash is flushed unchanged when a normal char follows.
    assert args2cmd(["a\\b"]) == "a\\b"


def test_args2cmd_multiple_backslashes_before_ordinary_char_are_literal():
    assert args2cmd(["a\\\\b"]) == "a\\\\b"


def test_args2cmd_backslash_run_then_char_inside_quoted_arg():
    # Quoted argument (contains a space): backslash before ordinary char is
    # flushed in the loop, and the closing quote is still appended.
    assert args2cmd(["x y\\z"]) == '"x y\\z"'


# ---------------------------------------------------------------------------
# format_int_list: duplicate values while a contiguous run is open
# ---------------------------------------------------------------------------

def test_format_int_list_duplicate_inside_open_range_is_ignored():
    # 1, 2 forms a run of length 2; the second 2 has delta 0 and is skipped.
    assert format_int_list([1, 2, 2]) == "1-2"


def test_format_int_list_duplicate_in_middle_of_run_is_ignored():
    assert format_int_list([1, 2, 2, 3]) == "1-3"


def test_format_int_list_duplicate_after_break_then_range():
    # After 5 breaks the run, 6 opens a run of length 2, then a repeated 6
    # hits the duplicate branch before the run is flushed as '6-7'.
    assert format_int_list([1, 5, 6, 6, 7]) == "1,5-7"

"""Regression tests for boltons.strutils.

These tests pin the behaviour of the current implementation. Where the
current output differs from a docstring example (for example
``pluralize('friend')`` returns ``'friendes'``), the test pins the actual
output and is marked with a NOTE comment.
"""

import re
import sys
import uuid
import zlib

import pytest

import boltons.strutils
from boltons.strutils import (
    DeaccenterDict,
    HTMLTextExtractor,
    MultiReplace,
    a10n,
    args2cmd,
    args2sh,
    asciify,
    bytes2human,
    camel2under,
    cardinalize,
    complement_int_list,
    escape_shell_args,
    find_hashtags,
    format_int_list,
    gunzip_bytes,
    gzip_bytes,
    html2text,
    indent,
    int_ranges_from_int_list,
    is_ascii,
    is_uuid,
    iter_splitlines,
    multi_replace,
    ordinalize,
    parse_int_list,
    pluralize,
    removeprefix,
    singularize,
    slugify,
    split_punct_ws,
    strip_ansi,
    under2camel,
    unit_len,
    unwrap_text,
)


# ---------------------------------------------------------------- exports

def test_all_exports_exist():
    for name in boltons.strutils.__all__:
        assert hasattr(boltons.strutils, name)


# ---------------------------------------------------------- camel2under

@pytest.mark.parametrize("value, expected", [
    ("BasicParseTest", "basic_parse_test"),
    ("camelCase", "camel_case"),
    ("HTTPServer", "http_server"),
    ("getHTTPResponse", "get_http_response"),
    ("version2Beta", "version2_beta"),
    ("abc", "abc"),
    ("ABC", "abc"),
    ("A", "a"),
    ("", ""),
])
def test_camel2under_converts(value, expected):
    assert camel2under(value) == expected


# ---------------------------------------------------------- under2camel

@pytest.mark.parametrize("value, expected", [
    ("complex_tokenizer", "ComplexTokenizer"),
    ("single", "Single"),
    ("a__b", "A_B"),
    ("", "_"),
    ("HTTP_server", "HttpServer"),
    ("snake_case_", "SnakeCase_"),
    ("_leading", "_Leading"),
])
def test_under2camel_converts(value, expected):
    assert under2camel(value) == expected


# ------------------------------------------------------------- slugify

@pytest.mark.parametrize("text, kwargs, expected", [
    ("First post! Hi!!!!~1    ", {}, "first_post_hi_1"),
    ("Hello World", {}, "hello_world"),
    ("Hello World", {"delim": "-"}, "hello-world"),
    ("Hello World", {"lower": False}, "Hello_World"),
    ("Kurt Gödel's", {}, "kurt_gödel_s"),
    ("", {}, ""),
    ("!!!", {}, "_"),
    ("   ", {}, "_"),
    ("a.b", {"delim": ""}, "ab"),
])
def test_slugify_returns_str(text, kwargs, expected):
    result = slugify(text, **kwargs)
    assert result == expected
    assert isinstance(result, str)


def test_slugify_ascii_flag_returns_bytes():
    result = slugify("Kurt Gödel's pretty cool.", ascii=True)
    assert result == b"kurt_goedel_s_pretty_cool"
    assert isinstance(result, bytes)


def test_slugify_ascii_flag_without_lower():
    assert slugify("Kurt Gödel's pretty cool.", ascii=True, lower=False) == \
        b"Kurt_Goedel_s_pretty_cool"


def test_slugify_ascii_flag_on_ascii_input_still_bytes():
    assert slugify("Hello World", ascii=True) == b"hello_world"


def test_slugify_ascii_flag_on_empty_text():
    assert slugify("", ascii=True) == b""


# ------------------------------------------------------- split_punct_ws

@pytest.mark.parametrize("text, expected", [
    ("First post! Hi!!!!~1    ", ["First", "post", "Hi", "1"]),
    ("", []),
    ("...", []),
    ("no-punct", ["no", "punct"]),
    ("a.b", ["a", "b"]),
    ("Gödel", ["Gödel"]),
])
def test_split_punct_ws(text, expected):
    assert split_punct_ws(text) == expected


# -------------------------------------------------------------- unit_len

def test_unit_len_plural_for_many_items():
    assert unit_len(range(10), "enemy") == "10 enemies"


def test_unit_len_singular_for_one_item():
    assert unit_len(["x"], "enemy") == "1 enemy"


def test_unit_len_default_noun_singular():
    assert unit_len(["a"]) == "1 item"


def test_unit_len_empty_uses_no_prefix():
    assert unit_len([], "child") == "No children"


# ------------------------------------------------------------ ordinalize

@pytest.mark.parametrize("number, expected", [
    (1, "1st"),
    (2, "2nd"),
    (3, "3rd"),
    (4, "4th"),
    (0, "0th"),
    (10, "10th"),
    (11, "11th"),
    (12, "12th"),
    (13, "13th"),
    (21, "21st"),
    (22, "22nd"),
    (23, "23rd"),
    (100, "100th"),
    (101, "101st"),
    (111, "111th"),
    (1515, "1515th"),
    (3694839230, "3694839230th"),
    (-1, "-1st"),
    ("22", "22nd"),
    ("hi", "hi"),
    ("1a", "1a"),
    ("", ""),
])
def test_ordinalize_full_suffix(number, expected):
    assert ordinalize(number) == expected


@pytest.mark.parametrize("number, expected", [
    (1, "st"),
    (22, "nd"),
    (11, "th"),
    (3694839230, "th"),
    ("hi", ""),
    ("", ""),
])
def test_ordinalize_ext_only(number, expected):
    assert ordinalize(number, ext_only=True) == expected


# ------------------------------------------------------------ cardinalize

@pytest.mark.parametrize("noun, count, expected", [
    ("enemy", 1, "enemy"),
    ("enemy", 0, "enemies"),
    ("enemy", 2, "enemies"),
    ("child", 3, "children"),
    ("Wish", 3, "Wishes"),
])
def test_cardinalize(noun, count, expected):
    assert cardinalize(noun, count) == expected


# ------------------------------------------------------------ pluralize

# NOTE: the expectations below pin the *current* behaviour of pluralize.
# Several differ from the module's docstrings (e.g. 'friend' -> 'friendes'
# rather than 'friends'); those cases are marked as pinned.

@pytest.mark.parametrize("word, expected", [
    ("enemy", "enemies"),
    ("Enemy", "Enemies"),
    ("ENEMY", "ENEMIES"),
    ("day", "dayes"),            # pinned: vowel before 'y' still goes to 'es'
    ("y", "yes"),
    ("box", "boxes"),
    ("church", "churches"),
    ("dish", "dishes"),
    ("wish", "wishes"),
    ("child", "children"),
    ("Child", "Children"),
    ("man", "men"),
    ("person", "people"),
    ("PERSON", "PEOPLE"),
    ("mouse", "mice"),
    ("formula", "formulas"),     # duplicate key in _IRR_S2P: last entry wins
    ("millennium", "milennia"),  # pinned: typo in the irregular table
])
def test_pluralize_words(word, expected):
    assert pluralize(word) == expected


def test_pluralize_friend_pinned_output():
    # NOTE: docstring suggests 'friends'; current output is 'friendes'.
    assert pluralize("friend") == "friendes"


def test_pluralize_word_ending_in_s_gets_extra_s_pinned():
    # NOTE: pinned current behaviour for words that already end in 's'.
    assert pluralize("bus") == "buss"


@pytest.mark.parametrize("word", ["Sheep", "sheep", "mice", "fish"])
def test_pluralize_irregular_unchanged_words(word):
    assert pluralize(word) == word


@pytest.mark.parametrize("word", ["", "   "])
def test_pluralize_empty_returns_original(word):
    assert pluralize(word) == word


def test_pluralize_strips_and_preserves_outer_whitespace_in_match_case():
    assert pluralize("  enemy ") == "enemies"


# ---------------------------------------------------------- singularize

@pytest.mark.parametrize("word, expected", [
    ("chances", "chance"),
    ("Activities", "Activity"),
    ("cities", "city"),
    ("cats", "cat"),
    ("boys", "boy"),
    ("days", "day"),
    ("boxes", "box"),
    ("children", "child"),
    ("Children", "Child"),
    ("FEET", "FOOT"),
    ("mice", "mouse"),
    ("oxen", "ox"),
    ("as", "a"),
    ("is", "i"),
    ("child", "child"),
    ("sheep", "sheep"),
    ("fish", "fish"),
    ("dog", "dog"),
    ("DOG", "DOG"),
    ("  cats ", "cat"),
    ("", ""),
    ("   ", "   "),
])
def test_singularize_words(word, expected):
    assert singularize(word) == expected


def test_singularize_glasses_pinned_output():
    # NOTE: docstring says 'Glass'; current output is 'Glasse'.
    assert singularize("Glasses") == "Glasse"


def test_singularize_bus_pinned_output():
    # NOTE: pinned current behaviour for words ending in 'us'.
    assert singularize("bus") == "bu"


# ---------------------------------------------------------- _match_case

@pytest.mark.parametrize("master, disciple, expected", [
    ("", "xyz", "xyz"),
    ("   ", "xyz", "xyz"),
    ("abc", "XYZ", "xyz"),
    ("ABC", "xyz", "XYZ"),
    ("Abc", "xyz", "Xyz"),
    ("aBc", "xyz", "xyz"),
    ("123", "Xyz", "xyz"),
])
def test_match_case(master, disciple, expected):
    assert boltons.strutils._match_case(master, disciple) == expected


# ------------------------------------------------------------ DeaccenterDict

def test_deaccenter_dict_uses_initial_mapping_values():
    d = DeaccenterDict(boltons.strutils._BASE_DEACCENT_MAP)
    assert d[0xe9] == "e"
    assert d[0xdf] == "ss"


def test_deaccenter_dict_computes_and_caches_decomposition():
    d = DeaccenterDict()
    assert ord("ś") not in d
    assert d[ord("ś")] == ord("s")
    assert ord("ś") in d
    assert d[ord("ś")] == ord("s")


def test_deaccenter_dict_diaeresis_decomposition_maps_to_none():
    d = DeaccenterDict()
    assert d[0x178] is None  # LATIN CAPITAL LETTER Y WITH DIAERESIS


def test_deaccenter_dict_plain_ascii_maps_to_itself():
    d = DeaccenterDict()
    assert d[ord("a")] == ord("a")


def test_deaccenter_dict_non_decomposable_maps_to_itself():
    d = DeaccenterDict()
    assert d[ord("中")] == ord("中")


# ----------------------------------------------------------------- a10n

@pytest.mark.parametrize("word, expected", [
    ("abbreviation", "a10n"),
    ("internationalization", "i18n"),
    ("", ""),
    ("a", "a"),
    ("ab", "ab"),
    ("abc", "a1c"),
    ("abcd", "a2d"),
    ("abcde", "a3e"),
])
def test_a10n(word, expected):
    assert a10n(word) == expected


# ------------------------------------------------------------ find_hashtags

@pytest.mark.parametrize("text, expected", [
    ("#atag http://asite/#ananchor", ["atag"]),
    ("", []),
    ("hello #world and #foo_bar", ["world", "foo_bar"]),
    ("a#b", []),
    ("#", []),
    ("##x", []),
    ("#one\n#two", ["one", "two"]),
    ("#a#b", ["a"]),
    ("#tag1 #Tag2", ["tag1", "Tag2"]),
    ("text #tag.", ["tag"]),
    ("\u53ef\u4ee5 \uff03\u80af\u5fb7\u57fa woo", ["\u80af\u5fb7\u57fa"]),
])
def test_find_hashtags(text, expected):
    assert find_hashtags(text) == expected


# ----------------------------------------------------------------- strip_ansi

@pytest.mark.parametrize("text, expected", [
    ("\x1b[0m\x1b[1;36mart\x1b[46;34m", "art"),
    ("", ""),
    ("plain text", "plain text"),
    ("\x1b[38;5;196mX\x1b[2J", "X"),
    ("\x1bMhello", "hello"),      # two-byte Fe sequence
    ("\x1b7hello", "\x1b7hello"),  # 0x37 is not a valid second byte
    ("\x1b", "\x1b"),             # lone ESC is left alone
    ("[31m", "[31m"),             # no ESC, nothing to strip
    ("é\x1b[0m", "é"),
])
def test_strip_ansi_str(text, expected):
    assert strip_ansi(text) == expected


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b"\x1b[31mred\x1b[0m")
    assert result == b"red"
    assert type(result) is bytes


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b"\x1b[1mX"))
    assert result == bytearray(b"X")
    assert type(result) is bytearray


# -------------------------------------------------------------- asciify

@pytest.mark.parametrize("text, expected", [
    ("Beyoncé", b"Beyonce"),
    ("Beyonce", b"Beyonce"),
    ("", b""),
    ("ü€", b"ue?"),
    ("中", b"?"),
    ("Æsir", b"AEsir"),
    ("“quoted”", b'"quoted"'),
    ("ś", b"s"),
    ("Ÿ", b""),  # decomposes to Y + diaeresis, which is dropped
])
def test_asciify_replace_mode(text, expected):
    assert asciify(text) == expected


def test_asciify_ignore_mode_drops_unencodable():
    assert asciify("ü€", ignore=True) == b"ue"


def test_asciify_bytes_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        asciify(b"abc")


# -------------------------------------------------------------- is_ascii

@pytest.mark.parametrize("value, expected", [
    ("Beyonce", True),
    ("Beyoncé", False),
    ("", True),
    (b"abc", True),
    (b"", True),
    ("Beyoncé".encode("utf-8"), False),
    (b"\xff", False),
])
def test_is_ascii(value, expected):
    assert is_ascii(value) is expected


@pytest.mark.parametrize("value", [123, None, ["a"], bytearray(b"a")])
def test_is_ascii_rejects_non_text(value):
    with pytest.raises(ValueError, match="expected text or bytes"):
        is_ascii(value)


# ------------------------------------------------------------- bytes2human

@pytest.mark.parametrize("nbytes, ndigits, expected", [
    (128991, 0, "126K"),
    (100001221, 0, "95M"),
    (0, 0, "0B"),
    (0, 2, "0.00B"),
    (1023, 0, "1023B"),
    (1024, 0, "1024B"),      # exact boundary stays in the lower unit
    (1025, 0, "1K"),
    (1536, 1, "1.5K"),
    (1536, 2, "1.50K"),
    (-2048, 1, "-2.0K"),
    (1024 ** 3, 0, "1024M"),
    (1024 ** 8, 0, "1024Z"),
    (1024 ** 9, 0, "1048576Z"),  # beyond the largest symbol
])
def test_bytes2human(nbytes, ndigits, expected):
    assert bytes2human(nbytes, ndigits) == expected


# ---------------------------------------------------------------- html2text

@pytest.mark.parametrize("html, expected", [
    ("<p>hello</p>", "hello"),
    ("", ""),
    ("<p>x</p>", "x"),
    ("<p>a&nbsp;b</p>", "a\xa0b"),
    ("<p>&foo;</p>", "&foo;"),
    ("<!-- hidden --><p>shown</p>", "shown"),
    ('<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>',
     "Test &(\u0394\u03b7\u03bc\u03ce)"),
])
def test_html2text(html, expected):
    assert html2text(html) == expected


def test_html_text_extractor_defaults():
    ext = HTMLTextExtractor()
    assert ext.strict is False
    assert ext.convert_charrefs is True
    assert ext.result == []
    assert ext.get_text() == ""


def test_html_text_extractor_handle_data_appends():
    ext = HTMLTextExtractor()
    ext.handle_data("x")
    ext.handle_data("y")
    assert ext.get_text() == "xy"


def test_html_text_extractor_hex_charref_lower_and_upper_x():
    ext = HTMLTextExtractor()
    ext.handle_charref("x41")
    ext.handle_charref("X42")
    assert ext.get_text() == "AB"


def test_html_text_extractor_decimal_charref():
    ext = HTMLTextExtractor()
    ext.handle_charref("67")
    assert ext.get_text() == "C"


def test_html_text_extractor_known_entityref():
    ext = HTMLTextExtractor()
    ext.handle_entityref("amp")
    assert ext.get_text() == "&"


def test_html_text_extractor_unknown_entityref_kept_verbatim():
    ext = HTMLTextExtractor()
    ext.handle_entityref("zzz")
    assert ext.get_text() == "&zzz;"


# ------------------------------------------------------------ gzip helpers

def test_gzip_bytes_has_gzip_magic():
    out = gzip_bytes(b"x")
    assert isinstance(out, bytes)
    assert out[:2] == b"\x1f\x8b"


def test_gzip_bytes_compresses_repetitive_input():
    assert len(gzip_bytes(b"a" * 10000)) < 100


@pytest.mark.parametrize("level", [1, 6, 9])
def test_gzip_roundtrip_levels(level):
    data = b"hello world " * 20
    assert gunzip_bytes(gzip_bytes(data, level=level)) == data


def test_gzip_roundtrip_empty():
    assert gunzip_bytes(gzip_bytes(b"")) == b""


def test_gunzip_bytes_empty_constant():
    assert gunzip_bytes(boltons.strutils._EMPTY_GZIP_BYTES) == b""


def test_gunzip_bytes_non_empty_constant():
    result = gunzip_bytes(boltons.strutils._NON_EMPTY_GZIP_BYTES)
    assert result.rstrip() == b"bytesahoy!"


def test_gunzip_bytes_invalid_input_raises():
    with pytest.raises(zlib.error):
        gunzip_bytes(b"not gzip")


# ------------------------------------------------------------ iter_splitlines

@pytest.mark.parametrize("text, expected", [
    ("\nhi\nbye\n", ["", "hi", "bye", ""]),
    ("\r\nhi\rbye\r\n", ["", "hi", "bye", ""]),
    ("", []),
    ("abc", ["abc"]),
    ("\n", ["", ""]),
    ("a\n\nb", ["a", "", "b"]),
    ("a\n", ["a", ""]),
    ("a\r\nb", ["a", "b"]),
    ("a\rb", ["a", "b"]),
    ("a\x0bb", ["a", "b"]),
    ("a\x0cb", ["a", "b"]),
    ("a\x85b", ["a", "b"]),
    ("a\u2028b", ["a", "b"]),
    ("a\u2029b", ["a", "b"]),
])
def test_iter_splitlines(text, expected):
    assert list(iter_splitlines(text)) == expected


def test_iter_splitlines_is_lazy_iterator():
    it = iter_splitlines("a\nb")
    assert next(it) == "a"
    assert next(it) == "b"
    with pytest.raises(StopIteration):
        next(it)


# -------------------------------------------------------------------- indent

@pytest.mark.parametrize("text, margin, newline, expected", [
    ("a\n\nb", "  ", "\n", "  a\n\n  b"),
    ("", "  ", "\n", ""),
    ("a", "", "\n", "a"),
    ("a\n", "> ", "\n", "> a\n"),
    ("a\nb", "> ", "\r\n", "> a\r\n> b"),
    (" \n", "#", "\n", "# \n"),
])
def test_indent(text, margin, newline, expected):
    assert indent(text, margin, newline=newline) == expected


def test_indent_custom_key_skips_lines():
    assert indent("a\nb", "-", key=lambda line: line != "b") == "-a\nb"


def test_indent_key_always_false_changes_nothing():
    assert indent("a\nb", "-", key=lambda line: False) == "a\nb"


# ------------------------------------------------------------------- is_uuid

V4 = "e682ccca-5a4c-4ef2-9711-73f9ad1e15ea"
V1 = "0221f0d9-d4b9-11e5-a478-10ddb1c2feb9"


def test_is_uuid_v4_string_default_version():
    assert is_uuid(V4) is True


def test_is_uuid_v1_string_fails_default_version():
    assert is_uuid(V1) is False


def test_is_uuid_v1_string_with_version_1():
    assert is_uuid(V1, version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert is_uuid(V1, version=0) is True


def test_is_uuid_version_none_skips_version_check():
    assert is_uuid(V1, version=None) is True


def test_is_uuid_version_as_string():
    assert is_uuid(V1, version="1") is True


def test_is_uuid_uuid_object_v4():
    assert is_uuid(uuid.UUID(V4)) is True


def test_is_uuid_uuid_object_v1_with_version_1():
    assert is_uuid(uuid.UUID(V1), version=1) is True


@pytest.mark.parametrize("value", ["not-a-uuid", "", None, 12345])
def test_is_uuid_invalid_values_return_false(value):
    assert is_uuid(value) is False


def test_is_uuid_invalid_version_raises():
    with pytest.raises(ValueError):
        is_uuid(V4, version="x")


# --------------------------------------------------------- escape_shell_args

def test_escape_shell_args_none_style_raises():
    with pytest.raises(ValueError,
                       match=r"style expected one of 'cmd' or 'sh', not None"):
        escape_shell_args(["a"])


def test_escape_shell_args_empty_style_raises():
    with pytest.raises(ValueError, match="not ''"):
        escape_shell_args(["a"], style="")


def test_escape_shell_args_sh_style_on_posix(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    assert escape_shell_args(["a b", "c"], style="sh") == "'a b' c"


def test_escape_shell_args_cmd_style_is_overridden_to_sh_on_posix(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    assert escape_shell_args(["a b", "c"], style="cmd") == "'a b' c"


def test_escape_shell_args_sh_style_is_overridden_to_cmd_on_windows(monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")
    assert escape_shell_args(["a b", "it's"], style="sh") == "a b it's"


def test_escape_shell_args_cmd_style_on_windows(monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")
    assert escape_shell_args(["a b", "it's"], style="cmd") == "a b it's"


def test_escape_shell_args_custom_sep(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    assert escape_shell_args(["a", "b"], sep=",", style="sh") == "a,b"


def test_escape_shell_args_empty_list(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    assert escape_shell_args([], style="sh") == ""


# ------------------------------------------------------------------- args2sh

@pytest.mark.parametrize("args, sep, expected", [
    ([], " ", ""),
    (["aa", "[bb]", "cc'cc", 'dd"dd'], " ", "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"),
    ([""], " ", "''"),
    ([None], " ", "''"),
    (["a", "b"], ",", "a,b"),
    (["x y"], " ", "'x y'"),
    (["$HOME"], " ", "'$HOME'"),
    (["/usr/bin/a-b_c.d+e=f:g@h%i,j"], " ", "/usr/bin/a-b_c.d+e=f:g@h%i,j"),
    (["it's"], " ", "'it'\"'\"'s'"),
    (["a\nb"], " ", "'a\nb'"),
    (["~"], " ", "'~'"),
])
def test_args2sh(args, sep, expected):
    assert args2sh(args, sep=sep) == expected


# ------------------------------------------------------------------- args2cmd

@pytest.mark.parametrize("args, sep, expected", [
    ([], " ", ""),
    (["aa", "[bb]", "cc'cc", 'dd"dd'], " ", 'aa [bb] cc\'cc dd\\"dd'),
    ([""], " ", '""'),
    (["a", ""], " ", 'a ""'),
    (["a b\tc"], " ", '"a b\tc"'),
    (["a\tb"], " ", "a\tb"),
    (["a b"], " ", "a b"),
    (["x\\y"], " ", "x\\y"),
    (['a"'], " ", 'a\\"'),
    (['a\\"b'], " ", 'a\\\\\\"b'),
    (["a", "b"], ",", "a b"),  # sep is ignored by args2cmd
    (['a b\t"'], " ", '"a b\t\\""'),
    # NOTE: pinned current behaviour. Trailing backslashes are emitted twice
    # when the argument is quoted.
    (["a b\t\\"], " ", '"a b\t\\\\"'),
])
def test_args2cmd(args, sep, expected):
    assert args2cmd(args, sep=sep) == expected


# -------------------------------------------------------------- parse_int_list

@pytest.mark.parametrize("text, expected", [
    ("1,3,5-8,10-11,15", [1, 3, 5, 6, 7, 8, 10, 11, 15]),
    ("", []),
    ("   ", []),
    (" 1 , 2 ", [1, 2]),
    ("5,1", [1, 5]),
    ("1,,2", [1, 2]),
    ("8-5", [5, 6, 7, 8]),
    ("3-3", [3]),
    ("1,1", [1, 1]),
    ("1-2-3", [1, 2, 3]),
    ("0", [0]),
])
def test_parse_int_list(text, expected):
    assert parse_int_list(text) == expected


def test_parse_int_list_custom_delimiters():
    assert parse_int_list("1;2;4-5", delim=";") == [1, 2, 4, 5]
    assert parse_int_list("1..3", range_delim="..") == [1, 2, 3]


@pytest.mark.parametrize("text", ["-3", "abc", "1-", "a-b", "1,x"])
def test_parse_int_list_invalid_raises(text):
    with pytest.raises(ValueError):
        parse_int_list(text)


# ------------------------------------------------------------ format_int_list

@pytest.mark.parametrize("ints, expected", [
    ([1, 3, 5, 6, 7, 8, 10, 11, 15], "1,3,5-8,10-11,15"),
    ([], ""),
    ([5], "5"),
    ([1, 2], "1-2"),
    ([1, 2, 3], "1-3"),
    ([1, 1, 2], "1-2"),
    ([2, 1], "1-2"),
    ([0, 1, 2, 4], "0-2,4"),
    ([1, 2, 4], "1-2,4"),
    ([1, 3], "1,3"),
    ({3, 1}, "1,3"),
])
def test_format_int_list(ints, expected):
    assert format_int_list(ints) == expected


def test_format_int_list_delim_space():
    assert format_int_list([1, 3], delim_space=True) == "1, 3"
    assert format_int_list([1, 2, 4], delim_space=True) == "1-2, 4"


def test_format_int_list_custom_delimiters():
    assert format_int_list([1, 2, 4], delim=";", range_delim="..") == "1..2;4"
    assert format_int_list([1, 2, 3], range_delim=":") == "1:3"


# --------------------------------------------------------- complement_int_list

@pytest.mark.parametrize("text, kwargs, expected", [
    ("1,3,5-8,10-11,15", {}, "0,2,4,9,12-14"),
    ("1,3,5-8,10-11,15", {"range_start": 0}, "0,2,4,9,12-14"),
    ("1,3,5-8,10-11,15", {"range_start": 1}, "2,4,9,12-14"),
    ("1,3,5-8,10-11,15", {"range_start": 2}, "2,4,9,12-14"),
    ("1,3,5-8,10-11,15", {"range_start": 3}, "4,9,12-14"),
    ("1,3,5-8,10-11,15", {"range_end": 15}, "0,2,4,9,12-14"),
    ("1,3,5-8,10-11,15", {"range_end": 14}, "0,2,4,9,12-13"),
    ("1,3,5-8,10-11,15", {"range_end": 13}, "0,2,4,9,12"),
    ("1,3,5-8,10-11,15", {"range_end": 20}, "0,2,4,9,12-14,16-19"),
    ("1,3,5-8,10-11,15", {"range_end": 0}, ""),
    ("1,3,5-8,10-11,15", {"range_start": -1}, "0,2,4,9,12-14"),
    ("1,3,5-8,10-11,15", {"range_end": -1}, ""),
    ("1,3,5-8", {"range_start": 1, "range_end": 1}, ""),
    ("1,3,5-8", {"range_start": 2, "range_end": 2}, ""),
    ("1,3,5-8", {"range_start": 2, "range_end": 3}, "2"),
    ("1,3,5-8", {"range_start": -10, "range_end": -5}, ""),
    ("1,3,5-8", {"range_start": 20, "range_end": 10}, ""),
    ("", {}, ""),
    ("", {"range_start": 2}, ""),
    ("", {"range_end": 3}, "0-2"),
    ("1,2,3", {}, "0"),
    ("1;3", {"delim": ";", "range_delim": ".."}, "0;2"),
])
def test_complement_int_list(text, kwargs, expected):
    assert complement_int_list(text, **kwargs) == expected


# ---------------------------------------------------- int_ranges_from_int_list

@pytest.mark.parametrize("text, kwargs, expected", [
    ("1,3,5-8,10-11,15", {}, ((1, 1), (3, 3), (5, 8), (10, 11), (15, 15))),
    ("1", {}, ((1, 1),)),
    ("", {}, ()),
    ("5-8,1", {}, ((1, 1), (5, 8))),
    ("1,1", {}, ((1, 1),)),
    ("0", {}, ((0, 0),)),
    ("1..3", {"range_delim": ".."}, ((1, 3),)),
    ("1;2", {"delim": ";"}, ((1, 2),)),
])
def test_int_ranges_from_int_list(text, kwargs, expected):
    assert int_ranges_from_int_list(text, **kwargs) == expected


def test_int_ranges_from_int_list_invalid_raises():
    with pytest.raises(ValueError):
        int_ranges_from_int_list("-3")


# -------------------------------------------------------------- MultiReplace

def test_multi_replace_dict_mapping():
    m = MultiReplace({"foo": "zoo", "cat": "hat", "bat": "kraken"})
    assert m.sub("The foo bar cat ate a bat") == "The zoo bar hat ate a kraken"


def test_multi_replace_iterable_of_tuples():
    m = MultiReplace([("foo", "zoo"), ("cat", "hat"), ("bat", "kraken")])
    assert m.sub("The foo bar cat ate a bat") == "The zoo bar hat ate a kraken"


def test_multi_replace_list_order_is_respected():
    m = MultiReplace([("foo", "baz"), ("baz", "bar")])
    assert m.sub("foo bar baz") == "baz bar bar"


def test_multi_replace_dict_order_is_insertion_order():
    m = MultiReplace({"foo": "baz", "baz": "bar"})
    assert m.sub("foo bar baz") == "baz bar bar"


def test_multi_replace_no_match_returns_text_unchanged():
    assert MultiReplace({"zz": "y"}).sub("abc") == "abc"


def test_multi_replace_empty_replacement_value():
    assert MultiReplace({"a": ""}).sub("banana") == "bnn"


def test_multi_replace_literal_keys_are_escaped_by_default():
    assert MultiReplace({"a.b": "X"}).sub("a.b axb") == "X axb"


def test_multi_replace_regex_keys():
    assert MultiReplace({r"\d+": "#"}, regex=True).sub("a12b3") == "a#b#"


def test_multi_replace_regex_false_treats_backslash_literally():
    assert MultiReplace({r"\d+": "#"}).sub(r"a\d+b 12") == "a#b 12"


def test_multi_replace_compiled_pattern_values():
    m = MultiReplace([(re.compile(r"\d+"), "N")])
    assert m.sub("x1y22") == "xNyN"


def test_multi_replace_flags_are_applied():
    m = MultiReplace({"hello": "hi"}, flags=re.IGNORECASE)
    assert m.sub("Hello HELLO hello") == "hi hi hi"


def test_multi_replace_structure_group_map_and_pattern():
    m = MultiReplace([("a", "1"), ("b", "2")])
    assert m.group_map == {"group0": "1", "group1": "2"}
    assert m.combined_pattern.pattern == "(?P<group0>a)|(?P<group1>b)"


def test_multi_replace_regex_pattern_structure():
    m = MultiReplace({r"\d+": "#"}, regex=True)
    assert m.combined_pattern.pattern == r"(?P<group0>\d+)"


def test_multi_replace_unknown_kwargs_are_ignored():
    assert MultiReplace({"a": "b"}, unused=1).sub("a") == "b"


def test_multi_replace_empty_mapping_raises_index_error():
    # Empty matches have no non-empty group, so _get_value fails.
    with pytest.raises(IndexError):
        MultiReplace({}).sub("abc")


def test_multi_replace_empty_key_raises_index_error():
    with pytest.raises(IndexError):
        MultiReplace({"": "x"}).sub("abc")


def test_multi_replace_function_matches_class():
    assert multi_replace("The foo bar cat ate a bat",
                         {"foo": "zoo", "cat": "hat", "bat": "kraken"}) == \
        "The zoo bar hat ate a kraken"


def test_multi_replace_function_simple():
    assert multi_replace("abc", {"a": "1"}) == "1bc"


def test_multi_replace_function_passes_kwargs():
    assert multi_replace("a1b", {r"\d": "#"}, regex=True) == "a#b"


# ------------------------------------------------------------------ unwrap_text

@pytest.mark.parametrize("text, expected", [
    ("Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph.",
     "Short lines wrapped small.\n\nAnother paragraph."),
    ("", ""),
    ("a\nb", "a b"),
    ("a\nb\n", "a b"),
    ("a\r\nb", "a b"),
    ("a\n\n\nb", "a\n\n\n\nb"),
    ("   \n  \n", "\n\n"),
    ("  hi  ", "hi"),
])
def test_unwrap_text_default_ending(text, expected):
    assert unwrap_text(text) == expected


def test_unwrap_text_custom_ending():
    assert unwrap_text("a\n\nb", ending=" ") == "a b"


def test_unwrap_text_none_ending_returns_list():
    assert unwrap_text("a\nb\n\nc", ending=None) == ["a b", "c"]


def test_unwrap_text_none_ending_empty_text():
    assert unwrap_text("", ending=None) == []


def test_unwrap_text_none_ending_keeps_blank_paragraphs():
    assert unwrap_text("\n\nx", ending=None) == ["", "", "x"]


# ---------------------------------------------------------------- removeprefix

@pytest.mark.parametrize("text, prefix, expected", [
    ("foobar", "foo", "bar"),
    ("foobar", "baz", "foobar"),
    ("foo", "foo", ""),
    ("foo", "", "foo"),
    ("", "a", ""),
    ("Foo", "foo", "Foo"),
    ("aaa", "a", "aa"),
    ("abc", "abcd", "abc"),
])
def test_removeprefix(text, prefix, expected):
    assert removeprefix(text, prefix) == expected


def test_removeprefix_non_str_raises_type_error():
    with pytest.raises(TypeError):
        removeprefix(b"x", "x")

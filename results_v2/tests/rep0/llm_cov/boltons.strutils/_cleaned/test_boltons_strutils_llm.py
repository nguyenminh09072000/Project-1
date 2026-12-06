import re
import sys
import unicodedata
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
from boltons.strutils import (
    _EMPTY_GZIP_BYTES,
    _IRR_P2S,
    _IRR_S2P,
    _NON_EMPTY_GZIP_BYTES,
    _match_case,
)


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_all_exported_names_exist():
    for name in boltons.strutils.__all__:
        assert hasattr(boltons.strutils, name), name


# ---------------------------------------------------------------------------
# camel2under / under2camel
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ("BasicParseTest", "basic_parse_test"),
    ("getHTTPResponseCode", "get_http_response_code"),
    ("HTTPServer", "http_server"),
    ("abc123Def", "abc123_def"),
    ("already_snake", "already_snake"),
    ("A", "a"),
    ("ABC", "abc"),
    ("", ""),
])
def test_camel2under_cases(text, expected):
    assert camel2under(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("complex_tokenizer", "ComplexTokenizer"),
    ("a__b", "A_B"),
    ("", "_"),
    ("_leading", "_Leading"),
    ("trailing_", "Trailing_"),
    ("ALL_CAPS", "AllCaps"),
    ("x", "X"),
])
def test_under2camel_cases(text, expected):
    assert under2camel(text) == expected


# ---------------------------------------------------------------------------
# slugify / split_punct_ws
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, kwargs, expected", [
    ("First post! Hi!!!!~1    ", {}, "first_post_hi_1"),
    ("hello world", {"delim": "-"}, "hello-world"),
    ("Hello World", {"lower": False}, "Hello_World"),
    ("!!!", {}, "_"),
    ("  ", {}, "_"),
    ("!!!", {"delim": "-"}, "-"),
    ("", {}, ""),
    ("a-b c", {"delim": ".", "lower": False}, "a.b.c"),
])
def test_slugify_str_results(text, kwargs, expected):
    result = slugify(text, **kwargs)
    assert result == expected
    assert isinstance(result, str)


def test_slugify_ascii_non_ascii_input_returns_bytes():
    result = slugify("Kurt G\u00f6del's pretty cool.", ascii=True)
    assert result == b"kurt_goedel_s_pretty_cool"
    assert isinstance(result, bytes)


def test_slugify_ascii_ascii_input_returns_bytes():
    assert slugify("Hello World", ascii=True) == b"hello_world"


def test_slugify_ascii_no_lower_keeps_case():
    assert slugify("Hello World", ascii=True, lower=False) == b"Hello_World"


def test_slugify_ascii_empty_string_returns_empty_bytes():
    assert slugify("", ascii=True) == b""


@pytest.mark.parametrize("text, expected", [
    ("First post! Hi!!!!~1    ", ["First", "post", "Hi", "1"]),
    ("", []),
    ("...", []),
    ("a,b;c", ["a", "b", "c"]),
    ("  hi", ["hi"]),
    ("a\tb\nc", ["a", "b", "c"]),
])
def test_split_punct_ws_cases(text, expected):
    assert split_punct_ws(text) == expected


# ---------------------------------------------------------------------------
# unit_len / cardinalize / ordinalize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seq, noun, expected", [
    (range(10), "number", "10 numbers"),
    ("aeiou", "vowel", "5 vowels"),
    ([], "worry", "No worries"),
    ([None], "item", "1 item"),
    ([1, 2], "item", "2 items"),
    ("", "item", "No items"),
    ([1], "Wish", "1 Wish"),
])
def test_unit_len_cases(seq, noun, expected):
    assert unit_len(seq, noun) == expected


def test_unit_len_default_noun_singular():
    assert unit_len([1]) == "1 item"


def test_unit_len_default_noun_plural():
    assert unit_len([1, 2]) == "2 items"


@pytest.mark.parametrize("noun, count, expected", [
    ("vowel", 5, "vowels"),
    ("Wish", 3, "Wishes"),
    ("x", 1, "x"),
    ("x", 0, "xs"),
    ("item", 2, "items"),
    ("Child", 2, "Children"),
])
def test_cardinalize_cases(noun, count, expected):
    assert cardinalize(noun, count) == expected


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
    (101, "101st"),
    (111, "111th"),
    (1515, "1515th"),
    (3694839230, "3694839230th"),
    ("12", "12th"),
    (-1, "-1st"),
    ("hi", "hi"),
    ("", ""),
    ("abc1", "abc1st"),
])
def test_ordinalize_cases(number, expected):
    assert ordinalize(number) == expected


@pytest.mark.parametrize("number, expected", [
    (21, "st"),
    (7, "th"),
    (1, "st"),
    ("hi", ""),
    ("", ""),
])
def test_ordinalize_ext_only(number, expected):
    assert ordinalize(number, ext_only=True) == expected


# ---------------------------------------------------------------------------
# singularize / pluralize / _match_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("word, expected", [
    ("chances", "chance"),
    ("Activities", "Activity"),
    ("Glasses", "Glass"),
    ("FEET", "FOOT"),
    ("CHANCES", "CHANCE"),
    ("Cats", "Cat"),
    ("cat", "cat"),
    ("  Cats  ", "Cat"),
    ("children", "child"),
    ("Children", "Child"),
    ("CHILDREN", "CHILD"),
    ("people", "person"),
    ("mice", "mouse"),
    ("Mice", "Mouse"),
    ("men", "man"),
    ("dwarves", "dwarf"),
    ("watches", "watch"),
    ("buses", "bus"),
    ("echoes", "echo"),
    ("Ladies", "Lady"),
    ("boies", "boie"),       # vowel before 'ies' skips the -y rule
    ("bus", "bu"),           # current heuristic: simple trailing-s strip
    ("series", "series"),    # irregular, listed as singular
    ("child", "child"),      # singular irregular returned unchanged
    ("sheep", "sheep"),
    ("", ""),
    ("   ", "   "),
])
def test_singularize_cases(word, expected):
    assert singularize(word) == expected


@pytest.mark.parametrize("word, expected", [
    ("friend", "friends"),
    ("enemy", "enemies"),
    ("Sheep", "Sheep"),
    ("sheep", "sheep"),
    ("Child", "Children"),
    ("CHILD", "CHILDREN"),
    ("day", "days"),
    ("key", "keys"),
    ("Day", "Days"),
    ("y", "ys"),
    ("bus", "buses"),
    ("buses", "buses"),
    ("church", "churches"),
    ("dish", "dishes"),
    ("box", "boxs"),          # current behaviour: 'x' endings are not special-cased
    ("mouse", "mice"),
    ("Mouse", "Mice"),
    ("person", "people"),
    ("formula", "formulas"),  # duplicate key in irregular table; last value wins
    ("millennium", "milennia"),  # value as stored in the table
    ("watch", "watches"),
    ("ox", "oxen"),
    ("Cat", "Cats"),
    ("CAT", "CATS"),
    ("", ""),
    ("  ", "  "),
])
def test_pluralize_cases(word, expected):
    assert pluralize(word) == expected


def test_irregular_tables_are_consistent():
    assert _IRR_P2S["children"] == "child"
    assert _IRR_S2P["child"] == "children"
    assert _IRR_S2P["formula"] == "formulas"


@pytest.mark.parametrize("master, disciple, expected", [
    ("", "Xyz", "Xyz"),
    ("   ", "Xyz", "Xyz"),
    ("abc", "XyZ", "xyz"),
    ("ABC", "xyZ", "XYZ"),
    ("Abc", "xYZ", "Xyz"),
    ("aBc", "XyZ", "XyZ"),
    ("1", "xY", "xy"),
    ("A", "x", "X"),
])
def test_match_case_cases(master, disciple, expected):
    assert _match_case(master, disciple) == expected


# ---------------------------------------------------------------------------
# asciify / is_ascii / DeaccenterDict
# ---------------------------------------------------------------------------

class _DecodeErrorOnEncode:
    """Object whose encode() fails with UnicodeDecodeError, forcing the
    decode-then-encode fallback in asciify."""

    def encode(self, encoding):
        raise UnicodeDecodeError("ascii", b"\xff", 0, 1, "boom")

    def decode(self, encoding):
        return "abc"


def test_asciify_accented_text():
    assert asciify("Beyonc\u00e9") == b"Beyonce"


def test_asciify_plain_ascii_returns_bytes():
    result = asciify("abc")
    assert result == b"abc"
    assert isinstance(result, bytes)


def test_asciify_ligatures_and_special_letters():
    assert asciify("\u00c6\u00d8") == b"AEOE"
    assert asciify("\u00df") == b"ss"
    assert asciify("\u00e6\u00f8\u00fe") == b"aeoeth"


def test_asciify_smart_quotes_mapped():
    assert asciify("\u201chi\u201d") == b'"hi"'


def test_asciify_macron_uses_decomposition():
    assert asciify("\u0101") == b"a"


def test_asciify_diaeresis_decomposition_drops_character():
    assert unicodedata.decomposition("\u1e4e") == "00D5 0308"
    assert asciify("\u1e4e") == b""


def test_asciify_unmappable_replaced_with_question_mark():
    assert asciify("\u65e5\u672c") == b"??"


def test_asciify_ignore_drops_unmappable():
    assert asciify("\u65e5\u672c", ignore=True) == b""
    assert asciify("a\u65e5b", ignore=True) == b"ab"


def test_asciify_non_ascii_mixed_replacement():
    assert asciify("a\u65e5b") == b"a?b"


def test_asciify_decode_fallback_branch():
    assert asciify(_DecodeErrorOnEncode()) == b"abc"


def test_asciify_bytes_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        asciify(b"abc")


@pytest.mark.parametrize("text, expected", [
    ("Beyonce", True),
    ("Beyonc\u00e9", False),
    ("", True),
    ("\x00", True),
    (b"abc", True),
    (b"\xff", False),
])
def test_is_ascii_cases(text, expected):
    assert is_ascii(text) is expected


@pytest.mark.parametrize("bad", [123, None, bytearray(b"a"), ["a"]])
def test_is_ascii_non_text_raises(bad):
    with pytest.raises(ValueError):
        is_ascii(bad)


def test_deaccenter_dict_present_key_returns_mapping():
    assert DeaccenterDict({0xe9: "e"})[0xe9] == "e"


def test_deaccenter_dict_missing_method_on_present_key():
    assert DeaccenterDict({1: "x"}).__missing__(1) == "x"


def test_deaccenter_dict_decomposition_base_letter():
    d = DeaccenterDict()
    assert d[0x101] == ord("a")
    assert 0x101 in d  # cached after lookup


def test_deaccenter_dict_plain_letter_maps_to_itself():
    assert DeaccenterDict()[ord("e")] == ord("e")


def test_deaccenter_dict_out_of_range_codepoint_maps_to_itself():
    assert DeaccenterDict()[0x110000] == 0x110000


def test_deaccenter_dict_combining_diaeresis_maps_to_none():
    d = DeaccenterDict()
    assert d[0x1e4e] is None
    assert 0x1e4e in d


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

V4 = "e682ccca-5a4c-4ef2-9711-73f9ad1e15ea"
V1 = "0221f0d9-d4b9-11e5-a478-10ddb1c2feb9"


def test_is_uuid_default_version_4_true():
    assert is_uuid(V4) is True


def test_is_uuid_default_version_4_false_for_v1():
    assert is_uuid(V1) is False


def test_is_uuid_version_1_matches_v1():
    assert is_uuid(V1, version=1) is True


def test_is_uuid_version_zero_skips_check():
    assert is_uuid(V1, version=0) is True


def test_is_uuid_version_given_as_string():
    assert is_uuid(V1, version="1") is True


def test_is_uuid_explicit_version_4():
    assert is_uuid(V4, version=4) is True


def test_is_uuid_hex_without_dashes_accepted():
    assert is_uuid(V4.replace("-", "")) is True


def test_is_uuid_uuid_object_accepted():
    u = uuid.UUID(V4)
    assert is_uuid(u) is True
    assert is_uuid(u, version=1) is False


def test_is_uuid_uuid_object_version_zero():
    assert is_uuid(uuid.UUID(V1), version=0) is True


@pytest.mark.parametrize("bad", ["not-a-uuid", "", 123, None, V4[:-1]])
def test_is_uuid_invalid_inputs_return_false(bad):
    assert is_uuid(bad) is False


# ---------------------------------------------------------------------------
# html2text / HTMLTextExtractor
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("html, expected", [
    ("plain", "plain"),
    ("", ""),
    ("<p>Hello <b>World</b></p>", "Hello World"),
    ('<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>',
     "Test &(\u0394\u03b7\u03bc\u03ce)"),
    ("a &lt; b &gt; c", "a < b > c"),
    ("&nbsp;", "\xa0"),
    ("&unknownentity;", "&unknownentity;"),
    ("&#65;&#x42;", "AB"),
])
def test_html2text_cases(html, expected):
    assert html2text(html) == expected


def test_html_extractor_initial_state():
    p = HTMLTextExtractor()
    assert p.strict is False
    assert p.convert_charrefs is True
    assert p.result == []
    assert p.get_text() == ""


def test_html_extractor_handle_data_appends():
    p = HTMLTextExtractor()
    p.handle_data("a")
    p.handle_data("b")
    assert p.get_text() == "ab"


@pytest.mark.parametrize("ref", ["x41", "X41", "65"])
def test_html_extractor_handle_charref_forms(ref):
    p = HTMLTextExtractor()
    p.handle_charref(ref)
    assert p.get_text() == "A"


def test_html_extractor_handle_entityref_known():
    p = HTMLTextExtractor()
    p.handle_entityref("amp")
    assert p.get_text() == "&"


def test_html_extractor_handle_entityref_unknown():
    p = HTMLTextExtractor()
    p.handle_entityref("nosuch")
    assert p.get_text() == "&nosuch;"


# ---------------------------------------------------------------------------
# strip_ansi
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ("\x1b[0m\x1b[1;36mart\x1b[46;34m", "art"),
    ("plain text", "plain text"),
    ("", ""),
    ("\u00e9\x1b[31m\u00e9", "\u00e9\u00e9"),
    ("a\x1bMb", "ab"),
    ("a\x1b[?25lb", "ab"),
    ("\x1b[2J\x1b[H", ""),
])
def test_strip_ansi_str_cases(text, expected):
    assert strip_ansi(text) == expected


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b"\x1b[31mred\x1b[0m")
    assert result == b"red"
    assert type(result) is bytes


def test_strip_ansi_bytes_without_escapes():
    result = strip_ansi(b"abc")
    assert result == b"abc"
    assert type(result) is bytes


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b"\x1b[31mred\x1b[0m"))
    assert result == bytearray(b"red")
    assert type(result) is bytearray


def test_strip_ansi_invalid_utf8_bytes_raises():
    with pytest.raises(UnicodeDecodeError):
        strip_ansi(b"\xff")


# ---------------------------------------------------------------------------
# find_hashtags
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ("#atag http://asite/#ananchor", ["atag"]),
    ("#one #two", ["one", "two"]),
    ("", []),
    ("no tags here", []),
    ("#a#b", ["a"]),
    ("##tag", []),
    ("  #spaced", ["spaced"]),
    ("\uff03tag", ["tag"]),
    ("#\u80af\u5fb7\u57fa", ["\u80af\u5fb7\u57fa"]),
    ("#", []),
    ("#tag_1 #2x", ["tag_1", "2x"]),
])
def test_find_hashtags_cases(text, expected):
    assert find_hashtags(text) == expected


# ---------------------------------------------------------------------------
# a10n
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("word, expected", [
    ("abbreviation", "a10n"),
    ("internationalization", "i18n"),
    ("", ""),
    ("a", "a"),
    ("ab", "ab"),
    ("abc", "a1c"),
    ("abcd", "a2d"),
])
def test_a10n_cases(word, expected):
    assert a10n(word) == expected


# ---------------------------------------------------------------------------
# bytes2human
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("nbytes, ndigits, expected", [
    (0, 0, "0B"),
    (0, 2, "0.00B"),
    (1023, 0, "1023B"),
    (1024, 0, "1024B"),
    (1025, 0, "1K"),
    (1536, 1, "1.5K"),
    (1536, 0, "2K"),
    (128991, 0, "126K"),
    (100001221, 0, "95M"),
    (-5 * 1024 ** 2, 1, "-5.0M"),
    (-100, 0, "-100B"),
    (1024 ** 3, 0, "1024M"),
    (2 * 1024 ** 3, 0, "2G"),
    (1024 ** 8, 0, "1024Z"),
    (1024 ** 9, 0, "1048576Z"),
])
def test_bytes2human_cases(nbytes, ndigits, expected):
    assert bytes2human(nbytes, ndigits) == expected


# ---------------------------------------------------------------------------
# gzip_bytes / gunzip_bytes
# ---------------------------------------------------------------------------

def test_gzip_bytes_has_gzip_magic():
    assert gzip_bytes(b"hello")[:2] == b"\x1f\x8b"


def test_gzip_bytes_default_size_of_repeated_data():
    assert len(gzip_bytes(b"a" * 10000)) == 46


@pytest.mark.parametrize("data", [
    b"",
    b"hello",
    b"a" * 10000,
    bytes(range(256)),
])
@pytest.mark.parametrize("level", [1, 6, 9])
def test_gzip_roundtrip(data, level):
    assert gunzip_bytes(gzip_bytes(data, level=level)) == data


def test_gunzip_bytes_empty_fixture():
    assert gunzip_bytes(_EMPTY_GZIP_BYTES) == b""


def test_gunzip_bytes_nonempty_fixture():
    assert gunzip_bytes(_NON_EMPTY_GZIP_BYTES).rstrip() == b"bytesahoy!"


def test_gunzip_bytes_invalid_data_raises_zlib_error():
    with pytest.raises(zlib.error):
        gunzip_bytes(b"not gzip")


def test_gzip_bytes_rejects_str():
    with pytest.raises(TypeError):
        gzip_bytes("text")


# ---------------------------------------------------------------------------
# iter_splitlines / indent
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ("\nhi\nbye\n", ["", "hi", "bye", ""]),
    ("\r\nhi\rbye\r\n", ["", "hi", "bye", ""]),
    ("", []),
    ("abc", ["abc"]),
    ("a\nb", ["a", "b"]),
    ("a\n", ["a", ""]),
    ("\n", ["", ""]),
    ("a\x0bb", ["a", "b"]),
    ("a\fb", ["a", "b"]),
    ("a\x85b", ["a", "b"]),
    ("a\rb", ["a", "b"]),
    ("a\r\nb", ["a", "b"]),
    ("\n\r", ["", "", ""]),
])
def test_iter_splitlines_cases(text, expected):
    assert list(iter_splitlines(text)) == expected


def test_iter_splitlines_u2028_u2029_not_separators():
    # Current behaviour: the pattern uses r'\x2028' / r'\x2029', which the
    # regex engine parses as '\x20' (space) followed by the digits '28'/'29',
    # so U+2028 and U+2029 are not treated as line endings.
    assert list(iter_splitlines("a\u2028b")) == ["a\u2028b"]
    assert list(iter_splitlines("a\u2029b")) == ["a\u2029b"]


@pytest.mark.parametrize("text, margin, kwargs, expected", [
    ("a\nb", "  ", {}, "  a\n  b"),
    ("a\n\nb", "> ", {}, "> a\n\n> b"),
    ("", "  ", {}, ""),
    ("a\nb", "-", {"newline": "|"}, "-a|-b"),
    ("a\nb", ">", {"key": lambda line: True}, ">a\n>b"),
    ("a\n\nb", ">", {"key": lambda line: True}, ">a\n>\n>b"),
    ("a\nb", "  ", {"key": lambda line: line != "a"}, "a\n  b"),
    ("a\n", "-", {}, "-a\n"),
    ("x", "", {}, "x"),
])
def test_indent_cases(text, margin, kwargs, expected):
    assert indent(text, margin, **kwargs) == expected


# ---------------------------------------------------------------------------
# escape_shell_args / args2sh / args2cmd
# ---------------------------------------------------------------------------

def test_escape_shell_args_sh_style():
    assert escape_shell_args(["aa", "b c"], style="sh") == "aa 'b c'"


def test_escape_shell_args_cmd_style():
    assert escape_shell_args(["aa", "b c"], style="cmd") == 'aa "b c"'


def test_escape_shell_args_custom_sep_is_ignored_by_sh_style():
    # Current behaviour: escape_shell_args forwards sep to args2sh, which
    # joins its output with a hard-coded space, so sep has no effect.
    assert escape_shell_args(["a", "b"], sep=",", style="sh") == "a b"


def test_escape_shell_args_invalid_style_raises():
    with pytest.raises(ValueError, match="style expected one of 'cmd' or 'sh'"):
        escape_shell_args(["a"], style="zsh")


def test_escape_shell_args_default_style_on_linux(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    assert escape_shell_args(["a b"]) == "'a b'"


def test_escape_shell_args_default_style_on_windows(monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")
    assert escape_shell_args(["a b"]) == '"a b"'


def test_escape_shell_args_empty_style_uses_platform_default(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    assert escape_shell_args(["a b"], style="") == "'a b'"


@pytest.mark.parametrize("args, sep, expected", [
    (["aa", "[bb]", "cc'cc", 'dd"dd'], " ", "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"),
    ([], " ", ""),
    (["a"], "+", "a"),
    # Current behaviour: args2sh ignores sep and always joins with a space.
    (["a", "b"], ", ", "a b"),
    (["", "x"], " ", "'' x"),
    (["a-b_c.d/e:f=g@h%i+j,k"], " ", "a-b_c.d/e:f=g@h%i+j,k"),
    (["$HOME"], " ", "'$HOME'"),
    (["a\\b"], " ", "'a\\b'"),
    (["it's"], " ", "'it'\"'\"'s'"),
    (["a\nb"], " ", "'a\nb'"),
])
def test_args2sh_cases(args, sep, expected):
    assert args2sh(args, sep=sep) == expected


@pytest.mark.parametrize("args, expected", [
    (["aa", "[bb]", "cc'cc", 'dd"dd'], 'aa [bb] cc\'cc dd\\"dd'),
    ([], ""),
    (["x"], "x"),
    (["a b", "c"], '"a b" c'),
    (["a\tb"], '"a\tb"'),
    ([""], '""'),
    (["a", ""], 'a ""'),
    (["a \"b\" c"], '"a \\"b\\" c"'),
    (['a\\"b'], 'a\\\\\\"b'),
    (["ab\\"], "ab\\"),
    # NOTE: a trailing backslash on a quoted argument is emitted twice
    # (current behaviour).
    (["a b\\"], '"a b\\\\"'),
])
def test_args2cmd_cases(args, expected):
    assert args2cmd(args) == expected


def test_args2cmd_ignores_sep_argument():
    # Current behaviour: the sep parameter is accepted but not used.
    assert args2cmd(["a", "b"], sep=",") == "a b"


# ---------------------------------------------------------------------------
# parse_int_list / format_int_list
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ("1,3,5-8,10-11,15", [1, 3, 5, 6, 7, 8, 10, 11, 15]),
    ("", []),
    ("   ", []),
    ("7", [7]),
    ("3-3", [3]),
    ("1,,2", [1, 2]),
    ("1,", [1]),
    ("2,1", [1, 2]),
    ("1,1", [1, 1]),
    ("1,5-3", [1, 3, 4, 5]),
    (" 7 ", [7]),
    ("1 , 2", [1, 2]),
])
def test_parse_int_list_cases(text, expected):
    assert parse_int_list(text) == expected


def test_parse_int_list_custom_delimiters():
    assert parse_int_list("1;2:3", delim=";", range_delim=":") == [1, 2, 3]


def test_parse_int_list_custom_delimiters_with_whitespace():
    assert parse_int_list("1 ; 2 - 4", delim=";") == [1, 2, 3, 4]


@pytest.mark.parametrize("text", ["a", "-3", "1,x"])
def test_parse_int_list_invalid_raises_value_error(text):
    with pytest.raises(ValueError):
        parse_int_list(text)


@pytest.mark.parametrize("values, expected", [
    ([], ""),
    ([5], "5"),
    ([1, 2], "1-2"),
    ([1, 2, 3], "1-3"),
    ([3, 1, 2], "1-3"),
    ([1, 1, 2], "1-2"),
    ([1, 1], "1"),
    ([2, 4], "2,4"),
    ([1, 3, 5, 6, 7, 8, 10, 11, 15], "1,3,5-8,10-11,15"),
    ([1, 2, 4, 5, 6, 8], "1-2,4-6,8"),
])
def test_format_int_list_cases(values, expected):
    assert format_int_list(values) == expected


def test_format_int_list_accepts_set():
    assert format_int_list({3, 1}) == "1,3"


def test_format_int_list_delim_space():
    assert format_int_list([1, 3, 5, 6], delim_space=True) == "1, 3, 5-6"


def test_format_int_list_custom_delim():
    assert format_int_list([1, 3], delim=";") == "1;3"


def test_format_int_list_custom_range_delim():
    assert format_int_list([1, 2], range_delim=":") == "1:2"


# ---------------------------------------------------------------------------
# complement_int_list / int_ranges_from_int_list
# ---------------------------------------------------------------------------

CASE = "1,3,5-8,10-11,15"


@pytest.mark.parametrize("range_string, kwargs, expected", [
    (CASE, {}, "0,2,4,9,12-14"),
    (CASE, {"range_start": 0}, "0,2,4,9,12-14"),
    (CASE, {"range_start": 1}, "2,4,9,12-14"),
    (CASE, {"range_start": 2}, "2,4,9,12-14"),
    (CASE, {"range_start": 3}, "4,9,12-14"),
    (CASE, {"range_end": 15}, "0,2,4,9,12-14"),
    (CASE, {"range_end": 14}, "0,2,4,9,12-13"),
    (CASE, {"range_end": 13}, "0,2,4,9,12"),
    (CASE, {"range_end": 20}, "0,2,4,9,12-14,16-19"),
    (CASE, {"range_end": 0}, ""),
    (CASE, {"range_start": -1}, "0,2,4,9,12-14"),
    (CASE, {"range_end": -1}, ""),
    ("1,3,5-8", {"range_start": 1, "range_end": 1}, ""),
    ("1,3,5-8", {"range_start": 2, "range_end": 2}, ""),
    ("1,3,5-8", {"range_start": 2, "range_end": 3}, "2"),
    ("1,3,5-8", {"range_start": -10, "range_end": -5}, ""),
    ("1,3,5-8", {"range_start": 20, "range_end": 10}, ""),
    ("", {}, ""),
    ("", {"range_end": 3}, "0-2"),
    ("1;3", {"delim": ";", "range_delim": ":"}, "0;2"),
])
def test_complement_int_list_cases(range_string, kwargs, expected):
    assert complement_int_list(range_string, **kwargs) == expected


@pytest.mark.parametrize("range_string, expected", [
    (CASE, ((1, 1), (3, 3), (5, 8), (10, 11), (15, 15))),
    ("1", ((1, 1),)),
    ("", ()),
    ("5-3", ((3, 5),)),
    ("1,2,3", ((1, 3),)),
    ("1,1", ((1, 1),)),
    ("1,,3", ((1, 1), (3, 3))),
])
def test_int_ranges_from_int_list_cases(range_string, expected):
    assert int_ranges_from_int_list(range_string) == expected


# ---------------------------------------------------------------------------
# MultiReplace / multi_replace
# ---------------------------------------------------------------------------

def test_multi_replace_dict_example():
    s = MultiReplace({"foo": "zoo", "cat": "hat", "bat": "kraken"})
    assert s.sub("The foo bar cat ate a bat") == "The zoo bar hat ate a kraken"


def test_multi_replace_list_is_single_pass():
    s = MultiReplace([("foo", "baz"), ("baz", "bar")])
    assert s.sub("foo bar baz") == "baz bar bar"


def test_multi_replace_replacement_not_rescanned():
    assert MultiReplace([("a", "aa")]).sub("a") == "aa"


def test_multi_replace_first_alternative_wins():
    assert MultiReplace([("a", "X"), ("ab", "Y")]).sub("ab") == "Xb"


def test_multi_replace_longer_key_first_wins():
    assert MultiReplace([("ab", "Y"), ("a", "X")]).sub("ab") == "Y"


def test_multi_replace_regex_mode():
    s = MultiReplace([(r"\d+", "N")], regex=True)
    assert s.sub("a1b22") == "aNbN"


def test_multi_replace_default_escapes_keys():
    s = MultiReplace([("1+", "N")])
    assert s.sub("a1+ 11") == "aN 11"


def test_multi_replace_compiled_pattern_key():
    s = MultiReplace([(re.compile(r"\s+"), "_")])
    assert s.sub("a  b c") == "a_b_c"


def test_multi_replace_flags_applied():
    s = MultiReplace([("abc", "x")], flags=re.IGNORECASE)
    assert s.sub("ABC abc") == "x x"


def test_multi_replace_no_flags_is_case_sensitive():
    s = MultiReplace([("abc", "x")])
    assert s.sub("ABC abc") == "ABC x"


def test_multi_replace_no_match_returns_text():
    assert MultiReplace({"zzz": "y"}).sub("abc") == "abc"


def test_multi_replace_empty_replacement_deletes():
    assert MultiReplace({"x": ""}).sub("axbx") == "ab"


def test_multi_replace_combined_pattern_escaped():
    m = MultiReplace([("a.", "x")])
    assert m.combined_pattern.pattern == r"(?P<group0>a\.)"


def test_multi_replace_group_map_order():
    m = MultiReplace([("a", "b"), ("c", "d")])
    assert m.group_map == {"group0": "b", "group1": "d"}


def test_multi_replace_empty_key_raises_index_error():
    # Current behaviour: an empty match has a falsy group, so no key is found.
    with pytest.raises(IndexError):
        MultiReplace([("", "x")]).sub("abc")


def test_multi_replace_empty_map_raises_index_error():
    # Current behaviour: empty pattern matches at every position.
    with pytest.raises(IndexError):
        MultiReplace({}).sub("abc")


def test_multi_replace_function_dict():
    result = multi_replace(
        "The foo bar cat ate a bat",
        {"foo": "zoo", "cat": "hat", "bat": "kraken"},
    )
    assert result == "The zoo bar hat ate a kraken"


def test_multi_replace_function_regex_kwarg():
    assert multi_replace("a1", [(r"\d", "N")], regex=True) == "aN"


# ---------------------------------------------------------------------------
# unwrap_text
# ---------------------------------------------------------------------------

def test_unwrap_text_docstring_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == "Short lines wrapped small.\n\nAnother paragraph."


def test_unwrap_text_empty_string():
    assert unwrap_text("") == ""
    assert unwrap_text("", ending=None) == []


def test_unwrap_text_single_paragraph_list():
    assert unwrap_text("a\nb", ending=None) == ["a b"]


def test_unwrap_text_multiple_blank_lines_make_empty_paragraphs():
    assert unwrap_text("a\n\n\nb") == "a\n\n\n\nb"


def test_unwrap_text_trailing_blank_line_is_not_an_extra_paragraph():
    # A blank line flushes the current paragraph; with nothing pending at
    # the end, no additional empty paragraph is appended.
    assert unwrap_text("a\n\n", ending=None) == ["a"]


def test_unwrap_text_custom_ending():
    assert unwrap_text("a\nb\n\nc", ending=" | ") == "a b | c"


def test_unwrap_text_whitespace_only_line_is_break():
    assert unwrap_text("a\n   \nb") == "a\n\nb"


def test_unwrap_text_crlf():
    assert unwrap_text("a\r\nb") == "a b"


# ---------------------------------------------------------------------------
# removeprefix
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, prefix, expected", [
    ("foobar", "foo", "bar"),
    ("foobar", "baz", "foobar"),
    ("foobar", "", "foobar"),
    ("foo", "foo", ""),
    ("foo", "foobar", "foo"),
    ("", "a", ""),
    ("Foobar", "foo", "Foobar"),
    ("foofoo", "foo", "foo"),
])
def test_removeprefix_cases(text, prefix, expected):
    assert removeprefix(text, prefix) == expected


def test_removeprefix_bytes_with_str_prefix_raises():
    with pytest.raises(TypeError):
        removeprefix(b"foo", "f")

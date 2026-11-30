"""Regression tests for boltons.strutils.

Expected values reflect the behavior of the current implementation.
"""

import re
import sys
import uuid
import zlib

import pytest

import boltons.strutils
from boltons.strutils import (
    DEACCENT_MAP,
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


# --------------------------------------------------------------- module surface

def test_all_exports_resolve():
    for name in boltons.strutils.__all__:
        assert hasattr(boltons.strutils, name), name


# ------------------------------------------------------------------ camel2under

@pytest.mark.parametrize('text, expected', [
    ('BasicParseTest', 'basic_parse_test'),
    ('camelCase', 'camel_case'),
    ('HTTPServer', 'http_server'),
    ('getHTTPResponse', 'get_http_response'),
    ('HTML5Parser', 'html5_parser'),
    ('version2Beta', 'version2_beta'),
    ('ABC', 'abc'),
    ('already_snake', 'already_snake'),
    ('', ''),
])
def test_camel2under_cases(text, expected):
    assert camel2under(text) == expected


def test_camel2under_leading_capital_not_prefixed():
    assert camel2under('Foo') == 'foo'


# ------------------------------------------------------------------ under2camel

@pytest.mark.parametrize('text, expected', [
    ('complex_tokenizer', 'ComplexTokenizer'),
    ('single', 'Single'),
    ('', '_'),
    ('a__b', 'A_B'),
    ('hello WORLD', 'Hello world'),
    ('_private', '_Private'),
    ('a_', 'A_'),
])
def test_under2camel_cases(text, expected):
    assert under2camel(text) == expected


# -------------------------------------------------------------------- slugify

@pytest.mark.parametrize('text, kwargs, expected', [
    ('First post! Hi!!!!~1    ', {}, 'first_post_hi_1'),
    ('', {}, ''),
    ('!!!', {}, '_'),
    ('   ', {}, '_'),
    ('!!!', {'delim': '-'}, '-'),
    ('Hello World', {}, 'hello_world'),
    ('Hello World', {'lower': False}, 'Hello_World'),
    ('Hello World', {'delim': '-'}, 'hello-world'),
    ('a_b-c', {'delim': '.'}, 'a.b.c'),
    ('ABC', {'lower': False}, 'ABC'),
])
def test_slugify_cases(text, kwargs, expected):
    assert slugify(text, **kwargs) == expected


def test_slugify_ascii_returns_bytes_lowercased():
    result = slugify("Kurt Gödel's pretty cool.", ascii=True)
    assert result == b'kurt_goedel_s_pretty_cool'
    assert isinstance(result, bytes)


def test_slugify_ascii_plain_text_returns_bytes():
    assert slugify('Hello World', ascii=True) == b'hello_world'


def test_slugify_ascii_without_lower_keeps_case():
    assert slugify("Kurt Gödel's", ascii=True, lower=False) == b'Kurt_Goedel_s'


def test_slugify_ascii_all_punctuation_returns_delim_bytes():
    assert slugify('!!!', ascii=True) == b'_'


def test_slugify_ascii_empty_string_returns_empty_bytes():
    # asciify is applied even when the slug is empty.
    assert slugify('', ascii=True) == b''


# ------------------------------------------------------------- split_punct_ws

def test_split_punct_ws_docstring_example():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


def test_split_punct_ws_empty_string():
    assert split_punct_ws('') == []


def test_split_punct_ws_only_punctuation_and_whitespace():
    assert split_punct_ws('...  !!') == []


def test_split_punct_ws_underscore_is_punctuation():
    assert split_punct_ws('a_b') == ['a', 'b']


def test_split_punct_ws_mixed_whitespace_characters():
    assert split_punct_ws('hello\tworld\n') == ['hello', 'world']


# ------------------------------------------------------------------- unit_len

def test_unit_len_docstring_examples():
    assert unit_len(range(10), 'number') == '10 numbers'
    assert unit_len('aeiou', 'vowel') == '5 vowels'
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_single_item_is_singular():
    assert unit_len([1], 'item') == '1 item'


def test_unit_len_default_noun():
    assert unit_len([1, 2, 3]) == '3 items'


def test_unit_len_empty_default_noun():
    assert unit_len([]) == 'No items'


def test_unit_len_zero_uses_plural_form_of_regular_noun():
    assert unit_len('', 'x') == 'No xs'


def test_unit_len_requires_sized_iterable():
    with pytest.raises(TypeError):
        unit_len(iter([1, 2]))


# ------------------------------------------------------------------ ordinalize

@pytest.mark.parametrize('number, expected', [
    (1, '1st'),
    (2, '2nd'),
    (3, '3rd'),
    (4, '4th'),
    (0, '0th'),
    (9, '9th'),
    (10, '10th'),
    (11, '11th'),
    (12, '12th'),
    (13, '13th'),
    (21, '21st'),
    (22, '22nd'),
    (23, '23rd'),
    (100, '100th'),
    (101, '101st'),
    (111, '111th'),
    (112, '112th'),
    (1515, '1515th'),
    (3694839230, '3694839230th'),
])
def test_ordinalize_integers(number, expected):
    assert ordinalize(number) == expected


def test_ordinalize_string_digits():
    assert ordinalize('1') == '1st'
    assert ordinalize('12') == '12th'


def test_ordinalize_non_digit_last_char_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_empty_string():
    assert ordinalize('') == ''


def test_ordinalize_letter_before_digit():
    assert ordinalize('a1') == 'a1st'


def test_ordinalize_negative_number():
    assert ordinalize(-1) == '-1st'


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'
    assert ordinalize(11, ext_only=True) == 'th'
    assert ordinalize(22, ext_only=True) == 'nd'


def test_ordinalize_ext_only_non_digit_returns_empty():
    assert ordinalize('hi', ext_only=True) == ''


def test_ordinalize_ext_only_empty_string_returns_empty():
    assert ordinalize('', ext_only=True) == ''


# ----------------------------------------------------------------- cardinalize

def test_cardinalize_plural_for_many():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_singular_for_one():
    assert cardinalize('vowel', 1) == 'vowel'


def test_cardinalize_plural_for_zero():
    assert cardinalize('vowel', 0) == 'vowels'


def test_cardinalize_preserves_title_case():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_irregular_plural():
    assert cardinalize('Child', 2) == 'Children'


# ----------------------------------------------------------------- singularize

@pytest.mark.parametrize('word, expected', [
    ('chances', 'chance'),
    ('Activities', 'Activity'),
    ('Glasses', 'Glass'),
    ('FEET', 'FOOT'),
    ('cat', 'cat'),
    ('', ''),
    ('   ', '   '),
    ('as', 'a'),
    ('dogs', 'dog'),
    ('eyes', 'eye'),
    ('Children', 'Child'),
    ('people', 'person'),
    ('dice', 'die'),
    ('ALUMNI', 'ALUMNUS'),
    ('series', 'series'),
    ('Series', 'Series'),
    ('sheep', 'sheep'),
    ('formulae', 'formulae'),
    ('formulas', 'formula'),
    ('ies', 'ie'),
    ('boss', 'bos'),
    ('boxes', 'boxe'),
])
def test_singularize_cases(word, expected):
    assert singularize(word) == expected


def test_singularize_strips_and_lowercases_for_lookup_only():
    # Returned value is built from the stripped word, matched to original case.
    assert singularize(' cats ') == 'cat'


def test_singularize_irregular_title_case_matches_original():
    assert singularize('Men') == 'Man'


# ------------------------------------------------------------------- pluralize

@pytest.mark.parametrize('word, expected', [
    ('friend', 'friends'),
    ('enemy', 'enemies'),
    ('Sheep', 'Sheep'),
    ('sheep', 'sheep'),
    ('day', 'days'),
    ('boy', 'boys'),
    ('bus', 'buses'),
    ('Bus', 'Buses'),
    ('church', 'churches'),
    ('wish', 'wishes'),
    ('access', 'accesses'),
    ('houses', 'houses'),
    ('child', 'children'),
    ('person', 'people'),
    ('PERSON', 'PEOPLE'),
    ('Friend', 'Friends'),
    ('formula', 'formulas'),
    ('data', 'data'),
    ('Die', 'Dice'),
    ('millennium', 'milennia'),
    ('cat', 'cats'),
    ('box', 'boxs'),
    ('x', 'xs'),
    ('y', 'ys'),
    ('mIxEd', 'mixeds'),
    ('', ''),
    ('  ', '  '),
])
def test_pluralize_cases(word, expected):
    assert pluralize(word) == expected


# ----------------------------------------------------------------- _match_case

@pytest.mark.parametrize('master, disciple, expected', [
    ('abc', 'XYZ', 'xyz'),
    ('ABC', 'xyz', 'XYZ'),
    ('A', 'xyz', 'XYZ'),
    ('a', 'XYZ', 'xyz'),
    ('Hello World', 'foo bar', 'Foo Bar'),
    ('mIxEd', 'abc', 'abc'),
    ('  ', 'abc', 'abc'),
    ('', 'abc', 'abc'),
    ('123', 'abc', 'abc'),
])
def test_match_case_direct(master, disciple, expected):
    assert boltons.strutils._match_case(master, disciple) == expected


# ------------------------------------------------------------------- hashtags

@pytest.mark.parametrize('text, expected', [
    ('#atag http://asite/#ananchor', ['atag']),
    ('hi #one and #two', ['one', 'two']),
    ('', []),
    ('#', []),
    ('a#b', []),
    ('#a #b_c #1', ['a', 'b_c', '1']),
    ('x\n#y', ['y']),
    ('##x', []),
    ('\uff03\u80af\u5fb7\u57fa', ['\u80af\u5fb7\u57fa']),
    ('ok \uff03tag', ['tag']),
])
def test_find_hashtags_cases(text, expected):
    assert find_hashtags(text) == expected


# ------------------------------------------------------------------------ a10n

@pytest.mark.parametrize('text, expected', [
    ('abbreviation', 'a10n'),
    ('internationalization', 'i18n'),
    ('localization', 'l10n'),
    ('', ''),
    ('a', 'a'),
    ('ab', 'ab'),
    ('abc', 'a1c'),
])
def test_a10n_cases(text, expected):
    assert a10n(text) == expected


# ------------------------------------------------------------------- strip_ansi

@pytest.mark.parametrize('text, expected', [
    ('\x1b[0m\x1b[1;36mart\x1b[46;34m', 'art'),
    ('plain', 'plain'),
    ('', ''),
    ('\x1b[31mred\x1b[0m', 'red'),
    ('\x1bMx', 'x'),
    ('\x1b7x', '\x1b7x'),
    ('\x1b[?25lb', 'b'),
    ('\x1b[31', '\x1b[31'),
    ('\x1b[ q', ''),
    ('a\x1b]b', 'ab'),
])
def test_strip_ansi_str_cases(text, expected):
    assert strip_ansi(text) == expected


def test_strip_ansi_str_returns_str():
    assert isinstance(strip_ansi('\x1b[1mX'), str)


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b'\x1b[31mred\x1b[0m')
    assert result == b'red'
    assert type(result) is bytes


def test_strip_ansi_bytes_without_escapes_returns_bytes():
    result = strip_ansi(b'plain')
    assert result == b'plain'
    assert type(result) is bytes


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[1mX\x1b[0m'))
    assert result == bytearray(b'X')
    assert type(result) is bytearray


def test_strip_ansi_empty_bytes():
    assert strip_ansi(b'') == b''


def test_strip_ansi_invalid_utf8_bytes_raises():
    with pytest.raises(UnicodeDecodeError):
        strip_ansi(b'\xff')


def test_strip_ansi_none_raises_type_error():
    with pytest.raises(TypeError):
        strip_ansi(None)


# ---------------------------------------------------------------------- asciify

@pytest.mark.parametrize('text, expected', [
    ('abc', b'abc'),
    ('', b''),
    ('Beyoncé', b'Beyonce'),
    ('Ærø', b'AEroe'),
    ('straße', b'strasse'),
    ('ěa', b'ea'),
    ('\uff21', b'A'),
    ('aé日', b'ae?'),
    ('日', b'?'),
    ('\u2014', b'?'),
    ('\u201cquoted\u201d', b'"quoted"'),
    ('\u2018x\u2019', b"'x'"),
    ('\u1e26', b''),
])
def test_asciify_cases(text, expected):
    assert asciify(text) == expected


def test_asciify_ignore_drops_unmappable_characters():
    assert asciify('aé日', ignore=True) == b'ae'
    assert asciify('日', ignore=True) == b''


def test_asciify_ignore_has_no_effect_on_pure_ascii():
    assert asciify('abc', ignore=True) == b'abc'


def test_asciify_bytes_input_raises_attribute_error():
    # bytes has no .encode, so the first except clause is never reached.
    with pytest.raises(AttributeError):
        asciify(b'abc')


# --------------------------------------------------------------------- is_ascii

@pytest.mark.parametrize('value, expected', [
    ('Beyonce', True),
    ('Beyoncé', False),
    ('', True),
    ('日', False),
    (b'abc', True),
    (b'\xc3\xa9', False),
    (b'', True),
])
def test_is_ascii_cases(value, expected):
    assert is_ascii(value) is expected


@pytest.mark.parametrize('value', [123, None, bytearray(b'abc'), ['a']])
def test_is_ascii_rejects_non_text(value):
    with pytest.raises(ValueError, match='expected text or bytes'):
        is_ascii(value)


# ------------------------------------------------------------- DeaccenterDict

def test_deaccenter_dict_prepopulated_key_returned_without_missing():
    d = DeaccenterDict({0x41: 'X'})
    assert d[0x41] == 'X'


def test_deaccenter_dict_decomposable_char_maps_to_base_codepoint():
    d = DeaccenterDict()
    # U+011B 'ě' decomposes to 'e' + combining caron.
    assert d[0x11B] == 0x65


def test_deaccenter_dict_caches_computed_value():
    d = DeaccenterDict()
    d[0x11B]
    assert 0x11B in d
    assert dict.__getitem__(d, 0x11B) == 0x65


def test_deaccenter_dict_no_decomposition_returns_key():
    d = DeaccenterDict()
    assert d[ord('a')] == ord('a')
    assert d[0x65E5] == 0x65E5


def test_deaccenter_dict_compatibility_decomposition_returns_key():
    d = DeaccenterDict()
    # U+FF21 FULLWIDTH LATIN CAPITAL LETTER A has a '<wide>' tag.
    assert d[0xFF21] == 0xFF21


def test_deaccenter_dict_combining_diaeresis_yields_none():
    d = DeaccenterDict()
    # U+1E26 LATIN CAPITAL LETTER H WITH DIAERESIS ends with U+0308.
    assert d[0x1E26] is None


def test_module_deaccent_map_is_deaccenter_dict_with_base_entries():
    assert isinstance(DEACCENT_MAP, DeaccenterDict)
    assert DEACCENT_MAP[0xE9] == 'e'
    assert DEACCENT_MAP[0xDF] == 'ss'


# ------------------------------------------------------------------ bytes2human

@pytest.mark.parametrize('nbytes, ndigits, expected', [
    (0, 0, '0B'),
    (0, 2, '0.00B'),
    (1, 0, '1B'),
    (1023, 0, '1023B'),
    (1024, 0, '1024B'),
    (1025, 0, '1K'),
    (1536, 1, '1.5K'),
    (128991, 0, '126K'),
    (100001221, 0, '95M'),
    (1024 ** 2, 2, '1024.00K'),
    (5 * 1024 ** 3, 1, '5.0G'),
    (1024 ** 8, 0, '1024Z'),
    (2 * 1024 ** 8, 0, '2048Z'),
    (-2048, 0, '-2K'),
    (-1, 1, '-1.0B'),
])
def test_bytes2human_cases(nbytes, ndigits, expected):
    assert bytes2human(nbytes, ndigits) == expected


def test_bytes2human_default_digits_is_zero():
    assert bytes2human(2048) == '2K'


# -------------------------------------------------------------- HTMLTextExtractor

def test_html_text_extractor_initial_state():
    ex = HTMLTextExtractor()
    assert ex.strict is False
    assert ex.convert_charrefs is True
    assert ex.result == []
    assert ex.get_text() == ''


def test_html_text_extractor_handle_data_appends():
    ex = HTMLTextExtractor()
    ex.handle_data('x')
    ex.handle_data('y')
    assert ex.get_text() == 'xy'


@pytest.mark.parametrize('number, expected', [
    ('65', 'A'),
    ('x41', 'A'),
    ('X41', 'A'),
])
def test_html_text_extractor_handle_charref(number, expected):
    ex = HTMLTextExtractor()
    ex.handle_charref(number)
    assert ex.get_text() == expected


def test_html_text_extractor_handle_entityref_known():
    ex = HTMLTextExtractor()
    ex.handle_entityref('amp')
    ex.handle_entityref('nbsp')
    assert ex.get_text() == '&\xa0'


def test_html_text_extractor_handle_entityref_unknown_keeps_text():
    ex = HTMLTextExtractor()
    ex.handle_entityref('bogus')
    assert ex.get_text() == '&bogus;'


# ------------------------------------------------------------------- html2text

@pytest.mark.parametrize('html, expected', [
    ('<p>Hello <b>world</b></p>', 'Hello world'),
    ('', ''),
    ('plain text', 'plain text'),
    ('Tom &amp; Jerry', 'Tom & Jerry'),
    ('a&nbsp;b', 'a\xa0b'),
    ('&#65;&#x42;', 'AB'),
    ('&lt;b&gt;', '<b>'),
    ('<i>&unknown;</i>', '&unknown;'),
    ('<!-- c -->x', 'x'),
    ('<br/>', ''),
])
def test_html2text_cases(html, expected):
    assert html2text(html) == expected


def test_html2text_docstring_example_with_entities():
    html = ('<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>')
    assert html2text(html) == 'Test &(\u0394\u03b7\u03bc\u03ce)'


# ---------------------------------------------------------------- gzip helpers

def test_gzip_bytes_has_gzip_magic():
    assert gzip_bytes(b'hello')[:2] == b'\x1f\x8b'


def test_gzip_round_trip_default_level():
    assert gunzip_bytes(gzip_bytes(b'hello world')) == b'hello world'


@pytest.mark.parametrize('level', [1, 6, 9])
def test_gzip_round_trip_levels(level):
    data = b'abcabcabc' * 100
    assert gunzip_bytes(gzip_bytes(data, level=level)) == data


def test_gzip_compresses_repetitive_data():
    assert len(gzip_bytes(b'a' * 10000)) < 10000


def test_gzip_round_trip_empty_bytes():
    assert gunzip_bytes(gzip_bytes(b'')) == b''


def test_gunzip_bytes_known_empty_fixture():
    assert gunzip_bytes(boltons.strutils._EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_known_non_empty_fixture():
    assert gunzip_bytes(boltons.strutils._NON_EMPTY_GZIP_BYTES).rstrip() == b'bytesahoy!'


def test_gunzip_bytes_invalid_data_raises_zlib_error():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'not gzip')


def test_gunzip_bytes_truncated_data_raises_zlib_error():
    truncated = gzip_bytes(b'hello world')[:-4]
    with pytest.raises(zlib.error):
        gunzip_bytes(truncated)


# ------------------------------------------------------------- iter_splitlines

@pytest.mark.parametrize('text, expected', [
    ('\nhi\nbye\n', ['', 'hi', 'bye', '']),
    ('\r\nhi\rbye\r\n', ['', 'hi', 'bye', '']),
    ('', []),
    ('abc', ['abc']),
    ('a\n', ['a', '']),
    ('a\nb', ['a', 'b']),
    ('a\n\nb', ['a', '', 'b']),
    ('\n\n', ['', '', '']),
    ('a\r\nb', ['a', 'b']),
    ('a\rb', ['a', 'b']),
    # The pattern uses r'\x2028' / r'\x2029', which regex reads as
    # '\x20' (space) followed by literal '28'/'29', so these are not split.
    ('a\x0bb\x0cc\x85d\u2028e\u2029f', ['a', 'b', 'c', 'd\u2028e\u2029f']),
])
def test_iter_splitlines_cases(text, expected):
    assert list(iter_splitlines(text)) == expected


def test_iter_splitlines_returns_lazy_iterator():
    it = iter_splitlines('a\nb')
    assert iter(it) is it
    assert next(it) == 'a'
    assert next(it) == 'b'
    with pytest.raises(StopIteration):
        next(it)


# --------------------------------------------------------------------- indent

@pytest.mark.parametrize('text, margin, kwargs, expected', [
    ('a\nb', '  ', {}, '  a\n  b'),
    ('a\n\nb', '  ', {}, '  a\n\n  b'),
    ('a\nb\n', '> ', {}, '> a\n> b\n'),
    ('', '>', {}, ''),
    ('\n', '>', {}, '\n'),
    ('a\nb', '-', {'newline': '\r\n'}, '-a\r\n-b'),
    ('a\n   \nb', '#', {'key': lambda s: s.strip()}, '#a\n   \n#b'),
    ('a\nb', '', {}, 'a\nb'),
    ('a\n\nb', '>', {'key': lambda s: True}, '>a\n>\n>b'),
])
def test_indent_cases(text, margin, kwargs, expected):
    assert indent(text, margin, **kwargs) == expected


# --------------------------------------------------------------------- is_uuid

V4 = 'e682ccca-5a4c-4ef2-9711-73f9ad1e15ea'
V1 = '0221f0d9-d4b9-11e5-a478-10ddb1c2feb9'


def test_is_uuid_v4_string_default_version():
    assert is_uuid(V4) is True


def test_is_uuid_v1_string_fails_default_version():
    assert is_uuid(V1) is False


def test_is_uuid_v1_string_with_version_1():
    assert is_uuid(V1, version=1) is True


def test_is_uuid_version_zero_skips_check():
    assert is_uuid(V1, version=0) is True


def test_is_uuid_version_none_skips_check():
    assert is_uuid(V1, version=None) is True


def test_is_uuid_version_given_as_string():
    assert is_uuid(V1, version='1') is True


def test_is_uuid_uuid_object_accepted():
    assert is_uuid(uuid.UUID(V4)) is True
    assert is_uuid(uuid.UUID(V1)) is False


def test_is_uuid_uppercase_accepted():
    assert is_uuid(V4.upper()) is True


def test_is_uuid_braced_form_accepted():
    assert is_uuid('{' + V4 + '}') is True


def test_is_uuid_hex_without_dashes_accepted():
    assert is_uuid(V4.replace('-', '')) is True


def test_is_uuid_malformed_string_returns_false():
    assert is_uuid('not-a-uuid') is False


def test_is_uuid_empty_string_returns_false():
    assert is_uuid('') is False


def test_is_uuid_none_returns_false():
    assert is_uuid(None) is False


def test_is_uuid_integer_returns_false():
    assert is_uuid(123) is False


# ------------------------------------------------------------ escape_shell_args

def test_escape_shell_args_explicit_sh_style():
    assert escape_shell_args(['a', 'b c'], style='sh') == "a 'b c'"


def test_escape_shell_args_explicit_cmd_style():
    assert escape_shell_args(['a', 'b c'], style='cmd') == 'a "b c"'


def test_escape_shell_args_separator_ignored_by_sh_style():
    # args2sh accepts sep but always joins with a space.
    assert escape_shell_args(['a', 'b'], sep=',', style='sh') == 'a b'


def test_escape_shell_args_separator_ignored_by_cmd_style():
    # args2cmd accepts sep but never uses it.
    assert escape_shell_args(['a', 'b'], sep=',', style='cmd') == 'a b'


def test_escape_shell_args_default_style_on_windows(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'win32')
    assert escape_shell_args(['a b', 'c']) == '"a b" c'


def test_escape_shell_args_default_style_on_linux(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert escape_shell_args(['a b', 'c']) == "'a b' c"


def test_escape_shell_args_empty_style_uses_platform(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert escape_shell_args(['a b'], style='') == "'a b'"


def test_escape_shell_args_invalid_style_raises():
    with pytest.raises(ValueError, match="style expected one of 'cmd' or 'sh'"):
        escape_shell_args(['a'], style='bogus')


# ----------------------------------------------------------------------- args2sh

@pytest.mark.parametrize('args, expected', [
    (['aa', '[bb]', "cc'cc", 'dd"dd'], "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"),
    (['abc_-./:=@%+,'], 'abc_-./:=@%+,'),
    ([''], "''"),
    ([], ''),
    (['a b'], "'a b'"),
    (['$HOME'], "'$HOME'"),
    (["it's"], "'it'\"'\"'s'"),
    (['a\\b'], "'a\\b'"),
    (['a\nb'], "'a\nb'"),
    (['a', ''], "a ''"),
])
def test_args2sh_cases(args, expected):
    assert args2sh(args) == expected


def test_args2sh_separator_ignored():
    # The sep parameter is accepted but args2sh always joins with a space.
    assert args2sh(['a', 'b'], sep='|') == 'a b'


# ----------------------------------------------------------------------- args2cmd

@pytest.mark.parametrize('args, expected', [
    (['aa', '[bb]', "cc'cc", 'dd"dd'], 'aa [bb] cc\'cc dd\\"dd'),
    (['a b', 'c'], '"a b" c'),
    ([''], '""'),
    (['a', ''], 'a ""'),
    (['a\tb'], '"a\tb"'),
    (['say "hi"'], '"say \\"hi\\""'),
    (['a\\b'], 'a\\b'),
    (['a\\'], 'a\\'),
    (['a b\\'], '"a b\\\\"'),
    ([], ''),
])
def test_args2cmd_cases(args, expected):
    assert args2cmd(args) == expected


def test_args2cmd_backslash_before_quote_is_doubled_and_escaped():
    assert args2cmd(['a\\"b']) == 'a' + '\\' * 3 + '"' + 'b'


def test_args2cmd_ignores_separator():
    assert args2cmd(['a', 'b'], sep=',') == 'a b'


# ------------------------------------------------------------------ parse_int_list

@pytest.mark.parametrize('text, expected', [
    ('1,3,5-8,10-11,15', [1, 3, 5, 6, 7, 8, 10, 11, 15]),
    ('', []),
    ('   ', []),
    ('5', [5]),
    ('5-5', [5]),
    ('8-5', [5, 6, 7, 8]),
    ('3,1,2', [1, 2, 3]),
    ('1,1', [1, 1]),
    ('1,,2', [1, 2]),
    (' 1 , 2 ', [1, 2]),
    ('1-3-5', [1, 2, 3, 4, 5]),
    ('0', [0]),
])
def test_parse_int_list_cases(text, expected):
    assert parse_int_list(text) == expected


def test_parse_int_list_custom_delimiters():
    assert parse_int_list('1;2;4-5', delim=';') == [1, 2, 4, 5]
    assert parse_int_list('1,3..5', range_delim='..') == [1, 3, 4, 5]


@pytest.mark.parametrize('text', ['a', '1-x', '-3'])
def test_parse_int_list_invalid_raises_value_error(text):
    with pytest.raises(ValueError):
        parse_int_list(text)


# ---------------------------------------------------------------- format_int_list

@pytest.mark.parametrize('values, expected', [
    ([], ''),
    ([7], '7'),
    ([1, 2], '1-2'),
    ([1, 3, 5, 6, 7, 8, 10, 11, 15], '1,3,5-8,10-11,15'),
    ([1, 1, 2], '1-2'),
    ([1, 2, 2, 3], '1-3'),
    ([1, 2, 3, 3, 5], '1-3,5'),
    ([5, 1, 2], '1-2,5'),
    ({3, 1, 2}, '1-3'),
    ([1, 3], '1,3'),
])
def test_format_int_list_cases(values, expected):
    assert format_int_list(values) == expected


def test_format_int_list_delim_space():
    assert format_int_list([1, 3], delim_space=True) == '1, 3'


def test_format_int_list_custom_range_delim():
    assert format_int_list([1, 2, 3], range_delim='..') == '1..3'


def test_format_int_list_custom_delim():
    assert format_int_list([1, 2, 4], delim=';') == '1-2;4'


# ----------------------------------------------------------- complement_int_list

@pytest.mark.parametrize('text, kwargs, expected', [
    ('1,3,5-8,10-11,15', {}, '0,2,4,9,12-14'),
    ('1,3,5-8,10-11,15', {'range_start': 0}, '0,2,4,9,12-14'),
    ('1,3,5-8,10-11,15', {'range_start': 1}, '2,4,9,12-14'),
    ('1,3,5-8,10-11,15', {'range_start': 2}, '2,4,9,12-14'),
    ('1,3,5-8,10-11,15', {'range_start': 3}, '4,9,12-14'),
    ('1,3,5-8,10-11,15', {'range_end': 15}, '0,2,4,9,12-14'),
    ('1,3,5-8,10-11,15', {'range_end': 14}, '0,2,4,9,12-13'),
    ('1,3,5-8,10-11,15', {'range_end': 13}, '0,2,4,9,12'),
    ('1,3,5-8,10-11,15', {'range_end': 20}, '0,2,4,9,12-14,16-19'),
    ('1,3,5-8,10-11,15', {'range_end': 0}, ''),
    ('1,3,5-8,10-11,15', {'range_start': -1}, '0,2,4,9,12-14'),
    ('1,3,5-8,10-11,15', {'range_end': -1}, ''),
    ('1,3,5-8', {'range_start': 1, 'range_end': 1}, ''),
    ('1,3,5-8', {'range_start': 2, 'range_end': 2}, ''),
    ('1,3,5-8', {'range_start': 2, 'range_end': 3}, '2'),
    ('1,3,5-8', {'range_start': -10, 'range_end': -5}, ''),
    ('1,3,5-8', {'range_start': 20, 'range_end': 10}, ''),
    ('', {}, ''),
    ('', {'range_start': 2}, ''),
    ('', {'range_end': 3}, '0-2'),
    ('0,1,2', {}, ''),
    ('1;3', {'delim': ';'}, '0;2'),
    ('1,6..8', {'range_delim': '..'}, '0,2..5'),
])
def test_complement_int_list_cases(text, kwargs, expected):
    assert complement_int_list(text, **kwargs) == expected


# ------------------------------------------------------------ int_ranges_from_int_list

@pytest.mark.parametrize('text, kwargs, expected', [
    ('1,3,5-8,10-11,15', {}, ((1, 1), (3, 3), (5, 8), (10, 11), (15, 15))),
    ('1', {}, ((1, 1),)),
    ('', {}, ()),
    ('5-2', {}, ((2, 5),)),
    ('1,1,2', {}, ((1, 2),)),
    ('1;2;4', {'delim': ';'}, ((1, 2), (4, 4))),
    ('1,3..5', {'range_delim': '..'}, ((1, 1), (3, 5))),
])
def test_int_ranges_from_int_list_cases(text, kwargs, expected):
    assert int_ranges_from_int_list(text, **kwargs) == expected


def test_int_ranges_from_int_list_returns_tuple():
    assert isinstance(int_ranges_from_int_list('1,2'), tuple)


# ---------------------------------------------------------------- MultiReplace

def test_multi_replace_dict_docstring_example():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_iterable_docstring_example():
    m = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_single_pass_does_not_rescan_replacements():
    m = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_first_listed_alternative_wins():
    assert MultiReplace([('a', '1'), ('ab', '2')]).sub('ab') == '1b'


def test_multi_replace_reversed_order_prefers_longer_key():
    assert MultiReplace([('ab', '2'), ('a', '1')]).sub('ab') == '2'


def test_multi_replace_non_regex_escapes_metacharacters():
    assert MultiReplace({'.': '!'}).sub('a.bxc') == 'a!bxc'
    assert MultiReplace({'+': ' plus '}).sub('a+b') == 'a plus b'


def test_multi_replace_regex_mode_uses_pattern():
    assert MultiReplace({r'\d+': '#'}, regex=True).sub('a12b3') == 'a#b#'


def test_multi_replace_compiled_pattern_key():
    assert MultiReplace([(re.compile(r'\d+'), '#')]).sub('a12b3') == 'a#b#'


def test_multi_replace_compiled_pattern_loses_its_own_flags():
    assert MultiReplace([(re.compile('x', re.IGNORECASE), 'y')]).sub('X') == 'X'


def test_multi_replace_flags_kwarg_applies_to_combined_pattern():
    assert MultiReplace({'cat': 'dog'}, flags=re.IGNORECASE).sub('Cat CAT') == 'dog dog'


def test_multi_replace_empty_replacement_value():
    assert MultiReplace({'x': ''}).sub('axb') == 'ab'


def test_multi_replace_no_match_returns_text_unchanged():
    assert MultiReplace({'zz': 'y'}).sub('nothing') == 'nothing'


def test_multi_replace_group_map_and_pattern_attributes():
    m = MultiReplace({'x': 'y', 'z': 'w'})
    assert m.group_map == {'group0': 'y', 'group1': 'w'}
    assert m.combined_pattern.pattern == '(?P<group0>x)|(?P<group1>z)'


def test_multi_replace_empty_pattern_key_raises_index_error():
    # An empty match has a falsy group, so no group is selected.
    with pytest.raises(IndexError):
        MultiReplace({'': 'x'}).sub('abc')


def test_multi_replace_empty_map_raises_index_error():
    with pytest.raises(IndexError):
        MultiReplace({}).sub('abc')


def test_multi_replace_function_docstring_example():
    result = multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


def test_multi_replace_function_passes_kwargs():
    assert multi_replace('a12', {r'\d': '#'}, regex=True) == 'a##'


def test_multi_replace_function_escapes_by_default():
    assert multi_replace('a+b', {'+': ' plus '}) == 'a plus b'


# ---------------------------------------------------------------- unwrap_text

def test_unwrap_text_docstring_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_returns_list_when_ending_is_none():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text, ending=None) == [
        'Short lines wrapped small.', 'Another paragraph.']


def test_unwrap_text_custom_ending():
    text = 'a\nb\n\nc'
    assert unwrap_text(text, ending='\n') == 'a b\nc'


def test_unwrap_text_empty_string():
    assert unwrap_text('') == ''
    assert unwrap_text('', ending=None) == []


def test_unwrap_text_multiple_blank_lines_produce_empty_paragraph():
    assert unwrap_text('a\n\n\nb', ending=None) == ['a', '', 'b']
    assert unwrap_text('a\n\n\nb') == 'a\n\n\n\nb'


def test_unwrap_text_trailing_blank_line_not_kept_as_paragraph():
    # The blank line only flushes the current paragraph; no extra empty
    # paragraph is appended at the end.
    assert unwrap_text('a\n\n', ending=None) == ['a']


def test_unwrap_text_whitespace_only_line_is_blank():
    assert unwrap_text('a\n   \nb', ending=None) == ['a', 'b']


def test_unwrap_text_handles_crlf_line_endings():
    assert unwrap_text('a\r\nb') == 'a b'


def test_unwrap_text_single_line():
    assert unwrap_text('hello') == 'hello'


# ----------------------------------------------------------------- removeprefix

@pytest.mark.parametrize('text, prefix, expected', [
    ('foobar', 'foo', 'bar'),
    ('foobar', 'baz', 'foobar'),
    ('foo', 'foo', ''),
    ('abc', '', 'abc'),
    ('', '', ''),
    ('ab', 'abc', 'ab'),
    ('foofoo', 'foo', 'foo'),
    ('Foobar', 'foo', 'Foobar'),
])
def test_removeprefix_cases(text, prefix, expected):
    assert removeprefix(text, prefix) == expected


def test_removeprefix_none_prefix_raises_type_error():
    with pytest.raises(TypeError):
        removeprefix('abc', None)


def test_removeprefix_none_text_raises_attribute_error():
    with pytest.raises(AttributeError):
        removeprefix(None, 'a')

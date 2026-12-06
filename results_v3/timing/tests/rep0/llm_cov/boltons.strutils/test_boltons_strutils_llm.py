import re
import sys
import uuid
import zlib

import pytest

import boltons.strutils
from boltons.strutils import (
    ANSI_SEQUENCES,
    DEACCENT_MAP,
    HASHTAG_RE,
    DeaccenterDict,
    HTMLTextExtractor,
    MultiReplace,
    _EMPTY_GZIP_BYTES,
    _IRR_P2S,
    _IRR_S2P,
    _NON_EMPTY_GZIP_BYTES,
    _match_case,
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


# ---------------------------------------------------------------- module surface

def test_all_exports_exist():
    for name in boltons.strutils.__all__:
        assert hasattr(boltons.strutils, name), name


# ---------------------------------------------------------------- camel2under / under2camel

@pytest.mark.parametrize("given, expected", [
    ('BasicParseTest', 'basic_parse_test'),
    ('', ''),
    ('camelCase', 'camel_case'),
    ('HTTPServer', 'http_server'),
    ('already_lower', 'already_lower'),
    ('Value2Name', 'value2_name'),
    ('ABC', 'abc'),
    ('aB', 'a_b'),
    ('abc123Def', 'abc123_def'),
])
def test_camel2under(given, expected):
    assert camel2under(given) == expected


@pytest.mark.parametrize("given, expected", [
    ('complex_tokenizer', 'ComplexTokenizer'),
    ('', '_'),
    ('a__b', 'A_B'),
    ('already', 'Already'),
    ('x_', 'X_'),
    ('HELLO_world', 'HelloWorld'),
    ('_leading', '_Leading'),
])
def test_under2camel(given, expected):
    assert under2camel(given) == expected


# ---------------------------------------------------------------- split_punct_ws

def test_split_punct_ws_mixed_punctuation_and_whitespace():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


def test_split_punct_ws_empty_string_gives_empty_list():
    assert split_punct_ws('') == []


def test_split_punct_ws_only_punctuation_gives_empty_list():
    assert split_punct_ws('...!!!') == []


def test_split_punct_ws_splits_on_tabs_and_newlines():
    assert split_punct_ws('a\tb\nc') == ['a', 'b', 'c']


def test_split_punct_ws_splits_apostrophe():
    assert split_punct_ws("don't") == ['don', 't']


# ---------------------------------------------------------------- slugify

@pytest.mark.parametrize("text, kwargs, expected", [
    ('First post! Hi!!!!~1    ', {}, 'first_post_hi_1'),
    ('', {}, ''),
    ('!!!', {}, '_'),
    ('!!!', {'delim': '-'}, '-'),
    ('Hello World', {'delim': '-'}, 'hello-world'),
    ('Hello World', {'lower': False}, 'Hello_World'),
    ('  Hello,  World!  ', {'delim': '.', 'lower': False}, 'Hello.World'),
    ('a', {}, 'a'),
])
def test_slugify_text_options(text, kwargs, expected):
    assert slugify(text, **kwargs) == expected


def test_slugify_ascii_returns_lowercase_bytes():
    result = slugify("Kurt G\u00f6del's pretty cool.", ascii=True)
    assert result == b'kurt_goedel_s_pretty_cool'
    assert isinstance(result, bytes)


def test_slugify_ascii_without_lower_keeps_case():
    assert slugify('Caf\u00e9', ascii=True, lower=False) == b'Cafe'


def test_slugify_ascii_on_punctuation_only_gives_delim_bytes():
    assert slugify('!!!', ascii=True) == b'_'


# ---------------------------------------------------------------- unit_len / cardinalize

@pytest.mark.parametrize("obj, noun, expected", [
    (range(10), 'number', '10 numbers'),
    ('aeiou', 'vowel', '5 vowels'),
    ([], 'worry', 'No worries'),
    ([1], 'item', '1 item'),
    ([1, 2], 'item', '2 items'),
    ([], 'item', 'No items'),
    ([1, 2], 'Wish', '2 Wishes'),
    ([1], 'Wish', '1 Wish'),
])
def test_unit_len(obj, noun, expected):
    assert unit_len(obj, noun) == expected


def test_unit_len_default_noun_is_item():
    assert unit_len([1, 2, 3]) == '3 items'


@pytest.mark.parametrize("noun, count, expected", [
    ('vowel', 1, 'vowel'),
    ('vowel', 5, 'vowels'),
    ('vowel', 0, 'vowels'),
    ('Wish', 3, 'Wishes'),
    ('Wish', 1, 'Wish'),
])
def test_cardinalize(noun, count, expected):
    assert cardinalize(noun, count) == expected


# ---------------------------------------------------------------- ordinalize

@pytest.mark.parametrize("number, expected", [
    (1, '1st'),
    (2, '2nd'),
    (3, '3rd'),
    (4, '4th'),
    (0, '0th'),
    (11, '11th'),
    (12, '12th'),
    (13, '13th'),
    (21, '21st'),
    (22, '22nd'),
    (23, '23rd'),
    (101, '101st'),
    (111, '111th'),
    (112, '112th'),
    (1515, '1515th'),
    (3694839230, '3694839230th'),
    (-1, '-1st'),
    ('7', '7th'),
    ('hi', 'hi'),
    ('', ''),
])
def test_ordinalize(number, expected):
    assert ordinalize(number) == expected


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'
    assert ordinalize(12, ext_only=True) == 'th'


def test_ordinalize_ext_only_non_digit_returns_empty():
    assert ordinalize('hi', ext_only=True) == ''


# ---------------------------------------------------------------- pluralize / singularize / _match_case

@pytest.mark.parametrize("word, expected", [
    ('friend', 'friends'),
    ('enemy', 'enemies'),
    ('Sheep', 'Sheep'),
    ('sheep', 'sheep'),
    ('day', 'days'),
    ('toy', 'toys'),
    ('y', 'ys'),
    ('child', 'children'),
    ('children', 'children'),
    ('Man', 'Men'),
    ('CAT', 'CATS'),
    ('Cat', 'Cats'),
    ('FOOT', 'FEET'),
    ('bus', 'buses'),
    ('buses', 'buses'),
    ('church', 'churches'),
    ('bush', 'bushes'),
    ('glass', 'glasses'),
    ('ox', 'oxen'),
    ('mouse', 'mice'),
    ('dwarf', 'dwarves'),
    ('wish', 'wishes'),
    ('Wish', 'Wishes'),
    ('potato', 'potatoes'),
    ('', ''),
    ('  ', '  '),
])
def test_pluralize(word, expected):
    assert pluralize(word) == expected


@pytest.mark.parametrize("word, expected", [
    ('chances', 'chance'),
    ('Activities', 'Activity'),
    ('Glasses', 'Glass'),
    ('FEET', 'FOOT'),
    ('cats', 'cat'),
    ('buses', 'bus'),
    ('wives', 'wife'),
    ('people', 'person'),
    ('children', 'child'),
    ('Men', 'Man'),
    ('WOMEN', 'WOMAN'),
    ('mice', 'mouse'),
    ('keys', 'key'),
    ('boys', 'boy'),
    ('as', 'a'),
    ('  cats  ', 'cat'),
    ('Cat', 'Cat'),
    ('child', 'child'),
    ('person', 'person'),
    ('', ''),
    ('   ', '   '),
])
def test_singularize(word, expected):
    assert singularize(word) == expected


def test_irregular_tables_reverse_consistency():
    assert _IRR_P2S['men'] == 'man'
    assert _IRR_P2S['children'] == 'child'
    assert _IRR_S2P['child'] == 'children'
    # 'formula' is a duplicate key in the source; the later entry wins.
    assert _IRR_S2P['formula'] == 'formulas'


@pytest.mark.parametrize("master, disciple, expected", [
    ('', 'xyz', 'xyz'),
    ('   ', 'xyz', 'xyz'),
    ('abc', 'XYZ', 'xyz'),
    ('ABC', 'xyz', 'XYZ'),
    ('Abc', 'xyz', 'Xyz'),
    ('aBc', 'xyz', 'xyz'),
    ('123', 'ABC', 'abc'),
    ('Hello World', 'big cat', 'Big Cat'),
])
def test_match_case(master, disciple, expected):
    assert _match_case(master, disciple) == expected


# ---------------------------------------------------------------- is_ascii / asciify / DeaccenterDict

@pytest.mark.parametrize("text, expected", [
    ('Beyonce', True),
    ('Beyonc\u00e9', False),
    ('', True),
    (b'abc', True),
    (b'\xff', False),
    ('\u65e5', False),
])
def test_is_ascii(text, expected):
    assert is_ascii(text) is expected


@pytest.mark.parametrize("bad", [None, 123, bytearray(b'abc'), ['a']])
def test_is_ascii_rejects_non_text(bad):
    with pytest.raises(ValueError, match='expected text or bytes'):
        is_ascii(bad)


@pytest.mark.parametrize("text, expected", [
    ('Beyonc\u00e9', b'Beyonce'),
    ('abc', b'abc'),
    ('', b''),
    ('\u00c6', b'AE'),
    ('\u00df', b'ss'),
    ('\u00d8', b'OE'),
    ('\u00c4', b'Ae'),
    ('\u00fc', b'ue'),
    ('\u201cq\u201d', b'"q"'),
    ('\u2018x\u2019', b"'x'"),
    ('\ufb01', b'fi'),          # NFKD normalisation of a ligature
    ('\u00f1', b'n'),           # combining tilde branch
    ('\u65e5', b'?'),           # no decomposition: replaced by '?'
    ('\u00eb', b''),            # diaeresis branch: mapped to None, removed
    ('a\u00ebb', b'ab'),
])
def test_asciify(text, expected):
    result = asciify(text)
    assert result == expected
    assert isinstance(result, bytes)


def test_asciify_ignore_drops_unmappable_characters():
    assert asciify('\u65e5', ignore=True) == b''


def test_asciify_ignore_keeps_mappable_characters():
    assert asciify('a\u00e9', ignore=True) == b'ae'.replace(b'e', b'e')[:1] + b'e'


def test_asciify_bytes_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        asciify(b'abc')


def test_deaccenter_dict_combining_mark_decomposition():
    d = DeaccenterDict()
    assert d[ord('\u00f1')] == ord('n')
    assert ord('\u00f1') in d  # cached after lookup


def test_deaccenter_dict_unmapped_char_maps_to_itself():
    d = DeaccenterDict()
    assert d[ord('x')] == ord('x')


def test_deaccent_map_is_deaccenter_dict_with_base_entries():
    assert isinstance(DEACCENT_MAP, DeaccenterDict)
    assert DEACCENT_MAP[0xe9] == 'e'
    assert DEACCENT_MAP[0xdf] == 'ss'


# ---------------------------------------------------------------- is_uuid

@pytest.mark.parametrize("obj, version, expected", [
    ('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea', 4, True),
    ('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', 4, False),
    ('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', 1, True),
    ('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', 0, True),
    ('e682ccca5a4c4ef2971173f9ad1e15ea', 4, True),
    ('{e682ccca-5a4c-4ef2-9711-73f9ad1e15ea}', 4, True),
    ('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea', '4', True),
    ('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea', 5, False),
    ('00000000-0000-0000-0000-000000000000', 4, False),
    ('00000000-0000-0000-0000-000000000000', 0, True),
    ('not-a-uuid', 4, False),
    ('', 4, False),
    (None, 4, False),
    (123, 4, False),
    (['x'], 4, False),
])
def test_is_uuid(obj, version, expected):
    assert is_uuid(obj, version=version) is expected


def test_is_uuid_accepts_uuid_objects():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True


def test_is_uuid_nil_uuid_object_has_no_version():
    assert is_uuid(uuid.UUID(int=0)) is False
    assert is_uuid(uuid.UUID(int=0), version=0) is True


# ---------------------------------------------------------------- find_hashtags / HASHTAG_RE

@pytest.mark.parametrize("text, expected", [
    ('#atag http://asite/#ananchor', ['atag']),
    ('', []),
    ('no tags here', []),
    ('hi #one and #two', ['one', 'two']),
    ('#a#b', ['a']),
    ('\uff03tag', ['tag']),
    ('#', []),
    ('#a_b', ['a_b']),
    ('#abc!', ['abc']),
    ('x\n#line', ['line']),
])
def test_find_hashtags(text, expected):
    assert find_hashtags(text) == expected


def test_hashtag_re_is_compiled_pattern():
    assert HASHTAG_RE.search('#x').group(1) == 'x'


# ---------------------------------------------------------------- a10n

@pytest.mark.parametrize("text, expected", [
    ('abbreviation', 'a10n'),
    ('internationalization', 'i18n'),
    ('', ''),
    ('a', 'a'),
    ('ab', 'ab'),
    ('abc', 'a1c'),
])
def test_a10n(text, expected):
    assert a10n(text) == expected


# ---------------------------------------------------------------- strip_ansi / ANSI_SEQUENCES

def test_strip_ansi_doc_example():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


@pytest.mark.parametrize("text, expected", [
    ('plain', 'plain'),
    ('', ''),
    ('\x1b[31mred\x1b[0m', 'red'),
    ('\x1b[1;31;42mX', 'X'),
    ('\x1bMx', 'x'),
    ('a\x1b[Kb', 'ab'),
    ('\x1b[?25l', ''),
    ('\x1b', '\x1b'),
    ('h\u00e9llo', 'h\u00e9llo'),
])
def test_strip_ansi_str(text, expected):
    assert strip_ansi(text) == expected


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b'\x1b[0mhi')
    assert result == b'hi'
    assert type(result) is bytes


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[1mhi'))
    assert result == bytearray(b'hi')
    assert type(result) is bytearray


def test_strip_ansi_empty_bytes():
    assert strip_ansi(b'') == b''


def test_strip_ansi_invalid_utf8_bytes_raises():
    with pytest.raises(UnicodeDecodeError):
        strip_ansi(b'\xff')


def test_ansi_sequences_pattern_matches_csi():
    assert ANSI_SEQUENCES.search('\x1b[0m') is not None
    assert ANSI_SEQUENCES.search('no escapes') is None


# ---------------------------------------------------------------- bytes2human

@pytest.mark.parametrize("nbytes, ndigits, expected", [
    (0, 0, '0B'),
    (1, 0, '1B'),
    (1023, 0, '1023B'),
    (1024, 0, '1024B'),
    (1025, 0, '1K'),
    (1536, 1, '1.5K'),
    (2560, 0, '2K'),
    (1048576, 0, '1024K'),
    (1048577, 0, '1M'),
    (128991, 0, '126K'),
    (100001221, 0, '95M'),
    (0, 2, '0.00B'),
    (128991, 2, '125.97K'),
    (-128991, 0, '-126K'),
    (1024 ** 3, 0, '1024M'),
    (1024 ** 8, 0, '1024Z'),
])
def test_bytes2human(nbytes, ndigits, expected):
    assert bytes2human(nbytes, ndigits) == expected


# ---------------------------------------------------------------- html2text / HTMLTextExtractor

@pytest.mark.parametrize("html, expected", [
    ('<p>Hello</p>', 'Hello'),
    ('<a href="#">Test &amp;<em>(x)</em></a>', 'Test &(x)'),
    ('<p>&lt;b&gt;</p>', '<b>'),
    ('<p>&#65;&#x42;</p>', 'AB'),
    ('<p>&copy;</p>', '\u00a9'),
    ('', ''),
    ('<p>a</p><p>b</p>', 'ab'),
    ('<br/>', ''),
])
def test_html2text(html, expected):
    assert html2text(html) == expected


def test_html_text_extractor_initial_state():
    e = HTMLTextExtractor()
    assert e.strict is False
    assert e.convert_charrefs is True
    assert e.get_text() == ''


def test_html_text_extractor_charref_decimal_and_hex():
    e = HTMLTextExtractor()
    e.handle_charref('65')
    e.handle_charref('x42')
    e.handle_charref('X43')
    assert e.get_text() == 'ABC'


def test_html_text_extractor_entityref_known_and_unknown():
    e = HTMLTextExtractor()
    e.handle_entityref('amp')
    e.handle_entityref('nosuch')
    assert e.get_text() == '&&nosuch;'


def test_html_text_extractor_handle_data_accumulates():
    e = HTMLTextExtractor()
    e.handle_data('x')
    e.handle_data('y')
    assert e.get_text() == 'xy'


# ---------------------------------------------------------------- gzip

def test_gunzip_bytes_empty_gzip_constant():
    assert gunzip_bytes(_EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_non_empty_gzip_constant():
    assert gunzip_bytes(_NON_EMPTY_GZIP_BYTES).rstrip() == b'bytesahoy!'


def test_gzip_bytes_round_trip():
    data = b'hello world' * 50
    assert gunzip_bytes(gzip_bytes(data)) == data


def test_gzip_bytes_empty_round_trip():
    assert gunzip_bytes(gzip_bytes(b'')) == b''


def test_gzip_bytes_has_gzip_magic():
    assert gzip_bytes(b'a' * 10000)[:2] == b'\x1f\x8b'


def test_gzip_bytes_compresses_repetitive_data():
    assert len(gzip_bytes(b'a' * 10000)) < 10000


def test_gzip_bytes_level_sets_xfl_header_byte():
    assert gzip_bytes(b'x', level=9)[8:9] == b'\x02'
    assert gzip_bytes(b'x', level=1)[8:9] == b'\x04'


def test_gunzip_bytes_invalid_data_raises():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'definitely not gzip')


# ---------------------------------------------------------------- iter_splitlines

@pytest.mark.parametrize("text, expected", [
    ('\nhi\nbye\n', ['', 'hi', 'bye', '']),
    ('\r\nhi\rbye\r\n', ['', 'hi', 'bye', '']),
    ('', []),
    ('abc', ['abc']),
    ('a\nb', ['a', 'b']),
    ('a\n', ['a', '']),
    ('a\n\nb', ['a', '', 'b']),
    ('a\x0bb', ['a', 'b']),
    ('a\x0cb', ['a', 'b']),
    ('a\x85b', ['a', 'b']),
    # The source regex uses r'\x2028' / r'\x2029', which re reads as
    # '\x20' (space) followed by literal '28' / '29'. Real U+2028/U+2029
    # therefore do not split.
    ('a\u2028b', ['a\u2028b']),
    ('a\u2029b', ['a\u2029b']),
    ('a 28b', ['a', 'b']),
    ('a\r\nb', ['a', 'b']),
])
def test_iter_splitlines(text, expected):
    assert list(iter_splitlines(text)) == expected


def test_iter_splitlines_is_lazy_iterator():
    gen = iter_splitlines('a\nb')
    assert next(gen) == 'a'
    assert next(gen) == 'b'
    with pytest.raises(StopIteration):
        next(gen)


# ---------------------------------------------------------------- indent

def test_indent_basic():
    assert indent('hi\nbye', '  ') == '  hi\n  bye'


def test_indent_skips_empty_lines_by_default():
    assert indent('hi\n\nbye\n', '> ') == '> hi\n\n> bye\n'


def test_indent_whitespace_only_line_is_indented():
    assert indent('a\n  \nb', '>') == '>a\n>  \n>b'


def test_indent_empty_text():
    assert indent('', '  ') == ''


def test_indent_custom_newline():
    assert indent('a\nb', '-', newline='\r\n') == '-a\r\n-b'


def test_indent_custom_key():
    assert indent('a\nb', '#', key=lambda line: line != 'a') == 'a\n#b'


def test_indent_key_always_true_indents_empty_lines():
    assert indent('a\n', '  ', key=lambda line: True) == '  a\n  '


# ---------------------------------------------------------------- escape_shell_args / args2sh / args2cmd

def test_args2sh_doc_example():
    args = ['aa', '[bb]', "cc'cc", 'dd"dd']
    assert args2sh(args) == "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


@pytest.mark.parametrize("args, sep, expected", [
    ([], ' ', ''),
    ([''], ' ', "''"),
    (['simple'], ' ', 'simple'),
    (['a/b.c-d_e'], ' ', 'a/b.c-d_e'),
    (['has space'], ' ', "'has space'"),
    # args2sh accepts `sep` but always joins with ' ' (sep is ignored).
    (['a', 'b'], ',', 'a b'),
    (['$HOME'], ' ', "'$HOME'"),
    (['a"b'], ' ', "'a\"b'"),
    (['a\nb'], ' ', "'a\nb'"),
    (['a=b', 'c:d', 'e,f'], ' ', 'a=b c:d e,f'),
])
def test_args2sh(args, sep, expected):
    assert args2sh(args, sep=sep) == expected


def test_args2cmd_doc_example():
    assert args2cmd(['aa', '[bb]', "cc'cc", 'dd"dd']) == 'aa [bb] cc\'cc dd\\"dd'


@pytest.mark.parametrize("args, expected", [
    (['a b'], '"a b"'),
    (['a\tb'], '"a\tb"'),
    ([''], '""'),
    (['a', ''], 'a ""'),
    ([], ''),
    (['say "hi"'], '"say \\"hi\\""'),
    (['a\\b'], 'a\\b'),
    (['a\\'], 'a\\'),
    (['a b\\'], '"a b\\\\"'),
])
def test_args2cmd(args, expected):
    assert args2cmd(args) == expected


def test_args2cmd_backslash_before_quote_is_doubled_and_escaped():
    assert args2cmd(['a\\"b']) == 'a' + '\\' * 3 + '"b'


def test_args2cmd_ignores_sep_argument():
    # Regression: the sep parameter is accepted but never used.
    assert args2cmd(['a', 'b'], sep=',') == 'a b'


def test_escape_shell_args_sh_style():
    assert escape_shell_args(['a b', 'c'], style='sh') == "'a b' c"


def test_escape_shell_args_cmd_style():
    assert escape_shell_args(['a b', 'c'], style='cmd') == '"a b" c'


def test_escape_shell_args_sep_passed_to_sh():
    # args2sh ignores sep, so the separator is not applied.
    assert escape_shell_args(['a', 'b'], sep=',', style='sh') == 'a b'


def test_escape_shell_args_sep_ignored_by_cmd():
    assert escape_shell_args(['x', 'y'], sep='|', style='cmd') == 'x y'


def test_escape_shell_args_default_style_on_linux(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert escape_shell_args(['a b']) == "'a b'"


def test_escape_shell_args_default_style_on_windows(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'win32')
    assert escape_shell_args(['a b']) == '"a b"'


def test_escape_shell_args_empty_style_uses_platform(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert escape_shell_args(['a b'], style='') == "'a b'"


def test_escape_shell_args_unknown_style_raises():
    with pytest.raises(ValueError, match="style expected one of 'cmd' or 'sh', not 'zsh'"):
        escape_shell_args([], style='zsh')


# ---------------------------------------------------------------- parse_int_list

@pytest.mark.parametrize("range_string, expected", [
    ('1,3,5-8,10-11,15', [1, 3, 5, 6, 7, 8, 10, 11, 15]),
    ('', []),
    ('   ', []),
    ('8-5', [5, 6, 7, 8]),
    ('3-3', [3]),
    ('1,,2', [1, 2]),
    ('1,', [1]),
    ('5,1', [1, 5]),
    ('1,1', [1, 1]),
    (' 1 , 2 ', [1, 2]),
    ('1-2-3', [1, 2, 3]),
])
def test_parse_int_list(range_string, expected):
    assert parse_int_list(range_string) == expected


def test_parse_int_list_custom_delimiters():
    assert parse_int_list('1;3..4', delim=';', range_delim='..') == [1, 3, 4]


@pytest.mark.parametrize("range_string", ['a', '1-a', '-5'])
def test_parse_int_list_invalid_raises(range_string):
    with pytest.raises(ValueError):
        parse_int_list(range_string)


# ---------------------------------------------------------------- format_int_list

@pytest.mark.parametrize("int_list, expected", [
    ([1, 3, 5, 6, 7, 8, 10, 11, 15], '1,3,5-8,10-11,15'),
    ([], ''),
    ([5], '5'),
    ([1, 2], '1-2'),
    ([1, 2, 3], '1-3'),
    ([1, 1, 2], '1-2'),
    ([3, 1], '1,3'),
    ([1, 2, 4], '1-2,4'),
    ([2, 2, 2], '2'),
    ({1, 2}, '1-2'),
])
def test_format_int_list(int_list, expected):
    assert format_int_list(int_list) == expected


def test_format_int_list_delim_space():
    assert format_int_list([1, 3, 5], delim_space=True) == '1, 3, 5'


def test_format_int_list_custom_delimiters():
    assert format_int_list([1, 2, 4], delim=';', range_delim='..') == '1..2;4'


# ---------------------------------------------------------------- complement_int_list

@pytest.mark.parametrize("range_string, kwargs, expected", [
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
    ('', {'range_end': 5}, '0-4'),
    ('1-3', {}, '0'),
    ('0,1,2', {}, ''),
])
def test_complement_int_list(range_string, kwargs, expected):
    assert complement_int_list(range_string, **kwargs) == expected


def test_complement_int_list_custom_delimiters():
    assert complement_int_list('1;3', delim=';', range_delim='..', range_end=5) == '0;2;4'


# ---------------------------------------------------------------- int_ranges_from_int_list

@pytest.mark.parametrize("range_string, expected", [
    ('1,3,5-8,10-11,15', ((1, 1), (3, 3), (5, 8), (10, 11), (15, 15))),
    ('1', ((1, 1),)),
    ('', ()),
    ('5-3', ((3, 5),)),
    ('1,1,2', ((1, 2),)),
    ('1,2,4-6,8', ((1, 2), (4, 6), (8, 8))),
])
def test_int_ranges_from_int_list(range_string, expected):
    assert int_ranges_from_int_list(range_string) == expected


def test_int_ranges_from_int_list_custom_delimiters():
    assert int_ranges_from_int_list('1;3-4', delim=';') == ((1, 1), (3, 4))


# ---------------------------------------------------------------- MultiReplace / multi_replace

def test_multi_replace_dict_mapping():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_iterable_of_tuples():
    m = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_single_pass_does_not_chain():
    m = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_earlier_alternative_wins():
    assert MultiReplace([('a', 'Y'), ('ab', 'X')]).sub('ab') == 'Yb'


def test_multi_replace_longer_first_wins():
    assert MultiReplace([('ab', 'X'), ('a', 'Y')]).sub('ab') == 'X'


def test_multi_replace_compiled_pattern_key():
    m = MultiReplace([(re.compile(r'\d+'), 'N')])
    assert m.sub('a1b22') == 'aNbN'


def test_multi_replace_regex_option_treats_string_as_pattern():
    m = MultiReplace([(r'\d+', 'N')], regex=True)
    assert m.sub('a1b22') == 'aNbN'


def test_multi_replace_default_escapes_string_keys():
    m = MultiReplace([(r'\d+', 'N')])
    assert m.sub(r'a\d+b1') == 'aNb1'


def test_multi_replace_flags_option():
    m = MultiReplace([('HELLO', 'hi')], flags=re.IGNORECASE)
    assert m.sub('Hello hello') == 'hi hi'


def test_multi_replace_no_match_returns_text():
    assert MultiReplace({'x': 'y'}).sub('abc') == 'abc'


def test_multi_replace_unknown_kwargs_are_ignored():
    assert MultiReplace({'a': 'b'}, bogus=1).sub('a') == 'b'


def test_multi_replace_combined_pattern_and_group_map():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat'})
    assert m.combined_pattern.pattern == '(?P<group0>foo)|(?P<group1>cat)'
    assert m.group_map == {'group0': 'zoo', 'group1': 'hat'}


def test_multi_replace_get_value_returns_replacement():
    m = MultiReplace({'foo': 'zoo'})
    match = m.combined_pattern.search('xfoo')
    assert m._get_value(match) == 'zoo'


def test_multi_replace_empty_mapping_raises_index_error():
    with pytest.raises(IndexError):
        MultiReplace({}).sub('abc')


def test_multi_replace_empty_key_raises_index_error():
    # An empty match yields an empty group, which _get_value cannot locate.
    with pytest.raises(IndexError):
        MultiReplace({'': 'x'}).sub('abc')


def test_multi_replace_non_string_non_pattern_key_raises():
    with pytest.raises(AttributeError):
        MultiReplace([(1, 'x')])


def test_multi_replace_function_shortcut():
    assert multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    ) == 'The zoo bar hat ate a kraken'


def test_multi_replace_function_passes_kwargs():
    assert multi_replace('a1b22', [(r'\d+', 'N')], regex=True) == 'aNbN'


# ---------------------------------------------------------------- unwrap_text

def test_unwrap_text_doc_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_empty_string():
    assert unwrap_text('') == ''
    assert unwrap_text('', ending=None) == []


def test_unwrap_text_blank_lines_produce_empty_paragraphs():
    assert unwrap_text('a\nb\n\n\nc', ending=None) == ['a b', '', 'c']


def test_unwrap_text_default_ending_between_paragraphs():
    assert unwrap_text('a\nb\n\n\nc') == 'a b\n\n\n\nc'


def test_unwrap_text_custom_ending():
    assert unwrap_text('x\n\ny', ending=' | ') == 'x | y'


def test_unwrap_text_whitespace_only_line_breaks_paragraph():
    assert unwrap_text('a\n   \nb', ending=None) == ['a', 'b']


def test_unwrap_text_single_paragraph():
    assert unwrap_text('one\ntwo\nthree') == 'one two three'


# ---------------------------------------------------------------- removeprefix

@pytest.mark.parametrize("text, prefix, expected", [
    ('foobar', 'foo', 'bar'),
    ('foobar', 'baz', 'foobar'),
    ('foo', '', 'foo'),
    ('', 'x', ''),
    ('foo', 'foo', ''),
    ('foo', 'foobar', 'foo'),
    ('foofoo', 'foo', 'foo'),
])
def test_removeprefix(text, prefix, expected):
    assert removeprefix(text, prefix) == expected


def test_removeprefix_non_string_prefix_raises():
    with pytest.raises(TypeError):
        removeprefix('foo', None)


# ---------------------------------------------------------------- split/punct helpers used elsewhere

def test_unit_len_with_zero_count_non_default_noun():
    assert unit_len([], 'Man') == 'No Men'

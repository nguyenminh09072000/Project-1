import sys
import uuid
import zlib

import pytest

import boltons.strutils as strutils


# ---------------------------------------------------------------------------
# camel2under / under2camel
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("given, expected", [
    ("BasicParseTest", "basic_parse_test"),
    ("", ""),
    ("lowercase", "lowercase"),
    ("already_snake", "already_snake"),
    ("ABC", "abc"),
    ("HTTPServer", "http_server"),
    ("getHTTPResponse", "get_http_response"),
    ("Version2Thing", "version2_thing"),
    ("abc1DEF", "abc1_def"),
])
def test_camel2under_cases(given, expected):
    assert strutils.camel2under(given) == expected


@pytest.mark.parametrize("given, expected", [
    ("complex_tokenizer", "ComplexTokenizer"),
    ("", "_"),
    ("a__b", "A_B"),
    ("already", "Already"),
    ("ABC_def", "AbcDef"),
    ("_leading", "_Leading"),
    ("trailing_", "Trailing_"),
    ("__", "___"),
    ("x", "X"),
])
def test_under2camel_cases(given, expected):
    assert strutils.under2camel(given) == expected


# ---------------------------------------------------------------------------
# split_punct_ws / slugify
# ---------------------------------------------------------------------------

def test_split_punct_ws_doc_example():
    assert strutils.split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


def test_split_punct_ws_empty_string_returns_empty_list():
    assert strutils.split_punct_ws('') == []


def test_split_punct_ws_only_punctuation_returns_empty_list():
    assert strutils.split_punct_ws('...') == []


def test_split_punct_ws_collapses_runs_of_separators():
    assert strutils.split_punct_ws('a--b,,c') == ['a', 'b', 'c']


def test_slugify_doc_example_default():
    assert strutils.slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_simple_punctuation():
    assert strutils.slugify('Hello, World!') == 'hello_world'


def test_slugify_lower_false_keeps_case():
    assert strutils.slugify('Hello World', lower=False) == 'Hello_World'


def test_slugify_custom_delim():
    assert strutils.slugify('a b c', delim='-') == 'a-b-c'


def test_slugify_empty_string_returns_empty_string():
    assert strutils.slugify('') == ''


def test_slugify_only_punctuation_returns_delim():
    assert strutils.slugify('!!!') == '_'


def test_slugify_only_whitespace_returns_delim():
    assert strutils.slugify('   ') == '_'


def test_slugify_only_punctuation_custom_delim():
    assert strutils.slugify('!!!', delim='-') == '-'


def test_slugify_unicode_kept_when_not_ascii():
    assert strutils.slugify('\u00dcn\u00ef') == '\u00fcn\u00ef'


def test_slugify_ascii_flag_returns_bytes_doc_example():
    assert strutils.slugify("Kurt G\u00f6del's pretty cool.", ascii=True) == b'kurt_goedel_s_pretty_cool'


def test_slugify_ascii_flag_on_ascii_input_returns_bytes():
    assert strutils.slugify('Abc', ascii=True) == b'abc'


def test_slugify_ascii_flag_empty_input_returns_empty_bytes():
    assert strutils.slugify('', ascii=True) == b''


def test_slugify_ascii_flag_without_lower_keeps_case():
    assert strutils.slugify('\u00c9a', ascii=True, lower=False) == b'Ea'


# ---------------------------------------------------------------------------
# unit_len / cardinalize / pluralize / singularize / _match_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seq, noun, expected", [
    (range(10), 'number', '10 numbers'),
    ('aeiou', 'vowel', '5 vowels'),
    ([], 'worry', 'No worries'),
    ([1], 'item', '1 item'),
    (['a', 'b'], 'file', '2 files'),
    ('', 'thing', 'No things'),
])
def test_unit_len_cases(seq, noun, expected):
    assert strutils.unit_len(seq, noun) == expected


def test_unit_len_default_noun_empty():
    assert strutils.unit_len([]) == 'No items'


def test_unit_len_default_noun_single():
    assert strutils.unit_len([0]) == '1 item'


@pytest.mark.parametrize("number, ext_only, expected", [
    (1, False, '1st'),
    (2, False, '2nd'),
    (3, False, '3rd'),
    (4, False, '4th'),
    (0, False, '0th'),
    (10, False, '10th'),
    (11, False, '11st'),
    (12, False, '12nd'),
    (13, False, '13rd'),
    (21, False, '21st'),
    (101, False, '101th'),
    (111, False, '111th'),
    (112, False, '112nd'),
    (123, False, '123rd'),
    (1001, False, '1001st'),
    (1515, False, '1515th'),
    (3694839230, False, '3694839230th'),
    (-1, False, '-1st'),
    ('4', False, '4th'),
    ('hi', False, 'hi'),
    ('', False, ''),
    (None, False, 'None'),
    (1, True, 'st'),
    (2, True, 'nd'),
    (11, True, 'st'),
    (1515, True, 'th'),
    ('hi', True, ''),
])
def test_ordinalize_cases(number, ext_only, expected):
    assert strutils.ordinalize(number, ext_only=ext_only) == expected


@pytest.mark.parametrize("unit, count, expected", [
    ('item', 1, 'item'),
    ('item', 0, 'items'),
    ('item', 2, 'items'),
    ('vowel', 5, 'vowels'),
    ('Wish', 3, 'Wishes'),
    ('worry', 0, 'worries'),
    ('Child', 2, 'Children'),
])
def test_cardinalize_cases(unit, count, expected):
    assert strutils.cardinalize(unit, count) == expected


@pytest.mark.parametrize("word, expected", [
    ('friend', 'friends'),
    ('Friend', 'Friends'),
    ('FRIEND', 'FRIENDS'),
    ('enemy', 'enemies'),
    ('Enemy', 'Enemies'),
    ('city', 'cities'),
    ('day', 'days'),
    ('boy', 'boys'),
    ('y', 'ys'),
    ('dish', 'dishes'),
    ('wish', 'wishes'),
    ('Wish', 'Wishes'),
    ('church', 'churchs'),
    ('kiss', 'kisss'),
    ('child', 'children'),
    ('Child', 'Children'),
    ('CHILD', 'CHILDREN'),
    ('foot', 'feet'),
    ('mouse', 'mice'),
    ('person', 'people'),
    ('ox', 'oxen'),
    ('Ox', 'Oxen'),
    ('cactus', 'cacti'),
    ('formula', 'formulas'),
    ('hero', 'heroes'),
    ('die', 'dice'),
    ('sheep', 'sheep'),
    ('Sheep', 'Sheep'),
    ('people', 'people'),
    ('oxen', 'oxen'),
    ('data', 'data'),
    ('', ''),
    ('   ', '   '),
    ('mIxEd', 'mixeds'),
    ('  Friend  ', 'Friends'),
])
def test_pluralize_cases(word, expected):
    assert strutils.pluralize(word) == expected


@pytest.mark.parametrize("word, expected", [
    ('chances', 'chance'),
    ('Activities', 'Activity'),
    ('Glasses', 'Glass'),
    ('FEET', 'FOOT'),
    ('feet', 'foot'),
    ('Feet', 'Foot'),
    ('children', 'child'),
    ('Children', 'Child'),
    ('CHILDREN', 'CHILD'),
    ('mice', 'mouse'),
    ('oxen', 'ox'),
    ('ox', 'ox'),
    ('teeth', 'tooth'),
    ('people', 'person'),
    ('data', 'datum'),
    ('formulae', 'formulae'),
    ('formulas', 'formula'),
    ('cat', 'cat'),
    ('Cats', 'Cat'),
    ('CATS', 'CAT'),
    ('dogs', 'dog'),
    ('buses', 'bus'),
    ('oranges', 'orange'),
    ('Ladies', 'Lady'),
    ('stories', 'story'),
    ('as', 'a'),
    ('is', 'i'),
    ('sheep', 'sheep'),
    ('Sheep', 'Sheep'),
    ('means', 'means'),
    ('die', 'die'),
    ('dice', 'die'),
    ('', ''),
    ('   ', '   '),
    ('  Cats  ', 'Cat'),
])
def test_singularize_cases(word, expected):
    assert strutils.singularize(word) == expected


@pytest.mark.parametrize("master, disciple, expected", [
    ('abc', 'XYZ', 'xyz'),
    ('ABC', 'xyz', 'XYZ'),
    ('Abc', 'xyz', 'Xyz'),
    ('aBc', 'xyz', 'xyz'),
    ('   ', 'xyz', 'xyz'),
    ('', 'xyz', 'xyz'),
    ('123', 'ABC', 'abc'),
    ('Hello World', 'foo bar', 'Foo Bar'),
])
def test_match_case_cases(master, disciple, expected):
    assert strutils._match_case(master, disciple) == expected


# ---------------------------------------------------------------------------
# asciify / is_ascii / DeaccenterDict
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ('Beyonc\u00e9', b'Beyonce'),
    ('abc', b'abc'),
    ('', b''),
    ('\u00c6ther', b'AEther'),
    ('\u00df', b'ss'),
    ('\u2019\u201c\u201d', b'\'""'),
    ('\ufb01', b'fi'),
    ('\u0101', b'a'),
    ('\u1e26a', b'a'),
    ('Kurt G\u00f6del', b'Kurt Goedel'),
])
def test_asciify_cases(text, expected):
    assert strutils.asciify(text) == expected


def test_asciify_returns_bytes_type():
    assert isinstance(strutils.asciify('Beyonc\u00e9'), bytes)


def test_asciify_unmappable_char_replaced_by_question_mark():
    assert strutils.asciify('\u4e2d') == b'?'


def test_asciify_unmappable_char_ignored_when_ignore_true():
    assert strutils.asciify('\u4e2d', ignore=True) == b''


def test_asciify_mixed_with_ignore_false():
    assert strutils.asciify('a\u00e9\u4e2d') == b'ae?'


def test_asciify_mixed_with_ignore_true():
    assert strutils.asciify('a\u00e9\u4e2d', ignore=True) == b'ae'


def test_asciify_bytes_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        strutils.asciify(b'abc')


@pytest.mark.parametrize("text, expected", [
    ('Beyonce', True),
    ('Beyonc\u00e9', False),
    ('', True),
    ('\x00', True),
    (b'abc', True),
    (b'', True),
    (b'\xff', False),
    (b'\x80abc', False),
    ('\u4e2d', False),
])
def test_is_ascii_cases(text, expected):
    assert strutils.is_ascii(text) is expected


@pytest.mark.parametrize("bad", [123, None, bytearray(b'a'), ['a']])
def test_is_ascii_non_text_raises_value_error(bad):
    with pytest.raises(ValueError, match='expected text or bytes'):
        strutils.is_ascii(bad)


def test_deaccenter_dict_maps_base_entry():
    assert strutils.DEACCENT_MAP[0xe9] == 'e'


def test_deaccenter_dict_missing_decomposable_char():
    d = strutils.DeaccenterDict()
    assert d[0x101] == 0x61


def test_deaccenter_dict_caches_missing_lookup():
    d = strutils.DeaccenterDict()
    d[0x101]
    assert 0x101 in d
    assert d[0x101] == 0x61


def test_deaccenter_dict_diaeresis_combining_returns_none():
    d = strutils.DeaccenterDict()
    assert d[0x1e26] is None


def test_deaccenter_dict_undecomposable_returns_key():
    d = strutils.DeaccenterDict()
    assert d[ord('a')] == ord('a')


def test_deaccenter_dict_explicit_entry_is_returned():
    d = strutils.DeaccenterDict({0xe9: 'E'})
    assert d[0xe9] == 'E'


# ---------------------------------------------------------------------------
# strip_ansi
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ('\x1b[0m\x1b[1;36mart\x1b[46;34m', 'art'),
    ('plain', 'plain'),
    ('', ''),
    ('\x1b[31mred\x1b[0m', 'red'),
    ('a\x1bMb', 'ab'),
    ('\x1bc', '\x1bc'),
    ('a\x1b[?25lb', 'ab'),
    ('a\x1b', 'a\x1b'),
    ('\x1b[', '\x1b['),
    ('\x1b]0;title\x07', '0;title\x07'),
    ('\x1b@x', 'x'),
    ('\x1b[ q', ''),
])
def test_strip_ansi_str_cases(text, expected):
    result = strutils.strip_ansi(text)
    assert result == expected
    assert type(result) is str


def test_strip_ansi_bytes_returns_bytes():
    result = strutils.strip_ansi(b'\x1b[31mred\x1b[0m')
    assert result == b'red'
    assert type(result) is bytes


def test_strip_ansi_bytes_without_escapes():
    assert strutils.strip_ansi(b'plain') == b'plain'


def test_strip_ansi_bytearray_returns_bytearray():
    result = strutils.strip_ansi(bytearray(b'\x1b[1mx'))
    assert result == bytearray(b'x')
    assert type(result) is bytearray


# ---------------------------------------------------------------------------
# bytes2human
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("nbytes, ndigits, expected", [
    (0, 0, '0B'),
    (0, 2, '0.00B'),
    (1, 0, '1B'),
    (1023, 0, '1023B'),
    (1024, 0, '1024B'),
    (1025, 0, '1K'),
    (2048, 0, '2K'),
    (1536, 1, '1.5K'),
    (1500, 2, '1.46K'),
    (128991, 0, '126K'),
    (100001221, 0, '95M'),
    (1024 ** 2, 0, '1024K'),
    (1024 ** 2 + 1, 0, '1M'),
    (5 * 1024 ** 2, 1, '5.0M'),
    (-2048, 0, '-2K'),
    (-1, 0, '-1B'),
    (1024 ** 9, 0, '1048576Z'),
])
def test_bytes2human_cases(nbytes, ndigits, expected):
    assert strutils.bytes2human(nbytes, ndigits) == expected


# ---------------------------------------------------------------------------
# html2text / HTMLTextExtractor
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("html, expected", [
    ('<p>Hello <b>world</b></p>', 'Hello world'),
    ('plain', 'plain'),
    ('', ''),
    ('a &amp; b', 'a & b'),
    ('&lt;b&gt;', '<b>'),
    ('&#65;&#x42;', 'AB'),
    ('&nbsp;', '\xa0'),
    ('<br/>', ''),
    ('<p>a</p><p>b</p>', 'ab'),
    ('<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>',
     'Test &(\u0394\u03b7\u03bc\u03ce)'),
])
def test_html2text_cases(html, expected):
    assert strutils.html2text(html) == expected


def test_html_text_extractor_handle_charref_decimal():
    h = strutils.HTMLTextExtractor()
    h.handle_charref('65')
    assert h.get_text() == 'A'


def test_html_text_extractor_handle_charref_hex_lower():
    h = strutils.HTMLTextExtractor()
    h.handle_charref('x41')
    assert h.get_text() == 'A'


def test_html_text_extractor_handle_charref_hex_upper():
    h = strutils.HTMLTextExtractor()
    h.handle_charref('X41')
    assert h.get_text() == 'A'


def test_html_text_extractor_handle_charref_invalid_raises():
    h = strutils.HTMLTextExtractor()
    with pytest.raises(ValueError):
        h.handle_charref('xZZ')


def test_html_text_extractor_handle_entityref_known():
    h = strutils.HTMLTextExtractor()
    h.handle_entityref('amp')
    assert h.get_text() == '&'


def test_html_text_extractor_handle_entityref_nbsp():
    h = strutils.HTMLTextExtractor()
    h.handle_entityref('nbsp')
    assert h.get_text() == '\xa0'


def test_html_text_extractor_handle_entityref_unknown_kept_literal():
    h = strutils.HTMLTextExtractor()
    h.handle_entityref('bogus')
    assert h.get_text() == '&bogus;'


def test_html_text_extractor_handle_data_accumulates():
    h = strutils.HTMLTextExtractor()
    h.handle_data('one')
    h.handle_data('two')
    assert h.get_text() == 'onetwo'


def test_html_text_extractor_empty_get_text():
    assert strutils.HTMLTextExtractor().get_text() == ''


# ---------------------------------------------------------------------------
# gzip_bytes / gunzip_bytes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("data", [b'', b'hello', b'x' * 5000])
@pytest.mark.parametrize("level", [1, 6, 9])
def test_gzip_roundtrip(data, level):
    assert strutils.gunzip_bytes(strutils.gzip_bytes(data, level=level)) == data


def test_gzip_bytes_output_has_gzip_magic():
    out = strutils.gzip_bytes(b'x')
    assert out[:2] == b'\x1f\x8b'
    assert out[2] == 8


def test_gzip_bytes_repetitive_input_length_doc_example():
    assert len(strutils.gzip_bytes(b'a' * 10000)) == 46


def test_gunzip_bytes_empty_fixture():
    assert strutils.gunzip_bytes(strutils._EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_nonempty_fixture():
    assert strutils.gunzip_bytes(strutils._NON_EMPTY_GZIP_BYTES).rstrip() == b'bytesahoy!'


def test_gunzip_bytes_invalid_data_raises_zlib_error():
    with pytest.raises(zlib.error):
        strutils.gunzip_bytes(b'not gzip data')


def test_gzip_bytes_rejects_str_input():
    with pytest.raises(TypeError):
        strutils.gzip_bytes('abc')


# ---------------------------------------------------------------------------
# iter_splitlines / indent
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ('\nhi\nbye\n', ['', 'hi', 'bye', '']),
    ('\r\nhi\rbye\r\n', ['', 'hi', 'bye', '']),
    ('', []),
    ('abc', ['abc']),
    ('a\n', ['a', '']),
    ('\n', ['', '']),
    ('\n\n', ['', '', '']),
    ('a\r\nb', ['a', 'b']),
    ('a\nb', ['a', 'b']),
    ('a\rb', ['a', 'b']),
    ('a\x0bb', ['a', 'b']),
    ('a\fb', ['a', 'b']),
    ('a\x85b', ['a', 'b']),
    ('a\u2028b', ['a', 'b']),
    ('a\u2029b', ['a', 'b']),
    ('a\n\nb', ['a', '', 'b']),
    ('a\r\n', ['a', '']),
])
def test_iter_splitlines_cases(text, expected):
    assert list(strutils.iter_splitlines(text)) == expected


def test_iter_splitlines_is_lazy_iterator():
    it = strutils.iter_splitlines('a\nb')
    assert iter(it) is it
    assert next(it) == 'a'
    assert next(it) == 'b'
    with pytest.raises(StopIteration):
        next(it)


@pytest.mark.parametrize("text, margin, kwargs, expected", [
    ('a\nb', '  ', {}, '  a\n  b'),
    ('a\n\nb', '> ', {}, '> a\n\n> b'),
    ('a\nb', '-', {'newline': '|'}, '-a|-b'),
    ('', '  ', {}, ''),
    ('a\n', '  ', {}, '  a\n'),
    ('   ', '#', {}, '#   '),
    ('x\ny', '>', {'key': lambda s: s.startswith('x')}, '>x\ny'),
    ('a\nb', '>', {'key': lambda _: False}, 'a\nb'),
])
def test_indent_cases(text, margin, kwargs, expected):
    assert strutils.indent(text, margin, **kwargs) == expected


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

V4 = 'e682ccca-5a4c-4ef2-9711-73f9ad1e15ea'
V1 = '0221f0d9-d4b9-11e5-a478-10ddb1c2feb9'


def test_is_uuid_v4_string_default_version():
    assert strutils.is_uuid(V4) is True


def test_is_uuid_v1_string_fails_default_version():
    assert strutils.is_uuid(V1) is False


def test_is_uuid_v1_string_with_version_1():
    assert strutils.is_uuid(V1, version=1) is True


def test_is_uuid_version_as_string():
    assert strutils.is_uuid(V1, version='1') is True


def test_is_uuid_version_zero_skips_check():
    assert strutils.is_uuid(V1, version=0) is True


def test_is_uuid_version_none_skips_check():
    assert strutils.is_uuid(V1, version=None) is True


def test_is_uuid_uppercase_string():
    assert strutils.is_uuid(V4.upper()) is True


def test_is_uuid_braces_form():
    assert strutils.is_uuid('{' + V4 + '}') is True


def test_is_uuid_urn_form():
    assert strutils.is_uuid('urn:uuid:' + V4) is True


def test_is_uuid_uuid_object_v4():
    assert strutils.is_uuid(uuid.uuid4()) is True


def test_is_uuid_uuid1_object_fails_default_version():
    assert strutils.is_uuid(uuid.uuid1()) is False


def test_is_uuid_uuid1_object_with_version_1():
    assert strutils.is_uuid(uuid.uuid1(), version=1) is True


@pytest.mark.parametrize("bad", [
    'not-a-uuid',
    '',
    'e682ccca5a4c4ef29711',
    None,
    123,
    object(),
    V4.encode(),
])
def test_is_uuid_invalid_inputs_return_false(bad):
    assert strutils.is_uuid(bad) is False


# ---------------------------------------------------------------------------
# escape_shell_args / args2sh / args2cmd
# ---------------------------------------------------------------------------

def test_escape_shell_args_explicit_sh_style():
    assert strutils.escape_shell_args(['a', 'b c'], style='sh') == "a 'b c'"


def test_escape_shell_args_explicit_cmd_style():
    assert strutils.escape_shell_args(['a', 'b c'], style='cmd') == 'a "b c"'


def test_escape_shell_args_default_on_posix_uses_sh(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert strutils.escape_shell_args(['a b']) == "'a b'"


def test_escape_shell_args_default_on_windows_uses_cmd(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'win32')
    assert strutils.escape_shell_args(['a b']) == '"a b"'


def test_escape_shell_args_custom_sep():
    assert strutils.escape_shell_args(['a', 'b'], sep=',', style='sh') == 'a,b'


def test_escape_shell_args_empty_list():
    assert strutils.escape_shell_args([], style='sh') == ''


@pytest.mark.parametrize("style", ['bogus', 'SH'])
def test_escape_shell_args_invalid_style_raises(style):
    with pytest.raises(ValueError, match='style expected one of'):
        strutils.escape_shell_args(['a'], style=style)


def test_args2sh_doc_example():
    assert strutils.args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == \
        "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


@pytest.mark.parametrize("args, expected", [
    ([], ''),
    ([''], "''"),
    (['a'], 'a'),
    (['a b'], "'a b'"),
    (["it's"], "'it'\"'\"'s'"),
    (['$HOME'], "'$HOME'"),
    (['a\nb'], "'a\nb'"),
    (['safe-Arg_1.2/x@y%+=:,'], 'safe-Arg_1.2/x@y%+=:,'),
    (['a', ''], "a ''"),
    (('a', 'b'), 'a b'),
])
def test_args2sh_cases(args, expected):
    assert strutils.args2sh(args) == expected


def test_args2sh_custom_sep():
    assert strutils.args2sh(['a', 'b c'], sep=',') == "a,'b c'"


def test_args2sh_single_arg_ignores_sep():
    assert strutils.args2sh(['a'], sep='|') == 'a'


def test_args2cmd_doc_example():
    assert strutils.args2cmd(['aa', '[bb]', "cc'cc", 'dd"dd']) == \
        'aa [bb] cc\'cc dd\\"dd'


@pytest.mark.parametrize("args, expected", [
    ([], ''),
    (['a'], 'a'),
    (['a b'], '"a b"'),
    (['a\tb'], '"a\tb"'),
    ([''], '""'),
    (['a', ''], 'a ""'),
    (['a"b'], r'a\"b'),
    (['a\\'], 'a\\'),
    (['a\\"b'], r'a\\\"b'),
    (['a b\\'], r'"a b\\"'),
    (['a b', 'c'], '"a b" c'),
    (['a"b c'], r'"a\"b c"'),
])
def test_args2cmd_cases(args, expected):
    assert strutils.args2cmd(args) == expected


def test_args2cmd_ignores_sep_parameter():
    assert strutils.args2cmd(['a', 'b'], sep=',') == 'a b'


# ---------------------------------------------------------------------------
# parse_int_list / format_int_list / complement_int_list / int_ranges_from_int_list
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ('1,3,5-8,10-11,15', [1, 3, 5, 6, 7, 8, 10, 11, 15]),
    ('', []),
    ('   ', []),
    ('5-3', [3, 4, 5]),
    ('1-3,2', [1, 2, 2, 3]),
    ('1,,2', [1, 2]),
    (' 1 , 2 ', [1, 2]),
    ('3-3', [3]),
    ('007', [7]),
    ('1 - 3', [1, 2, 3]),
])
def test_parse_int_list_cases(text, expected):
    assert strutils.parse_int_list(text) == expected


def test_parse_int_list_custom_delim():
    assert strutils.parse_int_list('1;2-4', delim=';') == [1, 2, 3, 4]


def test_parse_int_list_custom_range_delim():
    assert strutils.parse_int_list('1:3', range_delim=':') == [1, 2, 3]


@pytest.mark.parametrize("text", ['abc', 'a-3', '-3', '2-', '1,x'])
def test_parse_int_list_invalid_raises_value_error(text):
    with pytest.raises(ValueError):
        strutils.parse_int_list(text)


@pytest.mark.parametrize("int_list, kwargs, expected", [
    ([], {}, ''),
    ([7], {}, '7'),
    ([1, 2, 3], {}, '1-3'),
    ([3, 1, 2], {}, '1-3'),
    ({3, 1, 2}, {}, '1-3'),
    ([1, 2, 4], {}, '1-2,4'),
    ([1, 3], {}, '1-3'),
    ([1, 3, 5], {}, '1-3,5'),
    ([1, 3, 4], {}, '1-4'),
    ([1, 3, 5, 7], {}, '1-3,5-7'),
    ([1, 2, 3, 5, 6, 7], {}, '1-3,5-7'),
    ([1, 3, 5, 6, 7, 8, 10, 11, 15], {}, '1-3,5-8,10-11,15'),
    ([1, 2, 4, 5, 6, 8], {}, '1-2,4-6,8'),
    ([1, 1, 2, 2, 3], {}, '1-3'),
    ([5, 5], {}, '5-5'),
    ([1, 2, 4], {'delim_space': True}, '1-2, 4'),
    ([1, 2, 4], {'delim': ';'}, '1-2;4'),
    ([1, 2, 3], {'range_delim': '..'}, '1..3'),
    ([1, 2, 4], {'delim': ';', 'delim_space': True}, '1-2; 4'),
])
def test_format_int_list_cases(int_list, kwargs, expected):
    assert strutils.format_int_list(int_list, **kwargs) == expected


@pytest.mark.parametrize("args, kwargs", [
    (('1,3,5-8,10-11,15',), {}),
    (('1,3,5-8',), {'range_start': 1, 'range_end': 1}),
    (('',), {}),
    (('1,3',), {'range_end': 0}),
])
def test_complement_int_list_raises_type_error_on_set_addition(args, kwargs):
    # The final expression `set - set + set` is evaluated with `+` on sets,
    # which raises TypeError for every input that reaches it.
    with pytest.raises(TypeError, match='unsupported operand'):
        strutils.complement_int_list(*args, **kwargs)


def test_complement_int_list_invalid_range_string_raises_value_error():
    with pytest.raises(ValueError):
        strutils.complement_int_list('x')


@pytest.mark.parametrize("text, expected", [
    ('1,3,5-8,10-11,15', ((1, 3), (5, 8), (10, 11), (15, 15))),
    ('1', ((1, 1),)),
    ('', ()),
    ('1-3', ((1, 3),)),
    ('1,3', ((1, 3),)),
    ('5', ((5, 5),)),
    ('1,2,4-6,8', ((1, 2), (4, 6), (8, 8))),
    ('3,1', ((1, 3),)),
    ('1,1,2', ((1, 2),)),
])
def test_int_ranges_from_int_list_cases(text, expected):
    assert strutils.int_ranges_from_int_list(text) == expected


def test_int_ranges_from_int_list_returns_tuple():
    assert isinstance(strutils.int_ranges_from_int_list('1'), tuple)


def test_int_ranges_from_int_list_custom_delim():
    assert strutils.int_ranges_from_int_list('1;2;4', delim=';') == ((1, 2), (4, 4))


def test_int_ranges_from_int_list_custom_range_delim():
    assert strutils.int_ranges_from_int_list('1:3', range_delim=':') == ((1, 3),)


def test_int_ranges_from_int_list_invalid_raises_value_error():
    with pytest.raises(ValueError):
        strutils.int_ranges_from_int_list('x')


# ---------------------------------------------------------------------------
# MultiReplace / multi_replace
# ---------------------------------------------------------------------------

def test_multireplace_dict_doc_example():
    m = strutils.MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multireplace_iterable_doc_example():
    m = strutils.MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multireplace_group_map_names():
    m = strutils.MultiReplace([('a', '1'), ('b', '2')])
    assert m.group_map == {'group0': '1', 'group1': '2'}


def test_multireplace_sequential_order_no_rescan():
    m = strutils.MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multireplace_leftmost_alternative_wins():
    m = strutils.MultiReplace([('a', '1'), ('ab', '2')])
    assert m.sub('ab') == '1b'


def test_multireplace_literal_by_default():
    m = strutils.MultiReplace([(r'\d+', 'N')])
    assert m.sub('a12') == 'a12'


def test_multireplace_regex_true_treats_keys_as_patterns():
    m = strutils.MultiReplace([(r'\d+', 'N')], regex=True)
    assert m.sub('a12b3') == 'aNbN'


def test_multireplace_compiled_pattern_key():
    m = strutils.MultiReplace([(re.compile(r'\d+'), 'N')])
    assert m.sub('a12b3') == 'aNbN'


def test_multireplace_flags_ignorecase():
    import re as _re
    m = strutils.MultiReplace([('ABC', 'x')], flags=_re.IGNORECASE)
    assert m.sub('abc ABC') == 'x x'


def test_multireplace_replacement_is_literal_not_backreference():
    m = strutils.MultiReplace([('a', '\\1')])
    assert m.sub('a') == '\\1'


def test_multireplace_empty_text_returns_empty():
    assert strutils.MultiReplace({'a': 'b'}).sub('') == ''


def test_multireplace_empty_map_raises_index_error_on_sub():
    m = strutils.MultiReplace([])
    assert m.group_map == {}
    with pytest.raises(IndexError):
        m.sub('abc')


def test_multireplace_empty_key_match_raises_index_error():
    m = strutils.MultiReplace({'': 'x'})
    with pytest.raises(IndexError):
        m.sub('ab')


def test_multireplace_get_value_returns_mapped_replacement():
    m = strutils.MultiReplace([('a', 'X'), ('b', 'Y')])
    match = m.combined_pattern.search('zb')
    assert m._get_value(match) == 'Y'


def test_multi_replace_function_doc_example():
    assert strutils.multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    ) == 'The zoo bar hat ate a kraken'


def test_multi_replace_escapes_by_default():
    assert strutils.multi_replace('a.b', [('.', '!')]) == 'a!b'


def test_multi_replace_regex_kwarg_passed_through():
    assert strutils.multi_replace('a.b', [('.', '!')], regex=True) == '!!!'


# ---------------------------------------------------------------------------
# unwrap_text
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, ending, expected", [
    ("Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph.", '\n\n',
     'Short lines wrapped small.\n\nAnother paragraph.'),
    ('', '\n\n', ''),
    ('a\nb\n\nc', '\n', 'a b\nc'),
    ('a\n\n\nb', '\n\n', 'a\n\n\n\nb'),
    ('a\n   \nb', '\n\n', 'a\n\nb'),
    ('x y', '\n\n', 'x y'),
    ('a\n\n', '\n\n', 'a'),
    ('\na', '\n\n', '\n\na'),
    ('a\r\nb', '\n\n', 'a b'),
])
def test_unwrap_text_cases(text, ending, expected):
    assert strutils.unwrap_text(text, ending=ending) == expected


def test_unwrap_text_default_ending_is_double_newline():
    assert strutils.unwrap_text('a\nb\n\nc') == 'a b\n\nc'


def test_unwrap_text_ending_none_returns_list():
    assert strutils.unwrap_text('a\nb\n\nc', ending=None) == ['a b', 'c']


def test_unwrap_text_ending_none_empty_paragraphs_kept():
    assert strutils.unwrap_text('a\n\n\nb', ending=None) == ['a', '', 'b']


# ---------------------------------------------------------------------------
# removeprefix
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, prefix, expected", [
    ('foobar', 'foo', 'bar'),
    ('foobar', 'baz', 'foobar'),
    ('', 'a', ''),
    ('abc', '', 'abc'),
    ('abc', 'abc', ''),
    ('ab', 'abc', 'ab'),
    ('\u00fcn\u00efcode', '\u00fc', 'n\u00efcode'),
    ('aaa', 'a', 'aa'),
    ('foo', 'FOO', 'foo'),
])
def test_removeprefix_cases(text, prefix, expected):
    assert strutils.removeprefix(text, prefix) == expected


def test_removeprefix_bytes():
    assert strutils.removeprefix(b'abc', b'a') == b'bc'


def test_removeprefix_type_mismatch_raises_type_error():
    with pytest.raises(TypeError):
        strutils.removeprefix('abc', b'a')


# ---------------------------------------------------------------------------
# a10n
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("word, expected", [
    ('abbreviation', 'a10n'),
    ('internationalization', 'i18n'),
    ('abc', 'a1c'),
    ('abcd', 'a2d'),
    ('hello world', 'h9d'),
    ('ab', 'ab'),
    ('a', 'a'),
    ('', ''),
])
def test_a10n_cases(word, expected):
    assert strutils.a10n(word) == expected


# ---------------------------------------------------------------------------
# find_hashtags
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ('#atag http://asite/#ananchor', ['atag']),
    ('#a #b', ['a', 'b']),
    ('', []),
    ('no tags here', []),
    ('x#tag', []),
    ('#', []),
    ('##a', []),
    ('\uff03tag', ['tag']),
    ('#caf\u00e9', ['caf\u00e9']),
    ('hi #one#two', ['one']),
    ('a\n#b', ['b']),
    ('#a_b', ['a_b']),
    ('#a-b', ['a']),
    ('#a #a', ['a', 'a']),
    ('#1 #22', ['1', '22']),
])
def test_find_hashtags_cases(text, expected):
    assert strutils.find_hashtags(text) == expected


# ---------------------------------------------------------------------------
# ANSI_SEQUENCES constant sanity (used by strip_ansi)
# ---------------------------------------------------------------------------

def test_ansi_sequences_matches_csi_color_code():
    assert strutils.ANSI_SEQUENCES.search('\x1b[31m') is not None

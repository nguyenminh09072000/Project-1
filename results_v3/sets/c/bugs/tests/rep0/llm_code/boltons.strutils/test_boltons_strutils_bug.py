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


# ---------------------------------------------------------------- camel2under

@pytest.mark.parametrize("src, expected", [
    ("BasicParseTest", "basic_parse_test"),
    ("", ""),
    ("lower", "lower"),
    ("camelCase", "camel_case"),
    ("HTTPServer", "http_server"),
    ("abc2Def", "abc2_def"),
    ("ABC", "abc"),
    ("a1B", "a1_b"),
    ("Version2Beta", "version2_beta"),
])
def test_camel2under_cases(src, expected):
    assert camel2under(src) == expected


# ---------------------------------------------------------------- under2camel

@pytest.mark.parametrize("src, expected", [
    ("complex_tokenizer", "ComplexTokenizer"),
    ("single", "Single"),
    ("", "_"),  # empty input yields the fallback '_' from the `or '_'` branch
    ("a__b", "A_B"),
    ("ALREADY_upper", "AlreadyUpper"),
    ("_leading", "_Leading"),
    ("trailing_", "Trailing_"),
    ("hTTP_server", "HttpServer"),
])
def test_under2camel_cases(src, expected):
    assert under2camel(src) == expected


# ---------------------------------------------------------------- slugify

def test_slugify_default():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_empty_string_returns_empty():
    assert slugify('') == ''


def test_slugify_only_punctuation_returns_delim():
    assert slugify('!!!') == '_'


def test_slugify_only_whitespace_returns_delim():
    assert slugify('   ') == '_'


def test_slugify_custom_delim():
    assert slugify('First post', delim='-') == 'first-post'


def test_slugify_lower_false_keeps_case():
    assert slugify('Hello World', lower=False) == 'Hello_World'


def test_slugify_non_ascii_kept_without_ascii_flag():
    assert slugify('G\u00f6del') == 'g\u00f6del'


def test_slugify_ascii_flag_returns_bytes():
    result = slugify("Kurt G\u00f6del's pretty cool.", ascii=True)
    assert result == b'kurt_goedel_s_pretty_cool'
    assert isinstance(result, bytes)


def test_slugify_ascii_flag_lower_false():
    assert slugify("Kurt G\u00f6del's pretty cool.", ascii=True,
                   lower=False) == b'Kurt_Goedel_s_pretty_cool'


def test_slugify_ascii_flag_on_empty_string():
    assert slugify('', ascii=True) == b''


# ---------------------------------------------------------------- split_punct_ws

def test_split_punct_ws_doc_example():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


def test_split_punct_ws_empty():
    assert split_punct_ws('') == []


def test_split_punct_ws_only_punctuation():
    assert split_punct_ws('...') == []


def test_split_punct_ws_underscore_is_separator():
    assert split_punct_ws('a_b-c') == ['a', 'b', 'c']


def test_split_punct_ws_no_separators():
    assert split_punct_ws('abc') == ['abc']


def test_split_punct_ws_leading_trailing_whitespace():
    assert split_punct_ws('  leading  ') == ['leading']


# ---------------------------------------------------------------- unit_len

def test_unit_len_plural():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_string_input():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_zero_uses_no_and_plural():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_default_noun_singular():
    assert unit_len([1]) == '1 item'


def test_unit_len_default_noun_plural():
    assert unit_len([1, 2]) == '2 items'


def test_unit_len_default_noun_zero():
    assert unit_len([]) == 'No items'


def test_unit_len_singular_preserves_case():
    assert unit_len(['x'], 'Wish') == '1 Wish'


def test_unit_len_empty_string_noun_plural():
    assert unit_len('', 'thing') == 'No things'


def test_unit_len_rejects_unsized_iterable():
    with pytest.raises(TypeError):
        unit_len(x for x in [])


# ---------------------------------------------------------------- ordinalize

@pytest.mark.parametrize("number, expected", [
    (1, '1st'),
    (2, '2nd'),
    (3, '3rd'),
    (4, '4th'),
    (0, '0th'),
    (10, '10th'),
    (21, '21st'),
    (22, '22nd'),
    (23, '23rd'),
    (31, '31st'),
    (100, '100th'),
    (111, '111th'),
    (1001, '1001st'),
    (1515, '1515th'),
    (3694839230, '3694839230th'),
    ('7', '7th'),
    ('hi', 'hi'),
    ('', ''),
    ('12a', '12a'),
    (None, 'None'),
    (-1, '-1st'),
])
def test_ordinalize_cases(number, expected):
    assert ordinalize(number) == expected


# The implementation tests str(number)[+2] (the third character from the
# start) rather than the tens digit, so these values reflect current behaviour.
@pytest.mark.parametrize("number, expected", [
    (11, '11st'),
    (12, '12nd'),
    (13, '13rd'),
    (112, '112nd'),
    (121, '121th'),
])
def test_ordinalize_current_teen_handling(number, expected):
    assert ordinalize(number) == expected


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'
    assert ordinalize(2, ext_only=True) == 'nd'
    assert ordinalize(3, ext_only=True) == 'rd'
    assert ordinalize(5, ext_only=True) == 'th'


def test_ordinalize_ext_only_non_digit_returns_empty():
    assert ordinalize('hi', ext_only=True) == ''
    assert ordinalize('', ext_only=True) == ''


# ---------------------------------------------------------------- cardinalize

def test_cardinalize_plural_for_many():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_singular_for_one():
    assert cardinalize('vowel', 1) == 'vowel'


def test_cardinalize_plural_for_zero():
    assert cardinalize('vowel', 0) == 'vowels'


def test_cardinalize_plural_for_negative():
    assert cardinalize('vowel', -1) == 'vowels'


def test_cardinalize_preserves_case_when_pluralizing():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_singular_keeps_case():
    assert cardinalize('Wish', 1) == 'Wish'


# ---------------------------------------------------------------- pluralize

@pytest.mark.parametrize("word, expected", [
    ("friend", "friends"),
    ("enemy", "enemies"),
    ("Sheep", "Sheep"),
    ("sheep", "sheep"),
    ("child", "children"),
    ("CHILD", "CHILDREN"),
    ("Child", "Children"),
    ("Dog", "Dogs"),
    ("boy", "boys"),
    ("day", "days"),
    ("wish", "wishes"),
    ("Wish", "Wishes"),
    ("ash", "ashes"),
    ("ox", "oxen"),
    ("OX", "OXEN"),
    ("person", "people"),
    ("Person", "People"),
    ("man", "men"),
    ("mouse", "mice"),
    ("leaf", "leaves"),
    ("die", "dice"),
    ("dice", "dice"),
    ("millennium", "milennia"),  # typo in the irregular table, pinned as-is
    ("formula", "formulas"),     # duplicate 'formula' key in the table; last wins
    ("ABC", "ABCS"),
    ("y", "ys"),                 # empty slice is 'in' the vowel string
    ("", ""),
    ("  ", "  "),
    (" friend ", "friends"),     # surrounding whitespace is dropped
])
def test_pluralize_cases(word, expected):
    assert pluralize(word) == expected


# ---------------------------------------------------------------- singularize

@pytest.mark.parametrize("word, expected", [
    ("chances", "chance"),
    ("Activities", "Activity"),
    ("Glasses", "Glass"),
    ("FEET", "FOOT"),
    ("cats", "cat"),
    ("CATS", "CAT"),
    ("cat", "cat"),
    ("Cat", "Cat"),
    ("enemies", "enemy"),
    ("buses", "bus"),
    ("wolves", "wolf"),
    ("Oxen", "Ox"),
    ("people", "person"),
    ("Mice", "Mouse"),
    ("mice", "mouse"),
    ("sheep", "sheep"),
    ("Sheep", "Sheep"),
    ("series", "series"),
    ("dice", "die"),
    ("milennia", "millennium"),
    ("formulas", "formula"),
    ("formulae", "formulae"),    # not a key in the reverse index
    ("as", "a"),                 # two-letter branch
    ("", ""),
    ("   ", "   "),
    ("  hats  ", "hat"),
    ("Activity", "Activity"),
])
def test_singularize_cases(word, expected):
    assert singularize(word) == expected


def test_irregular_reverse_index_entries():
    assert boltons.strutils._IRR_P2S['children'] == 'child'
    assert boltons.strutils._IRR_S2P['formula'] == 'formulas'
    assert 'formulae' not in boltons.strutils._IRR_P2S


# ---------------------------------------------------------------- _match_case

@pytest.mark.parametrize("master, disciple, expected", [
    ('', 'Abc', 'Abc'),
    ('   ', 'Abc', 'Abc'),
    ('abc', 'XYZ', 'xyz'),
    ('ABC', 'xyz', 'XYZ'),
    ('Abc', 'xyz', 'Xyz'),
    ('aBc', 'xyz', 'xyz'),
    ('123', 'Abc', 'abc'),
    ('HELLO world', 'x', 'x'),
])
def test_match_case(master, disciple, expected):
    assert boltons.strutils._match_case(master, disciple) == expected


# ---------------------------------------------------------------- find_hashtags

def test_find_hashtags_doc_example_ignores_url_anchor():
    assert find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_multiple():
    assert find_hashtags('hi #one and #two') == ['one', 'two']


def test_find_hashtags_empty():
    assert find_hashtags('') == []


def test_find_hashtags_no_tags():
    assert find_hashtags('no tags here') == []


def test_find_hashtags_bare_hash_no_match():
    assert find_hashtags('#') == []


def test_find_hashtags_double_hash_no_match():
    assert find_hashtags('##double') == []


def test_find_hashtags_requires_preceding_whitespace():
    assert find_hashtags('x#a') == []


def test_find_hashtags_newline_is_separator():
    assert find_hashtags('a\n#b') == ['b']


def test_find_hashtags_adjacent_hashes():
    assert find_hashtags('#a#b') == ['a']


def test_find_hashtags_underscore_and_digits_included():
    assert find_hashtags('#foo_bar #tag1') == ['foo_bar', 'tag1']


def test_find_hashtags_trailing_punctuation_stripped():
    assert find_hashtags('#tag!') == ['tag']


def test_find_hashtags_fullwidth_hash_after_space():
    assert find_hashtags(' \uff03tag') == ['tag']


def test_find_hashtags_fullwidth_hash_at_start():
    assert find_hashtags('\uff03\u80af\u5fb7\u57fa') == ['\u80af\u5fb7\u57fa']


def test_find_hashtags_unicode_word():
    assert find_hashtags('#\u80af\u5fb7\u57fa') == ['\u80af\u5fb7\u57fa']


# ---------------------------------------------------------------- a10n

def test_a10n_doc_examples():
    assert a10n('abbreviation') == 'a10n'
    assert a10n('internationalization') == 'i18n'
    assert a10n('') == ''


@pytest.mark.parametrize("src, expected", [
    ('a', 'a'),
    ('ab', 'ab'),
    ('abc', 'a1c'),
    ('abcd', 'a2d'),
])
def test_a10n_short_and_boundary(src, expected):
    assert a10n(src) == expected


# ---------------------------------------------------------------- strip_ansi

def test_strip_ansi_doc_example():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_plain_text_unchanged():
    assert strip_ansi('plain') == 'plain'


def test_strip_ansi_empty():
    assert strip_ansi('') == ''


def test_strip_ansi_clear_screen_and_home():
    assert strip_ansi('\x1b[2J\x1b[H') == ''


def test_strip_ansi_multi_parameter_sgr():
    assert strip_ansi('\x1b[38;5;196mX') == 'X'


def test_strip_ansi_two_byte_escape():
    # 'M' (0x4D) is in the @-Z second-byte range.
    assert strip_ansi('a\x1bMb') == 'ab'


def test_strip_ansi_non_ascii_preserved():
    assert strip_ansi('\u00e9\x1b[1m') == '\u00e9'


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b'\x1b[31mred\x1b[0m')
    assert result == b'red'
    assert isinstance(result, bytes)


def test_strip_ansi_bytes_without_escapes_still_bytes():
    result = strip_ansi(b'plain')
    assert result == b'plain'
    assert isinstance(result, bytes)


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[31mx'))
    assert result == bytearray(b'x')
    assert isinstance(result, bytearray)


def test_strip_ansi_str_returns_str():
    assert isinstance(strip_ansi('x\x1b[0m'), str)


def test_strip_ansi_invalid_utf8_bytes_raises():
    with pytest.raises(UnicodeDecodeError):
        strip_ansi(b'\xff')


# ---------------------------------------------------------------- asciify

def test_asciify_doc_example():
    assert asciify('Beyonc\u00e9') == b'Beyonce'


def test_asciify_plain_ascii():
    assert asciify('abc') == b'abc'


def test_asciify_empty():
    assert asciify('') == b''


@pytest.mark.parametrize("src, expected", [
    ('\u00dc', b'Ue'),          # Ü via base map
    ('\u00df', b'ss'),          # ß
    ('\u00d8', b'OE'),          # Ø
    ('\u00e6', b'ae'),          # æ
    ('\u2018x\u2019', b"'x'"),  # curly single quotes
    ('\u201cq\u201d', b'"q"'),  # curly double quotes
    ('\u00f1', b'n'),           # not in base map: via decomposition
    ('\uff21', b'A'),           # fullwidth A: via NFKD
])
def test_asciify_deaccenting(src, expected):
    assert asciify(src) == expected


def test_asciify_unmappable_replaced_with_question_mark():
    assert asciify('\u4e2d') == b'?'


def test_asciify_unmappable_mixed_replace():
    assert asciify('a\u4e2db') == b'a?b'


def test_asciify_unmappable_ignore_drops_char():
    assert asciify('a\u4e2db', ignore=True) == b'ab'


def test_asciify_diaeresis_without_base_entry_is_removed():
    # Current behaviour: DeaccenterDict maps this to None, which translate deletes.
    assert asciify('\u0178') == b''


def test_asciify_bytes_input_raises_attribute_error():
    # Docstring says bytestrings are accepted, but bytes has no .encode().
    with pytest.raises(AttributeError):
        asciify(b'abc')


# ---------------------------------------------------------------- DeaccenterDict

def test_deaccenter_dict_decomposes_missing_key():
    d = DeaccenterDict()
    assert d[ord('\u00f1')] == ord('n')


def test_deaccenter_dict_caches_result():
    d = DeaccenterDict()
    key = ord('\u00f1')
    d[key]
    assert key in d


def test_deaccenter_dict_plain_ascii_maps_to_itself():
    d = DeaccenterDict()
    assert d[ord('A')] == ord('A')


def test_deaccenter_dict_no_decomposition_maps_to_itself():
    d = DeaccenterDict()
    assert d[0x1F600] == 0x1F600


def test_deaccenter_dict_diaeresis_without_base_maps_to_none():
    d = DeaccenterDict()
    assert d[0x178] is None


def test_deaccenter_dict_existing_keys_returned_directly():
    d = DeaccenterDict({0x41: 'x'})
    assert d[0x41] == 'x'


def test_deaccent_map_base_entries():
    assert isinstance(DEACCENT_MAP, DeaccenterDict)
    assert DEACCENT_MAP[0xe9] == 'e'


# ---------------------------------------------------------------- is_ascii

def test_is_ascii_str_true():
    assert is_ascii('Beyonce') is True


def test_is_ascii_str_false():
    assert is_ascii('Beyonc\u00e9') is False


def test_is_ascii_empty_str():
    assert is_ascii('') is True


def test_is_ascii_bytes_true():
    assert is_ascii(b'abc') is True


def test_is_ascii_empty_bytes():
    assert is_ascii(b'') is True


def test_is_ascii_bytes_false():
    assert is_ascii(b'\xff') is False


@pytest.mark.parametrize("bad", [bytearray(b'a'), 123, None, ['a']])
def test_is_ascii_rejects_non_text(bad):
    with pytest.raises(ValueError, match='expected text or bytes'):
        is_ascii(bad)


# ---------------------------------------------------------------- bytes2human

@pytest.mark.parametrize("nbytes, ndigits, expected", [
    (0, 0, '0B'),
    (0, 2, '0.00B'),
    (1023, 0, '1023B'),
    (1024, 0, '1024B'),           # boundary: upper bound is inclusive
    (1025, 0, '1K'),
    (1536, 1, '1.5K'),
    (1536, 2, '1.50K'),
    (128991, 0, '126K'),
    (100001221, 0, '95M'),
    (3 * 1024 ** 2, 2, '3.00M'),
    (5 * 1024 ** 3, 1, '5.0G'),
    (1024 ** 4 + 1, 0, '1T'),
    (1024 ** 8, 0, '1024Z'),      # beyond the table, last symbol reused
    (-1024, 0, '-1024B'),
    (-2048, 0, '-2K'),
])
def test_bytes2human_cases(nbytes, ndigits, expected):
    assert bytes2human(nbytes, ndigits) == expected


# ---------------------------------------------------------------- html2text

def test_html2text_doc_example():
    html = '<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>'
    assert html2text(html) == 'Test &(\u0394\u03b7\u03bc\u03ce)'


def test_html2text_strips_tags():
    assert html2text('<p>Hello <b>world</b></p>') == 'Hello world'


def test_html2text_plain_text():
    assert html2text('plain text') == 'plain text'


def test_html2text_empty():
    assert html2text('') == ''


def test_html2text_named_entity():
    assert html2text('<p>&copy; 2020</p>') == '\xa9 2020'


def test_html2text_nbsp_entity():
    assert html2text('<p>a&nbsp;b</p>') == 'a\xa0b'


def test_html2text_escaped_angle_brackets():
    assert html2text('&lt;b&gt;<i>x</i>') == '<b>x'


def test_html2text_decimal_charref():
    assert html2text('<p>&#65;</p>') == 'A'


def test_html2text_unknown_entity_left_alone():
    assert html2text('<p>&unknown;</p>') == '&unknown;'


def test_html2text_amp_before_break():
    assert html2text('Tom &amp; Jerry<br>') == 'Tom & Jerry'


def test_html_text_extractor_defaults():
    p = HTMLTextExtractor()
    assert p.strict is False
    assert p.convert_charrefs is True
    assert p.result == []
    assert p.get_text() == ''


def test_html_text_extractor_handle_data():
    p = HTMLTextExtractor()
    p.handle_data('abc')
    assert p.get_text() == 'abc'


def test_html_text_extractor_decimal_charref():
    p = HTMLTextExtractor()
    p.handle_charref('65')
    assert p.get_text() == 'A'


@pytest.mark.parametrize("number", ['x41', 'X41'])
def test_html_text_extractor_hex_charref(number):
    p = HTMLTextExtractor()
    p.handle_charref(number)
    assert p.get_text() == 'A'


def test_html_text_extractor_bad_charref_raises():
    p = HTMLTextExtractor()
    with pytest.raises(ValueError):
        p.handle_charref('x')


def test_html_text_extractor_known_entityref():
    p = HTMLTextExtractor()
    p.handle_entityref('copy')
    assert p.get_text() == '\xa9'


def test_html_text_extractor_unknown_entityref():
    p = HTMLTextExtractor()
    p.handle_entityref('bogus')
    assert p.get_text() == '&bogus;'


# ---------------------------------------------------------------- gzip

def test_gunzip_bytes_empty_fixture():
    assert gunzip_bytes(boltons.strutils._EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_non_empty_fixture():
    assert gunzip_bytes(boltons.strutils._NON_EMPTY_GZIP_BYTES).rstrip() == b'bytesahoy!'


@pytest.mark.parametrize("data", [b'', b'hello', b'a' * 5000, bytes(range(256))])
def test_gzip_roundtrip(data):
    assert gunzip_bytes(gzip_bytes(data)) == data


@pytest.mark.parametrize("level", [0, 1, 9])
def test_gzip_roundtrip_levels(level):
    data = b'levels ' * 100
    assert gunzip_bytes(gzip_bytes(data, level=level)) == data


def test_gzip_bytes_header_magic():
    out = gzip_bytes(b'abc')
    assert out[:2] == b'\x1f\x8b'
    assert out[2] == 8  # deflate method


def test_gzip_bytes_compresses_repetition():
    assert len(gzip_bytes(b'a' * 10000)) < 10000


def test_gzip_bytes_invalid_level_raises():
    with pytest.raises(zlib.error):
        gzip_bytes(b'x', level=10)


def test_gunzip_bytes_invalid_data_raises():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'not gzip data')


def test_gunzip_bytes_empty_input_raises():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'')


# ---------------------------------------------------------------- iter_splitlines

def test_iter_splitlines_doc_example_lf():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_doc_example_crlf_and_cr():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_no_separator():
    assert list(iter_splitlines('abc')) == ['abc']


def test_iter_splitlines_single_newline():
    assert list(iter_splitlines('\n')) == ['', '']


def test_iter_splitlines_trailing_newline():
    assert list(iter_splitlines('a\n')) == ['a', '']


def test_iter_splitlines_consecutive_newlines():
    assert list(iter_splitlines('a\n\nb')) == ['a', '', 'b']


@pytest.mark.parametrize("sep", ['\n', '\r', '\r\n', '\x0b', '\f', '\x85', '\u2028', '\u2029'])
def test_iter_splitlines_separators(sep):
    assert list(iter_splitlines('a' + sep + 'b')) == ['a', 'b']


def test_iter_splitlines_is_lazy_iterator():
    gen = iter_splitlines('a\nb')
    assert next(gen) == 'a'
    assert next(gen) == 'b'
    with pytest.raises(StopIteration):
        next(gen)


# ---------------------------------------------------------------- indent

def test_indent_basic():
    assert indent('a\nb', '  ') == '  a\n  b'


def test_indent_skips_empty_lines_by_default():
    assert indent('a\n\nb', '> ') == '> a\n\n> b'


def test_indent_custom_newline():
    assert indent('a\nb', '-', newline='|') == '-a|-b'


def test_indent_empty_text():
    assert indent('', '  ') == ''


def test_indent_trailing_newline_preserved():
    assert indent('a\n', '  ') == '  a\n'


def test_indent_key_always_true_indents_empty_lines():
    assert indent('a\n\nb', '>', key=lambda line: True) == '>a\n>\n>b'


def test_indent_custom_key():
    assert indent('xa\nb', '#', key=lambda line: line.startswith('x')) == '#xa\nb'


def test_indent_empty_margin_is_noop():
    assert indent('a\nb', '') == 'a\nb'


# ---------------------------------------------------------------- is_uuid

V4 = 'e682ccca-5a4c-4ef2-9711-73f9ad1e15ea'
V1 = '0221f0d9-d4b9-11e5-a478-10ddb1c2feb9'


def test_is_uuid_default_version_four_true():
    assert is_uuid(V4) is True


def test_is_uuid_default_version_four_false_for_v1():
    assert is_uuid(V1) is False


def test_is_uuid_explicit_version_match():
    assert is_uuid(V1, version=1) is True


def test_is_uuid_version_zero_skips_check():
    assert is_uuid(V1, version=0) is True


def test_is_uuid_version_none_skips_check():
    assert is_uuid(V1, version=None) is True


def test_is_uuid_version_as_string():
    assert is_uuid(V4, version='4') is True
    assert is_uuid(V1, version='1') is True


def test_is_uuid_uuid_object_accepted():
    assert is_uuid(uuid.UUID(V4)) is True
    assert is_uuid(uuid.UUID(V1)) is False


def test_is_uuid_uppercase_accepted():
    assert is_uuid(V4.upper()) is True


def test_is_uuid_no_dashes_accepted():
    assert is_uuid(V4.replace('-', '')) is True


def test_is_uuid_urn_prefix_accepted():
    assert is_uuid('urn:uuid:' + V4) is True


def test_is_uuid_braces_accepted():
    assert is_uuid('{' + V4 + '}') is True


def test_is_uuid_nil_uuid_has_no_version():
    nil = uuid.UUID(int=0)
    assert is_uuid(nil) is False
    assert is_uuid(nil, version=0) is True


@pytest.mark.parametrize("bad", ['not-a-uuid', '', 'e682ccca', None, 123])
def test_is_uuid_invalid_inputs_false(bad):
    assert is_uuid(bad) is False


# ---------------------------------------------------------------- escape_shell_args

def test_escape_shell_args_sh_style():
    assert escape_shell_args(['a b', 'c'], style='sh') == "'a b' c"


def test_escape_shell_args_cmd_style():
    assert escape_shell_args(['a b', 'c'], style='cmd') == '"a b" c'


def test_escape_shell_args_custom_sep():
    assert escape_shell_args(['a', 'b'], sep=',', style='sh') == 'a,b'


def test_escape_shell_args_empty_list():
    assert escape_shell_args([], style='sh') == ''


def test_escape_shell_args_invalid_style_raises():
    with pytest.raises(ValueError, match='style expected'):
        escape_shell_args(['a'], style='bogus')


@pytest.mark.parametrize("platform, expected", [
    ('win32', '"a b" c'),
    ('linux', "'a b' c"),
    ('darwin', "'a b' c"),
])
def test_escape_shell_args_default_style_follows_platform(monkeypatch, platform, expected):
    monkeypatch.setattr(sys, 'platform', platform)
    assert escape_shell_args(['a b', 'c']) == expected


# ---------------------------------------------------------------- args2sh

def test_args2sh_doc_example():
    assert args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == \
        "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_empty_argument_quoted():
    assert args2sh(['']) == "''"
    assert args2sh(['a', '']) == "a ''"


def test_args2sh_safe_characters_unquoted():
    assert args2sh(['abc-_./:@%+=,0']) == 'abc-_./:@%+=,0'


def test_args2sh_space_quoted():
    assert args2sh(['x y']) == "'x y'"


def test_args2sh_dollar_quoted():
    assert args2sh(['$HOME']) == "'$HOME'"


def test_args2sh_single_quote_only():
    assert args2sh(["'"]) == "''\"'\"''"


def test_args2sh_custom_sep():
    assert args2sh(['a', 'b'], sep=',') == 'a,b'


def test_args2sh_accepts_tuple():
    assert args2sh(('a b',)) == "'a b'"


def test_args2sh_empty_list():
    assert args2sh([]) == ''


# ---------------------------------------------------------------- args2cmd

def test_args2cmd_doc_example():
    assert args2cmd(['aa', '[bb]', "cc'cc", 'dd"dd']) == 'aa [bb] cc\'cc dd\\"dd'


def test_args2cmd_empty_argument_quoted():
    assert args2cmd(['']) == '""'
    assert args2cmd(['a', '']) == 'a ""'


def test_args2cmd_space_quoted():
    assert args2cmd(['a b']) == '"a b"'


def test_args2cmd_tab_quoted():
    assert args2cmd(['a\tb']) == '"a\tb"'


def test_args2cmd_lone_backslash_unchanged():
    assert args2cmd(['a\\b']) == 'a\\b'


def test_args2cmd_backslash_before_quote_doubled():
    # One backslash before a quote -> 2 backslashes + escaped quote.
    assert args2cmd(['a\\"b']) == 'a\\\\\\"b'


def test_args2cmd_trailing_backslash_in_quoted_arg_doubled():
    assert args2cmd(['a b\\']) == '"a b\\\\"'


def test_args2cmd_mixed_arguments():
    assert args2cmd(['a', 'b c', 'd']) == 'a "b c" d'


def test_args2cmd_empty_list():
    assert args2cmd([]) == ''


def test_args2cmd_ignores_sep_current_behaviour():
    # The sep parameter is accepted but not used by args2cmd.
    assert args2cmd(['a', 'b'], sep=',') == 'a b'


# ---------------------------------------------------------------- parse_int_list

def test_parse_int_list_doc_example():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_empty():
    assert parse_int_list('') == []


def test_parse_int_list_whitespace_only():
    assert parse_int_list('   ') == []


def test_parse_int_list_whitespace_around_items():
    assert parse_int_list(' 1 , 2 ') == [1, 2]


def test_parse_int_list_sorts_output():
    assert parse_int_list('10,2') == [2, 10]


def test_parse_int_list_reversed_range_is_normalised():
    assert parse_int_list('5-3') == [3, 4, 5]


def test_parse_int_list_single_element_range():
    assert parse_int_list('3-3') == [3]


def test_parse_int_list_keeps_duplicates():
    assert parse_int_list('1,1') == [1, 1]


def test_parse_int_list_multi_dash_uses_min_max():
    assert parse_int_list('1-2-3') == [1, 2, 3]


def test_parse_int_list_skips_empty_items():
    assert parse_int_list('1,,2') == [1, 2]


def test_parse_int_list_custom_delim():
    assert parse_int_list('1;2-4', delim=';') == [1, 2, 3, 4]


def test_parse_int_list_custom_range_delim():
    assert parse_int_list('2to4', range_delim='to') == [2, 3, 4]


@pytest.mark.parametrize("bad", ['-1', 'a', '1-', 'x-2'])
def test_parse_int_list_invalid_raises(bad):
    with pytest.raises(ValueError):
        parse_int_list(bad)


# ---------------------------------------------------------------- format_int_list
# NOTE: the implementation's first branch appends unconditionally while fewer
# than two values are buffered, so non-adjacent pairs are merged into a range.
# The expectations below reflect the current implementation.

@pytest.mark.parametrize("values, expected", [
    ([], ''),
    ([5], '5'),
    ([1, 2], '1-2'),
    ([1, 2, 3], '1-3'),
    ([1, 2, 4, 5], '1-2,4-5'),
    ([1, 2, 3, 5], '1-3,5'),
    ([2, 4, 6], '2-4,6'),
    ([1, 2, 2, 3], '1-3'),        # duplicates ignored once a range is open
    ([3, 1, 2], '1-3'),           # input is sorted internally
    ([4, 4], '4-4'),
    ([1, 3, 5, 6, 7, 8, 10, 11, 15], '1-3,5-8,10-11,15'),
    ([1, 4, 5, 6], '1-6'),        # current behaviour: 1 is merged with 4
    ([7, 9], '7-9'),              # current behaviour: non-adjacent pair merged
])
def test_format_int_list_cases(values, expected):
    assert format_int_list(values) == expected


def test_format_int_list_custom_delims():
    assert format_int_list([1, 2, 5], delim=';', range_delim='..') == '1..2;5'


def test_format_int_list_delim_space():
    assert format_int_list([1, 2, 5], delim_space=True) == '1-2, 5'


# ---------------------------------------------------------------- complement_int_list

@pytest.mark.parametrize("range_string, kwargs", [
    ('1,3,5-8,10-11,15', {}),
    ('', {}),
    ('1,3,5-8', {'range_start': 1, 'range_end': 1}),
    ('1,3,5-8', {'range_start': 2, 'range_end': 3}),
    ('1,3,5-8', {'range_end': 20}),
    ('1,3,5-8', {'range_start': 20, 'range_end': 10}),
])
def test_complement_int_list_raises_type_error(range_string, kwargs):
    # The return expression `set - set + set` attempts set + set, which
    # raises TypeError on every call.
    with pytest.raises(TypeError, match='unsupported operand'):
        complement_int_list(range_string, **kwargs)


def test_complement_int_list_parse_error_propagates():
    with pytest.raises(ValueError):
        complement_int_list('a')


# ---------------------------------------------------------------- int_ranges_from_int_list

def test_int_ranges_from_int_list_input_with_gaps():
    # The format_int_list merge quirk makes '1,3' into '1-3'.
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == \
        ((1, 3), (5, 8), (10, 11), (15, 15))


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty():
    assert int_ranges_from_int_list('') == ()


def test_int_ranges_from_int_list_whitespace_only():
    assert int_ranges_from_int_list('   ') == ()


def test_int_ranges_from_int_list_reversed_range():
    assert int_ranges_from_int_list('5-3') == ((3, 5),)


def test_int_ranges_from_int_list_separated_pair():
    assert int_ranges_from_int_list('1,2,4') == ((1, 2), (4, 4))


def test_int_ranges_from_int_list_merge_quirk():
    assert int_ranges_from_int_list('7,9') == ((7, 9),)


def test_int_ranges_from_int_list_custom_delim():
    assert int_ranges_from_int_list('1;2', delim=';') == ((1, 2),)


def test_int_ranges_from_int_list_returns_tuple_of_int_tuples():
    result = int_ranges_from_int_list('4-6')
    assert isinstance(result, tuple)
    assert all(isinstance(t, tuple) and all(isinstance(v, int) for v in t) for t in result)


# ---------------------------------------------------------------- MultiReplace

def test_multireplace_dict_sub():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multireplace_iterable_of_tuples_sub():
    m = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multireplace_is_single_pass_dict():
    m = MultiReplace({'foo': 'baz', 'baz': 'bar'})
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multireplace_is_single_pass_list():
    m = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multireplace_leftmost_alternative_wins():
    assert MultiReplace([('ab', 'X'), ('a', 'Y')]).sub('ab') == 'X'
    assert MultiReplace([('a', 'Y'), ('ab', 'X')]).sub('ab') == 'Yb'


def test_multireplace_literal_keys_escaped_by_default():
    assert MultiReplace([(r'\d+', 'N')]).sub('a12b3') == 'a12b3'


def test_multireplace_dot_in_key_is_literal():
    assert MultiReplace({'a.b': 'X'}).sub('a.b axb') == 'X axb'


def test_multireplace_regex_option():
    assert MultiReplace([(r'\d+', 'N')], regex=True).sub('a12b3') == 'aNbN'


def test_multireplace_flags_option():
    m = MultiReplace([('HELLO', 'bye')], flags=re.IGNORECASE)
    assert m.sub('hello world') == 'bye world'


def test_multireplace_compiled_pattern_used_as_regex():
    m = MultiReplace([(re.compile(r'x+'), 'Z')])
    assert m.sub('axxb') == 'aZb'


def test_multireplace_bytes_key_raises_attribute_error():
    with pytest.raises(AttributeError):
        MultiReplace([(b'a', 'b')])


def test_multireplace_empty_mapping_sub_raises_index_error():
    # With no keys the combined pattern is empty and matches everywhere,
    # so _get_value finds no truthy group.
    with pytest.raises(IndexError):
        MultiReplace({}).sub('abc')


def test_multireplace_empty_key_match_raises_index_error():
    # An empty-string group is falsy, so no key is found.
    with pytest.raises(IndexError):
        MultiReplace([('', 'X')]).sub('ab')


def test_multireplace_unknown_kwargs_ignored():
    assert MultiReplace({'a': 'b'}, unused=1).sub('aa') == 'bb'


def test_multireplace_group_map_and_pattern_structure():
    m = MultiReplace([('a', '1'), ('b', '2')])
    assert m.group_map == {'group0': '1', 'group1': '2'}
    assert m.combined_pattern.pattern == '(?P<group0>a)|(?P<group1>b)'


def test_multireplace_get_value_returns_mapped_value():
    m = MultiReplace({'x': 'Y'})
    match = m.combined_pattern.search('x')
    assert m._get_value(match) == 'Y'


def test_multi_replace_function_dict():
    assert multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    ) == 'The zoo bar hat ate a kraken'


def test_multi_replace_function_simple():
    assert multi_replace('aXbX', [('X', '-')]) == 'a-b-'


def test_multi_replace_function_forwards_flags():
    assert multi_replace('abc', [('A', 'z')], flags=re.IGNORECASE) == 'zbc'


def test_multi_replace_function_forwards_regex():
    assert multi_replace('a1', [(r'\d', 'D')], regex=True) == 'aD'


# ---------------------------------------------------------------- unwrap_text

DOC_TEXT = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."


def test_unwrap_text_doc_example():
    assert unwrap_text(DOC_TEXT) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_returns_list_when_ending_none():
    assert unwrap_text(DOC_TEXT, ending=None) == \
        ['Short lines wrapped small.', 'Another paragraph.']


def test_unwrap_text_empty_string():
    assert unwrap_text('') == ''


def test_unwrap_text_empty_string_list():
    assert unwrap_text('', ending=None) == []


def test_unwrap_text_whitespace_only_line_is_blank():
    assert unwrap_text('a\n   \nb') == 'a\n\nb'


def test_unwrap_text_multiple_blank_lines_produce_empty_entries():
    assert unwrap_text('a\n\n\n\nb', ending=None) == ['a', '', '', 'b']


def test_unwrap_text_trailing_blank_line_dropped():
    assert unwrap_text('a\n\n', ending=None) == ['a']


def test_unwrap_text_leading_blank_line_kept():
    assert unwrap_text('\na', ending=None) == ['', 'a']


def test_unwrap_text_custom_ending():
    assert unwrap_text('a\nb', ending=' | ') == 'a b'


# ---------------------------------------------------------------- removeprefix

@pytest.mark.parametrize("text, prefix, expected", [
    ('foobar', 'foo', 'bar'),
    ('foobar', 'baz', 'foobar'),
    ('foobar', 'bar', 'foobar'),
    ('foo', 'foo', ''),
    ('foo', '', 'foo'),
    ('', 'a', ''),
    ('', '', ''),
    ('aaa', 'a', 'aa'),
])
def test_removeprefix_cases(text, prefix, expected):
    assert removeprefix(text, prefix) == expected


def test_removeprefix_bytes():
    assert removeprefix(b'foo', b'fo') == b'o'


def test_removeprefix_non_str_prefix_raises_type_error():
    with pytest.raises(TypeError):
        removeprefix('foo', 1)


# ---------------------------------------------------------------- module surface

def test_module_exports_removeprefix_and_multireplace():
    assert 'removeprefix' in boltons.strutils.__all__
    assert 'MultiReplace' in boltons.strutils.__all__

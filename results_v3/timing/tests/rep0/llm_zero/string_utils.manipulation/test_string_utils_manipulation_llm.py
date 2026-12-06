import base64
import zlib

import pytest

import string_utils.manipulation
from string_utils.errors import InvalidInputError
from string_utils.manipulation import (
    asciify,
    booleanize,
    camel_case_to_snake,
    compress,
    decompress,
    prettify,
    reverse,
    roman_decode,
    roman_encode,
    shuffle,
    slugify,
    snake_case_to_camel,
    strip_html,
    strip_margin,
)


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_exact_public_api():
    assert string_utils.manipulation.__all__ == [
        'camel_case_to_snake',
        'snake_case_to_camel',
        'reverse',
        'shuffle',
        'strip_html',
        'prettify',
        'asciify',
        'slugify',
        'booleanize',
        'strip_margin',
        'compress',
        'decompress',
        'roman_encode',
        'roman_decode',
    ]


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

def test_reverse_basic():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string():
    assert reverse('') == ''


def test_reverse_single_char():
    assert reverse('a') == 'a'


def test_reverse_palindrome_is_unchanged():
    assert reverse('racecar') == 'racecar'


def test_reverse_keeps_whitespace_and_unicode_chars():
    assert reverse('a b\u00f1') == '\u00f1b a'


@pytest.mark.parametrize('bad', [None, 123, b'abc', ['a', 'b']])
def test_reverse_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        reverse(bad)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_docstring_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_simple_lower_camel():
    assert camel_case_to_snake('camelCase') == 'camel_case'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('camelCase', separator='-') == 'camel-case'


@pytest.mark.parametrize('value', ['snake_case', 'Hello World', ''])
def test_camel_case_to_snake_non_camel_is_returned_unchanged(value):
    assert camel_case_to_snake(value) == value


@pytest.mark.parametrize('bad', [None, 42, ['camelCase']])
def test_camel_case_to_snake_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(bad)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_default_upper_first():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_first():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is', separator='-') == 'TheSnakeIs'


@pytest.mark.parametrize('value', ['TheSnake', 'hello world', ''])
def test_snake_case_to_camel_non_snake_is_returned_unchanged(value):
    assert snake_case_to_camel(value) == value


@pytest.mark.parametrize('bad', [None, 1.5, ['the_snake']])
def test_snake_case_to_camel_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(bad)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_preserves_length_and_characters():
    result = shuffle('hello world')
    assert len(result) == 11
    assert sorted(result) == sorted('hello world')


def test_shuffle_empty_string():
    assert shuffle('') == ''


def test_shuffle_uses_random_shuffle_on_list_of_chars(monkeypatch):
    calls = []

    def fake_shuffle(items):
        calls.append(list(items))
        items.reverse()

    monkeypatch.setattr(string_utils.manipulation.random, 'shuffle', fake_shuffle)

    assert shuffle('abc') == 'cba'
    assert calls == [['a', 'b', 'c']]


def test_shuffle_identity_shuffle_returns_original(monkeypatch):
    monkeypatch.setattr(string_utils.manipulation.random, 'shuffle', lambda items: None)
    assert shuffle('xyz') == 'xyz'


@pytest.mark.parametrize('bad', [None, 3, b'bytes'])
def test_shuffle_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        shuffle(bad)


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_unchanged():
    assert strip_html('no tags here') == 'no tags here'


def test_strip_html_less_than_without_tag_name_is_kept():
    assert strip_html('1 < 2 > 0') == '1 < 2 > 0'


def test_strip_html_multiple_elements_removed_by_default():
    assert strip_html('<p>a</p><p>b</p>') == ''


def test_strip_html_multiple_elements_keep_content():
    assert strip_html('<p>a</p><p>b</p>', keep_tag_content=True) == 'ab'


def test_strip_html_uppercase_tags_keep_content():
    assert strip_html('<B>x</B>', keep_tag_content=True) == 'x'


def test_strip_html_empty_string():
    assert strip_html('') == ''


@pytest.mark.parametrize('bad', [None, 0, ['<p>x</p>']])
def test_strip_html_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        strip_html(bad)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_docstring_example():
    raw = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(raw) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_capitalizes_first_letter():
    assert prettify('hello') == 'Hello'


def test_prettify_keeps_single_spaces():
    assert prettify('hello world') == 'Hello world'


def test_prettify_strips_surrounding_spaces():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_capitalizes_after_sentence_end():
    assert prettify('hello. world') == 'Hello. World'


def test_prettify_preserves_email_address():
    assert prettify('mail me at john.doe@example.com now') == 'Mail me at john.doe@example.com now'


def test_prettify_empty_string():
    assert prettify('') == ''


def test_prettify_whitespace_only_string():
    assert prettify('   ') == ''


@pytest.mark.parametrize('bad', [None, 5, ['text']])
def test_prettify_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        prettify(bad)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_docstring_example():
    assert asciify('\u00e8\u00e9\u00f9\u00fa\u00f2\u00f3\u00e4\u00e5\u00eb\u00fd\u00f1\u00c5\u00c0\u00c1\u00c7\u00cc\u00cd\u00d1\u00d3\u00cb') \
        == 'eeuuooaaeynAAACIINOE'


def test_asciify_strips_diacritics():
    assert asciify('M\u00f6nst\u00e9r') == 'Monster'


def test_asciify_expands_ligature_via_nfkd():
    assert asciify('\ufb01') == 'fi'


def test_asciify_drops_unrepresentable_chars():
    assert asciify('\u20ac') == ''


def test_asciify_ascii_input_unchanged():
    assert asciify('Hello, World! 123') == 'Hello, World! 123'


def test_asciify_empty_string():
    assert asciify('') == ''


@pytest.mark.parametrize('bad', [None, 7, b'bytes'])
def test_asciify_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        asciify(bad)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_docstring_example_punctuation_and_numbers():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_docstring_example_accents():
    assert slugify('M\u00f6n\u00e9st\u00e9r M\u00e4gn\u00ebt') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Hello World', separator='_') == 'hello_world'


def test_slugify_collapses_repeated_spaces():
    assert slugify('  Hello   World  ') == 'hello-world'


def test_slugify_removes_punctuation_between_words():
    assert slugify('foo!!!bar') == 'foo-bar'


def test_slugify_empty_string():
    assert slugify('') == ''


def test_slugify_only_punctuation_gives_empty_string():
    assert slugify('!!!') == ''


@pytest.mark.parametrize('bad', [None, 12, ['text']])
def test_slugify_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        slugify(bad)


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', '0', 'no', 'n', '', 'nope', ' true', 'truee', 'on'])
def test_booleanize_negative_values(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('bad', [None, 1, True])
def test_booleanize_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        booleanize(bad)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_spaces_per_line():
    assert strip_margin('    line 1\n    line 2') == 'line 1\nline 2'


def test_strip_margin_removes_leading_tabs():
    assert strip_margin('\ta\n\tb') == 'a\nb'


def test_strip_margin_varied_indentation():
    assert strip_margin('a\n  b\n   c') == 'a\nb\nc'


def test_strip_margin_keeps_trailing_whitespace():
    assert strip_margin('  a  ') == 'a  '


def test_strip_margin_no_margin_unchanged():
    assert strip_margin('no margin') == 'no margin'


def test_strip_margin_preserves_blank_edge_lines():
    assert strip_margin('\n  x\n') == '\nx\n'


def test_strip_margin_empty_string():
    assert strip_margin('') == ''


@pytest.mark.parametrize('bad', [None, 0, ['  a'] ])
def test_strip_margin_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        strip_margin(bad)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

def _expected_compress(text, encoding='utf-8', level=9):
    raw = zlib.compress(text.encode(encoding), level)
    return base64.urlsafe_b64encode(raw).decode(encoding)


def test_compress_matches_zlib_base64_default_level():
    assert compress('hello world') == _expected_compress('hello world')


def test_compress_explicit_level_zero_matches_zlib():
    assert compress('abc', compression_level=0) == _expected_compress('abc', level=0)


def test_compress_level_affects_default_output_is_still_valid():
    text = 'word n1 word n2 word n3 ' * 20
    for level in range(10):
        assert decompress(compress(text, compression_level=level)) == text


def test_compress_repetitive_input_shrinks():
    text = 'a' * 1000
    assert len(compress(text)) < len(text)


@pytest.mark.parametrize('text', [
    'hello',
    ' ',
    'a' * 500,
    '\u00e0\u00e8\u00ec \u4e2d\u6587 \U0001f389',
])
def test_compress_decompress_round_trip(text):
    assert decompress(compress(text)) == text


def test_compress_decompress_utf16_round_trip():
    text = 'h\u00e9llo'
    packed = compress(text, encoding='utf-16')
    assert packed == _expected_compress(text, encoding='utf-16')
    assert decompress(packed, encoding='utf-16') == text


def test_compress_output_is_urlsafe_alphabet():
    packed = compress('some text that might need url safe chars \u00ff\u00fe')
    allowed = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_=')
    assert set(packed) <= allowed


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        compress('')


@pytest.mark.parametrize('bad', [None, b'bytes', 123])
def test_compress_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        compress(bad)


def test_compress_none_encoding_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        compress('abc', encoding=None)


@pytest.mark.parametrize('level', [10, -1, '5', 9.0])
def test_compress_invalid_compression_level_raises(level):
    with pytest.raises(ValueError, match='compression_level'):
        compress('abc', compression_level=level)


def test_compress_unknown_encoding_raises_lookup_error():
    with pytest.raises(LookupError):
        compress('abc', encoding='no-such-codec')


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        decompress('')


@pytest.mark.parametrize('bad', [None, b'bytes', 0])
def test_decompress_invalid_input_raises(bad):
    with pytest.raises(InvalidInputError):
        decompress(bad)


def test_decompress_none_encoding_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        decompress('YWJj', encoding=None)


def test_decompress_non_zlib_payload_raises_zlib_error():
    # 'YWJj' is base64 for b'abc', which is not valid zlib data
    with pytest.raises(zlib.error):
        decompress('YWJj')


def test_decompress_unknown_encoding_raises_lookup_error():
    packed = compress('abc')
    with pytest.raises(LookupError):
        decompress(packed, encoding='no-such-codec')


# ---------------------------------------------------------------------------
# roman_encode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('number, expected', [
    (1, 'I'),
    (2, 'II'),
    (3, 'III'),
    (4, 'IV'),
    (5, 'V'),
    (6, 'VI'),
    (8, 'VIII'),
    (9, 'IX'),
    (10, 'X'),
    (14, 'XIV'),
    (40, 'XL'),
    (50, 'L'),
    (90, 'XC'),
    (100, 'C'),
    (400, 'CD'),
    (500, 'D'),
    (900, 'CM'),
    (1000, 'M'),
    (37, 'XXXVII'),
    (444, 'CDXLIV'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_known_values(number, expected):
    assert roman_encode(number) == expected


def test_roman_encode_accepts_string_input():
    assert roman_encode('2020') == 'MMXX'
    assert roman_encode('37') == 'XXXVII'


def test_roman_encode_lower_bound_is_one():
    assert roman_encode(1) == 'I'


def test_roman_encode_upper_bound_is_3999():
    assert roman_encode(3999) == 'MMMCMXCIX'


@pytest.mark.parametrize('bad', [0, -1, 4000, '0', '4000'])
def test_roman_encode_out_of_range_raises(bad):
    with pytest.raises(ValueError, match=r'Input must be >= 1 and <= 3999'):
        roman_encode(bad)


@pytest.mark.parametrize('bad', ['abc', '', '3.5', None])
def test_roman_encode_non_integer_raises(bad):
    with pytest.raises(ValueError, match='Invalid input'):
        roman_encode(bad)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('numeral, expected', [
    ('I', 1),
    ('IV', 4),
    ('VII', 7),
    ('IX', 9),
    ('XL', 40),
    ('XC', 90),
    ('CD', 400),
    ('CM', 900),
    ('MMXX', 2020),
    ('XXXVII', 37),
    ('CDXLIV', 444),
    ('MCMXCIV', 1994),
    ('MMMCMXCIX', 3999),
])
def test_roman_decode_known_values(numeral, expected):
    assert roman_decode(numeral) == expected


def test_roman_decode_is_case_insensitive():
    assert roman_decode('mcmxciv') == 1994


def test_roman_decode_non_canonical_repetition_is_summed():
    assert roman_decode('IIII') == 4


def test_roman_decode_round_trip_for_all_valid_numbers():
    for number in range(1, 4000):
        assert roman_decode(roman_encode(number)) == number


@pytest.mark.parametrize('bad', ['', '   ', None])
def test_roman_decode_empty_or_non_string_raises(bad):
    with pytest.raises(ValueError, match='non empty string'):
        roman_decode(bad)


def test_roman_decode_invalid_token_raises():
    with pytest.raises(ValueError, match='Invalid token found: "B"'):
        roman_decode('ABC')


def test_roman_decode_invalid_leading_token_raises():
    with pytest.raises(ValueError, match='Invalid token found'):
        roman_decode('XIZ')

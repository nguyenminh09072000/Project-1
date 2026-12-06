"""Regression tests for string_utils.manipulation.

The current implementation is treated as the specification: every expected
value below is what the code returns or raises today.
"""

import base64
import random
import zlib

import pytest

import string_utils.manipulation as manipulation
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

NON_STRING_VALUES = [None, 0, 1, 1.5, b'bytes', ['a'], ('a',), {'a': 1}]


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_api_in_declared_order():
    assert manipulation.__all__ == [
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


def test_module_all_names_are_all_defined_and_callable():
    for name in manipulation.__all__:
        assert callable(getattr(manipulation, name)), name


# ---------------------------------------------------------------------------
# Shared invalid-input behaviour
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('func', [
    reverse,
    camel_case_to_snake,
    snake_case_to_camel,
    shuffle,
    strip_html,
    prettify,
    asciify,
    slugify,
    booleanize,
    strip_margin,
    compress,
    decompress,
])
@pytest.mark.parametrize('value', NON_STRING_VALUES)
def test_string_functions_reject_non_string_input(func, value):
    with pytest.raises(InvalidInputError):
        func(value)


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

def test_reverse_returns_reversed_string():
    assert reverse('hello') == 'olleh'


def test_reverse_single_char_unchanged():
    assert reverse('a') == 'a'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_palindrome_unchanged():
    assert reverse('racecar') == 'racecar'


def test_reverse_handles_unicode_chars():
    assert reverse('ab\u00e9') == '\u00e9ba'


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_converts_camel_string():
    assert camel_case_to_snake('camelCaseString') == 'camel_case_string'


def test_camel_case_to_snake_two_words():
    assert camel_case_to_snake('camelCase') == 'camel_case'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('camelCase', separator='-') == 'camel-case'


def test_camel_case_to_snake_non_camel_snake_input_returned_unchanged():
    assert camel_case_to_snake('hello_world') == 'hello_world'


def test_camel_case_to_snake_string_with_space_returned_unchanged():
    assert camel_case_to_snake('Hello World') == 'Hello World'


def test_camel_case_to_snake_empty_string_returned_unchanged():
    assert camel_case_to_snake('') == ''


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_default_uppercases_first_letter():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_upper_case_first_false_lowercases_first_token():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_ignores_empty_tokens_from_double_separator():
    assert snake_case_to_camel('the__snake') == 'TheSnake'


def test_snake_case_to_camel_non_snake_input_returned_unchanged():
    assert snake_case_to_camel('TheSnake') == 'TheSnake'


def test_snake_case_to_camel_string_with_space_returned_unchanged():
    assert snake_case_to_camel('Hello World') == 'Hello World'


def test_snake_case_to_camel_wrong_separator_returns_input_unchanged():
    assert snake_case_to_camel('the_snake', separator='-') == 'the_snake'


def test_snake_case_to_camel_empty_string_returned_unchanged():
    assert snake_case_to_camel('') == ''


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_uses_random_shuffle_on_list_of_chars(monkeypatch):
    calls = []

    def fake_shuffle(seq):
        calls.append(list(seq))
        seq.reverse()

    monkeypatch.setattr(manipulation.random, 'shuffle', fake_shuffle)

    assert shuffle('abc') == 'cba'
    assert calls == [['a', 'b', 'c']]


def test_shuffle_preserves_multiset_of_chars():
    original = 'hello world'
    result = shuffle(original)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


def test_shuffle_single_char_unchanged():
    assert shuffle('x') == 'x'


def test_shuffle_identity_shuffle_returns_same_string(monkeypatch):
    monkeypatch.setattr(random, 'shuffle', lambda seq: None)
    assert shuffle('keep order') == 'keep order'


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_its_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_preserves_text():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_removes_simple_bold_tag_with_content():
    assert strip_html('<b>bold</b> text') == ' text'


def test_strip_html_keep_tag_content_removes_only_tags():
    assert strip_html('<b>bold</b> text', keep_tag_content=True) == 'bold text'


def test_strip_html_plain_text_unchanged():
    assert strip_html('no markup here') == 'no markup here'


def test_strip_html_lone_less_than_sign_unchanged():
    assert strip_html('a < b') == 'a < b'


def test_strip_html_empty_string_returns_empty_string():
    assert strip_html('') == ''


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_empty_string_returns_empty_string():
    assert prettify('') == ''


def test_prettify_strips_surrounding_spaces_and_capitalizes():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_capitalizes_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_already_prettified_text_unchanged():
    assert prettify('Hello world.') == 'Hello world.'


def test_prettify_capitalizes_after_sentence_end():
    assert prettify('hello. world') == 'Hello. World'


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello  world') == 'Hello world'


def test_prettify_no_space_before_percent_after_number():
    assert prettify('100 %') == '100%'


def test_prettify_preserves_email_address_content():
    assert prettify('contact john.doe@example.com today') == 'Contact john.doe@example.com today'


def test_prettify_preserves_url_content():
    assert prettify('see https://example.com now') == 'See https://example.com now'


def test_string_formatter_constructor_stores_input():
    formatter = getattr(manipulation, '__StringFormatter')('abc')
    assert formatter.input_string == 'abc'


def test_string_formatter_constructor_rejects_non_string():
    with pytest.raises(InvalidInputError):
        getattr(manipulation, '__StringFormatter')(42)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_documented_example():
    assert asciify('\u00e8\u00e9\u00f9\u00fa\u00f2\u00f3\u00e4\u00e5\u00eb\u00fd\u00f1\u00c5\u00c0\u00c1\u00c7\u00cc\u00cd\u00d1\u00d3\u00cb') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_unchanged():
    assert asciify('hello World 123') == 'hello World 123'


def test_asciify_empty_string_returns_empty_string():
    assert asciify('') == ''


def test_asciify_drops_unrepresentable_chars():
    assert asciify('\u20ac') == ''


def test_asciify_decomposes_ligature_via_nfkd():
    assert asciify('\ufb01') == 'fi'


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_documented_example_with_punctuation_and_digits():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_transliterates_accents():
    assert slugify('M\u00f6nst\u00e9r M\u00e4gn\u00ebt') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Hello World', separator='_') == 'hello_world'


def test_slugify_dot_separator_is_escaped_properly():
    assert slugify('a b', separator='.') == 'a.b'


def test_slugify_collapses_repeated_spaces_into_single_separator():
    assert slugify('a  b') == 'a-b'


def test_slugify_only_punctuation_returns_empty_string():
    assert slugify('!!!') == ''


def test_slugify_empty_string_returns_empty_string():
    assert slugify('') == ''


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', '1', 'yes', 'y', 'TRUE', 'Yes', 'Y', 'tRuE'])
def test_booleanize_positive_values_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', '0', 'no', 'n', '', 'nope', 'truee', ' true', 'true '])
def test_booleanize_other_values_return_false(value):
    assert booleanize(value) is False


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_spaces_on_each_line():
    assert strip_margin('    line 1\n    line 2') == 'line 1\nline 2'


def test_strip_margin_removes_leading_tabs():
    assert strip_margin('\tline 1\n\t\tline 2') == 'line 1\nline 2'


def test_strip_margin_line_without_margin_unchanged():
    assert strip_margin('no margin\n  indented') == 'no margin\nindented'


def test_strip_margin_preserves_empty_lines():
    assert strip_margin('  a\n\n  b') == 'a\n\nb'


def test_strip_margin_empty_string_returns_empty_string():
    assert strip_margin('') == ''


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

def _expected_compressed(text, encoding='utf-8', level=9):
    raw = zlib.compress(text.encode(encoding), level)
    return base64.urlsafe_b64encode(raw).decode(encoding)


def test_compress_matches_zlib_base64_pipeline():
    assert compress('hello world') == _expected_compressed('hello world')


def test_compress_default_level_is_nine():
    text = 'the quick brown fox ' * 10
    assert compress(text) == compress(text, compression_level=9)
    assert compress(text) == _expected_compressed(text, level=9)


def test_compress_level_zero_uses_no_compression_pipeline():
    assert compress('abc', compression_level=0) == _expected_compressed('abc', level=0)


def test_compress_repetitive_input_is_shorter_than_input():
    text = 'a' * 1000
    assert len(compress(text)) < len(text)


def test_compress_latin1_encoding_matches_pipeline():
    assert compress('h\u00e9llo', encoding='latin-1') == _expected_compressed('h\u00e9llo', 'latin-1')


def test_compress_unencodable_text_raises_unicode_encode_error():
    with pytest.raises(UnicodeEncodeError):
        compress('\u00e9', encoding='ascii')


def test_compress_unknown_encoding_raises_lookup_error():
    with pytest.raises(LookupError):
        compress('abc', encoding='no-such-codec')


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        compress('')


@pytest.mark.parametrize('encoding', [None, 123])
def test_compress_non_string_encoding_raises_value_error(encoding):
    with pytest.raises(ValueError, match='Invalid encoding'):
        compress('abc', encoding=encoding)


@pytest.mark.parametrize('level', [-1, 10, 5.0, '5', None])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError, match='compression_level'):
        compress('abc', compression_level=level)


@pytest.mark.parametrize('text', ['hello', 'h\u00e9llo w\u00f6rld \u2713', 'word n1 word n2 word n3'])
def test_decompress_round_trip_utf8(text):
    assert decompress(compress(text)) == text


def test_decompress_round_trip_latin1():
    text = 'h\u00e9llo'
    assert decompress(compress(text, encoding='latin-1'), encoding='latin-1') == text


def test_decompress_known_value():
    assert decompress(_expected_compressed('hello')) == 'hello'


def test_decompress_wrong_encoding_raises_unicode_decode_error():
    value = compress('\u00e9', encoding='latin-1')
    with pytest.raises(UnicodeDecodeError):
        decompress(value, encoding='ascii')


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        decompress('')


@pytest.mark.parametrize('encoding', [None, 123])
def test_decompress_non_string_encoding_raises_value_error(encoding):
    with pytest.raises(ValueError, match='Invalid encoding'):
        decompress('x', encoding=encoding)


def test_decompress_valid_base64_but_not_zlib_raises_zlib_error():
    # base64 of b'hello' is not a zlib stream
    with pytest.raises(zlib.error):
        decompress('aGVsbG8=')


def test_decompress_non_base64_characters_yield_empty_stream_error():
    with pytest.raises(zlib.error):
        decompress('!!!')


def test_decompress_bad_base64_padding_raises_value_error():
    with pytest.raises(ValueError):
        decompress('abc')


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
    (7, 'VII'),
    (8, 'VIII'),
    (9, 'IX'),
    (10, 'X'),
    (14, 'XIV'),
    (40, 'XL'),
    (49, 'XLIX'),
    (50, 'L'),
    (90, 'XC'),
    (100, 'C'),
    (400, 'CD'),
    (500, 'D'),
    (900, 'CM'),
    (1000, 'M'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3888, 'MMMDCCCLXXXVIII'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_integer_values(number, expected):
    assert roman_encode(number) == expected


@pytest.mark.parametrize('text, expected', [
    ('1', 'I'),
    ('2020', 'MMXX'),
    ('3999', 'MMMCMXCIX'),
    ('10', 'X'),
])
def test_roman_encode_string_values(text, expected):
    assert roman_encode(text) == expected


def test_roman_encode_documented_example_37_matches_actual_output():
    # The docstring claims 'XXXVIII', but the code (correctly) yields 'XXXVII' for 37.
    assert roman_encode(37) == 'XXXVII'


@pytest.mark.parametrize('value', [0, 4000, -1, '0', '4000', '-5', 'abc', '', '3.5', None, 3.5])
def test_roman_encode_out_of_range_or_invalid_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_encode(value)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text, expected', [
    ('I', 1),
    ('III', 3),
    ('IV', 4),
    ('V', 5),
    ('VII', 7),
    ('IX', 9),
    ('X', 10),
    ('XIV', 14),
    ('XLIX', 49),
    ('XC', 90),
    ('CD', 400),
    ('CM', 900),
    ('MMXX', 2020),
    ('MCMXCIV', 1994),
    ('MMMCMXCIX', 3999),
])
def test_roman_decode_known_values(text, expected):
    assert roman_decode(text) == expected


def test_roman_decode_is_case_insensitive():
    assert roman_decode('mcmxciv') == 1994


def test_roman_decode_does_not_validate_repeated_subtractive_forms():
    # The decoder performs no canonical-form validation; "IIII" decodes to 4.
    assert roman_decode('IIII') == 4


def test_roman_decode_invalid_token_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token found'):
        roman_decode('ABC')


def test_roman_decode_single_invalid_token_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token found'):
        roman_decode('Z')


@pytest.mark.parametrize('value', ['', '   ', None])
def test_roman_decode_empty_or_non_string_raises_value_error(value):
    with pytest.raises(ValueError, match='non empty string'):
        roman_decode(value)


def test_roman_encode_decode_round_trip_for_all_supported_numbers():
    for number in range(1, 4000):
        encoded = roman_encode(number)
        assert set(encoded) <= set('IVXLCDM')
        assert roman_decode(encoded) == number

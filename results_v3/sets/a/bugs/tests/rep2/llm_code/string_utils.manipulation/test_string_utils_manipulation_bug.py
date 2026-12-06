# -*- coding: utf-8 -*-
"""Regression tests for string_utils.manipulation.

The expectations describe what the current implementation returns or raises.
Some of those results differ from the docstrings (for example booleanize, asciify,
slugify and the roman_encode docstring example). Those tests lock in the actual
behaviour so that any change to it is detected.
"""
import base64
import binascii
import re
import string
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

NON_STRING_VALUES = [123, None, 1.5, ['a'], b'bytes']


# ---------------------------------------------------------------------------
# public API surface
# ---------------------------------------------------------------------------

def test_all_exports_exact_public_api():
    expected = [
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
    assert sorted(manipulation.__all__) == sorted(expected)


@pytest.mark.parametrize('name', manipulation.__all__)
def test_all_exports_are_callable(name):
    assert callable(getattr(manipulation, name))


# ---------------------------------------------------------------------------
# generic InvalidInputError contract for string-only functions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', NON_STRING_VALUES)
@pytest.mark.parametrize(
    'func',
    [
        reverse,
        shuffle,
        strip_html,
        strip_margin,
        booleanize,
        camel_case_to_snake,
        snake_case_to_camel,
        prettify,
        compress,
        decompress,
    ],
)
def test_non_string_input_raises_invalid_input_error(func, value):
    with pytest.raises(InvalidInputError):
        func(value)


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

def test_reverse_simple_word():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_single_char_is_unchanged():
    assert reverse('a') == 'a'


def test_reverse_preserves_non_ascii_chars():
    assert reverse('abcé') == 'écba'


def test_reverse_keeps_spaces_in_place_relative_to_chars():
    assert reverse('a b') == 'b a'


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_returns_string_with_same_characters():
    result = shuffle('hello world')
    assert isinstance(result, str)
    assert len(result) == len('hello world')
    assert sorted(result) == sorted('hello world')


def test_shuffle_uses_random_shuffle_on_char_list(monkeypatch):
    # deterministic stand-in for random.shuffle: reverse the list in place
    monkeypatch.setattr(manipulation.random, 'shuffle', lambda seq: seq.reverse())
    assert shuffle('hello') == 'olleh'


def test_shuffle_empty_string_returns_empty_string(monkeypatch):
    monkeypatch.setattr(manipulation.random, 'shuffle', lambda seq: seq.reverse())
    assert shuffle('') == ''


def test_shuffle_single_char_returns_same_char():
    assert shuffle('x') == 'x'


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_returns_input_when_not_camel_case():
    assert camel_case_to_snake('hello world') == 'hello world'


def test_camel_case_to_snake_returns_input_for_hyphenated_text():
    assert camel_case_to_snake('hello-world') == 'hello-world'


def test_camel_case_to_snake_empty_string_returns_empty_string():
    assert camel_case_to_snake('') == ''


def test_camel_case_to_snake_returns_input_when_is_camel_case_false(monkeypatch):
    monkeypatch.setattr(manipulation, 'is_camel_case', lambda value: False)
    assert camel_case_to_snake('ThisIsCamel') == 'ThisIsCamel'


def test_camel_case_to_snake_drops_matched_chars_and_lowercases(monkeypatch):
    # The replacement callable returns None, which re.sub treats as an empty
    # replacement, so the matched characters are removed and the result lowercased.
    monkeypatch.setattr(manipulation, 'is_camel_case', lambda value: True)
    monkeypatch.setattr(manipulation, 'CAMEL_CASE_REPLACE_RE', re.compile(r'[A-Z]'))
    assert camel_case_to_snake('ThisIsCamel') == 'hissamel'


def test_camel_case_to_snake_separator_argument_is_not_used(monkeypatch):
    monkeypatch.setattr(manipulation, 'is_camel_case', lambda value: True)
    monkeypatch.setattr(manipulation, 'CAMEL_CASE_REPLACE_RE', re.compile(r'[A-Z]'))
    assert camel_case_to_snake('ThisIsCamel', separator='-') == 'hissamel'


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_returns_input_when_already_snake_case():
    assert snake_case_to_camel('the_snake_is_green') == 'the_snake_is_green'


def test_snake_case_to_camel_returns_input_when_already_snake_case_no_upper_first():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'the_snake_is_green'


def test_snake_case_to_camel_returns_input_when_is_snake_case_true(monkeypatch):
    monkeypatch.setattr(manipulation, 'is_snake_case', lambda value, separator='_': True)
    assert snake_case_to_camel('Hello World') == 'Hello World'


def test_snake_case_to_camel_converts_space_separated_text_to_title_case():
    # no underscore present, so the whole string is one token that is title-cased
    assert snake_case_to_camel('the snake is green') == 'The Snake Is Green'


def test_snake_case_to_camel_lowercases_first_token_when_upper_case_first_false():
    assert snake_case_to_camel('the snake is green', upper_case_first=False) == 'the snake is green'


def test_snake_case_to_camel_mixed_separators_keep_hyphen_and_space():
    assert snake_case_to_camel('the-snake is_green') == 'The-Snake IsGreen'


def test_snake_case_to_camel_mixed_separators_no_upper_first():
    assert snake_case_to_camel('the-snake is_green', upper_case_first=False) == 'the-snake isGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake is green', separator='-') == 'TheSnake Is Green'


def test_snake_case_to_camel_skips_empty_tokens():
    assert snake_case_to_camel('the__snake is') == 'TheSnake Is'


def test_snake_case_to_camel_skips_whitespace_only_tokens():
    assert snake_case_to_camel('the_ _snake is') == 'TheSnake Is'


def test_snake_case_to_camel_empty_string_returns_empty_string():
    assert snake_case_to_camel('') == ''


def test_snake_case_to_camel_empty_string_no_upper_first_raises_index_error():
    # no tokens survive filtering, so tokens[0] is out of range
    with pytest.raises(IndexError):
        snake_case_to_camel('', upper_case_first=False)


def test_snake_case_to_camel_whitespace_only_returns_empty_string():
    assert snake_case_to_camel('   ') == ''


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keeps_tag_content_when_requested():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_is_unchanged():
    assert strip_html('plain text') == 'plain text'


def test_strip_html_empty_string_returns_empty_string():
    assert strip_html('') == ''


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_docstring_example():
    raw = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    expected = 'Unprettified string, like this one, will be "prettified". It\'s awesome!'
    assert prettify(raw) == expected


def test_prettify_empty_string_returns_empty_string():
    assert prettify('') == ''


def test_prettify_whitespace_only_returns_empty_string():
    assert prettify('   ') == ''


def test_prettify_capitalizes_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_strips_surrounding_spaces():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_collapses_multiple_inner_spaces():
    assert prettify('hello   world') == 'Hello world'


def test_prettify_percentage_sign_not_preceded_by_space():
    assert prettify('100 %') == '100%'


def test_prettify_saxon_genitive():
    assert prettify("Dave' s dog") == "Dave's dog"


def test_prettify_preserves_email_address():
    assert prettify('write to foo@bar.com today') == 'Write to foo@bar.com today'


def test_prettify_preserves_url():
    assert prettify('see http://example.com/path now') == 'See http://example.com/path now'


# ---------------------------------------------------------------------------
# asciify (is_string check is inverted in the current code)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['', 'abc', 'café'])
def test_asciify_rejects_any_string_due_to_inverted_check(value):
    with pytest.raises(InvalidInputError):
        asciify(value)


@pytest.mark.parametrize('value', [123, None, b'abc'])
def test_asciify_non_string_raises_type_error_from_normalize(value):
    with pytest.raises(TypeError):
        asciify(value)


# ---------------------------------------------------------------------------
# slugify (is_string check is inverted in the current code)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['', 'Top 10 Reasons To Love Dogs!!!', 'x'])
def test_slugify_rejects_any_string_due_to_inverted_check(value):
    with pytest.raises(InvalidInputError):
        slugify(value)


@pytest.mark.parametrize('value', [123, None])
def test_slugify_non_string_raises_attribute_error(value):
    with pytest.raises(AttributeError):
        slugify(value)


# ---------------------------------------------------------------------------
# booleanize (returns the negated membership test)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'value, expected',
    [
        ('true', False),
        ('TRUE', False),
        ('True', False),
        ('1', False),
        ('yes', False),
        ('YES', False),
        ('y', False),
        ('Y', False),
        ('false', True),
        ('nope', True),
        ('no', True),
        ('0', True),
        ('', True),
        (' true', True),
        ('truee', True),
    ],
)
def test_booleanize_returns_negated_membership(value, expected):
    assert booleanize(value) is expected


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_spaces_and_tabs_per_line():
    assert strip_margin('   a\n\tb') == 'a\nb'


def test_strip_margin_keeps_line_breaks_and_trailing_newline():
    assert strip_margin('a\n  b\n') == 'a\nb\n'


def test_strip_margin_keeps_inner_spaces():
    assert strip_margin('  a  b') == 'a  b'


def test_strip_margin_line_without_margin_is_unchanged():
    assert strip_margin('a\nb') == 'a\nb'


def test_strip_margin_empty_string_returns_empty_string():
    assert strip_margin('') == ''


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

def test_compress_matches_zlib_and_urlsafe_base64_pipeline():
    expected = base64.urlsafe_b64encode(zlib.compress(b'hello', 9)).decode('utf-8')
    assert compress('hello') == expected


def test_compress_level_zero_matches_zlib_level_zero():
    expected = base64.urlsafe_b64encode(zlib.compress(b'hello', 0)).decode('utf-8')
    assert compress('hello', compression_level=0) == expected


def test_compress_uses_given_encoding():
    expected = base64.urlsafe_b64encode(
        zlib.compress('héllo'.encode('latin-1'), 9)
    ).decode('latin-1')
    assert compress('héllo', encoding='latin-1') == expected


def test_compress_output_uses_only_urlsafe_base64_alphabet():
    output = compress('word n0 ' * 20)
    allowed = set(string.ascii_letters + string.digits + '-_=')
    assert set(output) <= allowed


def test_compress_reduces_length_of_repetitive_text():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(compress(original)) < len(original)


@pytest.mark.parametrize(
    'original',
    ['hello', 'a', 'héllo wörld ✓', 'word n0 ' * 20],
)
def test_compress_decompress_round_trip(original):
    assert decompress(compress(original)) == original


def test_compress_decompress_round_trip_with_level_zero():
    assert decompress(compress('hello', compression_level=0)) == 'hello'


def test_decompress_round_trip_with_custom_encoding():
    assert decompress(compress('héllo', encoding='latin-1'), encoding='latin-1') == 'héllo'


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        compress('')


def test_compress_invalid_encoding_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        compress('hello', encoding=None)


@pytest.mark.parametrize('level', [-1, 10, '9', 9.0, None])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError, match='Invalid compression_level'):
        compress('hello', compression_level=level)


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        decompress('')


def test_decompress_invalid_encoding_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        decompress('abc', encoding=None)


def test_decompress_incorrect_base64_padding_raises_binascii_error():
    with pytest.raises(binascii.Error):
        decompress('abc')


def test_decompress_non_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'not zlib data').decode('utf-8')
    with pytest.raises(zlib.error):
        decompress(payload)


def test_decompress_non_utf8_payload_raises_unicode_decode_error():
    compressed = compress('é', encoding='latin-1')
    with pytest.raises(UnicodeDecodeError):
        decompress(compressed)


# ---------------------------------------------------------------------------
# roman_encode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'number, expected',
    [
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
        (19, 'XIX'),
        (40, 'XL'),
        (44, 'XLIV'),
        (90, 'XC'),
        (99, 'XCIX'),
        (100, 'C'),
        (400, 'CD'),
        (444, 'CDXLIV'),
        (500, 'D'),
        (900, 'CM'),
        (1000, 'M'),
        (1987, 'MCMLXXXVII'),
        (1994, 'MCMXCIV'),
        (3999, 'MMMCMXCIX'),
    ],
)
def test_roman_encode_integer_values(number, expected):
    assert roman_encode(number) == expected


def test_roman_encode_docstring_example_actual_value():
    # the docstring claims 'XXXVIII', but 37 is encoded as 'XXXVII'
    assert roman_encode(37) == 'XXXVII'


def test_roman_encode_string_input():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_string_input_with_leading_digit_zero_digits():
    assert roman_encode('10') == 'X'


def test_roman_encode_zero_raises_value_error():
    with pytest.raises(ValueError, match='Input must be >= 1'):
        roman_encode(0)


def test_roman_encode_above_upper_bound_raises_value_error():
    with pytest.raises(ValueError, match='Input must be >= 1'):
        roman_encode(4000)


def test_roman_encode_negative_number_raises_value_error():
    with pytest.raises(ValueError):
        roman_encode(-1)


@pytest.mark.parametrize('value', ['abc', '', '3.5', 3.5, 'True'])
def test_roman_encode_non_integer_raises_value_error(value):
    with pytest.raises(ValueError, match='Invalid input, only strings or integers are allowed'):
        roman_encode(value)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'roman, expected',
    [
        ('I', 1),
        ('II', 2),
        ('III', 3),
        ('IV', 4),
        ('V', 5),
        ('VI', 6),
        ('VII', 7),
        ('VIII', 8),
        ('IX', 9),
        ('X', 10),
        ('XI', 11),
        ('XL', 40),
        ('L', 50),
        ('C', 100),
        ('CD', 400),
        ('D', 500),
        ('CM', 900),
        ('M', 1000),
        ('MMXX', 2020),
        ('XXXVII', 37),
        ('MCMXCIV', 1994),
        ('MMMCMXCIX', 3999),
    ],
)
def test_roman_decode_standard_numerals(roman, expected):
    assert roman_decode(roman) == expected


def test_roman_decode_is_case_insensitive():
    assert roman_decode('mcmxciv') == 1994


def test_roman_decode_non_canonical_repeated_i():
    assert roman_decode('IIII') == 4


def test_roman_decode_subtractive_pair_with_larger_first_value():
    # 'IC' is not canonical but the algorithm subtracts: 100 - 1
    assert roman_decode('IC') == 99


def test_roman_decode_thousands_beyond_three_is_not_range_checked():
    assert roman_decode('MMMM') == 4000


def test_roman_decode_unknown_letter_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token found'):
        roman_decode('Z')


def test_roman_decode_partially_valid_string_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token found'):
        roman_decode('ABC')


def test_roman_decode_space_inside_string_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token found'):
        roman_decode('X I')


def test_roman_decode_digit_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token found'):
        roman_decode('1')


def test_roman_decode_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='Input must be a non empty string'):
        roman_decode('')


def test_roman_decode_whitespace_only_raises_value_error():
    with pytest.raises(ValueError, match='Input must be a non empty string'):
        roman_decode('   ')


@pytest.mark.parametrize('value', [123, None])
def test_roman_decode_non_string_raises_value_error(value):
    with pytest.raises(ValueError, match='Input must be a non empty string'):
        roman_decode(value)


@pytest.mark.parametrize('number', [1, 4, 37, 1994, 3999])
def test_roman_encode_decode_round_trip(number):
    assert roman_decode(roman_encode(number)) == number

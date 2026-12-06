# -*- coding: utf-8 -*-
import base64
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


NON_STRINGS = [None, 0, 1, 1.5, [], ['a'], {'a': 1}, b'bytes', ('a',)]

URLSAFE_ALPHABET = set(string.ascii_letters + string.digits + '-_=')


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

EXPECTED_PUBLIC_API = {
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
}


def test_all_exports_exactly_the_public_api():
    assert set(manipulation.__all__) == EXPECTED_PUBLIC_API


@pytest.mark.parametrize('name', sorted(EXPECTED_PUBLIC_API))
def test_all_exported_names_are_callable_attributes(name):
    assert callable(getattr(manipulation, name))


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text, expected', [
    ('', ''),
    ('a', 'a'),
    ('ab', 'ba'),
    ('abc', 'cba'),
    ('hello', 'olleh'),
    ('hello world', 'dlrow olleh'),
])
def test_reverse_returns_chars_in_reverse_order(text, expected):
    assert reverse(text) == expected


def test_reverse_keeps_unicode_chars_intact():
    assert reverse('h\u00e9\u4f60') == '\u4f60\u00e9h'


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_reverse_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        reverse(bad)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text, expected', [
    ('camelCase', 'camel_case'),
    ('camelCaseString', 'camel_case_string'),
])
def test_camel_case_to_snake_converts_camel_case_with_default_separator(text, expected):
    assert camel_case_to_snake(text) == expected


def test_camel_case_to_snake_uses_custom_separator():
    assert camel_case_to_snake('camelCase', '-') == 'camel-case'


def test_camel_case_to_snake_returns_non_camel_input_unchanged():
    assert camel_case_to_snake('Hello World') == 'Hello World'


def test_camel_case_to_snake_returns_snake_input_unchanged():
    assert camel_case_to_snake('snake_case') == 'snake_case'


def test_camel_case_to_snake_empty_string_returns_empty_string():
    assert camel_case_to_snake('') == ''


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_camel_case_to_snake_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(bad)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_upper_cases_first_letter_by_default():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_keeps_first_letter_lower_when_requested():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_uses_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_returns_non_snake_input_unchanged():
    assert snake_case_to_camel('TheSnake') == 'TheSnake'


def test_snake_case_to_camel_returns_plain_sentence_unchanged():
    assert snake_case_to_camel('Hello World') == 'Hello World'


def test_snake_case_to_camel_empty_string_returns_empty_string():
    assert snake_case_to_camel('') == ''


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_snake_case_to_camel_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(bad)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text', ['', 'a', 'hello world', 'aaaa', 'h\u00e9llo \u4f60\u597d'])
def test_shuffle_preserves_multiset_of_chars(text):
    result = shuffle(text)
    assert isinstance(result, str)
    assert sorted(result) == sorted(text)
    assert len(result) == len(text)


def test_shuffle_delegates_ordering_to_random_shuffle(monkeypatch):
    def fake_shuffle(items):
        items.reverse()

    monkeypatch.setattr(manipulation.random, 'shuffle', fake_shuffle)
    assert shuffle('hello') == 'olleh'


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_shuffle_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        shuffle(bad)


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keeps_tag_content_when_requested():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_removes_simple_bold_element_by_default():
    assert strip_html('<b>bold</b>') == ''


def test_strip_html_keeps_simple_bold_content_when_requested():
    assert strip_html('<b>bold</b>', keep_tag_content=True) == 'bold'


@pytest.mark.parametrize('text', ['plain text', '', 'no tags here 1 < 2'])
def test_strip_html_returns_text_without_markup_unchanged(text):
    assert strip_html(text) == text


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_strip_html_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        strip_html(bad)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_uppercases_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_strips_surrounding_spaces():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_uppercases_letter_after_dot():
    assert prettify('hello. world') == 'Hello. World'


def test_prettify_joins_percent_sign_to_preceding_number():
    assert prettify('100 %') == '100%'


def test_prettify_keeps_email_address_intact():
    assert prettify('mail me at john.doe@example.com now') == 'Mail me at john.doe@example.com now'


def test_prettify_empty_string_returns_empty_string():
    assert prettify('') == ''


def test_prettify_whitespace_only_returns_empty_string():
    assert prettify('   ') == ''


def test_prettify_returns_str_type():
    assert isinstance(prettify('abc'), str)


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_prettify_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        prettify(bad)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text, expected', [
    ('abc', 'abc'),
    ('', ''),
    ('Cr\u00e8me Br\u00fbl\u00e9e', 'Creme Brulee'),
    ('\u00e8\u00e9\u00f9\u00fa\u00f2\u00f3\u00e4\u00e5\u00eb\u00fd\u00f1\u00c5\u00c0\u00c1\u00c7\u00cc\u00cd\u00d1\u00d3\u00cb',
     'eeuuooaaeynAAACIINOE'),
])
def test_asciify_translates_to_closest_ascii(text, expected):
    assert asciify(text) == expected


def test_asciify_result_is_ascii_only():
    result = asciify('\u00e8\u00e9 \u00c5ngstr\u00f6m')
    assert result.isascii()


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_asciify_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        asciify(bad)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text, expected', [
    ('Top 10 Reasons To Love Dogs!!!', 'top-10-reasons-to-love-dogs'),
    ('M\u00f6nst\u00e9r M\u00e4gn\u00ebt', 'monster-magnet'),
    ('  Hello   World  ', 'hello-world'),
    ('Hello, World!', 'hello-world'),
    ('a--b', 'a-b'),
    ('', ''),
    ('!!!', ''),
])
def test_slugify_produces_lowercase_hyphenated_ascii(text, expected):
    assert slugify(text) == expected


def test_slugify_uses_custom_separator():
    assert slugify('Hello World', separator='_') == 'hello_world'


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_slugify_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        slugify(bad)


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values_return_true(text):
    assert booleanize(text) is True


@pytest.mark.parametrize('text', ['false', 'FALSE', '0', 'no', 'n', 'nope', ''])
def test_booleanize_other_values_return_false(text):
    assert booleanize(text) is False


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_booleanize_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        booleanize(bad)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_tab_from_each_line():
    assert strip_margin('\tline 1\n\tline 2') == 'line 1\nline 2'


def test_strip_margin_handles_line_without_margin():
    assert strip_margin('a\n\tb') == 'a\nb'


def test_strip_margin_single_line():
    assert strip_margin('\tonly') == 'only'


def test_strip_margin_without_margins_is_unchanged():
    assert strip_margin('line 1\nline 2') == 'line 1\nline 2'


def test_strip_margin_empty_string_returns_empty_string():
    assert strip_margin('') == ''


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_strip_margin_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        strip_margin(bad)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

ROUND_TRIP_SAMPLES = [
    'hello world',
    'a',
    'a' * 1000,
    'h\u00e9llo w\u00f6rld \u2713 \u4f60\u597d',
    'line one\nline two\ttabbed !?',
]


@pytest.mark.parametrize('text', ROUND_TRIP_SAMPLES)
def test_compress_then_decompress_restores_original(text):
    assert decompress(compress(text)) == text


def test_compress_matches_reference_zlib_base64_output():
    expected = base64.urlsafe_b64encode(zlib.compress('hello world'.encode('utf-8'), 9)).decode('ascii')
    assert compress('hello world') == expected


@pytest.mark.parametrize('level', [0, 3, 9])
def test_compress_honours_compression_level(level):
    expected = base64.urlsafe_b64encode(
        zlib.compress('hello world'.encode('utf-8'), level)
    ).decode('ascii')
    assert compress('hello world', compression_level=level) == expected


def test_compress_output_uses_urlsafe_alphabet_only():
    result = compress('some text with \u00e9 and more text ' * 5)
    assert set(result) <= URLSAFE_ALPHABET


def test_compress_reduces_highly_repetitive_input():
    original = 'a' * 1000
    assert len(compress(original)) < len(original)


def test_compress_returns_str_type():
    assert isinstance(compress('abc'), str)


def test_compress_supports_custom_encoding_round_trip():
    text = 'caf\u00e9'
    assert decompress(compress(text, encoding='latin-1'), encoding='latin-1') == text


def test_decompress_with_wrong_encoding_raises_decode_error():
    compressed = compress('\u00e9', encoding='utf-8')
    with pytest.raises(UnicodeDecodeError):
        decompress(compressed, encoding='ascii')


def test_decompress_rejects_data_that_is_not_zlib_compressed():
    not_zlib = base64.urlsafe_b64encode(b'plain text, not compressed').decode('ascii')
    with pytest.raises(zlib.error):
        decompress(not_zlib)


@pytest.mark.parametrize('level', [-1, 10, 100, '9', 9.0, None])
def test_compress_rejects_invalid_compression_level(level):
    with pytest.raises(ValueError):
        compress('abc', compression_level=level)


def test_compress_rejects_empty_string():
    with pytest.raises(ValueError):
        compress('')


def test_compress_rejects_invalid_encoding_type():
    with pytest.raises(ValueError):
        compress('abc', encoding=None)


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_compress_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        compress(bad)


def test_decompress_rejects_empty_string():
    with pytest.raises(ValueError):
        decompress('')


def test_decompress_rejects_invalid_encoding_type():
    with pytest.raises(ValueError):
        decompress('abc', encoding=None)


@pytest.mark.parametrize('bad', NON_STRINGS)
def test_decompress_rejects_non_string_input(bad):
    with pytest.raises(InvalidInputError):
        decompress(bad)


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
    (37, 'XXXVII'),
    (40, 'XL'),
    (49, 'XLIX'),
    (58, 'LVIII'),
    (90, 'XC'),
    (400, 'CD'),
    (900, 'CM'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_integer_input(number, expected):
    assert roman_encode(number) == expected


@pytest.mark.parametrize('text, expected', [
    ('1', 'I'),
    ('37', 'XXXVII'),
    ('2020', 'MMXX'),
    ('3999', 'MMMCMXCIX'),
])
def test_roman_encode_string_input(text, expected):
    assert roman_encode(text) == expected


def test_roman_encode_returns_str_type():
    assert isinstance(roman_encode(12), str)


@pytest.mark.parametrize('value', [0, -1, 4000, 10000])
def test_roman_encode_rejects_out_of_range_integers(value):
    with pytest.raises(ValueError):
        roman_encode(value)


@pytest.mark.parametrize('value', ['0', '4000', '-5'])
def test_roman_encode_rejects_out_of_range_strings(value):
    with pytest.raises(ValueError):
        roman_encode(value)


@pytest.mark.parametrize('value', ['abc', '', '3.5', 3.5, None])
def test_roman_encode_rejects_non_integer_input(value):
    with pytest.raises(ValueError):
        roman_encode(value)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text, expected', [
    ('I', 1),
    ('V', 5),
    ('X', 10),
    ('L', 50),
    ('C', 100),
    ('D', 500),
    ('M', 1000),
])
def test_roman_decode_single_symbols(text, expected):
    assert roman_decode(text) == expected


@pytest.mark.parametrize('text, expected', [
    ('IV', 4),
    ('IX', 9),
    ('XIV', 14),
    ('XL', 40),
    ('XC', 90),
    ('CD', 400),
    ('CM', 900),
    ('VII', 7),
    ('XXXVII', 37),
    ('LVIII', 58),
    ('MMXX', 2020),
    ('MCMXCIV', 1994),
    ('MMMCMXCIX', 3999),
])
def test_roman_decode_valid_numerals(text, expected):
    assert roman_decode(text) == expected


def test_roman_decode_is_case_insensitive():
    assert roman_decode('mcmxciv') == 1994


def test_roman_decode_returns_int_type():
    assert isinstance(roman_decode('X'), int)


@pytest.mark.parametrize('number', [1, 4, 9, 14, 99, 444, 1987, 3999])
def test_roman_decode_inverts_roman_encode(number):
    assert roman_decode(roman_encode(number)) == number


@pytest.mark.parametrize('text', ['', '   ', None, 5])
def test_roman_decode_rejects_empty_or_non_string_input(text):
    with pytest.raises(ValueError):
        roman_decode(text)


def test_roman_decode_rejects_unknown_symbol():
    with pytest.raises(ValueError):
        roman_decode('A')

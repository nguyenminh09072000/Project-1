import base64
import binascii
import random
import string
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
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_api():
    assert set(string_utils.manipulation.__all__) == {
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


def test_module_all_names_are_callable():
    for name in string_utils.manipulation.__all__:
        assert callable(getattr(string_utils.manipulation, name))


# ---------------------------------------------------------------------------
# reverse
# NOTE: the implementation uses the slice step -2, not -1, so only every
# second character (counting from the end) is returned. These are snapshot
# values of the current behaviour.
# ---------------------------------------------------------------------------

def test_reverse_odd_length_string_keeps_every_second_char_from_end():
    assert reverse('hello') == 'olh'


def test_reverse_even_length_string():
    assert reverse('abcd') == 'db'


def test_reverse_three_chars():
    assert reverse('abc') == 'ca'


def test_reverse_two_chars_returns_last_char():
    assert reverse('ab') == 'b'


def test_reverse_single_char_unchanged():
    assert reverse('a') == 'a'


def test_reverse_empty_string_returns_empty():
    assert reverse('') == ''


@pytest.mark.parametrize('value', [None, 123, ['a', 'b']])
def test_reverse_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        reverse(value)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_camel_input_returned_unchanged():
    assert camel_case_to_snake('someVarName') == 'someVarName'


def test_camel_case_to_snake_camel_input_ignores_separator():
    assert camel_case_to_snake('someVarName', separator='-') == 'someVarName'


def test_camel_case_to_snake_converts_mixed_input_default_separator():
    assert camel_case_to_snake('fooBar_baz') == 'foo_bar_baz'


def test_camel_case_to_snake_converts_mixed_input_custom_separator():
    assert camel_case_to_snake('fooBar_baz', separator='-') == 'foo-bar_baz'


def test_camel_case_to_snake_lowercase_input_unchanged():
    assert camel_case_to_snake('hello') == 'hello'


def test_camel_case_to_snake_capitalised_words_are_lowercased():
    assert camel_case_to_snake('Hello World') == 'hello world'


def test_camel_case_to_snake_empty_string():
    assert camel_case_to_snake('') == ''


@pytest.mark.parametrize('value', [None, 42])
def test_camel_case_to_snake_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(value)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# The string-type guard is inverted in the implementation (it raises for
# strings and proceeds for non-strings), so the conversion body is only
# reachable when the guard is patched out.
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_string_input_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        snake_case_to_camel('the_snake_is_green')


def test_snake_case_to_camel_empty_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        snake_case_to_camel('')


@pytest.mark.parametrize('value', [None, 42])
def test_snake_case_to_camel_non_string_returned_unchanged(value):
    assert snake_case_to_camel(value) == value


def test_snake_case_to_camel_conversion_upper_first(monkeypatch):
    monkeypatch.setattr('string_utils.manipulation.is_string', lambda obj: False)
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_conversion_lower_first(monkeypatch):
    monkeypatch.setattr('string_utils.manipulation.is_string', lambda obj: False)
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_conversion_custom_separator(monkeypatch):
    monkeypatch.setattr('string_utils.manipulation.is_string', lambda obj: False)
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_uses_random_shuffle(monkeypatch):
    monkeypatch.setattr(random, 'shuffle', lambda seq: seq.reverse())
    assert shuffle('abc') == 'cba'


def test_shuffle_preserves_characters_and_length():
    original = 'hello world'
    result = shuffle(original)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string():
    assert shuffle('') == ''


def test_shuffle_single_char():
    assert shuffle('x') == 'x'


@pytest.mark.parametrize('value', [None, 5])
def test_shuffle_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        shuffle(value)


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keeps_tag_content_when_requested():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_explicit_false_matches_default():
    value = 'test: <a href="foo/bar">click here</a>'
    assert strip_html(value, keep_tag_content=False) == strip_html(value)


def test_strip_html_plain_text_unchanged():
    assert strip_html('no tags here') == 'no tags here'


def test_strip_html_empty_string():
    assert strip_html('') == ''


@pytest.mark.parametrize('value', [None, 1])
def test_strip_html_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        strip_html(value)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_documented_example():
    raw = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(raw) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_uppercases_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_empty_string():
    assert prettify('') == ''


@pytest.mark.parametrize('value', [None, 3])
def test_prettify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        prettify(value)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_unchanged():
    assert asciify('abc XYZ 123') == 'abc XYZ 123'


def test_asciify_empty_string():
    assert asciify('') == ''


def test_asciify_unrepresentable_chars_are_dropped():
    assert asciify('\u20ac') == ''


def test_asciify_compatibility_ligature_is_decomposed():
    # U+FB01 LATIN SMALL LIGATURE FI decomposes to 'fi' under NFKD
    assert asciify('\ufb01') == 'fi'


@pytest.mark.parametrize('value', [None, 1.5])
def test_asciify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        asciify(value)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_documented_example_punctuation_and_case():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_documented_example_accents():
    assert slugify('Mönstér Mägnët') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Hello World', '_') == 'hello_world'


def test_slugify_collapses_repeated_spaces_into_one_separator():
    assert slugify('a  b') == 'a-b'


def test_slugify_only_punctuation_returns_empty():
    assert slugify('!!!') == ''


def test_slugify_empty_string():
    assert slugify('') == ''


@pytest.mark.parametrize('value', [None, 7])
def test_slugify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        slugify(value)


# ---------------------------------------------------------------------------
# booleanize
# NOTE: the implementation returns "not in" the positive set, so the result is
# inverted relative to the docstring. These are snapshot values.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', '1', 'yes', 'Yes', 'y', 'Y'])
def test_booleanize_positive_words_return_false(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('value', ['false', 'no', '0', 'n', '', 'nope', 'yes '])
def test_booleanize_other_strings_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', [None, 1, True])
def test_booleanize_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        booleanize(value)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_spaces_on_each_line():
    assert strip_margin('  line 1\n  line 2') == 'line 1\nline 2'


def test_strip_margin_line_without_margin_unchanged():
    assert strip_margin('a') == 'a'


def test_strip_margin_preserves_trailing_newline():
    assert strip_margin('x\n') == 'x\n'


def test_strip_margin_only_newline():
    assert strip_margin('\n') == '\n'


def test_strip_margin_empty_string():
    assert strip_margin('') == ''


@pytest.mark.parametrize('value', [None, 0])
def test_strip_margin_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        strip_margin(value)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

URLSAFE_B64_ALPHABET = set(string.ascii_letters + string.digits + '-_=')


def test_compress_matches_zlib_plus_urlsafe_base64():
    expected = base64.urlsafe_b64encode(zlib.compress(b'hello', 9)).decode('utf-8')
    assert compress('hello') == expected


def test_compress_output_uses_urlsafe_alphabet():
    out = compress('some text to compress ' * 5)
    assert set(out) <= URLSAFE_B64_ALPHABET


def test_compress_level_zero_uses_stored_zlib_header():
    header = base64.urlsafe_b64decode(compress('hello', compression_level=0))[:2]
    assert header == b'\x78\x01'


def test_compress_level_nine_uses_best_zlib_header():
    header = base64.urlsafe_b64decode(compress('hello', compression_level=9))[:2]
    assert header == b'\x78\xda'


@pytest.mark.parametrize('level', range(10))
def test_compress_decompress_round_trip_all_levels(level):
    text = 'word n{} '.format(level) * 10
    assert decompress(compress(text, compression_level=level)) == text


def test_compress_decompress_round_trip_latin1():
    assert decompress(compress('café', encoding='latin-1'), encoding='latin-1') == 'café'


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        compress('')


def test_compress_empty_check_precedes_encoding_check():
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        compress('', encoding=None)


@pytest.mark.parametrize('value', [None, b'bytes'])
def test_compress_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        compress(value)


def test_compress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        compress('abc', encoding=None)


@pytest.mark.parametrize('level', [-1, 10, '9', None])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError, match='Invalid compression_level'):
        compress('abc', compression_level=level)


def test_compress_unencodable_text_raises_unicode_encode_error():
    with pytest.raises(UnicodeEncodeError):
        compress('é', encoding='ascii')


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        decompress('')


def test_decompress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        decompress('abc', encoding=None)


@pytest.mark.parametrize('value', [None, b'bytes'])
def test_decompress_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        decompress(value)


def test_decompress_malformed_base64_raises_binascii_error():
    with pytest.raises(binascii.Error):
        decompress('abc')


def test_decompress_non_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'not zlib data').decode('ascii')
    with pytest.raises(zlib.error):
        decompress(payload)


def test_decompress_only_invalid_alphabet_chars_raises_zlib_error():
    # non-alphabet characters are discarded, leaving empty compressed data
    with pytest.raises(zlib.error):
        decompress('!!!')


def test_decompress_invalid_utf8_raises_unicode_decode_error():
    payload = base64.urlsafe_b64encode(zlib.compress(b'\xff\xfe\xfd', 9)).decode('ascii')
    with pytest.raises(UnicodeDecodeError):
        decompress(payload)


def test_decompress_same_bytes_decoded_with_latin1_succeeds():
    payload = base64.urlsafe_b64encode(zlib.compress(b'\xff\xfe\xfd', 9)).decode('ascii')
    assert decompress(payload, encoding='latin-1') == '\xff\xfe\xfd'


# ---------------------------------------------------------------------------
# roman_encode
# ---------------------------------------------------------------------------

ENCODE_CASES = [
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
    (11, 'XI'),
    (14, 'XIV'),
    (19, 'XIX'),
    (20, 'XX'),
    (37, 'XXXVII'),
    (40, 'XL'),
    (49, 'XLIX'),
    (50, 'L'),
    (58, 'LVIII'),
    (90, 'XC'),
    (99, 'XCIX'),
    (100, 'C'),
    (400, 'CD'),
    (500, 'D'),
    (900, 'CM'),
    (1000, 'M'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (2999, 'MMCMXCIX'),
    (3888, 'MMMDCCCLXXXVIII'),
    (3999, 'MMMCMXCIX'),
]


@pytest.mark.parametrize('number, expected', ENCODE_CASES)
def test_roman_encode_integer_input(number, expected):
    assert roman_encode(number) == expected


@pytest.mark.parametrize('number, expected', ENCODE_CASES)
def test_roman_encode_string_input(number, expected):
    assert roman_encode(str(number)) == expected


def test_roman_encode_documented_string_example():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_lower_bound_zero_raises():
    with pytest.raises(ValueError, match='Input must be >= 1 and <= 3999'):
        roman_encode(0)


def test_roman_encode_lower_bound_zero_string_raises():
    with pytest.raises(ValueError, match='Input must be >= 1 and <= 3999'):
        roman_encode('0')


def test_roman_encode_upper_bound_exceeded_raises():
    with pytest.raises(ValueError, match='Input must be >= 1 and <= 3999'):
        roman_encode(4000)


def test_roman_encode_upper_bound_exceeded_string_raises():
    with pytest.raises(ValueError, match='Input must be >= 1 and <= 3999'):
        roman_encode('4000')


def test_roman_encode_negative_number_raises_value_error():
    with pytest.raises(ValueError):
        roman_encode(-5)


@pytest.mark.parametrize('value', ['abc', '1.5', None])
def test_roman_encode_invalid_input_raises(value):
    with pytest.raises(ValueError, match='Invalid input'):
        roman_encode(value)


# ---------------------------------------------------------------------------
# roman_decode
# NOTE: decode() first passes the input through reverse(), which uses a slice
# step of -2. The values below are snapshot results of the current behaviour,
# which differ from standard Roman numeral values in several cases.
# ---------------------------------------------------------------------------

DECODE_CASES = [
    ('I', 1),
    ('II', 1),
    ('III', 2),
    ('IV', 5),
    ('V', 5),
    ('VI', 1),
    ('VII', 6),
    ('IX', 10),
    ('X', 10),
    ('XX', 10),
    ('XXX', 20),
    ('XIV', 15),
    ('LVIII', 52),
    ('MCMXC', 2100),
    ('MMXX', 1010),
    ('MMMCMXCIX', 3110),
]


@pytest.mark.parametrize('numeral, expected', DECODE_CASES)
def test_roman_decode_snapshot_values(numeral, expected):
    assert roman_decode(numeral) == expected


def test_roman_decode_is_case_insensitive():
    assert roman_decode('vii') == 6


@pytest.mark.parametrize('value', ['', '   ', None, 5])
def test_roman_decode_empty_or_non_string_raises(value):
    with pytest.raises(ValueError, match='Input must be a non empty string'):
        roman_decode(value)


def test_roman_decode_unknown_symbol_raises():
    with pytest.raises(ValueError, match='Invalid token found: "A"'):
        roman_decode('A')


def test_roman_decode_unknown_symbol_after_reverse_raises():
    # reverse('XIIZ') keeps 'Z' as the first token to be parsed
    with pytest.raises(ValueError, match='Invalid token found: "Z"'):
        roman_decode('XIIZ')

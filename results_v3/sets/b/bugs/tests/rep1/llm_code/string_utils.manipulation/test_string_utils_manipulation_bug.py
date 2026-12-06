import base64
import random
import re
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


def _expected_compress(text, level=9, encoding='utf-8'):
    # reference pipeline: zlib -> urlsafe base64 -> str
    raw = zlib.compress(text.encode(encoding), level)
    return base64.urlsafe_b64encode(raw).decode(encoding)


# ---------------------------------------------------------------- module API

def test_module_all_lists_public_api():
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


# ---------------------------------------------------------------- reverse
# NOTE: the implementation uses input_string[::-2] (step -2), not [::-1].
# These tests lock in the current behaviour.

def test_reverse_uses_step_of_minus_two():
    assert reverse('hello') == 'olh'


def test_reverse_two_chars_returns_last_char():
    assert reverse('ab') == 'b'


def test_reverse_three_chars():
    assert reverse('abc') == 'ca'


def test_reverse_single_char():
    assert reverse('a') == 'a'


def test_reverse_empty_string():
    assert reverse('') == ''


def test_reverse_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        reverse(123)


# ---------------------------------------------------------------- camel_case_to_snake

def test_camel_case_to_snake_converts_camel_string():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('ThisIsACamelStringTest', separator='-') == 'this-is-a-camel-case-string-test'


def test_camel_case_to_snake_snake_string_returned_unchanged():
    assert camel_case_to_snake('snake_case_string') == 'snake_case_string'


def test_camel_case_to_snake_string_with_space_returned_unchanged():
    assert camel_case_to_snake('hello world') == 'hello world'


def test_camel_case_to_snake_empty_string_returned_unchanged():
    assert camel_case_to_snake('') == ''


def test_camel_case_to_snake_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(123)


# ---------------------------------------------------------------- snake_case_to_camel
# NOTE: the type guard is inverted (`if is_string(...): raise`), so every string
# raises and non-strings are returned unchanged.

@pytest.mark.parametrize('value', ['the_snake_is_green', 'plain', ''])
def test_snake_case_to_camel_string_input_raises(value):
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(value)


def test_snake_case_to_camel_string_input_raises_with_upper_case_first_false():
    with pytest.raises(InvalidInputError):
        snake_case_to_camel('the_snake', upper_case_first=False)


def test_snake_case_to_camel_string_input_raises_with_custom_separator():
    with pytest.raises(InvalidInputError):
        snake_case_to_camel('the-snake', separator='-')


def test_snake_case_to_camel_none_returned_unchanged():
    assert snake_case_to_camel(None) is None


def test_snake_case_to_camel_int_returned_unchanged():
    assert snake_case_to_camel(123) == 123


# ---------------------------------------------------------------- shuffle

def test_shuffle_delegates_to_random_shuffle(monkeypatch):
    calls = []

    def fake_shuffle(items):
        calls.append(len(items))
        items.reverse()

    monkeypatch.setattr(random, 'shuffle', fake_shuffle)
    assert shuffle('abc') == 'cba'
    assert calls == [3]


def test_shuffle_preserves_characters_and_length():
    original = 'hello world'
    result = shuffle(original)
    assert isinstance(result, str)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string():
    assert shuffle('') == ''


def test_shuffle_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        shuffle(['a', 'b'])


# ---------------------------------------------------------------- strip_html
# NOTE: the type guard is inverted (`if is_string(...): raise`), so every string
# raises; non-strings reach re.sub and fail with a plain TypeError.

def test_strip_html_string_input_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        strip_html('test: <a href="foo/bar">click here</a>')


def test_strip_html_plain_string_input_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        strip_html('no tags here')


def test_strip_html_non_string_int_raises_type_error():
    with pytest.raises(TypeError) as exc_info:
        strip_html(123)
    assert not isinstance(exc_info.value, InvalidInputError)


def test_strip_html_non_string_with_keep_tag_content_raises_type_error():
    with pytest.raises(TypeError) as exc_info:
        strip_html(123, keep_tag_content=True)
    assert not isinstance(exc_info.value, InvalidInputError)


# ---------------------------------------------------------------- prettify

def test_prettify_capitalises_first_letter():
    assert prettify('hello') == 'Hello'


def test_prettify_empty_string():
    assert prettify('') == ''


def test_prettify_capitalises_after_sentence_end():
    assert prettify('hello. world') == 'Hello. World'


def test_prettify_preserves_url_placeholder():
    assert prettify('visit https://example.com today') == 'Visit https://example.com today'


def test_prettify_preserves_email_placeholder():
    assert prettify('contact john@example.com') == 'Contact john@example.com'


def test_prettify_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        prettify(123)


# ---------------------------------------------------------------- asciify

def test_asciify_strips_accents():
    assert asciify('café') == 'cafe'


def test_asciify_mixed_words():
    assert asciify('Mönstér Mägnët') == 'Monster Magnet'


def test_asciify_docstring_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_expands_compatibility_ligature():
    assert asciify('ﬁ') == 'fi'


def test_asciify_drops_untranslatable_chars():
    assert asciify('日本') == ''


def test_asciify_plain_ascii_unchanged():
    assert asciify('plain text 123') == 'plain text 123'


def test_asciify_empty_string():
    assert asciify('') == ''


def test_asciify_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        asciify(b'bytes')


# ---------------------------------------------------------------- slugify
# NOTE: the code computes `re.escape(separator) - r'+'` (subtraction instead of
# concatenation), so every valid call fails with TypeError after the guard.

def test_slugify_valid_string_raises_type_error():
    with pytest.raises(TypeError, match='unsupported operand'):
        slugify('Top 10 Reasons To Love Dogs!!!')


def test_slugify_empty_string_raises_type_error():
    with pytest.raises(TypeError, match='unsupported operand'):
        slugify('')


def test_slugify_custom_separator_raises_type_error():
    with pytest.raises(TypeError, match='unsupported operand'):
        slugify('hello world', separator='_')


def test_slugify_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        slugify(42)


# ---------------------------------------------------------------- booleanize

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', '0', 'no', 'n', '', 'nope', 'True ', ' yes'])
def test_booleanize_other_values_are_false(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('value', [True, 1, None])
def test_booleanize_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        booleanize(value)


# ---------------------------------------------------------------- strip_margin

def test_strip_margin_removes_leading_indentation():
    assert strip_margin('    a\n    b') == 'a\nb'


def test_strip_margin_keeps_unindented_lines():
    assert strip_margin('a\n  b') == 'a\nb'


def test_strip_margin_single_line():
    assert strip_margin('   x') == 'x'


def test_strip_margin_empty_string():
    assert strip_margin('') == ''


def test_strip_margin_only_newline_preserved():
    assert strip_margin('\n') == '\n'


def test_strip_margin_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        strip_margin(None)


# ---------------------------------------------------------------- compress

@pytest.mark.parametrize('text', [
    'a',
    'hello world',
    ' '.join('word n{}'.format(n) for n in range(20)),
    'héllo wörld ✓',
])
def test_compress_matches_zlib_base64_pipeline(text):
    assert compress(text) == _expected_compress(text)


def test_compress_default_level_is_nine():
    assert compress('abc') == compress('abc', 'utf-8', 9)


@pytest.mark.parametrize('level', [0, 1, 5, 9])
def test_compress_accepts_levels_zero_to_nine(level):
    text = 'word n1 word n2 word n3'
    assert compress(text, compression_level=level) == _expected_compress(text, level)


def test_compress_output_is_str_and_url_safe():
    out = compress('hello world')
    assert isinstance(out, str)
    assert re.fullmatch(r'[A-Za-z0-9_\-=]+', out) is not None


def test_compress_is_deterministic():
    assert compress('same input') == compress('same input')


def test_compress_level_zero_is_longer_than_level_nine_for_repetitive_text():
    text = 'a' * 1000
    assert len(compress(text, compression_level=0)) > len(compress(text, compression_level=9))


@pytest.mark.parametrize('level', [-1, 10, 9.0, '5', None])
def test_compress_invalid_level_raises_value_error(level):
    with pytest.raises(ValueError, match='Invalid compression_level'):
        compress('abc', compression_level=level)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        compress('')


@pytest.mark.parametrize('value', [123, b'bytes', None])
def test_compress_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        compress(value)


@pytest.mark.parametrize('encoding', [None, 5])
def test_compress_non_string_encoding_raises_value_error(encoding):
    with pytest.raises(ValueError, match='Invalid encoding'):
        compress('abc', encoding=encoding)


def test_compress_unknown_codec_raises_lookup_error():
    with pytest.raises(LookupError):
        compress('abc', 'no-such-codec')


def test_compress_latin1_encoding_matches_pipeline():
    text = 'café'
    assert compress(text, encoding='latin-1') == _expected_compress(text, 9, 'latin-1')


# ---------------------------------------------------------------- decompress

@pytest.mark.parametrize('text', ['a', 'hello world', 'héllo wörld ✓', 'x' * 500])
def test_decompress_round_trip_default_encoding(text):
    assert decompress(compress(text)) == text


def test_decompress_round_trip_utf16():
    text = 'héllo'
    assert decompress(compress(text, encoding='utf-16'), encoding='utf-16') == text


def test_decompress_round_trip_latin1():
    text = 'café'
    assert decompress(compress(text, encoding='latin-1'), encoding='latin-1') == text


def test_decompress_known_payload_from_stdlib():
    payload = _expected_compress('stdlib payload', 6)
    assert decompress(payload) == 'stdlib payload'


def test_decompress_wrong_encoding_raises_unicode_error():
    payload = compress('abc', encoding='utf-16')
    with pytest.raises(UnicodeDecodeError):
        decompress(payload)


def test_decompress_non_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'notzlib').decode('ascii')
    with pytest.raises(zlib.error):
        decompress(payload)


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        decompress('')


@pytest.mark.parametrize('value', [123, b'bytes', None])
def test_decompress_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        decompress(value)


@pytest.mark.parametrize('encoding', [None, 5])
def test_decompress_non_string_encoding_raises_value_error(encoding):
    with pytest.raises(ValueError, match='Invalid encoding'):
        decompress('abc', encoding=encoding)


# ---------------------------------------------------------------- roman_encode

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
    (19, 'XIX'),
    (37, 'XXXVII'),
    (40, 'XL'),
    (44, 'XLIV'),
    (90, 'XC'),
    (99, 'XCIX'),
    (400, 'CD'),
    (499, 'CDXCIX'),
    (900, 'CM'),
    (999, 'CMXCIX'),
    (1000, 'M'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_integer_values(number, expected):
    assert roman_encode(number) == expected


@pytest.mark.parametrize('text, expected', [
    ('1', 'I'),
    ('2020', 'MMXX'),
    ('3999', 'MMMCMXCIX'),
])
def test_roman_encode_string_values(text, expected):
    assert roman_encode(text) == expected


@pytest.mark.parametrize('number', [0, '0', 4000, '4000'])
def test_roman_encode_out_of_range_raises_value_error(number):
    with pytest.raises(ValueError, match='Input must be >= 1 and <= 3999'):
        roman_encode(number)


def test_roman_encode_negative_raises_value_error():
    with pytest.raises(ValueError):
        roman_encode(-1)


@pytest.mark.parametrize('value', ['abc', 3.5, '3.5', None])
def test_roman_encode_non_integer_raises_value_error(value):
    with pytest.raises(ValueError, match='Invalid input, only strings or integers are allowed'):
        roman_encode(value)


# ---------------------------------------------------------------- roman_decode
# NOTE: decode() reverses its input with reverse(), which uses step -2, so only
# every other character from the end is actually parsed. These expectations
# reflect the current (buggy) results.

@pytest.mark.parametrize('text, expected', [
    ('I', 1),
    ('V', 5),
    ('X', 10),
    ('L', 50),
    ('C', 100),
    ('D', 500),
    ('M', 1000),
    ('III', 2),
    ('IV', 5),
    ('IX', 10),
    ('VII', 6),
    ('MMM', 2000),
    ('MCMXCIV', 2105),
    ('MMXX', 1010),
    ('IAX', 9),
    ('vii', 6),
])
def test_roman_decode_current_results(text, expected):
    assert roman_decode(text) == expected


def test_roman_decode_invalid_token_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token found: "A"'):
        roman_decode('A')


def test_roman_decode_invalid_token_in_parsed_positions_raises():
    # reversed (step -2) view of 'ABC' is 'CA', so 'A' is the token that fails
    with pytest.raises(ValueError, match='Invalid token found: "A"'):
        roman_decode('ABC')


@pytest.mark.parametrize('value', ['', '   ', None, 123])
def test_roman_decode_non_full_string_raises_value_error(value):
    with pytest.raises(ValueError, match='Input must be a non empty string'):
        roman_decode(value)

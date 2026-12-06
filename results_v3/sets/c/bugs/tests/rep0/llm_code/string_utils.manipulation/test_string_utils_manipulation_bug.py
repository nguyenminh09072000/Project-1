import base64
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


def _expected_compressed(data: bytes, level: int = 9) -> str:
    # reference implementation of the documented pipeline: zlib -> urlsafe base64 -> str
    return base64.urlsafe_b64encode(zlib.compress(data, level)).decode('utf-8')


# ---------------------------------------------------------------------------
# reverse
# NOTE: the implementation uses input_string[::-2], i.e. every second char
# starting from the last one. These tests lock in that current behaviour.
# ---------------------------------------------------------------------------

def test_reverse_takes_every_second_char_from_end_odd_length():
    assert reverse('hello') == 'olh'


def test_reverse_takes_every_second_char_from_end_even_length():
    assert reverse('abcd') == 'db'


def test_reverse_six_chars():
    assert reverse('abcdef') == 'fdb'


def test_reverse_single_char_returned_unchanged():
    assert reverse('a') == 'a'


def test_reverse_two_chars_returns_last_char_only():
    assert reverse('ab') == 'b'


def test_reverse_empty_string():
    assert reverse('') == ''


def test_reverse_rejects_none():
    with pytest.raises(InvalidInputError):
        reverse(None)


def test_reverse_rejects_int():
    with pytest.raises(InvalidInputError):
        reverse(123)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_converts_pascal_case():
    assert camel_case_to_snake('CamelCase') == 'camel_case'


def test_camel_case_to_snake_converts_multiple_words():
    assert camel_case_to_snake('CamelCaseString') == 'camel_case_string'


def test_camel_case_to_snake_single_capitalised_word():
    assert camel_case_to_snake('Camel') == 'camel'


def test_camel_case_to_snake_valid_camel_case_is_returned_unchanged():
    assert camel_case_to_snake('camelCase') == 'camelCase'


def test_camel_case_to_snake_snake_case_input_is_unchanged():
    assert camel_case_to_snake('snake_case') == 'snake_case'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('CamelCase', separator='-') == 'camel-case'


def test_camel_case_to_snake_custom_separator_ignored_for_valid_camel_case():
    assert camel_case_to_snake('camelCase', separator='-') == 'camelCase'


def test_camel_case_to_snake_empty_string():
    assert camel_case_to_snake('') == ''


def test_camel_case_to_snake_rejects_none():
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(None)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# NOTE: the string guard is inverted in the implementation (`if is_string(...)
# raise`), so every str input currently raises InvalidInputError. The
# conversion logic is only reachable when the guard is bypassed, which the
# monkeypatched tests below do.
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_valid_string_currently_raises():
    with pytest.raises(InvalidInputError):
        snake_case_to_camel('the_snake_is_green')


def test_snake_case_to_camel_empty_string_currently_raises():
    with pytest.raises(InvalidInputError):
        snake_case_to_camel('')


def test_snake_case_to_camel_none_is_returned_unchanged():
    assert snake_case_to_camel(None) is None


def test_snake_case_to_camel_int_is_returned_unchanged():
    assert snake_case_to_camel(123) == 123


def test_snake_case_to_camel_conversion_logic_with_string_guard_bypassed(monkeypatch):
    # Bypass only the (inverted) str guard so the token logic can be exercised.
    monkeypatch.setattr(manipulation, 'is_string', lambda value: False)
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_first_with_string_guard_bypassed(monkeypatch):
    monkeypatch.setattr(manipulation, 'is_string', lambda value: False)
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_non_snake_input_returned_unchanged_with_string_guard_bypassed(monkeypatch):
    monkeypatch.setattr(manipulation, 'is_string', lambda value: False)
    assert snake_case_to_camel('NotSnake') == 'NotSnake'


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_preserves_characters_and_length():
    original = 'hello world'
    result = shuffle(original)
    assert isinstance(result, str)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string():
    assert shuffle('') == ''


def test_shuffle_uses_random_shuffle_on_char_list(monkeypatch):
    # deterministic: replace random.shuffle with an in-place reversal
    monkeypatch.setattr(manipulation.random, 'shuffle', lambda seq: seq.reverse())
    assert shuffle('abc') == 'cba'


def test_shuffle_rejects_none():
    with pytest.raises(InvalidInputError):
        shuffle(None)


def test_shuffle_rejects_list():
    with pytest.raises(InvalidInputError):
        shuffle(['a', 'b'])


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_its_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keeps_tag_content_when_requested():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_removes_simple_element_with_content_by_default():
    assert strip_html('<b>bold</b> text') == ' text'


def test_strip_html_plain_text_unchanged():
    assert strip_html('no tags here') == 'no tags here'


def test_strip_html_empty_string():
    assert strip_html('') == ''


def test_strip_html_rejects_none():
    with pytest.raises(InvalidInputError):
        strip_html(None)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_capitalises_first_letter_and_keeps_words():
    assert prettify('hello world') == 'Hello world'


def test_prettify_collapses_spaces_and_strips_edges():
    assert prettify('  hello   world  ') == 'Hello world'


def test_prettify_empty_string():
    assert prettify('') == ''


def test_prettify_whitespace_only_becomes_empty():
    assert prettify('   ') == ''


def test_prettify_documented_example():
    raw = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(raw) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_preserves_email_address_untouched():
    assert prettify('contact foo.bar@example.com today') == 'Contact foo.bar@example.com today'


def test_prettify_rejects_none():
    with pytest.raises(InvalidInputError):
        prettify(None)


def test_prettify_rejects_int():
    with pytest.raises(InvalidInputError):
        prettify(42)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_accented_word():
    assert asciify('café') == 'cafe'


def test_asciify_ascii_input_unchanged():
    assert asciify('abc XYZ 123') == 'abc XYZ 123'


def test_asciify_ligature_is_decomposed():
    assert asciify('\ufb01') == 'fi'


def test_asciify_unrepresentable_char_is_dropped():
    assert asciify('a\u20acb') == 'ab'


def test_asciify_empty_string():
    assert asciify('') == ''


def test_asciify_rejects_none():
    with pytest.raises(InvalidInputError):
        asciify(None)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_documented_example_punctuation_and_case():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_documented_example_accents():
    assert slugify('Mönstér Mägnët') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Hello World', separator='_') == 'hello_world'


def test_slugify_collapses_whitespace_and_strips_edges():
    assert slugify('  Hello   World  ') == 'hello-world'


def test_slugify_underscore_is_treated_as_separator_character():
    assert slugify('foo_bar') == 'foo-bar'


def test_slugify_only_punctuation_becomes_empty():
    assert slugify('!!!') == ''


def test_slugify_empty_string():
    assert slugify('') == ''


def test_slugify_rejects_none():
    with pytest.raises(InvalidInputError):
        slugify(None)


# ---------------------------------------------------------------------------
# booleanize
# NOTE: the implementation returns `lower() not in (...)`, so the result is
# inverted relative to the docstring: "true"/"1"/"yes"/"y" currently give False.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_words_currently_return_false(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('value', ['false', 'nope', '0', 'no', 'n', '', 'yes '])
def test_booleanize_other_strings_currently_return_true(value):
    assert booleanize(value) is True


def test_booleanize_rejects_none():
    with pytest.raises(InvalidInputError):
        booleanize(None)


def test_booleanize_rejects_bool():
    with pytest.raises(InvalidInputError):
        booleanize(True)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_spaces_on_each_line():
    assert strip_margin('    line 1\n    line 2') == 'line 1\nline 2'


def test_strip_margin_removes_leading_tabs_on_each_line():
    assert strip_margin('\t\tline 1\n\t\tline 2') == 'line 1\nline 2'


def test_strip_margin_unindented_text_unchanged():
    assert strip_margin('no margin') == 'no margin'


def test_strip_margin_preserves_empty_lines():
    assert strip_margin('a\n\nb') == 'a\n\nb'


def test_strip_margin_preserves_trailing_newline():
    assert strip_margin('  a\n') == 'a\n'


def test_strip_margin_empty_string():
    assert strip_margin('') == ''


def test_strip_margin_rejects_none():
    with pytest.raises(InvalidInputError):
        strip_margin(None)


# ---------------------------------------------------------------------------
# compress
# ---------------------------------------------------------------------------

def test_compress_default_level_matches_zlib_base64_pipeline():
    assert compress('hello') == _expected_compressed(b'hello', 9)


def test_compress_level_zero_matches_zlib_stored_pipeline():
    assert compress('hello', compression_level=0) == _expected_compressed(b'hello', 0)


def test_compress_level_nine_explicit_matches_default():
    assert compress('hello', compression_level=9) == compress('hello')


def test_compress_latin1_encoding_matches_reference():
    expected = _expected_compressed('héllo'.encode('latin-1'), 9)
    assert compress('héllo', encoding='latin-1') == expected


def test_compress_repeated_text_is_shorter_than_input():
    text = 'abc ' * 500
    assert len(compress(text)) < len(text)


def test_compress_rejects_none():
    with pytest.raises(InvalidInputError):
        compress(None)


def test_compress_rejects_bytes():
    with pytest.raises(InvalidInputError):
        compress(b'hello')


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


def test_compress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError):
        compress('a', encoding=None)


@pytest.mark.parametrize('level', [-1, 10, '9', 9.0])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError):
        compress('hello', compression_level=level)


def test_compress_unencodable_char_for_encoding_raises():
    with pytest.raises(UnicodeEncodeError):
        compress('é', encoding='ascii')


# ---------------------------------------------------------------------------
# decompress
# ---------------------------------------------------------------------------

def test_decompress_known_compressed_value():
    assert decompress(_expected_compressed(b'hello')) == 'hello'


def test_decompress_round_trip_simple():
    assert decompress(compress('hello')) == 'hello'


def test_decompress_round_trip_unicode():
    text = 'héllo wörld ✓ 日本'
    assert decompress(compress(text)) == text


def test_decompress_round_trip_long_text():
    text = 'word n{} '.format(7) * 300
    assert decompress(compress(text)) == text


def test_decompress_round_trip_latin1():
    assert decompress(compress('héllo', encoding='latin-1'), encoding='latin-1') == 'héllo'


def test_decompress_rejects_none():
    with pytest.raises(InvalidInputError):
        decompress(None)


def test_decompress_rejects_bytes():
    with pytest.raises(InvalidInputError):
        decompress(b'abc')


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        decompress('')


def test_decompress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError):
        decompress('abc', encoding=None)


def test_decompress_invalid_base64_raises_value_error():
    with pytest.raises(ValueError):
        decompress('a')


def test_decompress_valid_base64_but_not_zlib_raises_zlib_error():
    not_zlib = base64.urlsafe_b64encode(b'not compressed').decode('utf-8')
    with pytest.raises(zlib.error):
        decompress(not_zlib)


def test_decompress_wrong_encoding_raises_unicode_decode_error():
    compressed = compress('é')  # utf-8 bytes c3 a9
    with pytest.raises(UnicodeDecodeError):
        decompress(compressed, encoding='ascii')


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
        (8, 'VIII'),
        (9, 'IX'),
        (10, 'X'),
        (38, 'XXXVIII'),
        (40, 'XL'),
        (49, 'XLIX'),
        (58, 'LVIII'),
        (90, 'XC'),
        (400, 'CD'),
        (500, 'D'),
        (600, 'DC'),
        (900, 'CM'),
        (1000, 'M'),
        (1994, 'MCMXCIV'),
        (2024, 'MMXXIV'),
        (3999, 'MMMCMXCIX'),
    ],
)
def test_roman_encode_integer_inputs(number, expected):
    assert roman_encode(number) == expected


def test_roman_encode_string_input_same_as_integer():
    assert roman_encode('2020') == 'MMXX'
    assert roman_encode(2020) == 'MMXX'


def test_roman_encode_string_digit_seven():
    assert roman_encode('37') == 'XXXVII'


def test_roman_encode_lower_bound_is_one():
    assert roman_encode(1) == 'I'


def test_roman_encode_upper_bound_is_3999():
    assert roman_encode(3999) == 'MMMCMXCIX'


@pytest.mark.parametrize('value', [0, 4000, -1, '0', '4000', 3.5, 'abc', None])
def test_roman_encode_invalid_input_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_encode(value)


# ---------------------------------------------------------------------------
# roman_decode
# NOTE: decode() reverses the string with reverse() (every second char from
# the end), so multi-char results below reflect that current behaviour and
# differ from standard roman numeral values.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'roman, expected',
    [
        ('I', 1),
        ('V', 5),
        ('X', 10),
        ('L', 50),
        ('C', 100),
        ('D', 500),
        ('M', 1000),
        ('x', 10),
        ('II', 1),
        ('IV', 5),
        ('IX', 10),
        ('III', 2),
        ('VII', 6),
        ('IIX', 9),
        ('XIX', 20),
        ('MMXX', 1010),
        ('MCMXCIV', 2105),
    ],
)
def test_roman_decode_current_behaviour(roman, expected):
    assert roman_decode(roman) == expected


def test_roman_decode_unknown_token_raises_value_error():
    with pytest.raises(ValueError):
        roman_decode('ABC')


def test_roman_decode_single_unknown_token_raises_value_error():
    with pytest.raises(ValueError):
        roman_decode('Z')


@pytest.mark.parametrize('value', ['', '   ', None, 10])
def test_roman_decode_empty_or_non_string_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_decode(value)

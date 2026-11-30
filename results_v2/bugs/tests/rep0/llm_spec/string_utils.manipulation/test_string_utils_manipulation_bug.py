import base64
import random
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
# reverse
# ---------------------------------------------------------------------------

def test_reverse_simple_word():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_single_char_is_unchanged():
    assert reverse('x') == 'x'


def test_reverse_palindrome_is_unchanged():
    assert reverse('racecar') == 'racecar'


def test_reverse_handles_non_ascii_chars():
    assert reverse('h\u00e9llo') == 'oll\u00e9h'


def test_reverse_keeps_whitespace_and_punctuation_positions():
    assert reverse('a b,c') == 'c,b a'


@pytest.mark.parametrize('bad', [123, None, ['a', 'b'], b'bytes'])
def test_reverse_non_string_raises_invalid_input_error(bad):
    with pytest.raises(InvalidInputError):
        reverse(bad)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_converts_camel_string():
    assert camel_case_to_snake('thisIsCamel') == 'this_is_camel'


def test_camel_case_to_snake_converts_longer_camel_string():
    assert camel_case_to_snake('thisIsCamelCaseString') == 'this_is_camel_case_string'


def test_camel_case_to_snake_uses_custom_separator():
    assert camel_case_to_snake('thisIsCamel', '-') == 'this-is-camel'


def test_camel_case_to_snake_returns_non_camel_input_unchanged():
    assert camel_case_to_snake('snake_case_here') == 'snake_case_here'


def test_camel_case_to_snake_returns_string_with_spaces_unchanged():
    assert camel_case_to_snake('hello world') == 'hello world'


def test_camel_case_to_snake_empty_string_returns_empty_string():
    assert camel_case_to_snake('') == ''


def test_camel_case_to_snake_all_lowercase_is_unchanged():
    assert camel_case_to_snake('alllower') == 'alllower'


@pytest.mark.parametrize('bad', [123, None, ['thisIsCamel']])
def test_camel_case_to_snake_non_string_raises_invalid_input_error(bad):
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(bad)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_converts_snake_string_upper_first():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_first_when_requested():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_uses_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_returns_non_snake_input_unchanged():
    assert snake_case_to_camel('TheSnake') == 'TheSnake'


def test_snake_case_to_camel_empty_string_returns_empty_string():
    assert snake_case_to_camel('') == ''


def test_snake_case_to_camel_empty_string_lower_first_returns_empty_string():
    assert snake_case_to_camel('', upper_case_first=False) == ''


@pytest.mark.parametrize('bad', [123, None, ['the_snake']])
def test_snake_case_to_camel_non_string_raises_invalid_input_error(bad):
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(bad)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_returns_permutation_of_same_chars():
    random.seed(1234)
    source = 'hello world'
    result = shuffle(source)
    assert isinstance(result, str)
    assert len(result) == len(source)
    assert sorted(result) == sorted(source)


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


def test_shuffle_single_char_is_unchanged():
    assert shuffle('a') == 'a'


def test_shuffle_uses_random_shuffle_on_char_list(monkeypatch):
    def fake_shuffle(chars):
        chars.reverse()

    monkeypatch.setattr(random, 'shuffle', fake_shuffle)
    assert shuffle('abc') == 'cba'


@pytest.mark.parametrize('bad', [123, None, ['a', 'b']])
def test_shuffle_non_string_raises_invalid_input_error(bad):
    with pytest.raises(InvalidInputError):
        shuffle(bad)


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keeps_tag_content_when_requested():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_is_unchanged():
    assert strip_html('just plain text') == 'just plain text'


def test_strip_html_empty_string_returns_empty_string():
    assert strip_html('') == ''


@pytest.mark.parametrize('bad', [123, None, ['<b>x</b>']])
def test_strip_html_non_string_raises_invalid_input_error(bad):
    with pytest.raises(InvalidInputError):
        strip_html(bad)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_uppercases_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_strips_edges_and_collapses_spaces():
    assert prettify('  hello   world  ') == 'Hello world'


def test_prettify_uppercases_letter_after_sentence_end():
    assert prettify('hello. world') == 'Hello. World'


def test_prettify_removes_space_before_percent_sign():
    assert prettify('100 %') == '100%'


def test_prettify_spaces_around_quoted_text():
    assert prettify('Foo" bar"baz') == 'Foo "bar" baz'


def test_prettify_spaces_around_bracketed_text():
    assert prettify('Foo(bar )baz') == 'Foo (bar) baz'


def test_prettify_preserves_url_content():
    assert prettify('see https://example.com/Path now') == 'See https://example.com/Path now'


def test_prettify_empty_string_returns_empty_string():
    assert prettify('') == ''


@pytest.mark.parametrize('bad', [123, None, ['hello']])
def test_prettify_non_string_raises_invalid_input_error(bad):
    with pytest.raises(InvalidInputError):
        prettify(bad)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_converts_accented_chars_to_ascii():
    assert asciify('\u00e8\u00e9\u00f9\u00fa\u00f2\u00f3\u00e4\u00e5\u00eb\u00fd\u00f1\u00c5\u00c0\u00c1\u00c7\u00cc\u00cd\u00d1\u00d3\u00cb') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_is_unchanged():
    assert asciify('abc XYZ 123') == 'abc XYZ 123'


def test_asciify_empty_string_returns_empty_string():
    assert asciify('') == ''


def test_asciify_strips_unrepresentable_chars():
    assert asciify('a\u65e5b') == 'ab'


@pytest.mark.parametrize('bad', [123, None, ['abc']])
def test_asciify_non_string_raises_invalid_input_error(bad):
    with pytest.raises(InvalidInputError):
        asciify(bad)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_builds_slug_from_sentence():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_transliterates_accents():
    assert slugify('M\u00f6nst\u00e9r M\u00e4gn\u00ebt') == 'monster-magnet'


def test_slugify_collapses_repeated_spaces():
    assert slugify('Hello   World') == 'hello-world'


def test_slugify_uses_custom_separator():
    assert slugify('Hello World', separator='_') == 'hello_world'


def test_slugify_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        slugify(123)


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', 'FALSE', '0', 'no', 'n', 'nope', '', 'truthy'])
def test_booleanize_other_values_return_false(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('bad', [1, None, ['true']])
def test_booleanize_non_string_raises_invalid_input_error(bad):
    with pytest.raises(InvalidInputError):
        booleanize(bad)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_spaces_on_each_line():
    assert strip_margin('  a\n  b') == 'a\nb'


def test_strip_margin_keeps_empty_first_and_last_lines():
    assert strip_margin('\n  line 1\n  line 2\n') == '\nline 1\nline 2\n'


def test_strip_margin_removes_leading_tabs():
    assert strip_margin('\tx\n\ty') == 'x\ny'


def test_strip_margin_unindented_text_is_unchanged():
    assert strip_margin('a\nb') == 'a\nb'


def test_strip_margin_empty_string_returns_empty_string():
    assert strip_margin('') == ''


@pytest.mark.parametrize('bad', [123, None, ['  a']])
def test_strip_margin_non_string_raises_invalid_input_error(bad):
    with pytest.raises(InvalidInputError):
        strip_margin(bad)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

def test_compress_then_decompress_restores_original():
    original = 'hello world, hello world, hello world'
    assert decompress(compress(original)) == original


def test_compress_returns_str():
    assert isinstance(compress('hello'), str)


def test_compress_output_is_urlsafe_base64():
    allowed = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_=')
    assert set(compress('some text to compress ' * 10)) <= allowed


def test_compress_output_matches_zlib_and_base64_encoding():
    expected = base64.urlsafe_b64encode(zlib.compress(b'hello', 9)).decode('utf-8')
    assert compress('hello') == expected


def test_compress_repetitive_string_is_shorter_than_input():
    original = 'a' * 1000
    assert len(compress(original)) < len(original)


def test_compress_level_zero_roundtrip():
    assert decompress(compress('level zero', compression_level=0)) == 'level zero'


def test_compress_with_custom_encoding_roundtrip():
    original = 'caf\u00e9'
    assert decompress(compress(original, encoding='latin-1'), encoding='latin-1') == original


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


def test_compress_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        compress(123)


def test_compress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError):
        compress('abc', encoding=5)


@pytest.mark.parametrize('level', [-1, 10, '9', 9.0])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError):
        compress('abc', compression_level=level)


def test_compress_unknown_encoding_raises_lookup_error():
    with pytest.raises(LookupError):
        compress('abc', encoding='no-such-encoding')


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        decompress('')


def test_decompress_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        decompress(123)


def test_decompress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError):
        decompress(compress('abc'), encoding=None)


def test_decompress_non_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'definitely not zlib data').decode('utf-8')
    with pytest.raises(zlib.error):
        decompress(payload)


def test_decompress_wrong_encoding_raises_unicode_decode_error():
    compressed = compress('caf\u00e9', encoding='utf-8')
    with pytest.raises(UnicodeDecodeError):
        decompress(compressed, encoding='ascii')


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
    (37, 'XXXVII'),
    (40, 'XL'),
    (44, 'XLIV'),
    (49, 'XLIX'),
    (50, 'L'),
    (58, 'LVIII'),
    (90, 'XC'),
    (100, 'C'),
    (400, 'CD'),
    (500, 'D'),
    (900, 'CM'),
    (1000, 'M'),
    (1994, 'MCMXCIV'),
    (3000, 'MMM'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_integer_inputs(number, expected):
    assert roman_encode(number) == expected


def test_roman_encode_string_input():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_string_input_single_digit():
    assert roman_encode('9') == 'IX'


@pytest.mark.parametrize('bad', [0, 4000, -1, '0', '4000', 'abc', '', 3.5])
def test_roman_encode_out_of_range_or_invalid_raises_value_error(bad):
    with pytest.raises(ValueError):
        roman_encode(bad)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('roman, expected', [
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
    ('XIV', 14),
    ('XL', 40),
    ('XLIX', 49),
    ('L', 50),
    ('LVIII', 58),
    ('XC', 90),
    ('CD', 400),
    ('D', 500),
    ('CM', 900),
    ('M', 1000),
    ('MCM', 1900),
    ('MMXX', 2020),
    ('MCMXCIV', 1994),
    ('MMMCMXCIX', 3999),
])
def test_roman_decode_valid_numerals(roman, expected):
    assert roman_decode(roman) == expected


def test_roman_decode_is_case_insensitive():
    assert roman_decode('mcmxciv') == 1994


def test_roman_decode_subtractive_pair_ix():
    assert roman_decode('IX') == 9


def test_roman_decode_round_trip_for_all_supported_values():
    for number in range(1, 4000):
        assert roman_decode(roman_encode(number)) == number


def test_roman_decode_invalid_token_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token'):
        roman_decode('XIZ')


@pytest.mark.parametrize('bad', ['', '   ', 7, None])
def test_roman_decode_empty_or_non_string_raises_value_error(bad):
    with pytest.raises(ValueError):
        roman_decode(bad)

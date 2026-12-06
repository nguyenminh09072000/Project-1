import base64
import random
import zlib

import pytest

from string_utils.errors import InvalidInputError
from string_utils.manipulation import (
    camel_case_to_snake,
    snake_case_to_camel,
    reverse,
    shuffle,
    strip_html,
    prettify,
    asciify,
    slugify,
    booleanize,
    strip_margin,
    compress,
    decompress,
    roman_encode,
    roman_decode,
)


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

def test_reverse_even_length_string():
    assert reverse('abcd') == 'dcba'


def test_reverse_hello():
    assert reverse('hello') == 'olleh'


def test_reverse_odd_length_string():
    assert reverse('abc') == 'cba'


def test_reverse_single_char():
    assert reverse('x') == 'x'


def test_reverse_empty_string():
    assert reverse('') == ''


def test_reverse_is_involution():
    assert reverse(reverse('python rocks')) == 'python rocks'


@pytest.mark.parametrize('value', [123, None, ['a', 'b'], b'bytes'])
def test_reverse_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        reverse(value)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_basic():
    assert camel_case_to_snake('camelCaseString') == 'camel_case_string'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('camelCaseString', separator='-') == 'camel-case-string'


def test_camel_case_to_snake_returns_non_camel_unchanged():
    assert camel_case_to_snake('snake_case_string') == 'snake_case_string'


def test_camel_case_to_snake_returns_text_with_spaces_unchanged():
    assert camel_case_to_snake('Hello World') == 'Hello World'


@pytest.mark.parametrize('value', [123, None, ['camelCase']])
def test_camel_case_to_snake_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(value)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_default_upper_first():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_first():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_single_token():
    assert snake_case_to_camel('snake') == 'Snake'


def test_snake_case_to_camel_returns_non_snake_unchanged():
    assert snake_case_to_camel('Hello World') == 'Hello World'


@pytest.mark.parametrize('value', [123, None, ['the_snake']])
def test_snake_case_to_camel_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(value)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_preserves_characters_and_length():
    original = 'hello world'
    result = shuffle(original)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string():
    assert shuffle('') == ''


def test_shuffle_delegates_to_random_shuffle(monkeypatch):
    calls = []

    def fake_shuffle(items):
        calls.append(len(items))
        items.reverse()

    monkeypatch.setattr(random, 'shuffle', fake_shuffle)
    assert shuffle('abc') == 'cba'
    assert calls == [3]


@pytest.mark.parametrize('value', [123, None, ['a']])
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


def test_strip_html_default_removes_bold_content():
    assert strip_html('<b>bold</b> text') == ' text'


def test_strip_html_keep_content_for_bold():
    assert strip_html('<b>bold</b> text', keep_tag_content=True) == 'bold text'


def test_strip_html_plain_text_unchanged():
    assert strip_html('plain text') == 'plain text'


def test_strip_html_empty_string():
    assert strip_html('') == ''


@pytest.mark.parametrize('value', [123, None, ['<b>x</b>']])
def test_strip_html_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        strip_html(value)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_uppercases_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_strips_surrounding_spaces():
    assert prettify('  hello world  ') == 'Hello world'


def test_prettify_collapses_internal_spaces():
    assert prettify('hello   world') == 'Hello world'


def test_prettify_uppercases_after_dot():
    assert prettify('this is it. yes it is') == 'This is it. Yes it is'


def test_prettify_percentage_sign_attached_to_number():
    assert prettify('100 %') == '100%'


def test_prettify_saxon_genitive():
    assert prettify("Dave' s dog") == "Dave's dog"


def test_prettify_preserves_url():
    assert prettify('see http://example.com') == 'See http://example.com'


def test_prettify_preserves_email():
    assert prettify('mail john@example.com') == 'Mail john@example.com'


def test_prettify_empty_string():
    assert prettify('') == ''


def test_prettify_whitespace_only_becomes_empty():
    assert prettify('   ') == ''


@pytest.mark.parametrize('value', [123, None, ['x']])
def test_prettify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        prettify(value)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_unchanged():
    assert asciify('hello') == 'hello'


def test_asciify_empty_string():
    assert asciify('') == ''


def test_asciify_drops_unrepresentable_chars():
    assert asciify('€') == ''


@pytest.mark.parametrize('value', [123, None, ['é']])
def test_asciify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        asciify(value)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_documented_example():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_accented_letters_become_ascii():
    assert slugify('Mönstér Mägnët') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Hello World', separator='_') == 'hello_world'


def test_slugify_removes_punctuation():
    assert slugify('Hello, World!') == 'hello-world'


def test_slugify_collapses_repeated_separators():
    assert slugify('a  --  b') == 'a-b'


def test_slugify_strips_edge_spaces():
    assert slugify('  a b  ') == 'a-b'


def test_slugify_empty_string():
    assert slugify('') == ''


@pytest.mark.parametrize('value', [123, None, ['a b']])
def test_slugify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        slugify(value)


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', 'FALSE', '0', 'no', 'n', 'nope', 'off', ''])
def test_booleanize_negative_values(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('value', [1, 0, True, None, ['true']])
def test_booleanize_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        booleanize(value)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_tab_indentation():
    assert strip_margin('\t\tfoo\n\t\tbar') == 'foo\nbar'


def test_strip_margin_removes_space_indentation_and_keeps_trailing_newline():
    assert strip_margin('    line 1\n    line 2\n') == 'line 1\nline 2\n'


def test_strip_margin_without_indentation_unchanged():
    assert strip_margin('a\nb') == 'a\nb'


def test_strip_margin_keeps_empty_lines():
    assert strip_margin('\ta\n\n\tb') == 'a\n\nb'


def test_strip_margin_empty_string():
    assert strip_margin('') == ''


@pytest.mark.parametrize('value', [123, None, ['a']])
def test_strip_margin_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        strip_margin(value)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

URLSAFE_B64_CHARS = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_=')


def test_compress_matches_zlib_and_base64_pipeline():
    expected = base64.urlsafe_b64encode(zlib.compress(b'hello world', 9)).decode('utf-8')
    assert compress('hello world') == expected


def test_compress_level_zero_matches_zlib_pipeline():
    expected = base64.urlsafe_b64encode(zlib.compress(b'hello world', 0)).decode('utf-8')
    assert compress('hello world', compression_level=0) == expected


def test_compress_output_is_url_safe():
    out = compress('?>?>~~~ some data with punctuation +/ ' * 5)
    assert set(out) <= URLSAFE_B64_CHARS


def test_compress_is_deterministic():
    assert compress('repeat me') == compress('repeat me')


def test_compress_repetitive_text_is_shorter_than_input():
    text = 'a' * 1000
    assert len(compress(text)) < len(text)


def test_decompress_round_trip_default_encoding():
    text = 'The quick brown fox jumps over the lazy dog'
    assert decompress(compress(text)) == text


def test_decompress_round_trip_with_latin1_encoding():
    text = 'héllo wörld'
    assert decompress(compress(text, encoding='latin-1'), encoding='latin-1') == text


def test_decompress_round_trip_with_level_zero():
    assert decompress(compress('abc', compression_level=0)) == 'abc'


def test_decompress_manual_payload():
    payload = base64.urlsafe_b64encode(zlib.compress(b'manual', 9)).decode('utf-8')
    assert decompress(payload) == 'manual'


def test_decompress_invalid_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'definitely not zlib data').decode('utf-8')
    with pytest.raises(zlib.error):
        decompress(payload)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


def test_compress_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        compress(123)


def test_compress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError):
        compress('abc', encoding=None)


@pytest.mark.parametrize('level', [-1, 10, 100])
def test_compress_out_of_range_level_raises(level):
    with pytest.raises(ValueError):
        compress('abc', compression_level=level)


@pytest.mark.parametrize('level', ['9', 9.0, None])
def test_compress_non_int_level_raises(level):
    with pytest.raises(ValueError):
        compress('abc', compression_level=level)


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        decompress('')


def test_decompress_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        decompress(123)


# ---------------------------------------------------------------------------
# roman_encode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'number, expected',
    [
        (1, 'I'),
        (3, 'III'),
        (4, 'IV'),
        (5, 'V'),
        (6, 'VI'),
        (8, 'VIII'),
        (9, 'IX'),
        (10, 'X'),
        (37, 'XXXVII'),
        (38, 'XXXVIII'),
        (40, 'XL'),
        (90, 'XC'),
        (400, 'CD'),
        (500, 'D'),
        (900, 'CM'),
        (1000, 'M'),
        (1005, 'MV'),
        (1994, 'MCMXCIV'),
        (2020, 'MMXX'),
        (3999, 'MMMCMXCIX'),
    ],
)
def test_roman_encode_integers(number, expected):
    assert roman_encode(number) == expected


def test_roman_encode_string_input():
    assert roman_encode('2020') == 'MMXX'


@pytest.mark.parametrize('value', [0, -1, 4000, 10000])
def test_roman_encode_out_of_range_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_encode(value)


@pytest.mark.parametrize('value', ['abc', '3.5', 3.5, None, '0'])
def test_roman_encode_invalid_input_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_encode(value)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'text, expected',
    [
        ('I', 1),
        ('IV', 4),
        ('IX', 9),
        ('XL', 40),
        ('XC', 90),
        ('CD', 400),
        ('CM', 900),
        ('VII', 7),
        ('XXXVIII', 38),
        ('MMXX', 2020),
        ('MCMXCIV', 1994),
        ('MMMCMXCIX', 3999),
    ],
)
def test_roman_decode_valid_numerals(text, expected):
    assert roman_decode(text) == expected


def test_roman_decode_is_case_insensitive():
    assert roman_decode('vii') == 7
    assert roman_decode('mcm') == 1900


@pytest.mark.parametrize('value', ['', '   ', None])
def test_roman_decode_empty_or_missing_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_decode(value)


@pytest.mark.parametrize('value', ['ABC', 'Z', 'XQ'])
def test_roman_decode_invalid_token_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_decode(value)


def test_roman_encode_decode_round_trip_full_range():
    for number in range(1, 4000):
        assert roman_decode(roman_encode(number)) == number

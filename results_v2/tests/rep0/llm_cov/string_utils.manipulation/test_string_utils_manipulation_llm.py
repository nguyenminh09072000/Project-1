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


NON_STRING_INPUTS = [None, 123, 1.5, b'bytes', ['a'], ('a',)]

EXPECTED_ALL = [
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


# ---------------------------------------------------------------- public API

def test_all_lists_exact_public_api():
    assert string_utils.manipulation.__all__ == EXPECTED_ALL


@pytest.mark.parametrize('name', EXPECTED_ALL)
def test_all_names_are_exported_callables(name):
    assert callable(getattr(string_utils.manipulation, name))


# ---------------------------------------------- invalid input type (shared)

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
], ids=lambda f: f.__name__)
@pytest.mark.parametrize('bad', NON_STRING_INPUTS, ids=repr)
def test_string_functions_reject_non_string_input(func, bad):
    with pytest.raises(InvalidInputError):
        func(bad)


# ------------------------------------------------------------------- reverse

def test_reverse_simple_word():
    assert reverse('hello') == 'olleh'


def test_reverse_single_char():
    assert reverse('a') == 'a'


def test_reverse_empty_string():
    assert reverse('') == ''


def test_reverse_keeps_spaces_and_punctuation_positions():
    assert reverse('ab cd!') == '!dc ba'


# ------------------------------------------------------ camel_case_to_snake

def test_camel_case_to_snake_two_words():
    assert camel_case_to_snake('camelCase') == 'camel_case'


def test_camel_case_to_snake_three_words():
    assert camel_case_to_snake('camelCaseString') == 'camel_case_string'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('camelCaseString', separator='-') == 'camel-case-string'


def test_camel_case_to_snake_explicit_default_separator():
    assert camel_case_to_snake('camelCaseString', '_') == 'camel_case_string'


def test_camel_case_to_snake_returns_non_camel_unchanged():
    assert camel_case_to_snake('already_snake') == 'already_snake'


def test_camel_case_to_snake_space_separated_text_unchanged():
    assert camel_case_to_snake('Hello World') == 'Hello World'


def test_camel_case_to_snake_empty_string_returned_as_is():
    assert camel_case_to_snake('') == ''


# ------------------------------------------------------ snake_case_to_camel

def test_snake_case_to_camel_default_uppercase_first():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lowercase_first():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_two_tokens():
    assert snake_case_to_camel('a_b') == 'AB'


def test_snake_case_to_camel_two_tokens_lowercase_first():
    assert snake_case_to_camel('a_b', upper_case_first=False) == 'aB'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_returns_space_text_unchanged():
    assert snake_case_to_camel('Hello World') == 'Hello World'


def test_snake_case_to_camel_returns_camel_input_unchanged():
    assert snake_case_to_camel('alreadyCamel') == 'alreadyCamel'


def test_snake_case_to_camel_empty_string_returned_as_is():
    assert snake_case_to_camel('') == ''


# ------------------------------------------------------------------ shuffle

def test_shuffle_preserves_characters_and_length():
    original = 'hello world, this is a test'
    result = shuffle(original)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string():
    assert shuffle('') == ''


def test_shuffle_single_char():
    assert shuffle('x') == 'x'


def test_shuffle_delegates_to_random_shuffle(monkeypatch):
    calls = []

    def fake_shuffle(items):
        calls.append(list(items))
        items.reverse()

    monkeypatch.setattr(random, 'shuffle', fake_shuffle)
    assert shuffle('abcd') == 'dcba'
    assert calls == [['a', 'b', 'c', 'd']]


# --------------------------------------------------------------- strip_html

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_explicit_false_removes_tag_and_content():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=False) == 'test: '


def test_strip_html_keep_tag_content_preserves_text():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_default_removes_bold_element_with_content():
    assert strip_html('<b>bold</b> text') == ' text'


def test_strip_html_keep_content_removes_only_tags():
    assert strip_html('<b>bold</b> text', keep_tag_content=True) == 'bold text'


def test_strip_html_plain_text_unchanged():
    assert strip_html('plain text') == 'plain text'


def test_strip_html_empty_string():
    assert strip_html('') == ''


# ------------------------------------------------------------------ prettify

def test_prettify_docstring_example():
    source = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(source) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_capitalizes_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_empty_string():
    assert prettify('') == ''


def test_prettify_only_spaces_becomes_empty():
    assert prettify('   ') == ''


def test_prettify_strips_leading_and_trailing_spaces():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello  world') == 'Hello world'


def test_prettify_trailing_dot_kept_without_space():
    assert prettify('hello world.') == 'Hello world.'


def test_prettify_adds_space_after_comma():
    assert prettify('hello,world') == 'Hello, world'


def test_prettify_uppercases_letter_after_sentence_end():
    assert prettify('it is done. it works!') == 'It is done. It works!'


def test_prettify_removes_space_before_percent():
    assert prettify('100 %') == '100%'


def test_prettify_spaces_around_quotes():
    assert prettify('say "hi"') == 'Say "hi"'


def test_prettify_keeps_url_intact():
    assert prettify('see https://example.com/path') == 'See https://example.com/path'


# ------------------------------------------------------------------ asciify

def test_asciify_docstring_example():
    source = '\u00e8\u00e9\u00f9\u00fa\u00f2\u00f3\u00e4\u00e5\u00eb\u00fd\u00f1\u00c5\u00c0\u00c1\u00c7\u00cc\u00cd\u00d1\u00d3\u00cb'
    assert asciify(source) == 'eeuuooaaeynAAACIINOE'


def test_asciify_plain_ascii_unchanged():
    assert asciify('abc XYZ 123') == 'abc XYZ 123'


def test_asciify_ligature_decomposed():
    assert asciify('\ufb01') == 'fi'


def test_asciify_superscript_two_becomes_digit():
    assert asciify('\u00b2') == '2'


def test_asciify_drops_unrepresentable_char():
    assert asciify('\u20ac') == ''


def test_asciify_empty_string():
    assert asciify('') == ''


def test_asciify_output_is_ascii_only():
    result = asciify('\u00e0\u00e8\u00ec\u00f2\u00f9 \u00fc\u00f1')
    assert all(ord(c) < 128 for c in result)


# ------------------------------------------------------------------- slugify

def test_slugify_docstring_example_numbers_and_punctuation():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_docstring_example_accents():
    assert slugify('M\u00f6nst\u00e9r M\u00e4gn\u00ebt') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Hello, World!', separator='_') == 'hello_world'


def test_slugify_collapses_repeated_spaces():
    assert slugify('  multiple   spaces  ') == 'multiple-spaces'


def test_slugify_only_punctuation_becomes_empty():
    assert slugify('!!!') == ''


def test_slugify_empty_string():
    assert slugify('') == ''


# --------------------------------------------------------------- booleanize

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'Yes', 'y', 'Y'])
def test_booleanize_positive_values(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', '0', 'no', 'n', 'nope', '', ' yes', 'true ', 'on'])
def test_booleanize_negative_values(value):
    assert booleanize(value) is False


# -------------------------------------------------------------- strip_margin

def test_strip_margin_removes_leading_spaces_on_each_line():
    assert strip_margin('    line 1\n    line 2') == 'line 1\nline 2'


def test_strip_margin_removes_leading_tabs_on_each_line():
    assert strip_margin('\tline 1\n\t\tline 2') == 'line 1\nline 2'


def test_strip_margin_keeps_empty_lines():
    assert strip_margin('  a\n\n  b') == 'a\n\nb'


def test_strip_margin_no_margin_unchanged():
    assert strip_margin('no margin') == 'no margin'


def test_strip_margin_empty_string():
    assert strip_margin('') == ''


# ------------------------------------------------------- compress/decompress

def test_compress_matches_zlib_base64_pipeline_level_9():
    expected = base64.urlsafe_b64encode(zlib.compress(b'hello', 9)).decode('utf-8')
    assert compress('hello') == expected


def test_compress_respects_explicit_compression_level():
    expected = base64.urlsafe_b64encode(zlib.compress(b'abc', 0)).decode('utf-8')
    assert compress('abc', compression_level=0) == expected


def test_compress_output_is_url_safe_alphabet():
    result = compress('some text to compress ' * 5)
    assert isinstance(result, str)
    assert set(result) <= set(string.ascii_letters + string.digits + '-_=')


def test_compress_shrinks_repetitive_text():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(original) == 169
    assert len(compress(original)) < len(original)


def test_decompress_known_payload():
    payload = base64.urlsafe_b64encode(zlib.compress(b'hello', 9)).decode('utf-8')
    assert decompress(payload) == 'hello'


@pytest.mark.parametrize('text', [
    'hello',
    'a',
    'h\u00e9llo w\u00f6rld \u20ac',
    'word ' * 50,
])
def test_compress_decompress_round_trip_utf8(text):
    assert decompress(compress(text)) == text


def test_compress_decompress_round_trip_latin1():
    assert decompress(compress('caf\u00e9', encoding='latin-1'), encoding='latin-1') == 'caf\u00e9'


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        compress('')


def test_compress_invalid_encoding_type_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        compress('abc', encoding=None)


@pytest.mark.parametrize('level', [-1, 10, '9', 1.0])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError, match='Invalid compression_level'):
        compress('abc', compression_level=level)


def test_compress_unencodable_char_raises_unicode_error():
    with pytest.raises(UnicodeEncodeError):
        compress('\u20ac', encoding='latin-1')


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        decompress('')


def test_decompress_invalid_encoding_type_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        decompress('abc', encoding=None)


def test_decompress_invalid_base64_raises_binascii_error():
    with pytest.raises(binascii.Error):
        decompress('abc')


def test_decompress_non_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'not zlib data').decode('utf-8')
    with pytest.raises(zlib.error):
        decompress(payload)


def test_decompress_wrong_encoding_raises_unicode_error():
    payload = compress('\u00e9')
    with pytest.raises(UnicodeDecodeError):
        decompress(payload, encoding='ascii')


# ------------------------------------------------------------ roman_encode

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
    (50, 'L'),
    (90, 'XC'),
    (100, 'C'),
    (400, 'CD'),
    (500, 'D'),
    (900, 'CM'),
    (1000, 'M'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_integer_values(number, expected):
    assert roman_encode(number) == expected


def test_roman_encode_accepts_string_input():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_string_one():
    assert roman_encode('1') == 'I'


def test_roman_encode_zero_raises_range_error():
    with pytest.raises(ValueError, match='Input must be >= 1 and <= 3999'):
        roman_encode(0)


def test_roman_encode_above_upper_bound_raises_range_error():
    with pytest.raises(ValueError, match='Input must be >= 1 and <= 3999'):
        roman_encode(4000)


def test_roman_encode_negative_raises_value_error():
    with pytest.raises(ValueError):
        roman_encode(-5)


@pytest.mark.parametrize('bad', ['abc', '12.5', '', 3.0, True, None])
def test_roman_encode_non_integer_raises_invalid_input(bad):
    with pytest.raises(ValueError, match='Invalid input'):
        roman_encode(bad)


# ------------------------------------------------------------ roman_decode

@pytest.mark.parametrize('text, expected', [
    ('I', 1),
    ('III', 3),
    ('IV', 4),
    ('VII', 7),
    ('IX', 9),
    ('X', 10),
    ('XIV', 14),
    ('XL', 40),
    ('XC', 90),
    ('C', 100),
    ('CD', 400),
    ('D', 500),
    ('CM', 900),
    ('M', 1000),
    ('XXXVII', 37),
    ('MCMXCIV', 1994),
    ('MMXX', 2020),
    ('MMMCMXCIX', 3999),
])
def test_roman_decode_values(text, expected):
    assert roman_decode(text) == expected


def test_roman_decode_is_case_insensitive():
    assert roman_decode('mmxx') == 2020
    assert roman_decode('xiv') == 14


def test_roman_decode_does_not_validate_repetition():
    # current behaviour: repeated units are simply summed
    assert roman_decode('IIII') == 4


def test_roman_decode_invalid_token_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token found: "B"'):
        roman_decode('ABC')


@pytest.mark.parametrize('bad', ['', '   ', None])
def test_roman_decode_empty_or_non_string_raises_value_error(bad):
    with pytest.raises(ValueError, match='Input must be a non empty string'):
        roman_decode(bad)


def test_roman_round_trip_all_supported_values():
    for n in range(1, 4000):
        assert roman_decode(roman_encode(n)) == n

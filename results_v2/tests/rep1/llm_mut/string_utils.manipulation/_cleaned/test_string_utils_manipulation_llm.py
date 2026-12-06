import base64
import binascii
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


# ---------------------------------------------------------------- module surface

def test_all_exports_exact_public_api():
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


def test_all_exports_are_attributes_of_module():
    for name in manipulation.__all__:
        assert callable(getattr(manipulation, name))


# ---------------------------------------------------------------- reverse

def test_reverse_returns_chars_in_reverse_order():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_single_char_unchanged():
    assert reverse('a') == 'a'


def test_reverse_palindrome_unchanged():
    assert reverse('racecar') == 'racecar'


def test_reverse_preserves_spaces_positionally():
    assert reverse('a b') == 'b a'


@pytest.mark.parametrize('value', [None, 1, b'abc', ['a', 'b']])
def test_reverse_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        reverse(value)


# ---------------------------------------------------------------- camel_case_to_snake

def test_camel_case_to_snake_basic_camel_string():
    assert camel_case_to_snake('camelCase') == 'camel_case'


def test_camel_case_to_snake_multiple_words():
    assert camel_case_to_snake('helloWorldFoo') == 'hello_world_foo'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('camelCase', '-') == 'camel-case'


def test_camel_case_to_snake_snake_input_returned_unchanged():
    assert camel_case_to_snake('snake_case') == 'snake_case'


def test_camel_case_to_snake_text_with_space_returned_unchanged():
    assert camel_case_to_snake('hello world') == 'hello world'


def test_camel_case_to_snake_empty_string_returned_unchanged():
    assert camel_case_to_snake('') == ''


@pytest.mark.parametrize('value', [None, 42, ['camelCase']])
def test_camel_case_to_snake_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(value)


# ---------------------------------------------------------------- snake_case_to_camel

def test_snake_case_to_camel_default_upper_first():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_first_option():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_not_snake_returned_unchanged():
    assert snake_case_to_camel('hello world') == 'hello world'


def test_snake_case_to_camel_empty_string_returned_unchanged():
    assert snake_case_to_camel('') == ''


@pytest.mark.parametrize('value', [None, 3.14, ('the_snake',)])
def test_snake_case_to_camel_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(value)


# ---------------------------------------------------------------- shuffle

def test_shuffle_uses_random_shuffle_on_char_list(monkeypatch):
    seen = []

    def fake_shuffle(items):
        seen.append(type(items))
        items.reverse()

    monkeypatch.setattr(random, 'shuffle', fake_shuffle)
    assert shuffle('abc') == 'cba'
    assert seen == [list]


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


def test_shuffle_returns_permutation_of_same_chars():
    original = 'hello world'
    result = shuffle(original)
    assert isinstance(result, str)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


@pytest.mark.parametrize('value', [None, 10, ['a', 'b']])
def test_shuffle_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        shuffle(value)


# ---------------------------------------------------------------- strip_html

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_preserves_inner_text():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_unchanged():
    assert strip_html('plain text') == 'plain text'


def test_strip_html_empty_string_returns_empty_string():
    assert strip_html('') == ''


@pytest.mark.parametrize('value', [None, 0, ['<a>x</a>']])
def test_strip_html_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        strip_html(value)


# ---------------------------------------------------------------- prettify

def test_prettify_empty_string_returns_empty_string():
    assert prettify('') == ''


def test_prettify_uppercases_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_strips_surrounding_spaces():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_uppercases_letter_after_dot():
    assert prettify('hello. world') == 'Hello. World'


def test_prettify_docstring_example():
    source = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(source) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_keeps_email_intact():
    assert prettify('contact me at user@example.com') == 'Contact me at user@example.com'


@pytest.mark.parametrize('value', [None, 5, ['text']])
def test_prettify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        prettify(value)


# ---------------------------------------------------------------- asciify

def test_asciify_docstring_example():
    source = '\u00e8\u00e9\u00f9\u00fa\u00f2\u00f3\u00e4\u00e5\u00eb\u00fd\u00f1\u00c5\u00c0\u00c1\u00c7\u00cc\u00cd\u00d1\u00d3\u00cb'
    assert asciify(source) == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_unchanged():
    assert asciify('hello') == 'hello'


def test_asciify_empty_string_returns_empty_string():
    assert asciify('') == ''


def test_asciify_compatibility_ligature_decomposes():
    assert asciify('\ufb01') == 'fi'


def test_asciify_superscript_two_becomes_digit():
    assert asciify('\u00b2') == '2'


def test_asciify_unrepresentable_char_is_dropped():
    assert asciify('\u00df') == ''


def test_asciify_euro_sign_is_dropped():
    assert asciify('a\u20acb') == 'ab'


@pytest.mark.parametrize('value', [None, 1, b'abc'])
def test_asciify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        asciify(value)


# ---------------------------------------------------------------- slugify

def test_slugify_docstring_example_numbers_and_punctuation():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_transliterates_accents():
    assert slugify('M\u00f6nst\u00e9r M\u00e4gn\u00ebt') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Top 10 Reasons', '_') == 'top_10_reasons'


def test_slugify_collapses_repeated_separators():
    assert slugify('a -- b') == 'a-b'


def test_slugify_comma_removed():
    assert slugify('Hello, World') == 'hello-world'


def test_slugify_empty_string_returns_empty_string():
    assert slugify('') == ''


def test_slugify_only_punctuation_returns_empty_string():
    assert slugify('!!!') == ''


@pytest.mark.parametrize('value', [None, 7, ['a b']])
def test_slugify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        slugify(value)


# ---------------------------------------------------------------- booleanize

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', '0', 'no', 'n', '', 'nope', 'truee', ' true'])
def test_booleanize_other_values_return_false(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('value', [None, True, 1])
def test_booleanize_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        booleanize(value)


# ---------------------------------------------------------------- strip_margin

def test_strip_margin_removes_leading_whitespace_per_line():
    assert strip_margin('   a\n\tb') == 'a\nb'


def test_strip_margin_keeps_empty_lines():
    assert strip_margin('a\n\nb') == 'a\n\nb'


def test_strip_margin_text_without_margin_unchanged():
    assert strip_margin('plain') == 'plain'


def test_strip_margin_empty_string_returns_empty_string():
    assert strip_margin('') == ''


def test_strip_margin_mixed_indentation():
    assert strip_margin('  x\n    y\n  z') == 'x\ny\nz'


@pytest.mark.parametrize('value', [None, 0, ['  a']])
def test_strip_margin_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        strip_margin(value)


# ---------------------------------------------------------------- compress / decompress

def _expected_compress(text, encoding='utf-8', level=9):
    return base64.urlsafe_b64encode(zlib.compress(text.encode(encoding), level)).decode(encoding)


def test_compress_matches_zlib_base64_pipeline():
    assert compress('hello world') == _expected_compress('hello world')


def test_compress_level_zero_matches_zlib_level_zero():
    assert compress('hello world', compression_level=0) == _expected_compress('hello world', level=0)


def test_compress_output_is_urlsafe_alphabet():
    out = compress('a' * 500)
    assert '+' not in out
    assert '/' not in out


def test_compress_repetitive_text_is_shorter_than_input():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(original) == 169
    assert len(compress(original)) < len(original)


def test_decompress_round_trip_default_encoding():
    text = 'The quick brown fox jumps over the lazy dog'
    assert decompress(compress(text)) == text


def test_decompress_round_trip_level_zero():
    assert decompress(compress('abc', compression_level=0)) == 'abc'


def test_compress_decompress_round_trip_latin1_encoding():
    text = 'h\u00e9llo w\u00f6rld'
    assert decompress(compress(text, encoding='latin-1'), encoding='latin-1') == text


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


def test_compress_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        compress(123)


def test_compress_none_encoding_raises_value_error():
    with pytest.raises(ValueError):
        compress('abc', encoding=None)


@pytest.mark.parametrize('level', [10, -1, '9', 9.5, None])
def test_compress_invalid_compression_level_raises(level):
    with pytest.raises(ValueError):
        compress('abc', compression_level=level)


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        decompress('')


def test_decompress_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        decompress(b'abc')


def test_decompress_none_encoding_raises_value_error():
    with pytest.raises(ValueError):
        decompress('abc', encoding=None)


def test_decompress_invalid_zlib_stream_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'not zlib data').decode('utf-8')
    with pytest.raises(zlib.error):
        decompress(payload)


def test_decompress_invalid_base64_padding_raises_binascii_error():
    with pytest.raises(binascii.Error):
        decompress('abc')


def test_decompress_only_invalid_chars_raises_zlib_error():
    with pytest.raises(zlib.error):
        decompress('!!!')


# ---------------------------------------------------------------- roman_encode

@pytest.mark.parametrize('number, expected', [
    (1, 'I'),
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
    (44, 'XLIV'),
    (49, 'XLIX'),
    (90, 'XC'),
    (400, 'CD'),
    (900, 'CM'),
    (1000, 'M'),
    (1001, 'MI'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_integer_inputs(number, expected):
    assert roman_encode(number) == expected


@pytest.mark.parametrize('text, expected', [
    ('1', 'I'),
    ('1000', 'M'),
    ('2020', 'MMXX'),
])
def test_roman_encode_string_inputs(text, expected):
    assert roman_encode(text) == expected


@pytest.mark.parametrize('value', [0, 4000, -1, 'abc', '', '3.5', 3.5, None])
def test_roman_encode_invalid_input_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_encode(value)


# ---------------------------------------------------------------- roman_decode

@pytest.mark.parametrize('text, expected', [
    ('I', 1),
    ('IV', 4),
    ('VII', 7),
    ('IX', 9),
    ('XIV', 14),
    ('XLIV', 44),
    ('XLIX', 49),
    ('XC', 90),
    ('CD', 400),
    ('CM', 900),
    ('MMXX', 2020),
    ('MCMXCIV', 1994),
    ('MMMCMXCIX', 3999),
    ('xiv', 14),
])
def test_roman_decode_valid_numerals(text, expected):
    assert roman_decode(text) == expected


@pytest.mark.parametrize('text', ['', '   ', 'ABC', 'X1'])
def test_roman_decode_invalid_text_raises_value_error(text):
    with pytest.raises(ValueError):
        roman_decode(text)


@pytest.mark.parametrize('value', [123, None])
def test_roman_decode_non_string_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_decode(value)


def test_roman_encode_decode_round_trip_full_range():
    for number in range(1, 4000):
        assert roman_decode(roman_encode(number)) == number

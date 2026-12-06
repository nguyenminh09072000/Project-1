import string

import pytest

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


# ---------------------------------------------------------------- reverse

def test_reverse_documented_example():
    assert reverse('hello') == 'olleh'


def test_reverse_single_char_unchanged():
    assert reverse('a') == 'a'


def test_reverse_twice_returns_original():
    s = 'string with spaces 123'
    assert reverse(reverse(s)) == s


# ------------------------------------------------------ camel_case_to_snake

def test_camel_case_to_snake_documented_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('ThisIsATest', separator='-') == 'this-is-a-test'


# ------------------------------------------------------ snake_case_to_camel

def test_snake_case_to_camel_documented_example():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_upper_case_first_false():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


# ------------------------------------------------------------------ shuffle

def test_shuffle_preserves_characters():
    s = 'hello world'
    result = shuffle(s)
    assert isinstance(result, str)
    assert sorted(result) == sorted(s)


def test_shuffle_preserves_length():
    s = 'abcdefghijklmnopqrstuvwxyz'
    assert len(shuffle(s)) == len(s)


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


# --------------------------------------------------------------- strip_html

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_true_preserves_text():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_unchanged():
    assert strip_html('no markup here') == 'no markup here'


# ----------------------------------------------------------------- prettify

def test_prettify_documented_example():
    raw = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(raw) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_capitalizes_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello    world') == 'Hello world'


def test_prettify_percentage_sign_not_preceded_by_space_after_number():
    assert prettify('100 %') == '100%'


# ------------------------------------------------------------------ asciify

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_output_is_ascii_only():
    result = asciify('Mönstér Mägnët ç')
    result.encode('ascii')  # raises UnicodeEncodeError if not ascii
    assert isinstance(result, str)


def test_asciify_plain_ascii_unchanged():
    assert asciify('hello world 123') == 'hello world 123'


# ------------------------------------------------------------------ slugify

def test_slugify_documented_example_numbers_and_punctuation():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_documented_example_accents():
    assert slugify('Mönstér Mägnët') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Top 10 Reasons', separator='_') == 'top_10_reasons'


def test_slugify_output_has_no_spaces_and_is_lowercase():
    result = slugify('  Some MIXED   Case Text  ')
    assert ' ' not in result
    assert result == result.lower()


# -------------------------------------------------------------- booleanize

@pytest.mark.parametrize('value', ['true', '1', 'yes', 'y'])
def test_booleanize_positive_values_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['TRUE', 'Yes', 'Y', 'tRuE'])
def test_booleanize_is_case_insensitive(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['nope', 'false', '0', 'no'])
def test_booleanize_other_values_return_false(value):
    assert booleanize(value) is False


# ------------------------------------------------------------- strip_margin

def test_strip_margin_removes_tab_indentation():
    raw = '\tline 1\n\tline 2'
    result = strip_margin(raw)
    assert isinstance(result, str)
    for line in result.split('\n'):
        assert not line.startswith('\t')
    assert 'line 1' in result
    assert 'line 2' in result


# ---------------------------------------------------- compress / decompress

def test_compress_documented_example_length():
    n = 0
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(original) == 169
    compressed = compress(original)
    assert isinstance(compressed, str)
    assert len(compressed) == 88


def test_compress_decompress_round_trip():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert decompress(compress(original)) == original


def test_compress_decompress_round_trip_short_text():
    assert decompress(compress('hello')) == 'hello'


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


# ----------------------------------------------------------- roman_encode

def test_roman_encode_documented_integer_example():
    assert roman_encode(37) == 'XXXVIII'


def test_roman_encode_documented_string_example():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_lower_boundary():
    assert roman_encode(1) == 'I'


def test_roman_encode_upper_boundary():
    assert roman_encode(3999) == 'MMMCMXCIX'


# ----------------------------------------------------------- roman_decode

def test_roman_decode_documented_example():
    assert roman_decode('VII') == 7


def test_roman_decode_returns_int():
    assert isinstance(roman_decode('MMXX'), int)
    assert roman_decode('MMXX') == 2020


def test_roman_decode_upper_boundary():
    assert roman_decode('MMMCMXCIX') == 3999


@pytest.mark.parametrize('number', [1, 37, 444, 2020, 3999])
def test_roman_encode_decode_round_trip(number):
    assert roman_decode(roman_encode(number)) == number

import string

import pytest

from string_utils.manipulation import (
    asciify,
    camel_case_to_snake,
    compress,
    decompress,
    prettify,
    reverse,
    roman_encode,
    shuffle,
    snake_case_to_camel,
    strip_html,
)


# reverse

def test_reverse_returns_reversed_string():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_single_char_returns_same_char():
    assert reverse('a') == 'a'


def test_reverse_returns_str_type():
    assert isinstance(reverse('abc'), str)


# camel_case_to_snake

def test_camel_case_to_snake_converts_documented_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_uses_custom_separator():
    assert camel_case_to_snake('ThisIsACamelStringTest', '-') == 'this-is-a-camel-case-string-test'


def test_camel_case_to_snake_returns_str_type():
    assert isinstance(camel_case_to_snake('ThisIsACamelStringTest'), str)


# snake_case_to_camel

def test_snake_case_to_camel_converts_documented_example():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_upper_case_first_false_lowercases_first_letter():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_returns_str_type():
    assert isinstance(snake_case_to_camel('the_snake_is_green'), str)


# shuffle

def test_shuffle_preserves_characters_and_length():
    original = 'hello world'
    result = shuffle(original)
    assert isinstance(result, str)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


def test_shuffle_single_char_returns_same_char():
    assert shuffle('x') == 'x'


# strip_html

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_true_preserves_content():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_unchanged():
    assert strip_html('plain text') == 'plain text'


def test_strip_html_empty_string_returns_empty_string():
    assert strip_html('') == ''


# prettify

def test_prettify_converts_documented_example():
    result = prettify(' unprettified string ,, like this one,will be"prettified" .it\' s awesome! ')
    assert result == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_removes_percentage_space_after_number():
    assert prettify('100 %') == '100%'


def test_prettify_strips_leading_and_trailing_spaces():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_returns_str_type():
    assert isinstance(prettify('hello'), str)


# asciify

def test_asciify_converts_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_unchanged():
    assert asciify('hello world') == 'hello world'


def test_asciify_empty_string_returns_empty_string():
    assert asciify('') == ''


def test_asciify_returns_ascii_only_output():
    result = asciify('Mönstér Mägnët')
    assert isinstance(result, str)
    assert all(ord(ch) < 128 for ch in result)


# compress / decompress (round trip as documented in compress())

def test_compress_returns_str_type():
    assert isinstance(compress('hello'), str)


def test_compress_decompress_round_trip_short_string():
    assert decompress(compress('hello')) == 'hello'


def test_compress_decompress_round_trip_documented_example():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    compressed = compress(original)
    assert decompress(compressed) == original


def test_compress_documented_example_is_shorter_than_original():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(compress(original)) < len(original)


def test_compress_decompress_round_trip_with_explicit_encoding():
    text = 'àèìòù round trip'
    assert decompress(compress(text, encoding='utf-8'), encoding='utf-8') == text


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


# roman_encode

def test_roman_encode_int_documented_example():
    assert roman_encode(37) == 'XXXVIII'


def test_roman_encode_string_documented_example():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_lower_boundary_one():
    assert roman_encode(1) == 'I'


def test_roman_encode_upper_boundary_3999():
    assert roman_encode(3999) == 'MMMCMXCIX'

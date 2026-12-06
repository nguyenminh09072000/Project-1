import pytest

from string_utils.manipulation import (
    asciify,
    camel_case_to_snake,
    compress,
    prettify,
    reverse,
    roman_encode,
    shuffle,
    snake_case_to_camel,
    strip_html,
)


# ---------------------------------------------------------------- reverse

def test_reverse_documented_example():
    assert reverse('hello') == 'olleh'


def test_reverse_single_char_unchanged():
    assert reverse('a') == 'a'


def test_reverse_empty_string_returns_empty():
    assert reverse('') == ''


def test_reverse_twice_returns_original():
    assert reverse(reverse('python test')) == 'python test'


# ------------------------------------------------------ camel_case_to_snake

def test_camel_case_to_snake_documented_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('ThisIsACamelStringTest', separator='-') == \
        'this-is-a-camel-case-string-test'


def test_camel_case_to_snake_default_separator_is_underscore():
    assert camel_case_to_snake('ThisIsACamelStringTest') == \
        camel_case_to_snake('ThisIsACamelStringTest', separator='_')


# ------------------------------------------------------ snake_case_to_camel

def test_snake_case_to_camel_documented_example():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_upper_case_first_false():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_upper_case_first_true_explicit():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=True) == 'TheSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


# ----------------------------------------------------------------- shuffle

def test_shuffle_returns_str():
    assert isinstance(shuffle('hello world'), str)


def test_shuffle_keeps_same_length():
    assert len(shuffle('hello world')) == len('hello world')


def test_shuffle_keeps_same_chars():
    original = 'hello world'
    assert sorted(shuffle(original)) == sorted(original)


def test_shuffle_empty_string_returns_empty():
    assert shuffle('') == ''


# -------------------------------------------------------------- strip_html

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_true_preserves_text():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == \
        'test: click here'


def test_strip_html_keep_tag_content_false_explicit():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=False) == \
        'test: '


def test_strip_html_plain_text_unchanged():
    assert strip_html('plain text') == 'plain text'


# --------------------------------------------------------------- prettify

def test_prettify_removes_leading_and_trailing_spaces():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_first_letter_uppercase():
    assert prettify('hello world') == 'Hello world'


def test_prettify_space_after_comma():
    assert prettify('hello,world') == 'Hello, world'


def test_prettify_uppercase_after_dot():
    assert prettify('hi.it is') == 'Hi. It is'


def test_prettify_percentage_sign_no_space_after_number():
    assert prettify('100 %') == '100%'


def test_prettify_double_quotes_spacing():
    assert prettify('foo" bar"baz') == 'Foo "bar" baz'


def test_prettify_round_brackets_spacing():
    assert prettify('foo(bar )baz') == 'Foo (bar) baz'


def test_prettify_saxon_genitive():
    assert prettify("Dave' s dog") == "Dave's dog"


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello    world') == 'Hello world'


# ---------------------------------------------------------------- asciify

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_unchanged():
    assert asciify('hello world') == 'hello world'


def test_asciify_empty_string_returns_empty():
    assert asciify('') == ''


def test_asciify_output_is_ascii_only():
    result = asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË')
    assert all(ord(ch) < 128 for ch in result)


# ---------------------------------------------------------------- compress

def test_compress_returns_str():
    assert isinstance(compress('hello world'), str)


def test_compress_roundtrip_short_string():
    from string_utils.manipulation import decompress
    assert decompress(compress('hello world')) == 'hello world'


def test_compress_roundtrip_with_explicit_encoding():
    from string_utils.manipulation import decompress
    text = 'àèìòù ñ ç'
    assert decompress(compress(text, encoding='utf-8'), encoding='utf-8') == text


def test_compress_roundtrip_level_zero():
    from string_utils.manipulation import decompress
    assert decompress(compress('some text', compression_level=0)) == 'some text'


def test_compress_repetitive_string_is_shorter():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(compress(original)) < len(original)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


# ------------------------------------------------------------ roman_encode

def test_roman_encode_documented_int_example():
    assert roman_encode(37) == 'XXXVIII'


def test_roman_encode_documented_string_example():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_one():
    assert roman_encode(1) == 'I'


def test_roman_encode_string_one():
    assert roman_encode('1') == 'I'


def test_roman_encode_upper_bound_3999():
    assert roman_encode(3999) == 'MMMCMXCIX'

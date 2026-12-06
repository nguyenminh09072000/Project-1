import pytest

from string_utils.manipulation import (
    reverse,
    camel_case_to_snake,
    strip_html,
    prettify,
    asciify,
    strip_margin,
    compress,
    decompress,
)


# ---------------------------------------------------------------- reverse

def test_reverse_simple_word():
    assert reverse('hello') == 'olleh'


def test_reverse_two_chars():
    assert reverse('ab') == 'ba'


def test_reverse_single_char_unchanged():
    assert reverse('a') == 'a'


def test_reverse_empty_string():
    assert reverse('') == ''


def test_reverse_palindrome_unchanged():
    assert reverse('racecar') == 'racecar'


def test_reverse_with_spaces():
    assert reverse('ab cd') == 'dc ba'


# ------------------------------------------------------- camel_case_to_snake

def test_camel_case_to_snake_documented_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('ThisIsACamelStringTest', separator='-') == 'this-is-a-camel-case-string-test'


def test_camel_case_to_snake_returns_str():
    assert isinstance(camel_case_to_snake('ThisIsACamelStringTest'), str)


# ------------------------------------------------------------- strip_html

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_unchanged():
    assert strip_html('no html here') == 'no html here'


def test_strip_html_empty_string():
    assert strip_html('') == ''


# ---------------------------------------------------------------- prettify

def test_prettify_capitalizes_first_letter():
    assert prettify('hello') == 'Hello'


def test_prettify_removes_leading_and_trailing_spaces():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello    world') == 'Hello world'


def test_prettify_capitalizes_after_dot():
    assert prettify('hello. world') == 'Hello. World'


def test_prettify_documented_example():
    result = prettify(' unprettified string ,, like this one,will be"prettified" .it\' s awesome! ')
    assert result == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


# ---------------------------------------------------------------- asciify

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_plain_ascii_unchanged():
    assert asciify('abc') == 'abc'


def test_asciify_empty_string():
    assert asciify('') == ''


def test_asciify_output_is_ascii_only():
    result = asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË')
    assert all(ord(ch) < 128 for ch in result)


# ------------------------------------------------------------ strip_margin

def test_strip_margin_documented_example():
    source = '\n                line 1\n                line 2\n                line 3\n'
    assert strip_margin(source) == '\nline 1\nline 2\nline 3\n'


def test_strip_margin_no_indentation_unchanged():
    assert strip_margin('line 1\nline 2') == 'line 1\nline 2'


# ------------------------------------------------------------- compress

def test_compress_returns_str():
    assert isinstance(compress('hello world'), str)


def test_compress_repetitive_input_is_shorter():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(compress(original)) < len(original)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


def test_compress_round_trip_restores_original():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert decompress(compress(original)) == original

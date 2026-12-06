import pytest

from string_utils.manipulation import (
    asciify,
    camel_case_to_snake,
    compress,
    decompress,
    prettify,
    reverse,
    strip_html,
    strip_margin,
)


# ---------------------------------------------------------------- reverse

def test_reverse_returns_chars_in_reverse_order():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_single_char_returns_same_char():
    assert reverse('a') == 'a'


def test_reverse_palindrome_returns_same_string():
    assert reverse('racecar') == 'racecar'


def test_reverse_keeps_spaces_in_reversed_position():
    assert reverse('ab cd') == 'dc ba'


# ---------------------------------------------------------- camel_case_to_snake

def test_camel_case_to_snake_documented_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('ThisIsATest', '-') == 'this-is-a-test'


# ---------------------------------------------------------------- strip_html

def test_strip_html_removes_tag_and_its_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_true_preserves_content():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_keep_tag_content_false_is_explicit_default():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=False) == 'test: '


def test_strip_html_plain_text_is_unchanged():
    assert strip_html('no markup here') == 'no markup here'


# ------------------------------------------------------------------ prettify

def test_prettify_removes_leading_and_trailing_spaces():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello    world') == 'Hello world'


def test_prettify_capitalizes_first_letter():
    assert prettify('hello') == 'Hello'


def test_prettify_capitalizes_letter_after_dot():
    assert prettify('Hello.world') == 'Hello. World'


def test_prettify_removes_space_before_percent_after_number():
    assert prettify('100 %') == '100%'


def test_prettify_round_brackets_spacing():
    assert prettify('foo(bar )baz') == 'Foo (bar) baz'


def test_prettify_double_quotes_spacing():
    assert prettify('foo" bar"baz') == 'Foo "bar" baz'


def test_prettify_saxon_genitive():
    assert prettify("Dave' s dog") == "Dave's dog"


def test_prettify_documented_example():
    source = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(source) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


# ------------------------------------------------------------------ asciify

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_is_unchanged():
    assert asciify('hello world 123') == 'hello world 123'


def test_asciify_empty_string_returns_empty_string():
    assert asciify('') == ''


def test_asciify_output_is_ascii_only():
    result = asciify('Mönstér Mägnët')
    assert all(ord(ch) < 128 for ch in result)


# -------------------------------------------------------------- strip_margin

def test_strip_margin_removes_indentation_documented_example():
    source = '\n                line 1\n                line 2\n                line 3\n            '
    assert strip_margin(source) == '\nline 1\nline 2\nline 3\n'


def test_strip_margin_text_without_indentation_is_unchanged():
    assert strip_margin('line 1\nline 2') == 'line 1\nline 2'


# ------------------------------------------------------- compress/decompress

def test_compress_returns_str():
    assert isinstance(compress('hello world'), str)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


def test_compress_repetitive_input_is_shorter_than_original():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    compressed = compress(original)
    assert len(compressed) < len(original)


def test_compress_decompress_round_trip_default_arguments():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert decompress(compress(original)) == original


def test_compress_decompress_round_trip_compression_level_zero():
    original = 'some text to round trip'
    assert decompress(compress(original, compression_level=0)) == original


def test_compress_decompress_round_trip_unicode_text():
    original = 'Mönstér Mägnët ✓'
    assert decompress(compress(original)) == original

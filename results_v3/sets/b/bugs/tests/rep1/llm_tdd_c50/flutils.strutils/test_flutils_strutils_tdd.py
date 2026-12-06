import pytest

from flutils.strutils import (
    as_escaped_unicode_literal,
    as_escaped_utf8_literal,
    camel_to_underscore,
    convert_escaped_unicode_literal,
    convert_escaped_utf8_literal,
    underscore_to_camel,
)


# as_escaped_unicode_literal

def test_as_escaped_unicode_literal_documented_example():
    t = '1.\u2605 \U0001f6d1'
    expected = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert as_escaped_unicode_literal(t) == expected


def test_as_escaped_unicode_literal_single_ascii_digit():
    assert as_escaped_unicode_literal('1') == r'\x31'


def test_as_escaped_unicode_literal_single_bmp_character():
    assert as_escaped_unicode_literal('\u2605') == r'\u2605'


def test_as_escaped_unicode_literal_single_non_bmp_character():
    assert as_escaped_unicode_literal('\U0001f6d1') == r'\U0001f6d1'


def test_as_escaped_unicode_literal_space():
    assert as_escaped_unicode_literal(' ') == r'\x20'


def test_as_escaped_unicode_literal_empty_string():
    assert as_escaped_unicode_literal('') == ''


# as_escaped_utf8_literal

def test_as_escaped_utf8_literal_documented_example():
    t = '1.\u2605 \U0001f6d1'
    expected = r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    assert as_escaped_utf8_literal(t) == expected


def test_as_escaped_utf8_literal_single_ascii_digit():
    assert as_escaped_utf8_literal('1') == r'\x31'


def test_as_escaped_utf8_literal_multibyte_character():
    assert as_escaped_utf8_literal('\u2605') == r'\xe2\x98\x85'


def test_as_escaped_utf8_literal_four_byte_character():
    assert as_escaped_utf8_literal('\U0001f6d1') == r'\xf0\x9f\x9b\x91'


def test_as_escaped_utf8_literal_empty_string():
    assert as_escaped_utf8_literal('') == ''


# camel_to_underscore

def test_camel_to_underscore_documented_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


# convert_escaped_unicode_literal

def test_convert_escaped_unicode_literal_documented_example():
    a = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(a) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_x_form():
    assert convert_escaped_unicode_literal(r'\x31') == '1'


def test_convert_escaped_unicode_literal_u_form():
    assert convert_escaped_unicode_literal(r'\u0031') == '1'


def test_convert_escaped_unicode_literal_big_u_form():
    assert convert_escaped_unicode_literal(r'\U00000031') == '1'


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('abc') == 'abc'


def test_convert_escaped_unicode_literal_empty_string():
    assert convert_escaped_unicode_literal('') == ''


# convert_escaped_utf8_literal

def test_convert_escaped_utf8_literal_documented_example():
    a = r'test\xc2\xa9'
    assert convert_escaped_utf8_literal(a) == 'test\u00a9'


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('test') == 'test'


def test_convert_escaped_utf8_literal_invalid_utf8_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


# underscore_to_camel

def test_underscore_to_camel_documented_example():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_lower_first_false_documented_example():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_default_lowers_first_character():
    assert underscore_to_camel('_one__two___') == 'oneTwo'


def test_underscore_to_camel_single_word():
    assert underscore_to_camel('foo') == 'foo'

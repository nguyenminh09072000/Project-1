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
    text = '1.\u2605 \U0001f6d1'
    expected = '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    assert as_escaped_unicode_literal(text) == expected


def test_as_escaped_unicode_literal_returns_str():
    assert isinstance(as_escaped_unicode_literal('1'), str)


def test_as_escaped_unicode_literal_ascii_digit():
    assert as_escaped_unicode_literal('1') == '\\x31'


def test_as_escaped_unicode_literal_bmp_character():
    assert as_escaped_unicode_literal('\u2605') == '\\u2605'


def test_as_escaped_unicode_literal_non_bmp_character():
    assert as_escaped_unicode_literal('\U0001f6d1') == '\\U0001f6d1'


# as_escaped_utf8_literal

def test_as_escaped_utf8_literal_documented_example():
    text = '1.\u2605 \U0001f6d1'
    expected = '\\x31\\x2e\\xe2\\x98\\x85\\x20\\xf0\\x9f\\x9b\\x91'
    assert as_escaped_utf8_literal(text) == expected


def test_as_escaped_utf8_literal_returns_str():
    assert isinstance(as_escaped_utf8_literal('1'), str)


def test_as_escaped_utf8_literal_ascii_digit():
    assert as_escaped_utf8_literal('1') == '\\x31'


def test_as_escaped_utf8_literal_multibyte_character():
    assert as_escaped_utf8_literal('\u2605') == '\\xe2\\x98\\x85'


# camel_to_underscore

def test_camel_to_underscore_documented_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_returns_str():
    assert isinstance(camel_to_underscore('FooBar'), str)


# convert_escaped_unicode_literal

def test_convert_escaped_unicode_literal_documented_example():
    text = '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    expected = '1.\u2605 \U0001f6d1'
    assert convert_escaped_unicode_literal(text) == expected


def test_convert_escaped_unicode_literal_returns_str():
    assert isinstance(convert_escaped_unicode_literal('\\x31'), str)


def test_convert_escaped_unicode_literal_x_form():
    assert convert_escaped_unicode_literal('\\x31') == '1'


def test_convert_escaped_unicode_literal_u_form():
    assert convert_escaped_unicode_literal('\\u0031') == '1'


def test_convert_escaped_unicode_literal_U_form():
    assert convert_escaped_unicode_literal('\\U00000031') == '1'


def test_convert_escaped_unicode_literal_bmp_character():
    assert convert_escaped_unicode_literal('\\u2605') == '\u2605'


def test_convert_escaped_unicode_literal_non_bmp_character():
    assert convert_escaped_unicode_literal('\\U0001f6d1') == '\U0001f6d1'


def test_convert_escaped_unicode_literal_empty_string():
    assert convert_escaped_unicode_literal('') == ''


# convert_escaped_utf8_literal

def test_convert_escaped_utf8_literal_documented_example():
    assert convert_escaped_utf8_literal('test\\xc2\\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_returns_str():
    assert isinstance(convert_escaped_utf8_literal('\\x31'), str)


def test_convert_escaped_utf8_literal_ascii_byte():
    assert convert_escaped_utf8_literal('\\x31') == '1'


def test_convert_escaped_utf8_literal_multibyte_sequence():
    assert convert_escaped_utf8_literal('\\xe2\\x98\\x85') == '\u2605'


def test_convert_escaped_utf8_literal_invalid_utf8_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal('\\xff')


def test_convert_escaped_utf8_literal_lone_continuation_byte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal('\\x80')


# underscore_to_camel

def test_underscore_to_camel_documented_example():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_lower_first_false_with_extra_underscores():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_default_lower_first_true():
    assert underscore_to_camel('_one__two___') == 'oneTwo'


def test_underscore_to_camel_returns_str():
    assert isinstance(underscore_to_camel('foo_bar'), str)

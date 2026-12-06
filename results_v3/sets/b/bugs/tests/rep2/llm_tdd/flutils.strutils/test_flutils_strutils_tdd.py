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
    assert as_escaped_unicode_literal('1.\u2605 \U0001f6d1') == (
        '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    )


def test_as_escaped_unicode_literal_ascii_characters_escaped_as_hex():
    assert as_escaped_unicode_literal('1') == '\\x31'


def test_as_escaped_unicode_literal_bmp_character_uses_u_escape():
    assert as_escaped_unicode_literal('\u2605') == '\\u2605'


def test_as_escaped_unicode_literal_non_bmp_character_uses_capital_u_escape():
    assert as_escaped_unicode_literal('\U0001f6d1') == '\\U0001f6d1'


def test_as_escaped_unicode_literal_empty_string_returns_empty_string():
    assert as_escaped_unicode_literal('') == ''


# as_escaped_utf8_literal

def test_as_escaped_utf8_literal_documented_example():
    assert as_escaped_utf8_literal('1.\u2605 \U0001f6d1') == (
        '\\x31\\x2e\\xe2\\x98\\x85\\x20\\xf0\\x9f\\x9b\\x91'
    )


def test_as_escaped_utf8_literal_ascii_character():
    assert as_escaped_utf8_literal('1') == '\\x31'


def test_as_escaped_utf8_literal_multibyte_character_escapes_each_byte():
    assert as_escaped_utf8_literal('\u00a9') == '\\xc2\\xa9'


def test_as_escaped_utf8_literal_empty_string_returns_empty_string():
    assert as_escaped_utf8_literal('') == ''


# camel_to_underscore

def test_camel_to_underscore_documented_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


# convert_escaped_unicode_literal

def test_convert_escaped_unicode_literal_documented_example():
    text = '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    assert convert_escaped_unicode_literal(text) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_x_format():
    assert convert_escaped_unicode_literal('\\x31') == '1'


def test_convert_escaped_unicode_literal_u_format():
    assert convert_escaped_unicode_literal('\\u0031') == '1'


def test_convert_escaped_unicode_literal_big_u_format():
    assert convert_escaped_unicode_literal('\\U00000031') == '1'


def test_convert_escaped_unicode_literal_all_formats_same_character():
    assert convert_escaped_unicode_literal(
        '\\x31\\u0031\\U00000031'
    ) == '111'


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('abc') == 'abc'


def test_convert_escaped_unicode_literal_empty_string_returns_empty_string():
    assert convert_escaped_unicode_literal('') == ''


# convert_escaped_utf8_literal

def test_convert_escaped_utf8_literal_documented_example():
    assert convert_escaped_utf8_literal('test\\xc2\\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_multibyte_sequence():
    assert convert_escaped_utf8_literal(
        '\\xe2\\x98\\x85'
    ) == '\u2605'


def test_convert_escaped_utf8_literal_invalid_utf8_raises_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal('\\xff')


def test_convert_escaped_utf8_literal_empty_string_returns_empty_string():
    assert convert_escaped_utf8_literal('') == ''


# underscore_to_camel

def test_underscore_to_camel_documented_example_default_lower_first():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_documented_example_lower_first_false():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_lower_first_false_capitalises_first_word():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_lower_first_true_explicit_matches_default():
    assert underscore_to_camel('foo_bar', lower_first=True) == 'fooBar'

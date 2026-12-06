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


def test_as_escaped_unicode_literal_returns_str():
    assert isinstance(as_escaped_unicode_literal('a'), str)


def test_as_escaped_unicode_literal_empty_string():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_round_trip_documented_example():
    t = '1.\u2605 \U0001f6d1'
    assert convert_escaped_unicode_literal(as_escaped_unicode_literal(t)) == t


# as_escaped_utf8_literal

def test_as_escaped_utf8_literal_documented_example():
    t = '1.\u2605 \U0001f6d1'
    expected = r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    assert as_escaped_utf8_literal(t) == expected


def test_as_escaped_utf8_literal_returns_str():
    assert isinstance(as_escaped_utf8_literal('a'), str)


def test_as_escaped_utf8_literal_empty_string():
    assert as_escaped_utf8_literal('') == ''


# camel_to_underscore

def test_camel_to_underscore_documented_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_returns_str():
    assert isinstance(camel_to_underscore('FooBar'), str)


# convert_escaped_unicode_literal

def test_convert_escaped_unicode_literal_documented_example():
    a = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(a) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('hello') == 'hello'


def test_convert_escaped_unicode_literal_empty_string():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_hex_escape_ascii():
    assert convert_escaped_unicode_literal(r'\x31') == '1'


def test_convert_escaped_unicode_literal_u_escape_ascii():
    assert convert_escaped_unicode_literal(r'\u0031') == '1'


def test_convert_escaped_unicode_literal_big_u_escape_ascii():
    assert convert_escaped_unicode_literal(r'\U00000031') == '1'


# convert_escaped_utf8_literal

def test_convert_escaped_utf8_literal_documented_example():
    a = r'test\xc2\xa9'
    assert convert_escaped_utf8_literal(a) == 'test\u00a9'


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('hello') == 'hello'


def test_convert_escaped_utf8_literal_empty_string():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_hex_escape_ascii():
    assert convert_escaped_utf8_literal(r'\x31') == '1'


# underscore_to_camel

def test_underscore_to_camel_documented_example_default_lower_first():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_explicit_lower_first_true():
    assert underscore_to_camel('foo_bar', lower_first=True) == 'fooBar'


def test_underscore_to_camel_documented_example_lower_first_false():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_returns_str():
    assert isinstance(underscore_to_camel('foo_bar'), str)

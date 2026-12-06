import pytest

from flutils.strutils import (
    as_escaped_unicode_literal,
    as_escaped_utf8_literal,
    camel_to_underscore,
    convert_escaped_unicode_literal,
    underscore_to_camel,
)

# '1.★ 🛑'
MIXED_TEXT = '1.\u2605 \U0001f6d1'


# as_escaped_unicode_literal

def test_as_escaped_unicode_literal_documented_example():
    assert as_escaped_unicode_literal(MIXED_TEXT) == (
        r'\x31\x2e\u2605\x20\U0001f6d1'
    )


def test_as_escaped_unicode_literal_ascii_characters_use_x_escape():
    assert as_escaped_unicode_literal('ab') == r'\x61\x62'


def test_as_escaped_unicode_literal_returns_str():
    assert isinstance(as_escaped_unicode_literal(MIXED_TEXT), str)


def test_as_escaped_unicode_literal_round_trip_with_convert():
    escaped = as_escaped_unicode_literal(MIXED_TEXT)
    assert convert_escaped_unicode_literal(escaped) == MIXED_TEXT


# as_escaped_utf8_literal

def test_as_escaped_utf8_literal_documented_example():
    assert as_escaped_utf8_literal(MIXED_TEXT) == (
        r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    )


def test_as_escaped_utf8_literal_ascii_characters_use_x_escape():
    assert as_escaped_utf8_literal('ab') == r'\x61\x62'


def test_as_escaped_utf8_literal_two_byte_character():
    # 'é' is U+00E9, encoded in UTF-8 as C3 A9.
    assert as_escaped_utf8_literal('\u00e9') == r'\xc3\xa9'


def test_as_escaped_utf8_literal_returns_str():
    assert isinstance(as_escaped_utf8_literal(MIXED_TEXT), str)


# camel_to_underscore

def test_camel_to_underscore_documented_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


# convert_escaped_unicode_literal

def test_convert_escaped_unicode_literal_documented_example():
    text = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(text) == MIXED_TEXT


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('abc') == 'abc'


@pytest.mark.parametrize(
    'escaped',
    [
        r'\x31',
        r'\u0031',
        r'\U00000031',
    ],
)
def test_convert_escaped_unicode_literal_supported_formats(escaped):
    assert convert_escaped_unicode_literal(escaped) == '1'


# underscore_to_camel

def test_underscore_to_camel_documented_example():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_lower_first_false_documented_example():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_default_lowercases_first_character():
    assert underscore_to_camel('_one__two___') == 'oneTwo'


def test_underscore_to_camel_lower_first_false_on_simple_input():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'

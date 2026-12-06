import pytest

import flutils.strutils
from flutils.strutils import (
    as_escaped_unicode_literal,
    as_escaped_utf8_literal,
    camel_to_underscore,
    convert_escaped_unicode_literal,
    convert_escaped_utf8_literal,
    underscore_to_camel,
)


# ---------------------------------------------------------------------------
# as_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_as_escaped_unicode_literal_documented_example():
    # Documented example: '1.★ 🛑'
    t = '1.\u2605 \U0001f6d1'
    expected = '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    assert as_escaped_unicode_literal(t) == expected


def test_as_escaped_unicode_literal_ascii_digit():
    assert as_escaped_unicode_literal('1') == '\\x31'


def test_as_escaped_unicode_literal_space_character():
    assert as_escaped_unicode_literal(' ') == '\\x20'


def test_as_escaped_unicode_literal_returns_str():
    assert isinstance(as_escaped_unicode_literal('1.\u2605'), str)


def test_as_escaped_unicode_literal_round_trip_with_convert():
    t = '1.\u2605 \U0001f6d1'
    assert convert_escaped_unicode_literal(
        as_escaped_unicode_literal(t)
    ) == t


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_documented_example():
    # Documented example: '1.★ 🛑'
    t = '1.\u2605 \U0001f6d1'
    expected = '\\x31\\x2e\\xe2\\x98\\x85\\x20\\xf0\\x9f\\x9b\\x91'
    assert as_escaped_utf8_literal(t) == expected


def test_as_escaped_utf8_literal_ascii_digit():
    assert as_escaped_utf8_literal('1') == '\\x31'


def test_as_escaped_utf8_literal_multibyte_char_bytes():
    # U+2605 encodes to UTF-8 bytes e2 98 85
    assert as_escaped_utf8_literal('\u2605') == '\\xe2\\x98\\x85'


def test_as_escaped_utf8_literal_copyright_sign():
    # U+00A9 encodes to UTF-8 bytes c2 a9
    assert as_escaped_utf8_literal('\u00a9') == '\\xc2\\xa9'


def test_as_escaped_utf8_literal_returns_str():
    assert isinstance(as_escaped_utf8_literal('1.\u2605'), str)


def test_as_escaped_utf8_literal_round_trip_with_convert():
    t = 'test\u00a9'
    assert convert_escaped_utf8_literal(as_escaped_utf8_literal(t)) == t


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_documented_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_returns_str():
    assert isinstance(camel_to_underscore('FooBar'), str)


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_documented_example():
    a = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(a) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_x_format():
    assert convert_escaped_unicode_literal(r'\x31') == '1'


def test_convert_escaped_unicode_literal_u_format():
    assert convert_escaped_unicode_literal(r'\u0031') == '1'


def test_convert_escaped_unicode_literal_big_u_format():
    assert convert_escaped_unicode_literal(r'\U00000031') == '1'


def test_convert_escaped_unicode_literal_u_format_non_ascii():
    assert convert_escaped_unicode_literal(r'\u2605') == '\u2605'


def test_convert_escaped_unicode_literal_big_u_format_non_ascii():
    assert convert_escaped_unicode_literal(r'\U0001f6d1') == '\U0001f6d1'


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('abc') == 'abc'


def test_convert_escaped_unicode_literal_returns_str():
    assert isinstance(convert_escaped_unicode_literal(r'\x31'), str)


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_documented_example():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_multibyte_sequence():
    a = r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    assert convert_escaped_utf8_literal(a) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('abc') == 'abc'


def test_convert_escaped_utf8_literal_invalid_utf8_byte_raises():
    # 0xff can never appear in valid UTF-8
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


def test_convert_escaped_utf8_literal_lone_continuation_byte_raises():
    # 0x80 alone is not a valid UTF-8 start byte
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\x80')


def test_convert_escaped_utf8_literal_returns_str():
    assert isinstance(convert_escaped_utf8_literal(r'test\xc2\xa9'), str)


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

def test_underscore_to_camel_documented_example_default():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_documented_example_lower_first_false():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_lower_first_true_explicit():
    assert underscore_to_camel('foo_bar', lower_first=True) == 'fooBar'


def test_underscore_to_camel_lower_first_false_uppercases_first():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_leading_underscores_ignored_default():
    assert underscore_to_camel('_one__two___') == 'oneTwo'


def test_underscore_to_camel_returns_str():
    assert isinstance(underscore_to_camel('foo_bar'), str)

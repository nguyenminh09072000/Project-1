import pytest

from flutils.strutils import (
    as_escaped_unicode_literal,
    as_escaped_utf8_literal,
    camel_to_underscore,
    convert_escaped_unicode_literal,
    convert_escaped_utf8_literal,
    underscore_to_camel,
)

# Note: in the supplied documentation, several docstrings are attached to the
# wrong function names. The tests below follow the documented behaviour that
# matches each function's signature and examples:
#   - convert_escaped_unicode_literal: \x / \u / \U Unicode escapes.
#   - convert_escaped_utf8_literal: UTF-8 byte escapes, raises UnicodeDecodeError.
#   - underscore_to_camel: underscore-separated words to camel case.


# ---------------------------------------------------------------------------
# as_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_as_escaped_unicode_literal_documented_example():
    text = '1.\u2605 \U0001f6d1'
    expected = '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    assert as_escaped_unicode_literal(text) == expected


def test_as_escaped_unicode_literal_empty_string():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_returns_str():
    assert isinstance(as_escaped_unicode_literal('a'), str)


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_documented_example():
    text = '1.\u2605 \U0001f6d1'
    expected = (
        '\\x31\\x2e\\xe2\\x98\\x85\\x20\\xf0\\x9f\\x9b\\x91'
    )
    assert as_escaped_utf8_literal(text) == expected


def test_as_escaped_utf8_literal_empty_string():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_returns_str():
    assert isinstance(as_escaped_utf8_literal('a'), str)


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
    text = '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    expected = '1.\u2605 \U0001f6d1'
    assert convert_escaped_unicode_literal(text) == expected


def test_convert_escaped_unicode_literal_x_escape():
    assert convert_escaped_unicode_literal('\\x31') == '1'


def test_convert_escaped_unicode_literal_u_escape():
    assert convert_escaped_unicode_literal('\\u0031') == '1'


def test_convert_escaped_unicode_literal_big_u_escape():
    assert convert_escaped_unicode_literal('\\U00000031') == '1'


def test_convert_escaped_unicode_literal_empty_string():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_round_trip_with_as_escaped():
    original = '1.\u2605 \U0001f6d1'
    escaped = as_escaped_unicode_literal(original)
    assert convert_escaped_unicode_literal(escaped) == original


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_documented_example():
    assert convert_escaped_utf8_literal('test\\xc2\\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_empty_string():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_invalid_utf8_byte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal('\\xff')


def test_convert_escaped_utf8_literal_truncated_multibyte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal('\\xc2')


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

def test_underscore_to_camel_documented_example():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_lower_first_false_with_extra_underscores():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_default_lowercases_first_character():
    assert underscore_to_camel('_one__two___') == 'oneTwo'


def test_underscore_to_camel_empty_string():
    assert underscore_to_camel('') == ''

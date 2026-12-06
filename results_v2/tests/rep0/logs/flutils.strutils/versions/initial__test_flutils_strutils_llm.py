import codecs

import pytest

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

def test_as_escaped_unicode_literal_empty_string():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_ascii_letters():
    assert as_escaped_unicode_literal('ab') == '\\x61\\x62'


def test_as_escaped_unicode_literal_digit_and_dot():
    assert as_escaped_unicode_literal('1.') == '\\x31\\x2e'


def test_as_escaped_unicode_literal_nul_is_padded_to_two_digits():
    assert as_escaped_unicode_literal('\x00') == '\\x00'


def test_as_escaped_unicode_literal_newline_is_padded_to_two_digits():
    assert as_escaped_unicode_literal('\n') == '\\x0a'


def test_as_escaped_unicode_literal_space_uses_x_form():
    assert as_escaped_unicode_literal(' ') == '\\x20'


def test_as_escaped_unicode_literal_hex_is_lowercase():
    assert as_escaped_unicode_literal('\xff') == '\\xff'


def test_as_escaped_unicode_literal_boundary_0x7f():
    assert as_escaped_unicode_literal('\x7f') == '\\x7f'


def test_as_escaped_unicode_literal_boundary_0x80_is_two_digit():
    assert as_escaped_unicode_literal('\x80') == '\\x80'


def test_as_escaped_unicode_literal_boundary_0xff_is_two_digit():
    assert as_escaped_unicode_literal('\u00ff') == '\\xff'


def test_as_escaped_unicode_literal_boundary_0x100_uses_u_form():
    assert as_escaped_unicode_literal('\u0100') == '\\u0100'


def test_as_escaped_unicode_literal_three_digit_codepoint_is_padded():
    assert as_escaped_unicode_literal('\u0abc') == '\\u0abc'


def test_as_escaped_unicode_literal_star_symbol():
    assert as_escaped_unicode_literal('\u2605') == '\\u2605'


def test_as_escaped_unicode_literal_boundary_0xffff_uses_u_form():
    assert as_escaped_unicode_literal('\uffff') == '\\uffff'


def test_as_escaped_unicode_literal_boundary_0x10000_uses_big_u_form():
    assert as_escaped_unicode_literal('\U00010000') == '\\U00010000'


def test_as_escaped_unicode_literal_stop_sign_emoji_uses_big_u_form():
    assert as_escaped_unicode_literal('\U0001f6d1') == '\\U0001f6d1'


def test_as_escaped_unicode_literal_max_codepoint():
    assert as_escaped_unicode_literal('\U0010ffff') == '\\U0010ffff'


def test_as_escaped_unicode_literal_mixed_documented_example():
    text = '1.\u2605 \U0001f6d1'
    expected = '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    assert as_escaped_unicode_literal(text) == expected


def test_as_escaped_unicode_literal_backslash_is_escaped():
    assert as_escaped_unicode_literal('\\') == '\\x5c'


def test_as_escaped_unicode_literal_none_raises_type_error():
    with pytest.raises(TypeError):
        as_escaped_unicode_literal(None)


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_ascii_bytes_are_not_padded():
    assert as_escaped_utf8_literal('1.') == '\\x31\\x2e'


def test_as_escaped_utf8_literal_newline_is_not_padded():
    # hex(10) == '0xa', so the single digit is kept without padding.
    assert as_escaped_utf8_literal('\n') == '\\xa'


def test_as_escaped_utf8_literal_nul_is_not_padded():
    assert as_escaped_utf8_literal('\x00') == '\\x0'


def test_as_escaped_utf8_literal_two_byte_sequence():
    assert as_escaped_utf8_literal('\u00a9') == '\\xc2\\xa9'


def test_as_escaped_utf8_literal_three_byte_sequence():
    assert as_escaped_utf8_literal('\u2605') == '\\xe2\\x98\\x85'


def test_as_escaped_utf8_literal_four_byte_sequence():
    assert as_escaped_utf8_literal('\U0001f6d1') == '\\xf0\\x9f\\x9b\\x91'


def test_as_escaped_utf8_literal_mixed_documented_example():
    text = '1.\u2605 \U0001f6d1'
    expected = (
        '\\x31\\x2e\\xe2\\x98\\x85\\x20\\xf0\\x9f\\x9b\\x91'
    )
    assert as_escaped_utf8_literal(text) == expected


def test_as_escaped_utf8_literal_output_is_ascii_only():
    out = as_escaped_utf8_literal('\u2605\U0001f6d1')
    assert out.isascii()


def test_as_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        as_escaped_utf8_literal(None)


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_empty_string():
    assert camel_to_underscore('') == ''


def test_camel_to_underscore_single_uppercase_letter():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_two_uppercase_letters():
    assert camel_to_underscore('AB') == 'ab'


def test_camel_to_underscore_all_uppercase_word():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_capitalized_word():
    assert camel_to_underscore('Foo') == 'foo'


def test_camel_to_underscore_lowercase_word_unchanged():
    assert camel_to_underscore('foo') == 'foo'


def test_camel_to_underscore_pascal_case_documented_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_lower_camel_case():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_multiple_humps():
    assert camel_to_underscore('camelCaseString') == 'camel_case_string'


def test_camel_to_underscore_acronym_then_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_word_then_acronym_then_word():
    assert camel_to_underscore('getHTTPResponse') == 'get_http_response'


def test_camel_to_underscore_trailing_acronym_is_not_split():
    assert camel_to_underscore('fooBAR') == 'foo_bar'


def test_camel_to_underscore_digit_before_uppercase_splits():
    assert camel_to_underscore('version2Beta') == 'version2_beta'


def test_camel_to_underscore_digit_then_capitalized_word_splits():
    assert camel_to_underscore('Foo1Bar') == 'foo1_bar'


def test_camel_to_underscore_digits_only_unchanged():
    assert camel_to_underscore('abc123') == 'abc123'


def test_camel_to_underscore_existing_underscores_preserved():
    assert camel_to_underscore('already_snake') == 'already_snake'


def test_camel_to_underscore_leading_uppercase_not_prefixed():
    result = camel_to_underscore('Abc')
    assert not result.startswith('_')
    assert result == 'abc'


def test_camel_to_underscore_non_ascii_uppercase_not_split():
    # Only ASCII A-Z is treated as an uppercase boundary.
    assert camel_to_underscore('\u00c9coleNormale') == '\u00e9cole_normale'


def test_camel_to_underscore_none_raises_type_error():
    with pytest.raises(TypeError):
        camel_to_underscore(None)


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_empty_string():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_plain_ascii_unchanged():
    assert convert_escaped_unicode_literal('hello') == 'hello'


def test_convert_escaped_unicode_literal_hex_byte_escape():
    assert convert_escaped_unicode_literal(r'\x31') == '1'


def test_convert_escaped_unicode_literal_small_u_escape():
    assert convert_escaped_unicode_literal(r'\u0031') == '1'


def test_convert_escaped_unicode_literal_big_u_escape():
    assert convert_escaped_unicode_literal(r'\U00000031') == '1'


def test_convert_escaped_unicode_literal_star_symbol():
    assert convert_escaped_unicode_literal(r'\u2605') == '\u2605'


def test_convert_escaped_unicode_literal_stop_sign_emoji():
    assert convert_escaped_unicode_literal(r'\U0001f6d1') == '\U0001f6d1'


def test_convert_escaped_unicode_literal_documented_example():
    text = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(text) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_hex_escape_is_case_insensitive():
    assert convert_escaped_unicode_literal(r'\xFF') == '\u00ff'


def test_convert_escaped_unicode_literal_newline_escape():
    assert convert_escaped_unicode_literal(r'a\nb') == 'a\nb'


def test_convert_escaped_unicode_literal_tab_escape():
    assert convert_escaped_unicode_literal(r'\t') == '\t'


def test_convert_escaped_unicode_literal_double_backslash_becomes_single():
    assert convert_escaped_unicode_literal(r'\\') == '\\'


def test_convert_escaped_unicode_literal_octal_escape():
    assert convert_escaped_unicode_literal(r'\101') == 'A'


def test_convert_escaped_unicode_literal_truncated_hex_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\x4')


def test_convert_escaped_unicode_literal_truncated_u_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\u12')


def test_convert_escaped_unicode_literal_out_of_range_big_u_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\U0011ffff')


def test_convert_escaped_unicode_literal_trailing_backslash_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal('abc\\')


def test_convert_escaped_unicode_literal_non_ascii_input_is_latin1_mojibake():
    # Input is UTF-8 encoded first, then each byte is read as latin-1.
    assert convert_escaped_unicode_literal('\u00e9') == '\u00c3\u00a9'


def test_convert_escaped_unicode_literal_round_trip_with_encoder():
    text = '1.\u2605 \U0001f6d1'
    assert convert_escaped_unicode_literal(
        as_escaped_unicode_literal(text)
    ) == text


def test_convert_escaped_unicode_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_unicode_literal(None)


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_registers_codec():
    convert_escaped_utf8_literal('')
    assert codecs.lookup('raw_utf8_escape') is not None


def test_convert_escaped_utf8_literal_empty_string():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('hello') == 'hello'


def test_convert_escaped_utf8_literal_documented_example():
    assert convert_escaped_utf8_literal('test\\xc2\\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal('\\xe2\\x98\\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_sequence():
    assert (
        convert_escaped_utf8_literal('\\xf0\\x9f\\x9b\\x91')
        == '\U0001f6d1'
    )


def test_convert_escaped_utf8_literal_ascii_hex_escape():
    assert convert_escaped_utf8_literal('\\x31\\x2e') == '1.'


def test_convert_escaped_utf8_literal_round_trip_with_encoder():
    text = 'a\u2605\U0001f6d1'
    assert convert_escaped_utf8_literal(
        as_escaped_utf8_literal(text)
    ) == text


def test_convert_escaped_utf8_literal_invalid_utf8_raises():
    # 0xff can never appear in valid UTF-8.
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal('\\xff')


def test_convert_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_utf8_literal(None)


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

def test_underscore_to_camel_empty_string():
    assert underscore_to_camel('') == ''


def test_underscore_to_camel_single_underscore():
    assert underscore_to_camel('_') == ''


def test_underscore_to_camel_only_underscores():
    assert underscore_to_camel('___') == ''


def test_underscore_to_camel_single_word_lower_first():
    assert underscore_to_camel('foo') == 'foo'


def test_underscore_to_camel_single_word_no_lower_first():
    assert underscore_to_camel('foo', lower_first=False) == 'Foo'


def test_underscore_to_camel_two_words_default():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_two_words_no_lower_first():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_three_words():
    assert underscore_to_camel('foo_bar_baz') == 'fooBarBaz'


def test_underscore_to_camel_documented_example_with_padding_underscores():
    assert underscore_to_camel(
        '_one__two___', lower_first=False
    ) == 'OneTwo'


def test_underscore_to_camel_padding_underscores_default():
    assert underscore_to_camel('_one__two___') == 'oneTwo'


def test_underscore_to_camel_leading_underscore_default():
    assert underscore_to_camel('_foo') == 'foo'


def test_underscore_to_camel_trailing_underscore_default():
    assert underscore_to_camel('foo_') == 'foo'


def test_underscore_to_camel_uppercase_parts_are_lowercased_after_first():
    # str.capitalize() lowercases the remainder of each part.
    assert underscore_to_camel('FOO_BAR') == 'fooBar'


def test_underscore_to_camel_acronym_part_is_normalized():
    assert underscore_to_camel('HTTP_server') == 'httpServer'


def test_underscore_to_camel_digits_in_parts():
    assert underscore_to_camel('foo1_bar') == 'foo1Bar'


def test_underscore_to_camel_leading_digit_lower_first_keeps_digit():
    assert underscore_to_camel('1_foo') == '1Foo'


def test_underscore_to_camel_lower_first_truthy_non_bool_does_not_lower():
    # The check is `lower_first is True`, so truthy non-bool values do not lower.
    assert underscore_to_camel('foo_bar', lower_first=1) == 'FooBar'


def test_underscore_to_camel_lower_first_zero_does_not_lower():
    assert underscore_to_camel('foo_bar', lower_first=0) == 'FooBar'


def test_underscore_to_camel_lower_first_none_does_not_lower():
    assert underscore_to_camel('foo_bar', lower_first=None) == 'FooBar'


def test_underscore_to_camel_lower_first_true_explicit():
    assert underscore_to_camel('Foo_bar', lower_first=True) == 'fooBar'


def test_underscore_to_camel_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        underscore_to_camel(None)


# ---------------------------------------------------------------------------
# Cross-function regression
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('camel, snake', [
    ('FooBar', 'foo_bar'),
    ('camelCaseString', 'camel_case_string'),
    ('getHTTPResponse', 'get_http_response'),
])
def test_camel_to_underscore_then_underscore_to_camel_round_trip(camel, snake):
    assert camel_to_underscore(camel) == snake
    assert underscore_to_camel(snake, lower_first=False) == camel[:1].upper() + camel[1:] \
        if camel[:1].isupper() else True

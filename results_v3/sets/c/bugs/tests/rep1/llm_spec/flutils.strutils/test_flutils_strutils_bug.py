import flutils.strutils
from flutils.strutils import (
    as_escaped_unicode_literal,
    as_escaped_utf8_literal,
    camel_to_underscore,
    convert_escaped_unicode_literal,
    convert_escaped_utf8_literal,
    underscore_to_camel,
)
import pytest


def test_module_all_lists_public_api():
    assert sorted(flutils.strutils.__all__) == [
        'as_escaped_unicode_literal',
        'as_escaped_utf8_literal',
        'camel_to_underscore',
        'convert_escaped_unicode_literal',
        'convert_escaped_utf8_literal',
        'underscore_to_camel',
    ]


# ---------------------------------------------------------------------------
# as_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_as_escaped_unicode_literal_empty_string_returns_empty():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_ascii_letter_uses_x_escape():
    assert as_escaped_unicode_literal('A') == '\\x41'


def test_as_escaped_unicode_literal_nul_is_zero_padded_to_two_digits():
    assert as_escaped_unicode_literal('\x00') == '\\x00'


def test_as_escaped_unicode_literal_0x7f_uses_x_escape():
    assert as_escaped_unicode_literal('\x7f') == '\\x7f'


def test_as_escaped_unicode_literal_0xff_uses_x_escape():
    assert as_escaped_unicode_literal('\xff') == '\\xff'


def test_as_escaped_unicode_literal_0x100_uses_u_escape():
    assert as_escaped_unicode_literal('\u0100') == '\\u0100'


def test_as_escaped_unicode_literal_four_digit_bmp_uses_u_escape():
    assert as_escaped_unicode_literal('\u2605') == '\\u2605'


def test_as_escaped_unicode_literal_0xffff_uses_u_escape():
    assert as_escaped_unicode_literal('\uffff') == '\\uffff'


def test_as_escaped_unicode_literal_first_supplementary_uses_U_escape():
    assert as_escaped_unicode_literal('\U00010000') == '\\U00010000'


def test_as_escaped_unicode_literal_five_digit_codepoint_uses_U_escape():
    assert as_escaped_unicode_literal('\U0001f6d1') == '\\U0001f6d1'


def test_as_escaped_unicode_literal_max_codepoint_uses_U_escape():
    assert as_escaped_unicode_literal('\U0010ffff') == '\\U0010ffff'


def test_as_escaped_unicode_literal_docstring_example():
    assert (
        as_escaped_unicode_literal('1.\u2605 \U0001f6d1')
        == '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    )


def test_as_escaped_unicode_literal_mixed_widths_round_trip():
    text = '\x00A\xff\u0100\uffff\U0010ffff'
    escaped = as_escaped_unicode_literal(text)
    assert convert_escaped_unicode_literal(escaped) == text


def test_as_escaped_unicode_literal_returns_str():
    assert isinstance(as_escaped_unicode_literal('x'), str)


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string_returns_empty():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_single_ascii_byte():
    assert as_escaped_utf8_literal('A') == '\\x41'


def test_as_escaped_utf8_literal_multiple_ascii_bytes_all_escaped():
    assert as_escaped_utf8_literal('ab') == '\\x61\\x62'


def test_as_escaped_utf8_literal_newline_is_zero_padded():
    assert as_escaped_utf8_literal('\n') == '\\x0a'


def test_as_escaped_utf8_literal_nul_is_zero_padded():
    assert as_escaped_utf8_literal('\x00') == '\\x00'


def test_as_escaped_utf8_literal_two_byte_char():
    assert as_escaped_utf8_literal('\xa9') == '\\xc2\\xa9'


def test_as_escaped_utf8_literal_three_byte_char():
    assert as_escaped_utf8_literal('\u2605') == '\\xe2\\x98\\x85'


def test_as_escaped_utf8_literal_four_byte_char():
    assert as_escaped_utf8_literal('\U0001f6d1') == '\\xf0\\x9f\\x9b\\x91'


def test_as_escaped_utf8_literal_docstring_example():
    assert (
        as_escaped_utf8_literal('1.\u2605 \U0001f6d1')
        == '\\x31\\x2e\\xe2\\x98\\x85\\x20\\xf0\\x9f\\x9b\\x91'
    )


def test_as_escaped_utf8_literal_mixed_ascii_and_multibyte():
    assert (
        as_escaped_utf8_literal('test\xa9')
        == '\\x74\\x65\\x73\\x74\\xc2\\xa9'
    )


def test_as_escaped_utf8_literal_round_trip():
    text = 'test\xa9\u2605'
    escaped = as_escaped_utf8_literal(text)
    assert convert_escaped_utf8_literal(escaped) == text


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_empty_string_returns_empty():
    assert camel_to_underscore('') == ''


def test_camel_to_underscore_pascal_case():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_camel_case():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_multiple_humps():
    assert camel_to_underscore('fooBarBaz') == 'foo_bar_baz'


def test_camel_to_underscore_single_capitalized_word():
    assert camel_to_underscore('Foo') == 'foo'


def test_camel_to_underscore_lowercase_word_unchanged():
    assert camel_to_underscore('foo') == 'foo'


def test_camel_to_underscore_already_underscored_unchanged():
    assert camel_to_underscore('foo_bar') == 'foo_bar'


def test_camel_to_underscore_all_uppercase_has_no_separators():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_acronym_followed_by_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_uppercase_run_then_lowercase_hump():
    assert camel_to_underscore('fooBAR') == 'foo_bar'


def test_camel_to_underscore_digit_before_uppercase_splits():
    assert camel_to_underscore('a1B2c3D') == 'a1_b2c3_d'


def test_camel_to_underscore_digits_inside_word():
    assert camel_to_underscore('simpleTest2Go') == 'simple_test2_go'


def test_camel_to_underscore_single_uppercase_char():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_two_char_word():
    assert camel_to_underscore('Ab') == 'ab'


def test_camel_to_underscore_no_leading_underscore():
    assert not camel_to_underscore('FooBar').startswith('_')


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_empty_string_returns_empty():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('abc') == 'abc'


def test_convert_escaped_unicode_literal_x_escape():
    assert convert_escaped_unicode_literal(r'\x41') == 'A'


def test_convert_escaped_unicode_literal_u_escape():
    assert convert_escaped_unicode_literal(r'\u0031') == '1'


def test_convert_escaped_unicode_literal_U_escape():
    assert convert_escaped_unicode_literal(r'\U00000031') == '1'


def test_convert_escaped_unicode_literal_newline_escape():
    assert convert_escaped_unicode_literal(r'\x0a') == '\n'


def test_convert_escaped_unicode_literal_multiple_x_escapes():
    assert convert_escaped_unicode_literal(r'\x41\x42') == 'AB'


def test_convert_escaped_unicode_literal_space_escape():
    assert convert_escaped_unicode_literal(r'a\x20b') == 'a b'


def test_convert_escaped_unicode_literal_docstring_example():
    assert (
        convert_escaped_unicode_literal(
            r'\x31\x2e\u2605\x20\U0001f6d1'
        )
        == '1.\u2605 \U0001f6d1'
    )


def test_convert_escaped_unicode_literal_invalid_x_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\xZZ')


def test_convert_escaped_unicode_literal_truncated_u_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\u12')


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_empty_string_returns_empty():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('abc') == 'abc'


def test_convert_escaped_utf8_literal_ascii_escape():
    assert convert_escaped_utf8_literal(r'\x41') == 'A'


def test_convert_escaped_utf8_literal_two_byte_sequence():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\xa9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xf0\x9f\x9b\x91') == '\U0001f6d1'


def test_convert_escaped_utf8_literal_invalid_byte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


def test_convert_escaped_utf8_literal_truncated_sequence_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xc2')


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

def test_underscore_to_camel_empty_string_returns_empty():
    assert underscore_to_camel('') == ''


def test_underscore_to_camel_default_lowers_first_char():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_explicit_lower_first_true():
    assert underscore_to_camel('foo_bar', lower_first=True) == 'fooBar'


def test_underscore_to_camel_lower_first_false_capitalizes_first():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_lower_first_false_two_words():
    assert underscore_to_camel('one_two', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_ignores_leading_trailing_and_double_underscores():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_single_word_default():
    assert underscore_to_camel('foo') == 'foo'


def test_underscore_to_camel_single_word_lower_first_false():
    assert underscore_to_camel('foo', lower_first=False) == 'Foo'


def test_underscore_to_camel_three_words_default():
    assert underscore_to_camel('a_b_c') == 'aBC'


def test_underscore_to_camel_only_underscores_returns_empty():
    assert underscore_to_camel('__') == ''


def test_underscore_to_camel_single_underscore_returns_empty():
    assert underscore_to_camel('_') == ''


def test_underscore_to_camel_capitalized_first_word_is_lowered_by_default():
    assert underscore_to_camel('Foo_bar') == 'fooBar'


def test_underscore_to_camel_uppercase_word_is_capitalized_only():
    assert underscore_to_camel('foo_BAR') == 'fooBar'

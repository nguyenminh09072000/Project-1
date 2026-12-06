"""Regression tests for flutils.strutils.

Each expected value is what the current implementation returns or raises.
Several functions contain defects (noted inline). They are pinned as-is so
that any change in behaviour is detected.
"""
import codecs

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
# Module interface
# ---------------------------------------------------------------------------

def test_all_exports_exact_public_names():
    assert len(flutils.strutils.__all__) == 6
    assert set(flutils.strutils.__all__) == {
        'as_escaped_unicode_literal',
        'as_escaped_utf8_literal',
        'camel_to_underscore',
        'convert_escaped_unicode_literal',
        'convert_escaped_utf8_literal',
        'underscore_to_camel',
    }


# ---------------------------------------------------------------------------
# as_escaped_unicode_literal
#
# Actual behaviour: a character whose hex digits number 1 or 2 (code points
# 0x00-0xFF) is emitted as '\U' + 8 zero-padded digits. Any character whose
# hex has 3 or more digits is emitted as '\x' + hex (no padding, no
# truncation). The '\u' branch is unreachable.
# ---------------------------------------------------------------------------

def test_as_escaped_unicode_literal_empty_string():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_ascii_letter_uses_capital_U_form():
    assert as_escaped_unicode_literal('a') == r'\U00000061'


def test_as_escaped_unicode_literal_nul_char_is_zero_padded():
    assert as_escaped_unicode_literal('\x00') == r'\U00000000'


def test_as_escaped_unicode_literal_single_hex_digit_char_is_padded():
    # hex(5) == '0x5' -> one hex digit, padded to eight.
    assert as_escaped_unicode_literal('\x05') == r'\U00000005'


def test_as_escaped_unicode_literal_latin1_max_uses_capital_U_form():
    assert as_escaped_unicode_literal('\xff') == r'\U000000ff'


def test_as_escaped_unicode_literal_three_digit_code_point_uses_x_form():
    assert as_escaped_unicode_literal('\u0100') == r'\x100'


def test_as_escaped_unicode_literal_four_digit_code_point_uses_x_form():
    assert as_escaped_unicode_literal('\u2605') == r'\x2605'


def test_as_escaped_unicode_literal_five_digit_code_point_uses_x_form():
    assert as_escaped_unicode_literal('\U0001f6d1') == r'\x1f6d1'


def test_as_escaped_unicode_literal_mixed_docstring_example():
    text = '1.\u2605 \U0001f6d1'
    assert as_escaped_unicode_literal(text) == (
        r'\U00000031\U0000002e\x2605\U00000020\x1f6d1'
    )


def test_as_escaped_unicode_literal_returns_str():
    assert isinstance(as_escaped_unicode_literal('xy'), str)


def test_as_escaped_unicode_literal_none_raises_type_error():
    with pytest.raises(TypeError):
        as_escaped_unicode_literal(None)


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
#
# Actual behaviour: the loop assigns (=) instead of appending (+=), so only
# the escape for the LAST UTF-8 byte is returned. Bytes are formatted with
# hex() and not padded, so 0x00 becomes '\x0'.
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_single_ascii_char():
    assert as_escaped_utf8_literal('a') == r'\x61'


def test_as_escaped_utf8_literal_only_last_byte_is_returned():
    assert as_escaped_utf8_literal('ab') == r'\x62'


def test_as_escaped_utf8_literal_nul_is_not_padded():
    assert as_escaped_utf8_literal('\x00') == r'\x0'


def test_as_escaped_utf8_literal_two_byte_char_returns_last_byte():
    # 'e' with acute -> UTF-8 0xC3 0xA9; last byte 0xA9.
    assert as_escaped_utf8_literal('\u00e9') == r'\xa9'


def test_as_escaped_utf8_literal_three_byte_char_returns_last_byte():
    # U+2605 -> UTF-8 0xE2 0x98 0x85; last byte 0x85.
    assert as_escaped_utf8_literal('\u2605') == r'\x85'


def test_as_escaped_utf8_literal_four_byte_char_returns_last_byte():
    # U+1F6D1 -> UTF-8 0xF0 0x9F 0x9B 0x91; last byte 0x91.
    assert as_escaped_utf8_literal('\U0001f6d1') == r'\x91'


def test_as_escaped_utf8_literal_mixed_text_returns_last_byte():
    assert as_escaped_utf8_literal('1.\u2605 \U0001f6d1') == r'\x91'


def test_as_escaped_utf8_literal_lone_surrogate_raises_encode_error():
    with pytest.raises(UnicodeEncodeError):
        as_escaped_utf8_literal('\ud800')


def test_as_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        as_escaped_utf8_literal(None)


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_empty_string():
    assert camel_to_underscore('') == ''


def test_camel_to_underscore_basic_camel_case():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_leading_lowercase():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_single_leading_capital_is_not_split():
    assert camel_to_underscore('Foo') == 'foo'


def test_camel_to_underscore_single_capital_letter():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_all_uppercase_is_only_lowercased():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_uppercase_run_then_word():
    assert camel_to_underscore('FOOBar') == 'foo_bar'


def test_camel_to_underscore_acronym_then_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_digit_before_capital_splits():
    assert camel_to_underscore('version2Beta') == 'version2_beta'


def test_camel_to_underscore_capital_after_digits_in_acronym():
    assert camel_to_underscore('parseHTML5Tag') == 'parse_html5_tag'


def test_camel_to_underscore_capital_after_letter_then_capital():
    assert camel_to_underscore('AbC') == 'ab_c'


def test_camel_to_underscore_digit_then_capital_at_start():
    assert camel_to_underscore('A1B') == 'a1_b'


def test_camel_to_underscore_space_before_capital_is_kept():
    assert camel_to_underscore('Foo Bar') == 'foo _bar'


def test_camel_to_underscore_already_underscored_is_unchanged():
    assert camel_to_underscore('foo_bar') == 'foo_bar'


def test_camel_to_underscore_lowercase_only_is_unchanged():
    assert camel_to_underscore('foo') == 'foo'


def test_camel_to_underscore_none_raises_type_error():
    with pytest.raises(TypeError):
        camel_to_underscore(None)


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_empty_string():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('plain') == 'plain'


def test_convert_escaped_unicode_literal_x_form():
    assert convert_escaped_unicode_literal(r'\x31') == '1'


def test_convert_escaped_unicode_literal_u_form():
    assert convert_escaped_unicode_literal(r'\u0031') == '1'


def test_convert_escaped_unicode_literal_capital_U_form():
    assert convert_escaped_unicode_literal(r'\U00000031') == '1'


def test_convert_escaped_unicode_literal_uppercase_hex_digits():
    assert convert_escaped_unicode_literal(r'\x4A') == 'J'


def test_convert_escaped_unicode_literal_lowercase_hex_digits():
    assert convert_escaped_unicode_literal(r'\x4a') == 'J'


def test_convert_escaped_unicode_literal_octal_escape():
    assert convert_escaped_unicode_literal(r'\101') == 'A'


def test_convert_escaped_unicode_literal_simple_control_escapes():
    assert convert_escaped_unicode_literal(r'\n') == '\n'
    assert convert_escaped_unicode_literal(r'\t') == '\t'


def test_convert_escaped_unicode_literal_double_backslash_is_single():
    assert convert_escaped_unicode_literal(r'\\') == '\\'


def test_convert_escaped_unicode_literal_docstring_example():
    text = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(text) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_non_ascii_input_is_mojibake():
    # Input is encoded as UTF-8 and then decoded by unicode_escape, which
    # treats each byte as Latin-1: 'e' with acute becomes two characters.
    assert convert_escaped_unicode_literal('\u00e9') == '\u00c3\u00a9'


def test_convert_escaped_unicode_literal_truncated_x_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\x3')


def test_convert_escaped_unicode_literal_truncated_u_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\u12')


def test_convert_escaped_unicode_literal_out_of_range_U_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\U0011ffff')


def test_convert_escaped_unicode_literal_trailing_backslash_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal('abc\\')


def test_convert_escaped_unicode_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_unicode_literal(None)


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_empty_string():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_plain_ascii_unchanged():
    assert convert_escaped_utf8_literal('abc') == 'abc'


def test_convert_escaped_utf8_literal_two_byte_sequence():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xf0\x9f\x9b\x91') == '\U0001f6d1'


def test_convert_escaped_utf8_literal_registers_codec():
    convert_escaped_utf8_literal('')
    # Raises LookupError if the codec was not registered.
    assert codecs.lookup('raw_utf8_escape') is not None


def test_convert_escaped_utf8_literal_invalid_utf8_bytes_raise():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


def test_convert_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_utf8_literal(None)


# ---------------------------------------------------------------------------
# underscore_to_camel
#
# Actual behaviour: with lower_first True (the default), the code evaluates
# `out[:1].lower() - out[1:]`, which subtracts two strings and raises
# TypeError for every input. Only lower_first values that are not the
# object True (False, 0, None, 1, ...) return a result.
# ---------------------------------------------------------------------------

def test_underscore_to_camel_default_lower_first_raises_type_error():
    with pytest.raises(TypeError):
        underscore_to_camel('foo_bar')


def test_underscore_to_camel_explicit_lower_first_true_raises_type_error():
    with pytest.raises(TypeError):
        underscore_to_camel('foo_bar', lower_first=True)


def test_underscore_to_camel_empty_with_default_raises_type_error():
    with pytest.raises(TypeError):
        underscore_to_camel('')


def test_underscore_to_camel_empty_string_lower_first_false():
    assert underscore_to_camel('', lower_first=False) == ''


def test_underscore_to_camel_basic_words_lower_first_false():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_positional_lower_first_false():
    assert underscore_to_camel('foo_bar', False) == 'FooBar'


def test_underscore_to_camel_single_word_lower_first_false():
    assert underscore_to_camel('foo', lower_first=False) == 'Foo'


def test_underscore_to_camel_only_underscores_lower_first_false():
    assert underscore_to_camel('___', lower_first=False) == ''


def test_underscore_to_camel_leading_trailing_and_double_underscores():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_double_underscore_between_words():
    assert underscore_to_camel('foo__bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_uppercase_input_is_lowercased_per_word():
    assert underscore_to_camel('FOO_BAR', lower_first=False) == 'FooBar'


def test_underscore_to_camel_capitalises_already_capital_word():
    assert underscore_to_camel('x_Y', lower_first=False) == 'XY'


def test_underscore_to_camel_digits_are_preserved():
    assert underscore_to_camel('a1_b2', lower_first=False) == 'A1B2'


def test_underscore_to_camel_leading_digit_word_is_unchanged():
    assert underscore_to_camel('foo_123bar', lower_first=False) == 'Foo123bar'


def test_underscore_to_camel_truthy_non_bool_skips_lowering():
    # `lower_first is True` is False for 1, so no TypeError occurs.
    assert underscore_to_camel('foo_bar', 1) == 'FooBar'


def test_underscore_to_camel_falsy_zero_skips_lowering():
    assert underscore_to_camel('foo_bar', 0) == 'FooBar'


def test_underscore_to_camel_none_lower_first_skips_lowering():
    assert underscore_to_camel('foo_bar', None) == 'FooBar'


def test_underscore_to_camel_none_text_raises_attribute_error():
    with pytest.raises(AttributeError):
        underscore_to_camel(None, lower_first=False)

import flutils.codecs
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


# ---------------------------------------------------------------------------
# Module-level API
# ---------------------------------------------------------------------------

def test_module_all_exports_exact_public_names():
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


def test_as_escaped_unicode_literal_ascii_letter_uses_x_format():
    assert as_escaped_unicode_literal('a') == r'\x61'


def test_as_escaped_unicode_literal_digit_one_uses_x_format():
    assert as_escaped_unicode_literal('1') == r'\x31'


def test_as_escaped_unicode_literal_nul_is_zero_padded_to_two_digits():
    assert as_escaped_unicode_literal('\x00') == r'\x00'


def test_as_escaped_unicode_literal_single_hex_digit_is_zero_padded():
    # ord 0x09 -> hex '9' (length 1) -> padded to '09'
    assert as_escaped_unicode_literal('\t') == r'\x09'


def test_as_escaped_unicode_literal_space_uses_x_format():
    assert as_escaped_unicode_literal(' ') == r'\x20'


def test_as_escaped_unicode_literal_highest_one_byte_char_uses_x_format():
    assert as_escaped_unicode_literal('\xff') == r'\xff'


def test_as_escaped_unicode_literal_latin_e_acute_uses_x_format():
    assert as_escaped_unicode_literal('\xe9') == r'\xe9'


def test_as_escaped_unicode_literal_smallest_three_digit_code_point_uses_u_format():
    # U+0100 -> hex '100' (length 3) -> '\u0100'
    assert as_escaped_unicode_literal('\u0100') == r'\u0100'


def test_as_escaped_unicode_literal_largest_three_digit_code_point_uses_u_format():
    # U+0FFF -> hex 'fff' (length 3) -> '\u0fff'
    assert as_escaped_unicode_literal('\u0fff') == r'\u0fff'


def test_as_escaped_unicode_literal_four_digit_code_point_uses_capital_u_format():
    # U+2605 -> hex '2605' (length 4) falls to the else branch -> 8-digit \U form
    assert as_escaped_unicode_literal('\u2605') == r'\U00002605'


def test_as_escaped_unicode_literal_smallest_four_digit_code_point_uses_capital_u():
    # U+1000 -> hex '1000' (length 4) -> '\U00001000'
    assert as_escaped_unicode_literal('\u1000') == r'\U00001000'


def test_as_escaped_unicode_literal_largest_bmp_code_point_uses_capital_u():
    assert as_escaped_unicode_literal('\uffff') == r'\U0000ffff'


def test_as_escaped_unicode_literal_five_digit_code_point_uses_u_format_unpadded():
    # U+1F6D1 -> hex '1f6d1' (length 5) -> '\u' + 5 digits (no truncation)
    assert as_escaped_unicode_literal('\U0001f6d1') == r'\u1f6d1'


def test_as_escaped_unicode_literal_smallest_five_digit_code_point():
    # U+10000 -> hex '10000' (length 5) -> '\u10000'
    assert as_escaped_unicode_literal('\U00010000') == r'\u10000'


def test_as_escaped_unicode_literal_largest_five_digit_code_point():
    # U+FFFFF -> hex 'fffff' (length 5) -> '\ufffff'
    assert as_escaped_unicode_literal('\U000fffff') == r'\ufffff'


def test_as_escaped_unicode_literal_six_digit_code_point_uses_capital_u():
    # U+100000 -> hex '100000' (length 6) -> '\U00100000'
    assert as_escaped_unicode_literal('\U00100000') == r'\U00100000'


def test_as_escaped_unicode_literal_max_code_point_uses_capital_u():
    assert as_escaped_unicode_literal('\U0010ffff') == r'\U0010ffff'


def test_as_escaped_unicode_literal_mixed_string_each_char_escaped_independently():
    text = '1.\u2605 \U0001f6d1'
    assert as_escaped_unicode_literal(text) == r'\x31\x2e\U00002605\x20\u1f6d1'


def test_as_escaped_unicode_literal_output_length_per_char_is_deterministic():
    # 'a' -> 4 chars, '\u0100' -> 6 chars, '\u2605' -> 10 chars
    assert len(as_escaped_unicode_literal('a')) == 4
    assert len(as_escaped_unicode_literal('\u0100')) == 6
    assert len(as_escaped_unicode_literal('\u2605')) == 10


def test_as_escaped_unicode_literal_none_raises_type_error():
    with pytest.raises(TypeError):
        as_escaped_unicode_literal(None)


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# NOTE: the loop reassigns `out` on every iteration, so only the escape for
# the LAST UTF-8 byte is returned. Single-digit bytes are not zero-padded.
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string_returns_empty():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_single_ascii_char():
    assert as_escaped_utf8_literal('a') == r'\x61'


def test_as_escaped_utf8_literal_only_last_byte_is_kept():
    assert as_escaped_utf8_literal('ab') == r'\x62'


def test_as_escaped_utf8_literal_long_ascii_returns_last_byte_only():
    assert as_escaped_utf8_literal('hello') == r'\x6f'


def test_as_escaped_utf8_literal_single_digit_byte_not_zero_padded():
    # hex(5) == '0x5' -> '\x5'
    assert as_escaped_utf8_literal('\x05') == r'\x5'


def test_as_escaped_utf8_literal_nul_byte_not_zero_padded():
    assert as_escaped_utf8_literal('\x00') == r'\x0'


def test_as_escaped_utf8_literal_two_byte_char_returns_last_byte():
    # U+00E9 -> utf8 c3 a9 -> last byte a9
    assert as_escaped_utf8_literal('\u00e9') == r'\xa9'


def test_as_escaped_utf8_literal_three_byte_char_returns_last_byte():
    # U+2605 -> utf8 e2 98 85 -> last byte 85
    assert as_escaped_utf8_literal('\u2605') == r'\x85'


def test_as_escaped_utf8_literal_four_byte_char_returns_last_byte():
    # U+1F6D1 -> utf8 f0 9f 9b 91 -> last byte 91
    assert as_escaped_utf8_literal('\U0001f6d1') == r'\x91'


def test_as_escaped_utf8_literal_mixed_string_returns_last_byte_of_last_char():
    assert as_escaped_utf8_literal('1.\u2605 \U0001f6d1') == r'\x91'


def test_as_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        as_escaped_utf8_literal(None)


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_empty_string_returns_empty():
    assert camel_to_underscore('') == ''


def test_camel_to_underscore_lowercase_unchanged():
    assert camel_to_underscore('foo') == 'foo'


def test_camel_to_underscore_single_uppercase_letter_lowercased():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_leading_capital_no_underscore():
    assert camel_to_underscore('Foo') == 'foo'


def test_camel_to_underscore_basic_camel_case():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_lower_then_upper():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_two_letters_lower_then_upper():
    assert camel_to_underscore('aB') == 'a_b'


def test_camel_to_underscore_all_uppercase_has_no_underscores():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_acronym_followed_by_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_acronym_inside_word():
    assert camel_to_underscore('getHTTPResponseCode') == 'get_http_response_code'


def test_camel_to_underscore_trailing_uppercase_run_has_no_split():
    assert camel_to_underscore('fooBAR') == 'foo_bar'


def test_camel_to_underscore_digit_before_uppercase_splits():
    assert camel_to_underscore('version2Beta') == 'version2_beta'


def test_camel_to_underscore_digit_before_uppercase_in_middle():
    assert camel_to_underscore('Foo9Bar') == 'foo9_bar'


def test_camel_to_underscore_trailing_digits_no_split():
    assert camel_to_underscore('Foo2') == 'foo2'


def test_camel_to_underscore_existing_space_is_not_replaced():
    assert camel_to_underscore('Foo Bar') == 'foo bar'


def test_camel_to_underscore_existing_underscore_is_kept():
    assert camel_to_underscore('a_B') == 'a_b'


def test_camel_to_underscore_leading_underscore_then_capital_gets_extra_underscore():
    assert camel_to_underscore('_Foo') == '__foo'


def test_camel_to_underscore_non_ascii_uppercase_is_not_split_point():
    # 'C' follows a non-ASCII letter, which is not in [a-z0-9]; the second
    # alternative still matches because 'C' is followed by a lowercase letter.
    assert camel_to_underscore('\u00e9Clair') == '\u00e9_clair'


def test_camel_to_underscore_none_raises_type_error():
    with pytest.raises(TypeError):
        camel_to_underscore(None)


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_empty_string_returns_empty():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('plain') == 'plain'


def test_convert_escaped_unicode_literal_x_escape():
    assert convert_escaped_unicode_literal(r'\x41') == 'A'


def test_convert_escaped_unicode_literal_x_escape_nul():
    assert convert_escaped_unicode_literal(r'\x00') == '\x00'


def test_convert_escaped_unicode_literal_u_escape():
    assert convert_escaped_unicode_literal(r'\u2605') == '\u2605'


def test_convert_escaped_unicode_literal_capital_u_escape():
    assert convert_escaped_unicode_literal(r'\U0001f6d1') == '\U0001f6d1'


def test_convert_escaped_unicode_literal_docstring_example():
    text = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(text) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_control_escapes():
    assert convert_escaped_unicode_literal(r'a\tb') == 'a\tb'
    assert convert_escaped_unicode_literal(r'a\nb') == 'a\nb'


def test_convert_escaped_unicode_literal_named_escape():
    assert convert_escaped_unicode_literal(r'\N{BULLET}') == '\u2022'


def test_convert_escaped_unicode_literal_raw_non_ascii_is_read_as_latin1_bytes():
    # 'é' is UTF-8 encoded to c3 a9, then decoded as latin-1 by unicode_escape
    assert convert_escaped_unicode_literal('\u00e9') == '\u00c3\u00a9'


def test_convert_escaped_unicode_literal_round_trip_with_escaped_output():
    original = '\u00e9\u2605'
    escaped = as_escaped_unicode_literal(original)
    assert convert_escaped_unicode_literal(escaped) == original


def test_convert_escaped_unicode_literal_five_digit_round_trip_is_not_lossless():
    # as_escaped_unicode_literal emits '\u1f6d1' for U+1F6D1, and \u only
    # consumes 4 hex digits, so the round trip yields U+1F6D followed by '1'.
    escaped = as_escaped_unicode_literal('\U0001f6d1')
    assert convert_escaped_unicode_literal(escaped) == '\u1f6d' + '1'


def test_convert_escaped_unicode_literal_truncated_x_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\x4')


def test_convert_escaped_unicode_literal_truncated_u_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\u12')


def test_convert_escaped_unicode_literal_out_of_range_capital_u_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\U0011ffff')


def test_convert_escaped_unicode_literal_invalid_hex_digits_raise():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\xZZ')


def test_convert_escaped_unicode_literal_trailing_backslash_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal('abc\\')


def test_convert_escaped_unicode_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_unicode_literal(None)


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_empty_string_returns_empty():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('hello') == 'hello'


def test_convert_escaped_utf8_literal_docstring_example():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_invalid_utf8_byte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


def test_convert_escaped_utf8_literal_registers_codecs_on_each_call(monkeypatch):
    real_register = flutils.codecs.register_codecs
    calls = []

    def fake_register():
        calls.append(1)
        real_register()

    monkeypatch.setattr(flutils.codecs, 'register_codecs', fake_register)
    assert convert_escaped_utf8_literal('abc') == 'abc'
    assert convert_escaped_utf8_literal('abc') == 'abc'
    assert calls == [1, 1]


def test_convert_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_utf8_literal(None)


# ---------------------------------------------------------------------------
# underscore_to_camel
# NOTE: the list comprehension evaluates `x.capitalize() and ''`, which is
# always '' (either the falsy capitalize() result or the empty string), so
# the joined output is always ''. Every input therefore yields ''.
# ---------------------------------------------------------------------------

def test_underscore_to_camel_empty_string_returns_empty():
    assert underscore_to_camel('') == ''


def test_underscore_to_camel_basic_input_returns_empty():
    assert underscore_to_camel('foo_bar') == ''


def test_underscore_to_camel_lower_first_false_returns_empty():
    assert underscore_to_camel('foo_bar', lower_first=False) == ''


def test_underscore_to_camel_lower_first_default_matches_explicit_true():
    assert underscore_to_camel('foo_bar') == underscore_to_camel('foo_bar', lower_first=True)


def test_underscore_to_camel_only_underscores_returns_empty():
    assert underscore_to_camel('_one__two___', lower_first=False) == ''


def test_underscore_to_camel_single_word_returns_empty():
    assert underscore_to_camel('foo') == ''


def test_underscore_to_camel_non_ascii_input_returns_empty():
    assert underscore_to_camel('\u00e9_\u2605') == ''


def test_underscore_to_camel_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        underscore_to_camel(None)

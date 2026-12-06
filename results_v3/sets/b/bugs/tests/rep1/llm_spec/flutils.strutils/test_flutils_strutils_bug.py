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
# Module-level API
# ---------------------------------------------------------------------------

def test_module_all_lists_public_functions():
    assert sorted(flutils.strutils.__all__) == [
        'as_escaped_unicode_literal',
        'as_escaped_utf8_literal',
        'camel_to_underscore',
        'convert_escaped_unicode_literal',
        'convert_escaped_utf8_literal',
        'underscore_to_camel',
    ]


def test_module_all_names_are_callable():
    for name in flutils.strutils.__all__:
        assert callable(getattr(flutils.strutils, name))


# ---------------------------------------------------------------------------
# as_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_as_escaped_unicode_literal_empty_string_returns_empty():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_ascii_letter_uses_hex_escape():
    assert as_escaped_unicode_literal('a') == r'\x61'


def test_as_escaped_unicode_literal_digit_uses_hex_escape():
    assert as_escaped_unicode_literal('1') == r'\x31'


def test_as_escaped_unicode_literal_space_uses_hex_escape():
    assert as_escaped_unicode_literal(' ') == r'\x20'


def test_as_escaped_unicode_literal_nul_is_zero_padded_hex():
    assert as_escaped_unicode_literal('\x00') == r'\x00'


def test_as_escaped_unicode_literal_latin1_char_uses_hex_escape():
    assert as_escaped_unicode_literal('\xe9') == r'\xe9'


def test_as_escaped_unicode_literal_0xff_boundary_uses_hex_escape():
    assert as_escaped_unicode_literal('\xff') == r'\xff'


def test_as_escaped_unicode_literal_0x100_boundary_uses_u_escape():
    assert as_escaped_unicode_literal('\u0100') == r'\u0100'


def test_as_escaped_unicode_literal_bmp_low_digits_zero_padded():
    assert as_escaped_unicode_literal('\u0a01') == r'\u0a01'


def test_as_escaped_unicode_literal_bmp_max_uses_u_escape():
    assert as_escaped_unicode_literal('\uffff') == r'\uffff'


def test_as_escaped_unicode_literal_supplementary_start_uses_U_escape():
    assert as_escaped_unicode_literal('\U00010000') == r'\U00010000'


def test_as_escaped_unicode_literal_max_codepoint_uses_U_escape():
    assert as_escaped_unicode_literal('\U0010ffff') == r'\U0010ffff'


def test_as_escaped_unicode_literal_supplementary_emoji_uses_U_escape():
    assert as_escaped_unicode_literal('\U0001f6d1') == r'\U0001f6d1'


def test_as_escaped_unicode_literal_mixed_string():
    assert as_escaped_unicode_literal('a\u2605') == r'\x61\u2605'


def test_as_escaped_unicode_literal_documented_example():
    text = '1.\u2605 \U0001f6d1'
    assert as_escaped_unicode_literal(text) == r'\x31\x2e\u2605\x20\U0001f6d1'


def test_as_escaped_unicode_literal_round_trips_through_convert():
    text = '1.\u2605 \U0001f6d1 abc\xe9'
    assert convert_escaped_unicode_literal(
        as_escaped_unicode_literal(text)
    ) == text


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string_returns_empty():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_single_ascii_char():
    assert as_escaped_utf8_literal('a') == r'\x61'


def test_as_escaped_utf8_literal_multiple_ascii_chars_all_present():
    assert as_escaped_utf8_literal('abc') == r'\x61\x62\x63'


def test_as_escaped_utf8_literal_nul_byte():
    assert as_escaped_utf8_literal('\x00') == r'\x00'


def test_as_escaped_utf8_literal_small_byte_is_zero_padded():
    assert as_escaped_utf8_literal('\x05') == r'\x05'


def test_as_escaped_utf8_literal_single_byte_upper_boundary():
    assert as_escaped_utf8_literal('\x7f') == r'\x7f'


def test_as_escaped_utf8_literal_two_byte_char():
    assert as_escaped_utf8_literal('\xe9') == r'\xc3\xa9'


def test_as_escaped_utf8_literal_three_byte_char():
    assert as_escaped_utf8_literal('\u2605') == r'\xe2\x98\x85'


def test_as_escaped_utf8_literal_four_byte_char():
    assert as_escaped_utf8_literal('\U0001f6d1') == r'\xf0\x9f\x9b\x91'


def test_as_escaped_utf8_literal_documented_example():
    text = '1.\u2605 \U0001f6d1'
    assert as_escaped_utf8_literal(text) == (
        r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    )


def test_as_escaped_utf8_literal_round_trips_through_convert():
    text = '1.\u2605 \U0001f6d1'
    assert convert_escaped_utf8_literal(
        as_escaped_utf8_literal(text)
    ) == text


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_documented_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_empty_string_returns_empty():
    assert camel_to_underscore('') == ''


def test_camel_to_underscore_lowercase_unchanged():
    assert camel_to_underscore('foo') == 'foo'


def test_camel_to_underscore_single_capital_is_lowered():
    assert camel_to_underscore('Foo') == 'foo'


def test_camel_to_underscore_single_uppercase_char():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_lower_then_upper_inserts_underscore():
    assert camel_to_underscore('aB') == 'a_b'


def test_camel_to_underscore_fooBar_lowercase_start():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_multiple_words():
    assert camel_to_underscore('fooBarBaz') == 'foo_bar_baz'


def test_camel_to_underscore_acronym_before_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_acronym_inside_word():
    assert camel_to_underscore('getHTTPResponseCode') == (
        'get_http_response_code'
    )


def test_camel_to_underscore_digit_before_capital():
    assert camel_to_underscore('version2Beta') == 'version2_beta'


def test_camel_to_underscore_digits_without_capital_unchanged():
    assert camel_to_underscore('Field1') == 'field1'


def test_camel_to_underscore_all_caps_has_no_underscores():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_trailing_acronym_not_split():
    assert camel_to_underscore('fooBAR') == 'foo_bar'


def test_camel_to_underscore_existing_underscores_preserved():
    assert camel_to_underscore('already_snake') == 'already_snake'


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_empty_string_returns_empty():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('plain') == 'plain'


def test_convert_escaped_unicode_literal_hex_escape():
    assert convert_escaped_unicode_literal(r'\x41') == 'A'


def test_convert_escaped_unicode_literal_multiple_hex_escapes():
    assert convert_escaped_unicode_literal(r'\x31\x2e') == '1.'


def test_convert_escaped_unicode_literal_hex_nul():
    assert convert_escaped_unicode_literal(r'\x00') == '\x00'


def test_convert_escaped_unicode_literal_hex_tilde():
    assert convert_escaped_unicode_literal(r'\x7e') == '~'


def test_convert_escaped_unicode_literal_u_escape():
    assert convert_escaped_unicode_literal(r'\u0041') == 'A'


def test_convert_escaped_unicode_literal_u_escape_non_ascii():
    assert convert_escaped_unicode_literal(r'\u2605') == '\u2605'


def test_convert_escaped_unicode_literal_U_escape():
    assert convert_escaped_unicode_literal(r'\U00000041') == 'A'


def test_convert_escaped_unicode_literal_U_escape_emoji():
    assert convert_escaped_unicode_literal(r'\U0001f6d1') == '\U0001f6d1'


def test_convert_escaped_unicode_literal_escaped_backslash_is_literal():
    assert convert_escaped_unicode_literal(r'\\x41') == r'\x41'


def test_convert_escaped_unicode_literal_newline_escape():
    assert convert_escaped_unicode_literal(r'a\nb') == 'a\nb'


def test_convert_escaped_unicode_literal_documented_example():
    text = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(text) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_invalid_hex_raises():
    with pytest_raises_unicode_decode_error():
        convert_escaped_unicode_literal(r'\xZZ')


def test_convert_escaped_unicode_literal_truncated_u_escape_raises():
    with pytest_raises_unicode_decode_error():
        convert_escaped_unicode_literal(r'\u12')


def test_convert_escaped_unicode_literal_out_of_range_U_escape_raises():
    with pytest_raises_unicode_decode_error():
        convert_escaped_unicode_literal(r'\U00110000')


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_empty_string_returns_empty():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('plain') == 'plain'


def test_convert_escaped_utf8_literal_two_byte_sequence():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_sequence():
    assert convert_escaped_utf8_literal(
        r'\xf0\x9f\x9b\x91'
    ) == '\U0001f6d1'


def test_convert_escaped_utf8_literal_documented_example():
    text = r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    assert convert_escaped_utf8_literal(text) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_utf8_literal_invalid_utf8_byte_raises():
    with pytest_raises_unicode_decode_error():
        convert_escaped_utf8_literal(r'\xff')


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

def test_underscore_to_camel_documented_default_example():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_lower_first_true_explicit():
    assert underscore_to_camel('foo_bar', lower_first=True) == 'fooBar'


def test_underscore_to_camel_lower_first_false_capitalizes_first():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_documented_false_example_with_extra_underscores():
    assert underscore_to_camel(
        '_one__two___', lower_first=False
    ) == 'OneTwo'


def test_underscore_to_camel_leading_underscore_default():
    assert underscore_to_camel('_one') == 'one'


def test_underscore_to_camel_consecutive_underscores_false():
    assert underscore_to_camel('one__two', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_three_words_default():
    assert underscore_to_camel('foo_bar_baz') == 'fooBarBaz'


def test_underscore_to_camel_three_words_false():
    assert underscore_to_camel('a_b_c', lower_first=False) == 'ABC'


def test_underscore_to_camel_uppercase_input_is_normalized_false():
    assert underscore_to_camel('FOO_BAR', lower_first=False) == 'FooBar'


def test_underscore_to_camel_uppercase_input_is_normalized_default():
    assert underscore_to_camel('FOO_BAR') == 'fooBar'


def test_underscore_to_camel_mixed_case_first_word_default():
    assert underscore_to_camel('Foo_bar') == 'fooBar'


def test_underscore_to_camel_single_word_default_unchanged():
    assert underscore_to_camel('foo') == 'foo'


def test_underscore_to_camel_single_word_false_capitalized():
    assert underscore_to_camel('foo', lower_first=False) == 'Foo'


def test_underscore_to_camel_no_underscore_word_default():
    assert underscore_to_camel('foobar') == 'foobar'


def test_underscore_to_camel_empty_string_default_returns_empty():
    assert underscore_to_camel('') == ''


def test_underscore_to_camel_empty_string_false_returns_empty():
    assert underscore_to_camel('', lower_first=False) == ''


def test_underscore_to_camel_only_underscore_false_returns_empty():
    assert underscore_to_camel('_', lower_first=False) == ''


def test_underscore_to_camel_only_underscores_default_returns_empty():
    assert underscore_to_camel('___') == ''


# ---------------------------------------------------------------------------
# helper for exception assertions
# ---------------------------------------------------------------------------

def pytest_raises_unicode_decode_error():
    import pytest
    return pytest.raises(UnicodeDecodeError)

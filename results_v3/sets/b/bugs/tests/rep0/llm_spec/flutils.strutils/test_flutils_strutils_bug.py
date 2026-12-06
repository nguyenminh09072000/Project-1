import pytest

from flutils.strutils import (
    __all__ as public_names,
    as_escaped_unicode_literal,
    as_escaped_utf8_literal,
    camel_to_underscore,
    convert_escaped_unicode_literal,
    convert_escaped_utf8_literal,
    underscore_to_camel,
)


# ---------------------------------------------------------------------------
# __all__
# ---------------------------------------------------------------------------

def test_all_exports_exactly_the_public_functions():
    assert sorted(public_names) == sorted([
        'as_escaped_unicode_literal',
        'as_escaped_utf8_literal',
        'camel_to_underscore',
        'convert_escaped_unicode_literal',
        'convert_escaped_utf8_literal',
        'underscore_to_camel',
    ])


# ---------------------------------------------------------------------------
# as_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_as_escaped_unicode_literal_empty_string_returns_empty():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_returns_str():
    assert isinstance(as_escaped_unicode_literal('a'), str)


def test_as_escaped_unicode_literal_ascii_digit_uses_two_digit_x_escape():
    assert as_escaped_unicode_literal('1') == r'\x31'


def test_as_escaped_unicode_literal_ascii_period_uses_two_digit_x_escape():
    assert as_escaped_unicode_literal('.') == r'\x2e'


def test_as_escaped_unicode_literal_space_uses_two_digit_x_escape():
    assert as_escaped_unicode_literal(' ') == r'\x20'


def test_as_escaped_unicode_literal_nul_is_padded_to_two_digits():
    assert as_escaped_unicode_literal('\x00') == r'\x00'


def test_as_escaped_unicode_literal_latin1_upper_boundary_0xff():
    assert as_escaped_unicode_literal('\xff') == r'\xff'


def test_as_escaped_unicode_literal_latin1_char_0x80():
    assert as_escaped_unicode_literal('\x80') == r'\x80'


def test_as_escaped_unicode_literal_0x7f_is_two_digit_x_escape():
    assert as_escaped_unicode_literal('\x7f') == r'\x7f'


def test_as_escaped_unicode_literal_0x100_uses_u_escape():
    assert as_escaped_unicode_literal('\u0100') == r'\u0100'


def test_as_escaped_unicode_literal_bmp_star_uses_u_escape():
    assert as_escaped_unicode_literal('\u2605') == r'\u2605'


def test_as_escaped_unicode_literal_0xffff_uses_u_escape():
    assert as_escaped_unicode_literal('\uffff') == r'\uffff'


def test_as_escaped_unicode_literal_0x10000_uses_capital_u_escape():
    assert as_escaped_unicode_literal('\U00010000') == r'\U00010000'


def test_as_escaped_unicode_literal_astral_stop_sign_uses_capital_u_escape():
    assert as_escaped_unicode_literal('\U0001f6d1') == r'\U0001f6d1'


def test_as_escaped_unicode_literal_max_codepoint_uses_capital_u_escape():
    assert as_escaped_unicode_literal('\U0010ffff') == r'\U0010ffff'


def test_as_escaped_unicode_literal_documented_example():
    text = '1.\u2605 \U0001f6d1'
    assert as_escaped_unicode_literal(text) == (
        r'\x31\x2e\u2605\x20\U0001f6d1'
    )


def test_as_escaped_unicode_literal_output_is_ascii_only():
    result = as_escaped_unicode_literal('a\u2605\U0001f6d1')
    assert result.isascii()


def test_as_escaped_unicode_literal_multiple_ascii_chars_concatenate():
    assert as_escaped_unicode_literal('ab') == r'\x61\x62'


def test_as_escaped_unicode_literal_round_trip_with_convert():
    from flutils.strutils import convert_escaped_unicode_literal as conv
    text = '1.\u2605 \U0001f6d1'
    assert conv(as_escaped_unicode_literal(text)) == text


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string_returns_empty():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_returns_str():
    assert isinstance(as_escaped_utf8_literal('a'), str)


def test_as_escaped_utf8_literal_single_ascii_char():
    assert as_escaped_utf8_literal('A') == r'\x41'


def test_as_escaped_utf8_literal_nul_byte_is_zero_padded():
    assert as_escaped_utf8_literal('\x00') == r'\x00'


def test_as_escaped_utf8_literal_newline_is_zero_padded():
    assert as_escaped_utf8_literal('\n') == r'\x0a'


def test_as_escaped_utf8_literal_two_ascii_chars_keeps_every_byte():
    assert as_escaped_utf8_literal('ab') == r'\x61\x62'


def test_as_escaped_utf8_literal_two_byte_char():
    assert as_escaped_utf8_literal('\u00a9') == r'\xc2\xa9'


def test_as_escaped_utf8_literal_three_byte_char():
    assert as_escaped_utf8_literal('\u2605') == r'\xe2\x98\x85'


def test_as_escaped_utf8_literal_four_byte_char():
    assert as_escaped_utf8_literal('\U0001f6d1') == r'\xf0\x9f\x9b\x91'


def test_as_escaped_utf8_literal_documented_example():
    text = '1.\u2605 \U0001f6d1'
    assert as_escaped_utf8_literal(text) == (
        r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    )


def test_as_escaped_utf8_literal_output_length_is_four_per_byte():
    text = '1.\u2605 \U0001f6d1'
    encoded_len = len(text.encode('utf8'))
    assert len(as_escaped_utf8_literal(text)) == 4 * encoded_len


def test_as_escaped_utf8_literal_output_is_ascii_only():
    assert as_escaped_utf8_literal('\u2605').isascii()


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_empty_string_returns_empty():
    assert camel_to_underscore('') == ''


def test_camel_to_underscore_documented_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_lower_camel_case():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_single_lowercase_word_unchanged():
    assert camel_to_underscore('camel') == 'camel'


def test_camel_to_underscore_single_capitalized_word_is_lowered():
    assert camel_to_underscore('Foo') == 'foo'


def test_camel_to_underscore_single_uppercase_letter():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_all_uppercase_has_no_underscores():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_acronym_then_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_acronym_in_middle():
    assert camel_to_underscore('getHTTPResponseCode') == (
        'get_http_response_code'
    )


def test_camel_to_underscore_leading_acronym_then_lower_camel():
    assert camel_to_underscore('XMLHttpRequest') == 'xml_http_request'


def test_camel_to_underscore_digit_before_uppercase_gets_underscore():
    assert camel_to_underscore('version2Beta') == 'version2_beta'


def test_camel_to_underscore_digit_at_boundary_after_letter():
    assert camel_to_underscore('a1B2c') == 'a1_b2c'


def test_camel_to_underscore_lowercase_then_uppercase_pair():
    assert camel_to_underscore('aB') == 'a_b'


def test_camel_to_underscore_already_snake_case_unchanged():
    assert camel_to_underscore('foo_bar') == 'foo_bar'


def test_camel_to_underscore_lowercase_only_unchanged():
    assert camel_to_underscore('foobar') == 'foobar'


def test_camel_to_underscore_uppercase_run_followed_by_lowercase():
    assert camel_to_underscore('FooBAR') == 'foo_bar'


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_empty_string_returns_empty():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_returns_str():
    assert isinstance(convert_escaped_unicode_literal(r'\x31'), str)


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('abc') == 'abc'


def test_convert_escaped_unicode_literal_x_escape_to_digit():
    assert convert_escaped_unicode_literal(r'\x31') == '1'


def test_convert_escaped_unicode_literal_u_escape_to_star():
    assert convert_escaped_unicode_literal(r'\u2605') == '\u2605'


def test_convert_escaped_unicode_literal_capital_u_escape_to_stop_sign():
    assert convert_escaped_unicode_literal(r'\U0001f6d1') == '\U0001f6d1'


def test_convert_escaped_unicode_literal_documented_example():
    text = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(text) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_mixed_escaped_and_plain():
    assert convert_escaped_unicode_literal(r'a\x62c') == 'abc'


def test_convert_escaped_unicode_literal_newline_escape():
    assert convert_escaped_unicode_literal(r'\n') == '\n'


def test_convert_escaped_unicode_literal_non_ascii_plain_text_unchanged():
    assert convert_escaped_unicode_literal('caf\u00e9') == 'caf\u00e9'


def test_convert_escaped_unicode_literal_invalid_hex_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\xZZ')


def test_convert_escaped_unicode_literal_truncated_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\x3')


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_empty_string_returns_empty():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_returns_str():
    assert isinstance(convert_escaped_utf8_literal(r'\x41'), str)


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('abc') == 'abc'


def test_convert_escaped_utf8_literal_ascii_escape():
    assert convert_escaped_utf8_literal(r'\x41') == 'A'


def test_convert_escaped_utf8_literal_documented_example():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xf0\x9f\x9b\x91') == (
        '\U0001f6d1'
    )


def test_convert_escaped_utf8_literal_mixed_plain_and_escaped():
    assert convert_escaped_utf8_literal(r'1.\xe2\x98\x85 ') == (
        '1.\u2605 '
    )


def test_convert_escaped_utf8_literal_invalid_utf8_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


def test_convert_escaped_utf8_literal_truncated_multibyte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xe2\x98')


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

def test_underscore_to_camel_empty_string_returns_empty():
    assert underscore_to_camel('', lower_first=False) == ''


def test_underscore_to_camel_empty_string_default_returns_empty():
    assert underscore_to_camel('') == ''


def test_underscore_to_camel_documented_example_default_lower_first():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_documented_example_lower_first_false():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_lower_first_true_explicit():
    assert underscore_to_camel('foo_bar', lower_first=True) == 'fooBar'


def test_underscore_to_camel_lower_first_false_capitalizes_first_word():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_lower_first_false_positional():
    assert underscore_to_camel('foo_bar', False) == 'FooBar'


def test_underscore_to_camel_three_words_lower_first():
    assert underscore_to_camel('one_two_three') == 'oneTwoThree'


def test_underscore_to_camel_three_words_upper_first():
    assert underscore_to_camel('one_two_three', lower_first=False) == (
        'OneTwoThree'
    )


def test_underscore_to_camel_single_word_lower_first_unchanged():
    assert underscore_to_camel('foo') == 'foo'


def test_underscore_to_camel_single_word_upper_first():
    assert underscore_to_camel('foo', lower_first=False) == 'Foo'


def test_underscore_to_camel_lowercases_rest_of_each_word():
    assert underscore_to_camel('FOO_bAR', lower_first=False) == 'FooBar'


def test_underscore_to_camel_consecutive_underscores_are_skipped():
    assert underscore_to_camel('foo__bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_only_underscores_returns_empty():
    assert underscore_to_camel('___', lower_first=False) == ''


def test_underscore_to_camel_leading_and_trailing_underscores_ignored():
    assert underscore_to_camel('_foo_bar_', lower_first=False) == 'FooBar'


def test_underscore_to_camel_digits_in_word():
    assert underscore_to_camel('foo_2bar', lower_first=False) == 'Foo2bar'


def test_underscore_to_camel_lower_first_with_leading_underscore():
    assert underscore_to_camel('_foo_bar') == 'fooBar'


def test_underscore_to_camel_round_trip_with_camel_to_underscore():
    assert camel_to_underscore(
        underscore_to_camel('foo_bar_baz')
    ) == 'foo_bar_baz'

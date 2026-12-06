import flutils.strutils as strutils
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
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_exports_exact_public_names():
    assert sorted(strutils.__all__) == [
        'as_escaped_unicode_literal',
        'as_escaped_utf8_literal',
        'camel_to_underscore',
        'convert_escaped_unicode_literal',
        'convert_escaped_utf8_literal',
        'underscore_to_camel',
    ]


# ---------------------------------------------------------------------------
# as_escaped_unicode_literal
# Branches: len(hex) in (1, 2) -> \xHH ; in (3, 5) -> \uXXXX ; else -> \UXXXXXXXX
# NOTE (regression, current behavior): 4-digit code points fall into the
# \U branch, and 5-digit code points use the \u branch with no truncation,
# producing \u followed by 5 digits.
# ---------------------------------------------------------------------------

def test_as_escaped_unicode_literal_empty_string_returns_empty():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_uppercase_ascii_letter():
    assert as_escaped_unicode_literal('A') == r'\x41'


def test_as_escaped_unicode_literal_digit_zero_two_hex_digits():
    assert as_escaped_unicode_literal('0') == r'\x30'


def test_as_escaped_unicode_literal_nul_is_zero_padded_to_two_digits():
    assert as_escaped_unicode_literal('\x00') == r'\x00'


def test_as_escaped_unicode_literal_del_character():
    assert as_escaped_unicode_literal('\x7f') == r'\x7f'


def test_as_escaped_unicode_literal_latin1_upper_boundary_uses_x_form():
    assert as_escaped_unicode_literal('\u00ff') == r'\xff'


def test_as_escaped_unicode_literal_e_acute_uses_x_form():
    assert as_escaped_unicode_literal('\u00e9') == r'\xe9'


def test_as_escaped_unicode_literal_three_digit_code_point_uses_u_form():
    assert as_escaped_unicode_literal('\u0100') == r'\u0100'


def test_as_escaped_unicode_literal_three_digit_upper_boundary():
    assert as_escaped_unicode_literal('\u0fff') == r'\u0fff'


def test_as_escaped_unicode_literal_four_digit_code_point_uses_big_u_form():
    # 4 hex digits fall through to the else branch (\U + 8 digits).
    assert as_escaped_unicode_literal('\u1000') == r'\U00001000'


def test_as_escaped_unicode_literal_black_star_uses_big_u_form():
    assert as_escaped_unicode_literal('\u2605') == r'\U00002605'


def test_as_escaped_unicode_literal_bmp_max_uses_big_u_form():
    assert as_escaped_unicode_literal('\uffff') == r'\U0000ffff'


def test_as_escaped_unicode_literal_five_digit_code_point_not_truncated():
    # Regression: 5 hex digits go to the \u branch; '{:0>4}' does not
    # truncate, so the result has 5 digits after \u.
    assert as_escaped_unicode_literal('\U00010000') == r'\u10000'


def test_as_escaped_unicode_literal_stop_sign_five_digits():
    assert as_escaped_unicode_literal('\U0001f6d1') == r'\u1f6d1'


def test_as_escaped_unicode_literal_six_digit_max_code_point():
    assert as_escaped_unicode_literal('\U0010ffff') == r'\U0010ffff'


def test_as_escaped_unicode_literal_six_digit_low_code_point():
    assert as_escaped_unicode_literal('\U00100000') == r'\U00100000'


def test_as_escaped_unicode_literal_multiple_characters_concatenated():
    assert as_escaped_unicode_literal('AB') == r'\x41\x42'


def test_as_escaped_unicode_literal_mixed_string():
    text = '1.\u2605 \U0001f6d1'
    assert as_escaped_unicode_literal(text) == r'\x31\x2e\U00002605\x20\u1f6d1'


def test_as_escaped_unicode_literal_round_trip_bmp_char():
    escaped = as_escaped_unicode_literal('\u2605')
    assert convert_escaped_unicode_literal(escaped) == '\u2605'


def test_as_escaped_unicode_literal_round_trip_ascii():
    text = 'Hello, World!'
    escaped = as_escaped_unicode_literal(text)
    assert convert_escaped_unicode_literal(escaped) == text


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# NOTE (regression, current behavior): the loop reassigns `out` on every
# iteration, so only the LAST UTF-8 byte is returned. Also hex() is not
# zero-padded, so byte 0x00 yields \x0.
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string_returns_empty():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_single_ascii_char():
    assert as_escaped_utf8_literal('A') == r'\x41'


def test_as_escaped_utf8_literal_only_last_byte_is_kept():
    assert as_escaped_utf8_literal('ab') == r'\x62'


def test_as_escaped_utf8_literal_nul_not_zero_padded():
    assert as_escaped_utf8_literal('\x00') == r'\x0'


def test_as_escaped_utf8_literal_byte_sixteen_no_padding_needed():
    assert as_escaped_utf8_literal('\x10') == r'\x10'


def test_as_escaped_utf8_literal_del_character():
    assert as_escaped_utf8_literal('\x7f') == r'\x7f'


def test_as_escaped_utf8_literal_two_byte_char_returns_last_byte():
    # '\u00e9' encodes to b'\xc3\xa9'; last byte is 0xa9.
    assert as_escaped_utf8_literal('\u00e9') == r'\xa9'


def test_as_escaped_utf8_literal_latin1_ff_last_byte():
    # '\u00ff' encodes to b'\xc3\xbf'; last byte is 0xbf.
    assert as_escaped_utf8_literal('\u00ff') == r'\xbf'


def test_as_escaped_utf8_literal_three_byte_char_returns_last_byte():
    # '\u2605' encodes to b'\xe2\x98\x85'; last byte is 0x85.
    assert as_escaped_utf8_literal('\u2605') == r'\x85'


def test_as_escaped_utf8_literal_four_byte_char_returns_last_byte():
    # '\U0001f6d1' encodes to b'\xf0\x9f\x9b\x91'; last byte is 0x91.
    assert as_escaped_utf8_literal('\U0001f6d1') == r'\x91'


def test_as_escaped_utf8_literal_mixed_string_returns_last_byte_only():
    assert as_escaped_utf8_literal('1.\u2605 \U0001f6d1') == r'\x91'


def test_as_escaped_utf8_literal_result_is_lowercase_hex():
    # 0xbf must render lowercase.
    assert as_escaped_utf8_literal('\u00ff') == r'\xbf'
    assert as_escaped_utf8_literal('\u00ff') == r'\xbf'.upper().lower()


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_empty_string():
    assert camel_to_underscore('') == ''


def test_camel_to_underscore_single_lowercase_char():
    assert camel_to_underscore('x') == 'x'


def test_camel_to_underscore_single_uppercase_char_is_lowered():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_two_letters_no_split_at_start():
    assert camel_to_underscore('Ab') == 'ab'


def test_camel_to_underscore_foo_bar_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_lower_first_camel():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_multiple_words():
    assert camel_to_underscore('camelCaseString') == 'camel_case_string'


def test_camel_to_underscore_three_pascal_words():
    assert camel_to_underscore('FooBarBaz') == 'foo_bar_baz'


def test_camel_to_underscore_all_uppercase_has_no_split():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_acronym_then_word():
    assert camel_to_underscore('HTTPResponse') == 'http_response'


def test_camel_to_underscore_acronym_in_middle():
    assert camel_to_underscore('getHTTPResponse') == 'get_http_response'


def test_camel_to_underscore_xml_http_request():
    assert camel_to_underscore('XMLHttpRequest') == 'xml_http_request'


def test_camel_to_underscore_digit_before_uppercase_splits():
    assert camel_to_underscore('version2Beta') == 'version2_beta'


def test_camel_to_underscore_digit_then_uppercase_at_end():
    assert camel_to_underscore('a1B') == 'a1_b'


def test_camel_to_underscore_digits_between_words():
    assert camel_to_underscore('fooBar2Baz') == 'foo_bar2_baz'


def test_camel_to_underscore_already_snake_case_unchanged():
    assert camel_to_underscore('already_snake') == 'already_snake'


def test_camel_to_underscore_underscore_before_uppercase_no_extra_underscore():
    assert camel_to_underscore('a_B') == 'a_b'


def test_camel_to_underscore_alternating_case():
    assert camel_to_underscore('aBcD') == 'a_bc_d'


def test_camel_to_underscore_space_is_preserved():
    # Only the uppercase letter after a space gets a leading underscore.
    assert camel_to_underscore('Hello World') == 'hello _world'


def test_camel_to_underscore_non_ascii_uppercase_not_split():
    assert camel_to_underscore('\u00e9B') == '\u00e9b'


def test_camel_to_underscore_lowercases_everything():
    assert camel_to_underscore('ALLCAPS') == 'allcaps'


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_empty_string():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_plain_ascii_passthrough():
    assert convert_escaped_unicode_literal('abc') == 'abc'


def test_convert_escaped_unicode_literal_x_form():
    assert convert_escaped_unicode_literal(r'\x41') == 'A'


def test_convert_escaped_unicode_literal_u_form():
    assert convert_escaped_unicode_literal(r'\u0031') == '1'


def test_convert_escaped_unicode_literal_big_u_form():
    assert convert_escaped_unicode_literal(r'\U00000031') == '1'


def test_convert_escaped_unicode_literal_multiple_x_forms():
    assert convert_escaped_unicode_literal(r'\x41\x42') == 'AB'


def test_convert_escaped_unicode_literal_mixed_forms_example():
    text = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert convert_escaped_unicode_literal(text) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_newline_escape():
    assert convert_escaped_unicode_literal(r'a\nb') == 'a\nb'


def test_convert_escaped_unicode_literal_tab_escape():
    assert convert_escaped_unicode_literal(r'a\tb') == 'a\tb'


def test_convert_escaped_unicode_literal_double_backslash_becomes_single():
    assert convert_escaped_unicode_literal(r'\\') == '\\'


def test_convert_escaped_unicode_literal_octal_escape():
    assert convert_escaped_unicode_literal(r'\101') == 'A'


def test_convert_escaped_unicode_literal_non_ascii_literal_is_latin1_mangled():
    # Regression: non-ASCII input is UTF-8 encoded, then decoded as
    # unicode_escape (latin-1 for raw bytes), so 'e-acute' becomes two chars.
    assert convert_escaped_unicode_literal('\u00e9') == '\u00c3\u00a9'


def test_convert_escaped_unicode_literal_truncated_x_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\x4')


def test_convert_escaped_unicode_literal_invalid_hex_digits_raise():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\xZZ')


def test_convert_escaped_unicode_literal_truncated_u_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\u12')


def test_convert_escaped_unicode_literal_trailing_backslash_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal('abc\\')


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal (depends on flutils.codecs 'raw_utf8_escape')
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_empty_string():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_plain_ascii_passthrough():
    assert convert_escaped_utf8_literal('abc') == 'abc'


def test_convert_escaped_utf8_literal_single_byte_escape():
    assert convert_escaped_utf8_literal(r'\x41') == 'A'


def test_convert_escaped_utf8_literal_copyright_example():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_is_repeatable():
    first = convert_escaped_utf8_literal(r'test\xc2\xa9')
    second = convert_escaped_utf8_literal(r'test\xc2\xa9')
    assert first == second == 'test\u00a9'


def test_convert_escaped_utf8_literal_invalid_utf8_byte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


# ---------------------------------------------------------------------------
# underscore_to_camel
# NOTE (regression, current behavior): the comprehension expression
# `x.capitalize() and ''` always evaluates to '' for every segment, so the
# joined result is always '' regardless of input. Both lower_first branches
# therefore return ''.
# ---------------------------------------------------------------------------

def test_underscore_to_camel_returns_str_type():
    assert isinstance(underscore_to_camel('foo_bar'), str)


def test_underscore_to_camel_empty_input_returns_empty():
    assert underscore_to_camel('') == ''


def test_underscore_to_camel_default_lower_first_returns_empty():
    assert underscore_to_camel('foo_bar') == ''


def test_underscore_to_camel_lower_first_true_explicit_returns_empty():
    assert underscore_to_camel('foo_bar', lower_first=True) == ''


def test_underscore_to_camel_lower_first_false_returns_empty():
    assert underscore_to_camel('_one__two___', lower_first=False) == ''


def test_underscore_to_camel_docstring_example_does_not_match_actual():
    # Documented as 'fooBar'; actual current behavior is ''.
    assert underscore_to_camel('foo_bar') != 'fooBar'
    assert underscore_to_camel('foo_bar') == ''


def test_underscore_to_camel_single_word_returns_empty():
    assert underscore_to_camel('word') == ''


def test_underscore_to_camel_only_underscores_returns_empty():
    assert underscore_to_camel('___') == ''


def test_underscore_to_camel_non_bool_truthy_lower_first_returns_empty():
    # Only the identity check `is True` selects the lowering branch;
    # a truthy non-True value takes the other path. Both yield ''.
    assert underscore_to_camel('foo_bar', lower_first=1) == ''


def test_underscore_to_camel_falsy_lower_first_returns_empty():
    assert underscore_to_camel('foo_bar', lower_first=0) == ''


def test_underscore_to_camel_long_input_still_returns_empty():
    assert underscore_to_camel('one_two_three_four_five') == ''

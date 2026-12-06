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
# module surface
# ---------------------------------------------------------------------------

def test_all_exports_exact_names():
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

def test_as_escaped_unicode_literal_empty_string():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_uppercase_ascii():
    assert as_escaped_unicode_literal('A') == r'\U00000041'


def test_as_escaped_unicode_literal_lowercase_ascii():
    assert as_escaped_unicode_literal('a') == r'\U00000061'


def test_as_escaped_unicode_literal_nul_single_digit_hex():
    # hex(0) is '0' (length 1), takes the \U branch with padding
    assert as_escaped_unicode_literal('\x00') == r'\U00000000'


def test_as_escaped_unicode_literal_tab_single_digit_hex():
    # hex(9) is '9' (length 1)
    assert as_escaped_unicode_literal('\t') == r'\U00000009'


def test_as_escaped_unicode_literal_two_digit_hex_boundary_0x7f():
    assert as_escaped_unicode_literal('\x7f') == r'\U0000007f'


def test_as_escaped_unicode_literal_two_digit_hex_boundary_0xff():
    assert as_escaped_unicode_literal('\xff') == r'\U000000ff'


def test_as_escaped_unicode_literal_three_digit_hex_0x100():
    # length 3 hits the first branch: '\x' followed by unpadded digits
    assert as_escaped_unicode_literal('\u0100') == r'\x100'


def test_as_escaped_unicode_literal_three_digit_hex_0xfff():
    assert as_escaped_unicode_literal('\u0fff') == r'\xfff'


def test_as_escaped_unicode_literal_four_digit_hex_0x1000():
    assert as_escaped_unicode_literal('\u1000') == r'\x1000'


def test_as_escaped_unicode_literal_four_digit_hex_star():
    assert as_escaped_unicode_literal('\u2605') == r'\x2605'


def test_as_escaped_unicode_literal_four_digit_hex_0xffff():
    assert as_escaped_unicode_literal('\uffff') == r'\xffff'


def test_as_escaped_unicode_literal_five_digit_hex_0x10000():
    assert as_escaped_unicode_literal('\U00010000') == r'\x10000'


def test_as_escaped_unicode_literal_six_digit_hex_max_codepoint():
    assert as_escaped_unicode_literal('\U0010ffff') == r'\x10ffff'


def test_as_escaped_unicode_literal_lone_surrogate():
    assert as_escaped_unicode_literal('\ud800') == r'\xd800'


def test_as_escaped_unicode_literal_mixed_example_from_docstring_input():
    text = '1.\u2605 \U0001f6d1'
    assert as_escaped_unicode_literal(text) == (
        r'\U00000031\U0000002e\x2605\U00000020\x1f6d1'
    )


def test_as_escaped_unicode_literal_preserves_order_of_characters():
    assert as_escaped_unicode_literal('ab') == r'\U00000061\U00000062'


def test_as_escaped_unicode_literal_non_string_iterable_raises_type_error():
    with pytest.raises(TypeError):
        as_escaped_unicode_literal(65)


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# (current implementation overwrites `out` on each byte, so only the
#  LAST UTF-8 byte is returned, and hex is not zero-padded)
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_single_ascii_uppercase():
    assert as_escaped_utf8_literal('A') == r'\x41'


def test_as_escaped_utf8_literal_only_last_byte_is_kept():
    assert as_escaped_utf8_literal('ab') == r'\x62'


def test_as_escaped_utf8_literal_tab_is_not_zero_padded():
    assert as_escaped_utf8_literal('\t') == r'\x9'


def test_as_escaped_utf8_literal_nul_is_not_zero_padded():
    assert as_escaped_utf8_literal('\x00') == r'\x0'


def test_as_escaped_utf8_literal_two_byte_char_returns_last_byte():
    # U+00E9 encodes to C3 A9
    assert as_escaped_utf8_literal('\xe9') == r'\xa9'


def test_as_escaped_utf8_literal_three_byte_char_returns_last_byte():
    # U+20AC (euro) encodes to E2 82 AC
    assert as_escaped_utf8_literal('\u20ac') == r'\xac'


def test_as_escaped_utf8_literal_four_byte_char_returns_last_byte():
    # U+1F6D1 encodes to F0 9F 9B 91
    assert as_escaped_utf8_literal('\U0001f6d1') == r'\x91'


def test_as_escaped_utf8_literal_mixed_example_returns_last_byte():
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


def test_camel_to_underscore_single_uppercase_letter():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_lowercase_unchanged():
    assert camel_to_underscore('foo') == 'foo'


def test_camel_to_underscore_leading_capital_not_prefixed():
    assert camel_to_underscore('Foo') == 'foo'


def test_camel_to_underscore_foo_bar_pascal_case():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_foo_bar_camel_case():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_consecutive_uppercase_all_caps():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_two_letters_lower_then_upper():
    assert camel_to_underscore('aB') == 'a_b'


def test_camel_to_underscore_acronym_followed_by_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_acronym_in_middle():
    assert camel_to_underscore('getHTTPResponse') == 'get_http_response'


def test_camel_to_underscore_xml_http_request():
    assert camel_to_underscore('XMLHttpRequest') == 'xml_http_request'


def test_camel_to_underscore_digits_before_capital():
    assert camel_to_underscore('fooBar2Baz') == 'foo_bar2_baz'


def test_camel_to_underscore_digit_then_capital():
    assert camel_to_underscore('a1B') == 'a1_b'


def test_camel_to_underscore_already_snake_case_unchanged():
    assert camel_to_underscore('already_snake') == 'already_snake'


def test_camel_to_underscore_capital_after_underscore_gets_double_underscore():
    assert camel_to_underscore('foo_Bar') == 'foo__bar'


def test_camel_to_underscore_capital_before_lowercase_after_capital():
    assert camel_to_underscore('ABc') == 'a_bc'


def test_camel_to_underscore_space_before_capital_is_not_split():
    assert camel_to_underscore('a B') == 'a b'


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


def test_convert_escaped_unicode_literal_x_escape():
    assert convert_escaped_unicode_literal(r'\x31') == '1'


def test_convert_escaped_unicode_literal_u_escape():
    assert convert_escaped_unicode_literal(r'\u0031') == '1'


def test_convert_escaped_unicode_literal_big_u_escape():
    assert convert_escaped_unicode_literal(r'\U00000031') == '1'


def test_convert_escaped_unicode_literal_multiple_x_escapes():
    assert convert_escaped_unicode_literal(r'\x41\x42') == 'AB'


def test_convert_escaped_unicode_literal_mixed_example_from_docstring():
    assert convert_escaped_unicode_literal(
        r'\x31\x2e\u2605\x20\U0001f6d1'
    ) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_u_escape_non_ascii():
    assert convert_escaped_unicode_literal(r'\u00e9') == '\xe9'


def test_convert_escaped_unicode_literal_standard_newline_escape():
    assert convert_escaped_unicode_literal(r'a\nb') == 'a\nb'


def test_convert_escaped_unicode_literal_tab_escape_mixed_with_text():
    assert convert_escaped_unicode_literal(r'a\tb') == 'a\tb'


def test_convert_escaped_unicode_literal_x_escape_takes_exactly_two_digits():
    # \x takes exactly two hex digits: \x26 is '&', followed by literal '05'
    assert convert_escaped_unicode_literal(r'\x2605') == '&05'


def test_convert_escaped_unicode_literal_non_ascii_literal_is_mangled():
    # Input is UTF-8 encoded then decoded as unicode_escape, so raw
    # non-ASCII bytes are read as Latin-1: C3 A9 -> 'A~' and '©'
    assert convert_escaped_unicode_literal('\xe9') == '\xc3\xa9'


def test_convert_escaped_unicode_literal_truncated_x_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\x4')


def test_convert_escaped_unicode_literal_invalid_hex_digits_raise():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\xZZ')


def test_convert_escaped_unicode_literal_truncated_u_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\u12')


def test_convert_escaped_unicode_literal_out_of_range_big_u_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\UFFFFFFFF')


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


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('plain') == 'plain'


def test_convert_escaped_utf8_literal_two_byte_sequence_docstring_example():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\xa9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xf0\x9f\x9b\x91') == '\U0001f6d1'


def test_convert_escaped_utf8_literal_invalid_utf8_byte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


def test_convert_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_utf8_literal(None)


# ---------------------------------------------------------------------------
# underscore_to_camel
# NOTE: with lower_first=True (the default) the current implementation
# evaluates `str - str`, which raises TypeError for every input.
# ---------------------------------------------------------------------------

def test_underscore_to_camel_default_lower_first_raises_type_error():
    with pytest.raises(TypeError, match='unsupported operand'):
        underscore_to_camel('foo_bar')


def test_underscore_to_camel_explicit_lower_first_true_raises_type_error():
    with pytest.raises(TypeError):
        underscore_to_camel('foo_bar', lower_first=True)


def test_underscore_to_camel_empty_string_default_raises_type_error():
    with pytest.raises(TypeError):
        underscore_to_camel('')


def test_underscore_to_camel_lower_first_false_two_words():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_lower_first_false_positional():
    assert underscore_to_camel('foo_bar', False) == 'FooBar'


def test_underscore_to_camel_lower_first_false_single_word():
    assert underscore_to_camel('foo', lower_first=False) == 'Foo'


def test_underscore_to_camel_lower_first_false_empty_string():
    assert underscore_to_camel('', lower_first=False) == ''


def test_underscore_to_camel_lower_first_false_docstring_example():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_lower_first_false_only_underscores():
    assert underscore_to_camel('__', lower_first=False) == ''


def test_underscore_to_camel_lower_first_false_three_words():
    assert underscore_to_camel('foo_bar_baz', lower_first=False) == 'FooBarBaz'


def test_underscore_to_camel_lower_first_false_capitalize_lowercases_rest():
    # str.capitalize() lowercases the remainder of each word
    assert underscore_to_camel('FOO_BAR', lower_first=False) == 'FooBar'


def test_underscore_to_camel_lower_first_false_digits_kept():
    assert underscore_to_camel('a1_b2', lower_first=False) == 'A1B2'


def test_underscore_to_camel_lower_first_false_trailing_underscore():
    assert underscore_to_camel('foo_', lower_first=False) == 'Foo'


def test_underscore_to_camel_lower_first_false_hyphen_not_split():
    assert underscore_to_camel('foo-bar', lower_first=False) == 'Foo-bar'


def test_underscore_to_camel_lower_first_false_already_capitalized():
    assert underscore_to_camel('Foo', lower_first=False) == 'Foo'


@pytest.mark.parametrize('flag', [1, 0, None, 'yes', []])
def test_underscore_to_camel_truthy_or_falsy_non_bool_skips_lower_branch(flag):
    # Only the identity check `lower_first is True` triggers the broken branch
    assert underscore_to_camel('foo_bar', lower_first=flag) == 'FooBar'

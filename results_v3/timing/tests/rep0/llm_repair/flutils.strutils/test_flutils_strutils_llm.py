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
# Module-level surface
# ---------------------------------------------------------------------------

def test_module_all_lists_public_names_in_order():
    assert flutils.strutils.__all__ == [
        'as_escaped_unicode_literal',
        'as_escaped_utf8_literal',
        'camel_to_underscore',
        'convert_escaped_unicode_literal',
        'convert_escaped_utf8_literal',
        'underscore_to_camel',
    ]


def test_module_all_names_are_callable_attributes():
    for name in flutils.strutils.__all__:
        assert callable(getattr(flutils.strutils, name))


def test_camel_regex_pattern_constant_is_unchanged():
    pattern = flutils.strutils._CAMEL_TO_UNDERSCORE_RE.pattern
    assert pattern == '((?<=[a-z0-9])[A-Z]|(?!^)[A-Z](?=[a-z]))'


# ---------------------------------------------------------------------------
# as_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_as_escaped_unicode_literal_empty_string_returns_empty():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_ascii_letter_uses_x_escape():
    assert as_escaped_unicode_literal('A') == r'\x41'


def test_as_escaped_unicode_literal_nul_is_zero_padded_to_two_digits():
    assert as_escaped_unicode_literal('\x00') == r'\x00'


def test_as_escaped_unicode_literal_single_digit_hex_is_padded():
    assert as_escaped_unicode_literal('\x01') == r'\x01'
    assert as_escaped_unicode_literal('\t') == r'\x09'


def test_as_escaped_unicode_literal_max_two_digit_value_uses_x_escape():
    assert as_escaped_unicode_literal('\xff') == r'\xff'
    assert as_escaped_unicode_literal('\x7f') == r'\x7f'


@pytest.mark.parametrize(
    'char, expected',
    [
        ('\u0100', r'\u0100'),   # smallest 3-digit hex
        ('\u0fff', r'\u0fff'),   # largest 3-digit hex
        ('\u1000', r'\u1000'),   # smallest 4-digit hex
        ('\uffff', r'\uffff'),   # largest 4-digit hex
    ],
)
def test_as_escaped_unicode_literal_three_and_four_digit_use_u_escape(char, expected):
    assert as_escaped_unicode_literal(char) == expected


@pytest.mark.parametrize(
    'char, expected',
    [
        ('\U00010000', r'\U00010000'),  # smallest 5-digit hex
        ('\U0001f6d1', r'\U0001f6d1'),  # stop sign
        ('\U0010ffff', r'\U0010ffff'),  # largest code point
    ],
)
def test_as_escaped_unicode_literal_five_plus_digit_uses_big_u_escape(char, expected):
    assert as_escaped_unicode_literal(char) == expected


def test_as_escaped_unicode_literal_docstring_example():
    assert as_escaped_unicode_literal('1.\u2605 \U0001f6d1') == (
        r'\x31\x2e\u2605\x20\U0001f6d1'
    )


def test_as_escaped_unicode_literal_concatenates_each_character():
    assert as_escaped_unicode_literal('ab') == r'\x61\x62'


def test_as_escaped_unicode_literal_round_trips_through_convert():
    text = 'a\u2605\U0001f6d11'
    assert convert_escaped_unicode_literal(as_escaped_unicode_literal(text)) == text


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string_returns_empty():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_ascii_letter():
    assert as_escaped_utf8_literal('A') == r'\x41'


def test_as_escaped_utf8_literal_nul_is_not_zero_padded():
    # hex(0) is '0x0', so the output has a single digit.
    assert as_escaped_utf8_literal('\x00') == r'\x0'


def test_as_escaped_utf8_literal_single_digit_byte_is_not_padded():
    assert as_escaped_utf8_literal('\t') == r'\x9'
    assert as_escaped_utf8_literal('\n') == r'\xa'


def test_as_escaped_utf8_literal_two_digit_byte_below_0x80():
    assert as_escaped_utf8_literal('\x10') == r'\x10'
    assert as_escaped_utf8_literal('\x7f') == r'\x7f'


def test_as_escaped_utf8_literal_two_byte_sequence():
    assert as_escaped_utf8_literal('\u00e9') == r'\xc3\xa9'


def test_as_escaped_utf8_literal_three_byte_sequence():
    assert as_escaped_utf8_literal('\u2605') == r'\xe2\x98\x85'


def test_as_escaped_utf8_literal_docstring_example():
    assert as_escaped_utf8_literal('1.\u2605 \U0001f6d1') == (
        r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    )


def test_as_escaped_utf8_literal_uses_lowercase_hex():
    assert as_escaped_utf8_literal('\u00ff') == r'\xc3\xbf'


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_empty_string():
    assert camel_to_underscore('') == ''


def test_camel_to_underscore_single_uppercase_letter():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_all_lowercase_unchanged():
    assert camel_to_underscore('foo') == 'foo'


def test_camel_to_underscore_already_snake_case_unchanged():
    assert camel_to_underscore('already_snake_case') == 'already_snake_case'


def test_camel_to_underscore_pascal_case_leading_capital_not_prefixed():
    assert camel_to_underscore('Foo') == 'foo'


def test_camel_to_underscore_docstring_example():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_lower_camel_case():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_multiple_words():
    assert camel_to_underscore('fooBarBaz') == 'foo_bar_baz'


def test_camel_to_underscore_trailing_single_capital():
    assert camel_to_underscore('fooB') == 'foo_b'


def test_camel_to_underscore_all_uppercase_run_is_not_split():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_uppercase_run_after_lowercase_splits_once():
    assert camel_to_underscore('fooBAR') == 'foo_bar'


def test_camel_to_underscore_acronym_followed_by_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_acronym_at_start_of_longer_name():
    assert camel_to_underscore('XMLHttpRequest') == 'xml_http_request'


def test_camel_to_underscore_acronym_in_middle():
    assert camel_to_underscore('getHTTPResponseCode') == 'get_http_response_code'


def test_camel_to_underscore_digit_before_capital_splits():
    assert camel_to_underscore('foo2Bar') == 'foo2_bar'
    assert camel_to_underscore('Foo2Bar') == 'foo2_bar'
    assert camel_to_underscore('a1B2') == 'a1_b2'


def test_camel_to_underscore_space_before_capital_inserts_underscore_after_space():
    # Current behavior: the space is not a boundary character, so the
    # underscore is inserted directly before the capital letter.
    assert camel_to_underscore('Foo Bar') == 'foo _bar'


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_empty_string():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('abc') == 'abc'


def test_convert_escaped_unicode_literal_x_escape():
    assert convert_escaped_unicode_literal(r'\x31') == '1'


def test_convert_escaped_unicode_literal_lowercase_and_uppercase_hex_digits():
    assert convert_escaped_unicode_literal(r'\x4a') == 'J'
    assert convert_escaped_unicode_literal(r'\x4A') == 'J'


def test_convert_escaped_unicode_literal_u_escape():
    assert convert_escaped_unicode_literal(r'\u0031') == '1'


def test_convert_escaped_unicode_literal_big_u_escape():
    assert convert_escaped_unicode_literal(r'\U00000031') == '1'


def test_convert_escaped_unicode_literal_docstring_example():
    assert convert_escaped_unicode_literal(
        r'\x31\x2e\u2605\x20\U0001f6d1'
    ) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_unicode_literal_standard_backslash_escapes():
    assert convert_escaped_unicode_literal(r'\n') == '\n'
    assert convert_escaped_unicode_literal(r'\t') == '\t'


def test_convert_escaped_unicode_literal_octal_escape():
    assert convert_escaped_unicode_literal(r'\101') == 'A'


def test_convert_escaped_unicode_literal_escaped_backslash_is_single_backslash():
    assert convert_escaped_unicode_literal(r'\\') == '\\'


def test_convert_escaped_unicode_literal_escaped_backslash_prevents_decoding():
    # r'\\x31' is a backslash followed by the literal text 'x31'.
    assert convert_escaped_unicode_literal(r'\\x31') == r'\x31'


def test_convert_escaped_unicode_literal_non_ascii_input_is_decoded_bytewise():
    # Current behavior: the input is UTF-8 encoded and then decoded with
    # 'unicode_escape', which treats each byte as Latin-1.
    assert convert_escaped_unicode_literal('\u00e9') == '\u00c3\u00a9'


def test_convert_escaped_unicode_literal_truncated_x_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\x4')


def test_convert_escaped_unicode_literal_invalid_x_digits_raise():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\xZZ')


def test_convert_escaped_unicode_literal_truncated_u_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\u12')


def test_convert_escaped_unicode_literal_out_of_range_big_u_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\U0011ffff')


def test_convert_escaped_unicode_literal_trailing_backslash_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal('abc\\')


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_empty_string():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('plain') == 'plain'


def test_convert_escaped_utf8_literal_ascii_escape():
    assert convert_escaped_utf8_literal(r'\x41') == 'A'


def test_convert_escaped_utf8_literal_two_byte_docstring_example():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xf0\x9f\x9b\x91') == '\U0001f6d1'


def test_convert_escaped_utf8_literal_mixed_sequence():
    assert convert_escaped_utf8_literal(
        r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    ) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_utf8_literal_invalid_lone_byte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


def test_convert_escaped_utf8_literal_incomplete_sequence_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xc2')


def test_convert_escaped_utf8_literal_invalid_continuation_byte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xc3\x28')


def test_convert_escaped_utf8_literal_registers_raw_utf8_escape_codec():
    convert_escaped_utf8_literal('')
    # Lookup raises LookupError if the codec was not registered.
    codecs.lookup('raw_utf8_escape')


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

def test_underscore_to_camel_empty_string_default():
    assert underscore_to_camel('') == ''


def test_underscore_to_camel_empty_string_lower_first_false():
    assert underscore_to_camel('', lower_first=False) == ''


def test_underscore_to_camel_only_underscores_returns_empty():
    assert underscore_to_camel('___') == ''


def test_underscore_to_camel_single_word_lower_first_default():
    assert underscore_to_camel('foo') == 'foo'


def test_underscore_to_camel_single_word_lower_first_false():
    assert underscore_to_camel('foo', lower_first=False) == 'Foo'


def test_underscore_to_camel_single_character():
    assert underscore_to_camel('x') == 'x'
    assert underscore_to_camel('x', lower_first=False) == 'X'


def test_underscore_to_camel_docstring_example_default():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_two_words_lower_first_false():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_docstring_example_with_empty_segments():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_empty_segments_with_lower_first():
    assert underscore_to_camel('_one__two___') == 'oneTwo'


def test_underscore_to_camel_uppercase_input_is_normalized():
    assert underscore_to_camel('FOO_BAR') == 'fooBar'


def test_underscore_to_camel_mixed_case_segment_is_normalized():
    assert underscore_to_camel('foo_BAR') == 'fooBar'


def test_underscore_to_camel_three_single_letter_words():
    assert underscore_to_camel('a_b_c') == 'aBC'


def test_underscore_to_camel_digit_leading_segment():
    assert underscore_to_camel('foo_2bar') == 'foo2bar'


def test_underscore_to_camel_explicit_true_matches_default():
    assert underscore_to_camel('foo_bar', lower_first=True) == 'fooBar'


def test_underscore_to_camel_truthy_non_bool_does_not_lowercase_first():
    # Current behavior: the check is `lower_first is True`, so a truthy
    # non-bool value leaves the first character capitalized.
    assert underscore_to_camel('foo_bar', lower_first=1) == 'FooBar'


def test_underscore_to_camel_falsy_non_bool_does_not_lowercase_first():
    assert underscore_to_camel('foo_bar', lower_first=0) == 'FooBar'

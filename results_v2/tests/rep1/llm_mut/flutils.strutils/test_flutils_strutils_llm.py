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

def test_as_escaped_unicode_literal_empty_string_returns_empty():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_ascii_letter_uses_x_escape():
    assert as_escaped_unicode_literal('A') == '\\x41'


def test_as_escaped_unicode_literal_digit_and_punctuation():
    assert as_escaped_unicode_literal('1.') == '\\x31\\x2e'


def test_as_escaped_unicode_literal_nul_is_zero_padded_to_two_digits():
    assert as_escaped_unicode_literal('\x00') == '\\x00'


def test_as_escaped_unicode_literal_low_newline_is_zero_padded():
    assert as_escaped_unicode_literal('\n') == '\\x0a'


def test_as_escaped_unicode_literal_0x7f_boundary():
    assert as_escaped_unicode_literal('\x7f') == '\\x7f'


def test_as_escaped_unicode_literal_0xff_uses_x_escape():
    assert as_escaped_unicode_literal('\xff') == '\\xff'


def test_as_escaped_unicode_literal_0x100_switches_to_u_escape():
    assert as_escaped_unicode_literal('\u0100') == '\\u0100'


def test_as_escaped_unicode_literal_0xfff_still_u_escape():
    assert as_escaped_unicode_literal('\u0fff') == '\\u0fff'


def test_as_escaped_unicode_literal_0x1000_u_escape():
    assert as_escaped_unicode_literal('\u1000') == '\\u1000'


def test_as_escaped_unicode_literal_0xffff_u_escape():
    assert as_escaped_unicode_literal('\uffff') == '\\uffff'


def test_as_escaped_unicode_literal_0x10000_uses_big_u_escape():
    assert as_escaped_unicode_literal('\U00010000') == '\\U00010000'


def test_as_escaped_unicode_literal_max_codepoint_uses_big_u_escape():
    assert as_escaped_unicode_literal('\U0010ffff') == '\\U0010ffff'


def test_as_escaped_unicode_literal_star_is_u_escape():
    assert as_escaped_unicode_literal('\u2605') == '\\u2605'


def test_as_escaped_unicode_literal_emoji_is_big_u_escape():
    assert as_escaped_unicode_literal('\U0001f6d1') == '\\U0001f6d1'


def test_as_escaped_unicode_literal_mixed_string():
    assert (
        as_escaped_unicode_literal('1.\u2605 \U0001f6d1')
        == '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
    )


def test_as_escaped_unicode_literal_output_is_pure_ascii():
    out = as_escaped_unicode_literal('\u2605\U0001f6d1\xff')
    assert all(ord(ch) < 128 for ch in out)


def test_as_escaped_unicode_literal_non_iterable_raises_type_error():
    with pytest.raises(TypeError):
        as_escaped_unicode_literal(None)


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string_returns_empty():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_ascii_letter():
    assert as_escaped_utf8_literal('A') == '\\x41'


def test_as_escaped_utf8_literal_newline_is_not_zero_padded():
    assert as_escaped_utf8_literal('\n') == '\\xa'


def test_as_escaped_utf8_literal_nul_is_not_zero_padded():
    assert as_escaped_utf8_literal('\x00') == '\\x0'


def test_as_escaped_utf8_literal_two_byte_char_copyright():
    assert as_escaped_utf8_literal('\u00a9') == '\\xc2\\xa9'


def test_as_escaped_utf8_literal_0xff_two_byte_encoding():
    assert as_escaped_utf8_literal('\xff') == '\\xc3\\xbf'


def test_as_escaped_utf8_literal_three_byte_char_star():
    assert as_escaped_utf8_literal('\u2605') == '\\xe2\\x98\\x85'


def test_as_escaped_utf8_literal_four_byte_char_emoji():
    assert as_escaped_utf8_literal('\U0001f6d1') == '\\xf0\\x9f\\x9b\\x91'


def test_as_escaped_utf8_literal_mixed_string():
    assert (
        as_escaped_utf8_literal('1.\u2605 \U0001f6d1')
        == '\\x31\\x2e\\xe2\\x98\\x85\\x20\\xf0\\x9f\\x9b\\x91'
    )


def test_as_escaped_utf8_literal_output_is_pure_ascii():
    out = as_escaped_utf8_literal('\u2605\U0001f6d1\xff')
    assert all(ord(ch) < 128 for ch in out)


def test_as_escaped_utf8_literal_non_str_raises_attribute_error():
    with pytest.raises(AttributeError):
        as_escaped_utf8_literal(None)


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

def test_camel_to_underscore_empty_string():
    assert camel_to_underscore('') == ''


def test_camel_to_underscore_single_uppercase_letter_no_separator():
    assert camel_to_underscore('A') == 'a'


def test_camel_to_underscore_single_lowercase_letter():
    assert camel_to_underscore('a') == 'a'


def test_camel_to_underscore_pascal_case():
    assert camel_to_underscore('FooBar') == 'foo_bar'


def test_camel_to_underscore_lower_camel_case():
    assert camel_to_underscore('fooBar') == 'foo_bar'


def test_camel_to_underscore_three_words():
    assert camel_to_underscore('FooBarBaz') == 'foo_bar_baz'


def test_camel_to_underscore_all_uppercase_has_no_separators():
    assert camel_to_underscore('ABC') == 'abc'


def test_camel_to_underscore_trailing_acronym_stays_together():
    assert camel_to_underscore('fooBAR') == 'foo_bar'


def test_camel_to_underscore_acronym_followed_by_word_splits_before_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_uppercase_run_then_word_splits():
    assert camel_to_underscore('ABCdef') == 'ab_cdef'


def test_camel_to_underscore_digit_before_uppercase_splits():
    assert camel_to_underscore('version2Beta') == 'version2_beta'


def test_camel_to_underscore_digits_inside_word():
    assert camel_to_underscore('Foo2Bar') == 'foo2_bar'


def test_camel_to_underscore_lowercase_before_uppercase_pair():
    assert camel_to_underscore('AbCd') == 'ab_cd'


def test_camel_to_underscore_uppercase_pair_then_lowercase():
    assert camel_to_underscore('ABc') == 'a_bc'


def test_camel_to_underscore_existing_underscore_before_uppercase_doubles():
    assert camel_to_underscore('foo_Bar') == 'foo__bar'


def test_camel_to_underscore_already_snake_case_unchanged():
    assert camel_to_underscore('already_snake') == 'already_snake'


def test_camel_to_underscore_lowercase_unchanged():
    assert camel_to_underscore('lower') == 'lower'


def test_camel_to_underscore_none_raises_type_error():
    with pytest.raises(TypeError):
        camel_to_underscore(None)


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_unicode_literal_empty_string():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('hello') == 'hello'


def test_convert_escaped_unicode_literal_x_escape():
    assert convert_escaped_unicode_literal('\\x31') == '1'


def test_convert_escaped_unicode_literal_u_escape():
    assert convert_escaped_unicode_literal('\\u2605') == '\u2605'


def test_convert_escaped_unicode_literal_big_u_escape():
    assert convert_escaped_unicode_literal('\\U0001f6d1') == '\U0001f6d1'


def test_convert_escaped_unicode_literal_mixed_escapes():
    assert (
        convert_escaped_unicode_literal(
            '\\x31\\x2e\\u2605\\x20\\U0001f6d1'
        )
        == '1.\u2605 \U0001f6d1'
    )


def test_convert_escaped_unicode_literal_newline_escape():
    assert convert_escaped_unicode_literal('a\\nb') == 'a\nb'


def test_convert_escaped_unicode_literal_non_ascii_input_is_latin1_mangled():
    # The input is UTF-8 encoded and then decoded with unicode_escape,
    # which interprets the raw bytes as latin-1.
    assert convert_escaped_unicode_literal('\u00e9') == '\u00c3\u00a9'


def test_convert_escaped_unicode_literal_invalid_x_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal('\\xZZ')


def test_convert_escaped_unicode_literal_truncated_u_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal('\\u12')


def test_convert_escaped_unicode_literal_round_trip():
    original = '1.\u2605 \U0001f6d1'
    escaped = as_escaped_unicode_literal(original)
    assert convert_escaped_unicode_literal(escaped) == original


def test_convert_escaped_unicode_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_unicode_literal(None)


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_empty_string():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('test') == 'test'


def test_convert_escaped_utf8_literal_copyright_bytes():
    assert convert_escaped_utf8_literal('test\\xc2\\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal('\\xe2\\x98\\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_sequence():
    assert convert_escaped_utf8_literal('\\xf0\\x9f\\x9b\\x91') == '\U0001f6d1'


def test_convert_escaped_utf8_literal_invalid_utf8_start_byte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal('\\xff')


def test_convert_escaped_utf8_literal_truncated_multibyte_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal('\\xc3')


def test_convert_escaped_utf8_literal_round_trip():
    original = '1.\u2605 \U0001f6d1'
    escaped = as_escaped_utf8_literal(original)
    assert convert_escaped_utf8_literal(escaped) == original


def test_convert_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_utf8_literal(None)


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

def test_underscore_to_camel_empty_string():
    assert underscore_to_camel('') == ''


def test_underscore_to_camel_empty_string_lower_first_false():
    assert underscore_to_camel('', lower_first=False) == ''


def test_underscore_to_camel_single_word_lower_first_default():
    assert underscore_to_camel('foo') == 'foo'


def test_underscore_to_camel_single_word_lower_first_false():
    assert underscore_to_camel('foo', lower_first=False) == 'Foo'


def test_underscore_to_camel_two_words_default_lowers_first():
    assert underscore_to_camel('foo_bar') == 'fooBar'


def test_underscore_to_camel_two_words_lower_first_false():
    assert underscore_to_camel('foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_three_words():
    assert underscore_to_camel('a_b_c') == 'aBC'


def test_underscore_to_camel_uppercase_words_are_lowercased_then_capitalized():
    assert underscore_to_camel('FOO_BAR') == 'fooBar'


def test_underscore_to_camel_mixed_case_word_is_normalized():
    assert underscore_to_camel('foo_BAR') == 'fooBar'


def test_underscore_to_camel_leading_capital_is_lowered_by_default():
    assert underscore_to_camel('Foo_bar') == 'fooBar'


def test_underscore_to_camel_leading_capital_kept_when_lower_first_false():
    assert underscore_to_camel('Foo_bar', lower_first=False) == 'FooBar'


def test_underscore_to_camel_repeated_and_edge_underscores_are_ignored():
    assert underscore_to_camel('_one__two___', lower_first=False) == 'OneTwo'


def test_underscore_to_camel_repeated_and_edge_underscores_default():
    assert underscore_to_camel('_one__two___') == 'oneTwo'


def test_underscore_to_camel_only_underscores_returns_empty():
    assert underscore_to_camel('___') == ''


def test_underscore_to_camel_digit_first_word_is_unchanged_by_lowering():
    assert underscore_to_camel('1_foo') == '1Foo'


def test_underscore_to_camel_truthy_non_bool_lower_first_is_not_lowered():
    # The implementation checks `lower_first is True`, so truthy values
    # other than the singleton True do not lowercase the first character.
    assert underscore_to_camel('foo_bar', lower_first=1) == 'FooBar'


def test_underscore_to_camel_zero_lower_first_is_not_lowered():
    assert underscore_to_camel('foo_bar', lower_first=0) == 'FooBar'


def test_underscore_to_camel_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        underscore_to_camel(None)

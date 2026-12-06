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

@pytest.mark.parametrize(
    'text, expected',
    [
        ('1', r'\x31'),
        ('.', r'\x2e'),
        (' ', r'\x20'),
        ('A', r'\x41'),
        ('\x00', r'\x00'),
        ('\x7f', r'\x7f'),
        ('\u00e9', r'\xe9'),
        ('\u00ff', r'\xff'),
    ],
)
def test_as_escaped_unicode_literal_two_digit_range_uses_x_prefix(text, expected):
    assert as_escaped_unicode_literal(text) == expected


@pytest.mark.parametrize(
    'text, expected',
    [
        ('\u0100', r'\u0100'),
        ('\u0101', r'\u0101'),
        ('\u20ac', r'\u20ac'),
        ('\u2605', r'\u2605'),
    ],
)
def test_as_escaped_unicode_literal_bmp_char_uses_u_prefix(text, expected):
    assert as_escaped_unicode_literal(text) == expected


def test_as_escaped_unicode_literal_ffff_boundary_uses_u_prefix():
    assert as_escaped_unicode_literal('\uffff') == r'\uffff'


@pytest.mark.parametrize(
    'text, expected',
    [
        ('\U00010000', r'\U00010000'),
        ('\U0001f6d1', r'\U0001f6d1'),
        ('\U0010ffff', r'\U0010ffff'),
    ],
)
def test_as_escaped_unicode_literal_astral_char_uses_big_u_prefix(text, expected):
    assert as_escaped_unicode_literal(text) == expected


def test_as_escaped_unicode_literal_empty_string_returns_empty():
    assert as_escaped_unicode_literal('') == ''


def test_as_escaped_unicode_literal_documented_example():
    text = '1.\u2605 \U0001f6d1'
    expected = r'\x31\x2e\u2605\x20\U0001f6d1'
    assert as_escaped_unicode_literal(text) == expected


def test_as_escaped_unicode_literal_output_is_lowercase_hex():
    assert as_escaped_unicode_literal('\u00ab') == r'\xab'
    assert as_escaped_unicode_literal('\u20ac') == r'\u20ac'


def test_as_escaped_unicode_literal_preserves_character_order():
    assert as_escaped_unicode_literal('ab') == r'\x61\x62'


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string_returns_empty():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_single_ascii_char():
    assert as_escaped_utf8_literal('1') == r'\x31'


def test_as_escaped_utf8_literal_multibyte_char_emits_every_byte():
    # U+2605 encodes to E2 98 85
    assert as_escaped_utf8_literal('\u2605') == r'\xe2\x98\x85'


def test_as_escaped_utf8_literal_two_byte_char_emits_every_byte():
    # U+00E9 encodes to C3 A9
    assert as_escaped_utf8_literal('\u00e9') == r'\xc3\xa9'


def test_as_escaped_utf8_literal_four_byte_char_emits_every_byte():
    # U+1F6D1 encodes to F0 9F 9B 91
    assert as_escaped_utf8_literal('\U0001f6d1') == r'\xf0\x9f\x9b\x91'


def test_as_escaped_utf8_literal_low_byte_is_zero_padded():
    # 0x0a must be rendered as two hex digits, not as '\xa'
    assert as_escaped_utf8_literal('\n') == r'\x0a'


def test_as_escaped_utf8_literal_nul_byte_is_zero_padded():
    assert as_escaped_utf8_literal('\x00') == r'\x00'


def test_as_escaped_utf8_literal_documented_example():
    text = '1.\u2605 \U0001f6d1'
    expected = r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    assert as_escaped_utf8_literal(text) == expected


def test_as_escaped_utf8_literal_round_trips_through_convert():
    text = 'test\u00a9 \u2605'
    escaped = as_escaped_utf8_literal(text)
    assert convert_escaped_utf8_literal(escaped) == text


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'text, expected',
    [
        ('FooBar', 'foo_bar'),
        ('fooBar', 'foo_bar'),
        ('camelCase', 'camel_case'),
        ('Foo', 'foo'),
        ('foo', 'foo'),
        ('A', 'a'),
        ('aB', 'a_b'),
        ('', ''),
    ],
)
def test_camel_to_underscore_basic_cases(text, expected):
    assert camel_to_underscore(text) == expected


def test_camel_to_underscore_all_uppercase_is_not_split():
    assert camel_to_underscore('FOO') == 'foo'


def test_camel_to_underscore_acronym_followed_by_word():
    assert camel_to_underscore('HTTPServer') == 'http_server'


def test_camel_to_underscore_acronym_in_middle():
    assert camel_to_underscore('getHTTPResponseCode') == 'get_http_response_code'


def test_camel_to_underscore_uppercase_run_then_lowercase_word():
    # 'B' is followed by 'c', so it starts a new word; 'A' stays with it.
    assert camel_to_underscore('ABc') == 'a_bc'


def test_camel_to_underscore_digit_before_uppercase_splits():
    assert camel_to_underscore('version2Name') == 'version2_name'


def test_camel_to_underscore_digit_then_uppercase_splits():
    assert camel_to_underscore('Foo2Bar') == 'foo2_bar'


def test_camel_to_underscore_already_snake_case_is_unchanged():
    assert camel_to_underscore('already_snake') == 'already_snake'


def test_camel_to_underscore_lowercase_only_is_unchanged():
    assert camel_to_underscore('lowercase') == 'lowercase'


# ---------------------------------------------------------------------------
# convert_escaped_unicode_literal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'text, expected',
    [
        (r'\x31', '1'),
        (r'\x2e', '.'),
        (r'\x20', ' '),
        (r'\u2605', '\u2605'),
        (r'\U0001f6d1', '\U0001f6d1'),
        (r'\x31\x2e\u2605\x20\U0001f6d1', '1.\u2605 \U0001f6d1'),
    ],
)
def test_convert_escaped_unicode_literal_each_format(text, expected):
    assert convert_escaped_unicode_literal(text) == expected


def test_convert_escaped_unicode_literal_plain_text_unchanged():
    assert convert_escaped_unicode_literal('plain') == 'plain'


def test_convert_escaped_unicode_literal_empty_string_returns_empty():
    assert convert_escaped_unicode_literal('') == ''


def test_convert_escaped_unicode_literal_newline_escape():
    assert convert_escaped_unicode_literal(r'a\nb') == 'a\nb'


def test_convert_escaped_unicode_literal_double_backslash_yields_single():
    assert convert_escaped_unicode_literal(r'\\') == '\\'


def test_convert_escaped_unicode_literal_invalid_hex_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\xZZ')


def test_convert_escaped_unicode_literal_truncated_escape_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\x3')


def test_convert_escaped_unicode_literal_out_of_range_codepoint_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_unicode_literal(r'\U00110000')


def test_convert_escaped_unicode_literal_round_trip():
    text = '1.\u2605 \U0001f6d1'
    assert convert_escaped_unicode_literal(as_escaped_unicode_literal(text)) == text


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_documented_example():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_char():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_char():
    assert convert_escaped_utf8_literal(r'\xf0\x9f\x9b\x91') == '\U0001f6d1'


def test_convert_escaped_utf8_literal_mixed_text_and_escapes():
    text = r'1.\xe2\x98\x85 \xf0\x9f\x9b\x91'
    assert convert_escaped_utf8_literal(text) == '1.\u2605 \U0001f6d1'


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('abc') == 'abc'


def test_convert_escaped_utf8_literal_empty_string_returns_empty():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_invalid_utf8_bytes_raise():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


def test_convert_escaped_utf8_literal_truncated_multibyte_sequence_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xc3')


def test_convert_escaped_utf8_literal_round_trip():
    text = 'test\u00a9 \u2605 \U0001f6d1'
    assert convert_escaped_utf8_literal(as_escaped_utf8_literal(text)) == text


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'text, expected',
    [
        ('foo_bar', 'fooBar'),
        ('foo_bar_baz', 'fooBarBaz'),
        ('a_b', 'aB'),
        ('foo', 'foo'),
        ('', ''),
        ('_one__two___', 'oneTwo'),
    ],
)
def test_underscore_to_camel_default_lower_first(text, expected):
    assert underscore_to_camel(text) == expected


@pytest.mark.parametrize(
    'text, expected',
    [
        ('foo_bar', 'FooBar'),
        ('foo', 'Foo'),
        ('', ''),
        ('_one__two___', 'OneTwo'),
    ],
)
def test_underscore_to_camel_lower_first_false(text, expected):
    assert underscore_to_camel(text, lower_first=False) == expected


def test_underscore_to_camel_lower_first_true_explicit_matches_default():
    assert underscore_to_camel('foo_bar', lower_first=True) == 'fooBar'


def test_underscore_to_camel_lower_first_passed_positionally():
    assert underscore_to_camel('foo_bar', False) == 'FooBar'


def test_underscore_to_camel_only_underscores_returns_empty():
    assert underscore_to_camel('___') == ''


def test_underscore_to_camel_leading_uppercase_first_segment_lowered():
    assert underscore_to_camel('Foo_bar') == 'fooBar'

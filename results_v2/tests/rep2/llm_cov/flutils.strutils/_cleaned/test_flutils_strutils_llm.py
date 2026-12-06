import flutils.codecs
import flutils.strutils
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

def test_all_exports_exact_public_names():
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


def test_as_escaped_unicode_literal_ascii_letter_uses_x_escape():
    assert as_escaped_unicode_literal('A') == r'\x41'


def test_as_escaped_unicode_literal_nul_is_zero_padded_to_two_digits():
    assert as_escaped_unicode_literal('\x00') == r'\x00'


def test_as_escaped_unicode_literal_tab_is_zero_padded_to_two_digits():
    assert as_escaped_unicode_literal('\t') == r'\x09'


def test_as_escaped_unicode_literal_single_hex_digit_padded():
    assert as_escaped_unicode_literal('\x0f') == r'\x0f'


def test_as_escaped_unicode_literal_two_digit_upper_boundary():
    assert as_escaped_unicode_literal('\x7f') == r'\x7f'
    assert as_escaped_unicode_literal('\xff') == r'\xff'


def test_as_escaped_unicode_literal_three_digit_uses_u_escape_padded():
    assert as_escaped_unicode_literal('\u0100') == r'\u0100'


def test_as_escaped_unicode_literal_four_digit_upper_boundary():
    assert as_escaped_unicode_literal('\uffff') == r'\uffff'


def test_as_escaped_unicode_literal_surrogate_uses_u_escape():
    assert as_escaped_unicode_literal('\ud800') == r'\ud800'


def test_as_escaped_unicode_literal_five_digit_uses_big_u_escape():
    assert as_escaped_unicode_literal('\U00010000') == r'\U00010000'


def test_as_escaped_unicode_literal_max_codepoint():
    assert as_escaped_unicode_literal('\U0010ffff') == r'\U0010ffff'


def test_as_escaped_unicode_literal_mixed_text():
    assert (
        as_escaped_unicode_literal('1.\u2605 \U0001f6d1')
        == r'\x31\x2e\u2605\x20\U0001f6d1'
    )


def test_as_escaped_unicode_literal_output_has_no_raw_characters():
    result = as_escaped_unicode_literal('abc\u2605')
    assert all(ord(ch) < 128 for ch in result)


def test_as_escaped_unicode_literal_none_raises_type_error():
    with pytest.raises(TypeError):
        as_escaped_unicode_literal(None)


def test_as_escaped_unicode_literal_int_raises_type_error():
    with pytest.raises(TypeError):
        as_escaped_unicode_literal(5)


# ---------------------------------------------------------------------------
# as_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_as_escaped_utf8_literal_empty_string():
    assert as_escaped_utf8_literal('') == ''


def test_as_escaped_utf8_literal_ascii_letter():
    assert as_escaped_utf8_literal('A') == r'\x41'


def test_as_escaped_utf8_literal_newline_is_not_zero_padded():
    # Implementation uses hex(c)[1:] without padding, so 0x0a -> '\xa'.
    assert as_escaped_utf8_literal('\n') == r'\xa'


def test_as_escaped_utf8_literal_nul_is_not_zero_padded():
    assert as_escaped_utf8_literal('\x00') == r'\x0'


def test_as_escaped_utf8_literal_del_char():
    assert as_escaped_utf8_literal('\x7f') == r'\x7f'


def test_as_escaped_utf8_literal_two_byte_sequence():
    assert as_escaped_utf8_literal('\u00e9') == r'\xc3\xa9'


def test_as_escaped_utf8_literal_three_byte_sequence():
    assert as_escaped_utf8_literal('\u2605') == r'\xe2\x98\x85'


def test_as_escaped_utf8_literal_four_byte_sequence():
    assert as_escaped_utf8_literal('\U0001f6d1') == r'\xf0\x9f\x9b\x91'


def test_as_escaped_utf8_literal_mixed_text():
    assert (
        as_escaped_utf8_literal('1.\u2605 \U0001f6d1')
        == r'\x31\x2e\xe2\x98\x85\x20\xf0\x9f\x9b\x91'
    )


def test_as_escaped_utf8_literal_lone_surrogate_raises_encode_error():
    with pytest.raises(UnicodeEncodeError):
        as_escaped_utf8_literal('\ud800')


def test_as_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        as_escaped_utf8_literal(None)


def test_as_escaped_utf8_literal_int_raises_attribute_error():
    with pytest.raises(AttributeError):
        as_escaped_utf8_literal(5)


# ---------------------------------------------------------------------------
# camel_to_underscore
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'given, expected',
    [
        ('FooBar', 'foo_bar'),
        ('fooBar', 'foo_bar'),
        ('camelCase', 'camel_case'),
        ('HTTPServer', 'http_server'),
        ('getHTTPResponseCode', 'get_http_response_code'),
        ('ABCDef', 'abc_def'),
        ('ABc', 'a_bc'),
        ('AB', 'ab'),
        ('A', 'a'),
        ('aB', 'a_b'),
        ('version2Beta', 'version2_beta'),
        ('a1B2c3D', 'a1_b2c3_d'),
        ('foo', 'foo'),
        ('FOO', 'foo'),
        ('', ''),
        ('Foo_Bar', 'foo__bar'),
        ('Foo Bar', 'foo _bar'),
    ],
)
def test_camel_to_underscore_cases(given, expected):
    assert camel_to_underscore(given) == expected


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
    assert convert_escaped_unicode_literal(r'\x31') == '1'


def test_convert_escaped_unicode_literal_u_escape():
    assert convert_escaped_unicode_literal(r'\u2605') == '\u2605'


def test_convert_escaped_unicode_literal_big_u_escape():
    assert convert_escaped_unicode_literal(r'\U0001f6d1') == '\U0001f6d1'


def test_convert_escaped_unicode_literal_mixed_escapes():
    assert (
        convert_escaped_unicode_literal(r'\x31\x2e\u2605\x20\U0001f6d1')
        == '1.\u2605 \U0001f6d1'
    )


def test_convert_escaped_unicode_literal_control_escapes():
    assert convert_escaped_unicode_literal(r'a\nb') == 'a\nb'
    assert convert_escaped_unicode_literal(r'a\tb') == 'a\tb'


def test_convert_escaped_unicode_literal_double_backslash_becomes_single():
    assert convert_escaped_unicode_literal(r'\\') == '\\'


def test_convert_escaped_unicode_literal_raw_non_ascii_is_utf8_then_latin1():
    # Non-ASCII input is encoded to UTF-8 bytes, which unicode_escape then
    # decodes byte-wise as latin-1.
    assert convert_escaped_unicode_literal('\u00e9') == '\u00c3\u00a9'


def test_convert_escaped_unicode_literal_raw_bmp_char_is_utf8_then_latin1():
    assert convert_escaped_unicode_literal('\u2605') == '\u00e2\u0098\u0085'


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
        convert_escaped_unicode_literal(r'\U00110000')


def test_convert_escaped_unicode_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_unicode_literal(None)


@pytest.mark.parametrize(
    'text',
    ['1.\u2605 \U0001f6d1', 'a\\b\n\t', 'plain', '\x00\x7f\xff'],
)
def test_convert_escaped_unicode_literal_round_trips_with_as_escaped(text):
    escaped = as_escaped_unicode_literal(text)
    assert convert_escaped_unicode_literal(escaped) == text


# ---------------------------------------------------------------------------
# convert_escaped_utf8_literal
# ---------------------------------------------------------------------------

def test_convert_escaped_utf8_literal_calls_register_codecs(monkeypatch):
    # The real register_codecs must still run, otherwise the
    # 'raw_utf8_escape' codec is never registered and decoding fails.
    original_register = flutils.codecs.register_codecs
    calls = []

    def recording_register():
        calls.append(True)
        original_register()

    monkeypatch.setattr('flutils.codecs.register_codecs', recording_register)
    result = convert_escaped_utf8_literal('hello')
    assert calls == [True]
    assert result == 'hello'


def test_convert_escaped_utf8_literal_empty_string():
    assert convert_escaped_utf8_literal('') == ''


def test_convert_escaped_utf8_literal_plain_text_unchanged():
    assert convert_escaped_utf8_literal('hello') == 'hello'


def test_convert_escaped_utf8_literal_two_byte_sequence():
    assert convert_escaped_utf8_literal(r'test\xc2\xa9') == 'test\u00a9'


def test_convert_escaped_utf8_literal_three_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xe2\x98\x85') == '\u2605'


def test_convert_escaped_utf8_literal_four_byte_sequence():
    assert convert_escaped_utf8_literal(r'\xf0\x9f\x9b\x91') == '\U0001f6d1'


def test_convert_escaped_utf8_literal_invalid_utf8_raises():
    with pytest.raises(UnicodeDecodeError):
        convert_escaped_utf8_literal(r'\xff')


def test_convert_escaped_utf8_literal_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        convert_escaped_utf8_literal(None)


def test_convert_escaped_utf8_literal_round_trips_with_as_escaped_utf8():
    text = '1.\u2605 \U0001f6d1'
    assert convert_escaped_utf8_literal(as_escaped_utf8_literal(text)) == text


# ---------------------------------------------------------------------------
# underscore_to_camel
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'given, expected',
    [
        ('foo_bar', 'fooBar'),
        ('hello_world_2', 'helloWorld2'),
        ('FOO_BAR', 'fooBar'),
        ('fooBar', 'foobar'),
        ('a_b_c', 'aBC'),
        ('a__b', 'aB'),
        ('_foo', 'foo'),
        ('1_abc', '1Abc'),
        ('a', 'a'),
        ('', ''),
        ('_', ''),
        ('__', ''),
        ('\u00e9lan_vital', '\u00e9lanVital'),
    ],
)
def test_underscore_to_camel_default_lower_first(given, expected):
    assert underscore_to_camel(given) == expected


@pytest.mark.parametrize(
    'given, expected',
    [
        ('foo_bar', 'FooBar'),
        ('_one__two___', 'OneTwo'),
        ('a', 'A'),
        ('', ''),
        ('_', ''),
        ('FOO_BAR', 'FooBar'),
    ],
)
def test_underscore_to_camel_lower_first_false(given, expected):
    assert underscore_to_camel(given, lower_first=False) == expected


def test_underscore_to_camel_default_strips_and_lowers_first_word():
    assert underscore_to_camel('_one__two___') == 'oneTwo'


def test_underscore_to_camel_positional_lower_first_false():
    assert underscore_to_camel('foo_bar', False) == 'FooBar'


@pytest.mark.parametrize('flag', [0, 1, 'yes', None])
def test_underscore_to_camel_non_bool_lower_first_is_not_lowered(flag):
    # Only the identity check `lower_first is True` lowercases the first char.
    assert underscore_to_camel('foo_bar', lower_first=flag) == 'FooBar'


def test_underscore_to_camel_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        underscore_to_camel(None)

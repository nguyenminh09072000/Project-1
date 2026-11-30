"""Regression tests for string_utils.manipulation.

Expectations record what the current implementation returns or raises. Several
functions contain conditions that look inverted or otherwise defective
(snake_case_to_camel, booleanize, asciify, slugify, camel_case_to_snake's
separator handling, and the roman_encode(37) docstring). Those tests pin the
present behaviour and carry comments saying so.
"""
import base64
import zlib

import pytest

import string_utils.manipulation as manipulation

InvalidInputError = manipulation.InvalidInputError

NON_STRING_VALUES = [None, 0, 1, 1.5, b'bytes', ['a'], {'a': 1}]

_ROMAN = getattr(manipulation, '__RomanNumbers')
_encode_digit = getattr(_ROMAN, '_RomanNumbers__encode_digit')
_index_for_sign = getattr(_ROMAN, '_RomanNumbers__index_for_sign')


def _expected_compress(text, encoding='utf-8', level=9):
    raw = zlib.compress(text.encode(encoding), level)
    return base64.urlsafe_b64encode(raw).decode(encoding)


@pytest.fixture
def string_check_bypassed(monkeypatch):
    # makes is_string() report False so the body of functions with inverted
    # string checks (asciify, slugify) can be exercised
    monkeypatch.setattr(manipulation, 'is_string', lambda value: False)


# ---------------------------------------------------------------------------
# Shared: non-string input rejection
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('function', [
    manipulation.reverse,
    manipulation.camel_case_to_snake,
    manipulation.snake_case_to_camel,
    manipulation.shuffle,
    manipulation.strip_html,
    manipulation.prettify,
    manipulation.booleanize,
    manipulation.strip_margin,
    manipulation.compress,
    manipulation.decompress,
])
@pytest.mark.parametrize('value', NON_STRING_VALUES)
def test_string_functions_reject_non_string_input(function, value):
    with pytest.raises(InvalidInputError):
        function(value)


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

def test_reverse_returns_characters_in_reverse_order():
    assert manipulation.reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert manipulation.reverse('') == ''


def test_reverse_single_character_is_unchanged():
    assert manipulation.reverse('x') == 'x'


def test_reverse_handles_non_ascii_code_points():
    assert manipulation.reverse('ab\u00e9') == '\u00e9ba'


def test_reverse_is_its_own_inverse():
    text = 'the quick brown fox'
    assert manipulation.reverse(manipulation.reverse(text)) == text


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['snake_case_string', 'hello world', ''])
def test_camel_case_to_snake_non_camel_input_is_returned_unchanged(value):
    assert manipulation.camel_case_to_snake(value) == value


def test_camel_case_to_snake_camel_input_applies_replace_regex_and_lowercases():
    # the replacement callable returns None, so each match is removed, then the result is lowercased
    text = 'camelCaseString'
    expected = manipulation.CAMEL_CASE_REPLACE_RE.sub(lambda match: None, text).lower()
    assert manipulation.camel_case_to_snake(text) == expected


def test_camel_case_to_snake_ignores_separator_argument():
    # current behaviour: the separator parameter has no effect
    text = 'camelCaseString'
    assert manipulation.camel_case_to_snake(text, separator='-') == manipulation.camel_case_to_snake(text)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['the_snake_is_green', 'hello_world'])
def test_snake_case_to_camel_snake_input_is_returned_unchanged(value):
    # current behaviour: the snake-case check is inverted, so valid snake input is echoed back
    assert manipulation.snake_case_to_camel(value) == value


def test_snake_case_to_camel_single_word_is_capitalised():
    assert manipulation.snake_case_to_camel('hello') == 'Hello'


def test_snake_case_to_camel_title_cases_each_token_and_joins():
    assert manipulation.snake_case_to_camel('hello world_foo') == 'Hello WorldFoo'


def test_snake_case_to_camel_lowercases_first_token_when_upper_case_first_is_false():
    assert manipulation.snake_case_to_camel('hello world_foo', upper_case_first=False) == 'hello worldFoo'


def test_snake_case_to_camel_title_cases_mixed_case_word():
    assert manipulation.snake_case_to_camel('TheSnakeIsGreen') == 'Thesnakeisgreen'


def test_snake_case_to_camel_single_token_lowercased_when_upper_case_first_is_false():
    assert manipulation.snake_case_to_camel('TheSnake', upper_case_first=False) == 'thesnake'


def test_snake_case_to_camel_empty_string_returns_empty_string():
    assert manipulation.snake_case_to_camel('') == ''


def test_snake_case_to_camel_empty_string_without_upper_first_raises_index_error():
    with pytest.raises(IndexError):
        manipulation.snake_case_to_camel('', upper_case_first=False)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_passes_list_of_characters_to_random_shuffle(monkeypatch):
    seen = []

    def fake_shuffle(items):
        seen.append(list(items))
        items.reverse()

    monkeypatch.setattr(manipulation.random, 'shuffle', fake_shuffle)
    assert manipulation.shuffle('hello') == 'olleh'
    assert seen == [['h', 'e', 'l', 'l', 'o']]


def test_shuffle_empty_string_returns_empty_string():
    assert manipulation.shuffle('') == ''


@pytest.mark.parametrize('text', ['a', 'hello world', 'aabbcc'])
def test_shuffle_preserves_multiset_of_characters(text):
    result = manipulation.shuffle(text)
    assert len(result) == len(text)
    assert sorted(result) == sorted(text)


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_its_content():
    assert manipulation.strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keeps_tag_content_when_requested():
    assert manipulation.strip_html(
        'test: <a href="foo/bar">click here</a>', keep_tag_content=True
    ) == 'test: click here'


def test_strip_html_plain_text_is_unchanged():
    assert manipulation.strip_html('no tags here') == 'no tags here'


def test_strip_html_empty_string_returns_empty_string():
    assert manipulation.strip_html('') == ''


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text, expected', [
    ('hello world', 'Hello world'),
    ('  hello world  ', 'Hello world'),
    ('hello. world', 'Hello. World'),
    ('100 %', '100%'),
    ('', ''),
    ('   ', ''),
])
def test_prettify_applies_formatting_rules(text, expected):
    assert manipulation.prettify(text) == expected


def test_prettify_keeps_url_intact():
    assert 'https://example.com' in manipulation.prettify('visit https://example.com today')


def test_prettify_keeps_email_address_intact():
    assert 'john.doe@example.com' in manipulation.prettify('contact john.doe@example.com today')


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text', ['abc', ''])
def test_asciify_string_input_raises_because_check_is_inverted(text):
    # current behaviour: `if is_string(...)` raises for valid strings
    with pytest.raises(InvalidInputError):
        manipulation.asciify(text)


@pytest.mark.parametrize('value', [None, 123])
def test_asciify_non_string_fails_inside_unicodedata(value):
    with pytest.raises(TypeError) as excinfo:
        manipulation.asciify(value)
    assert not isinstance(excinfo.value, InvalidInputError)


@pytest.mark.usefixtures('string_check_bypassed')
def test_asciify_strips_diacritics_when_string_check_is_bypassed():
    assert manipulation.asciify('\u00e0\u00e8\u00ec\u00f2\u00f9') == 'aeiou'


@pytest.mark.usefixtures('string_check_bypassed')
def test_asciify_drops_characters_without_ascii_decomposition():
    assert manipulation.asciify('a\u20acb\u00dfc') == 'abc'


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text', ['Hello World', ''])
def test_slugify_string_input_raises_because_check_is_inverted(text):
    with pytest.raises(InvalidInputError):
        manipulation.slugify(text)


@pytest.mark.parametrize('value', [None, 123])
def test_slugify_non_string_fails_on_lower_call(value):
    with pytest.raises(AttributeError):
        manipulation.slugify(value)


@pytest.mark.usefixtures('string_check_bypassed')
@pytest.mark.parametrize('text, expected', [
    ('Hello World', 'hello-world'),
    ('Top 10 Reasons To Love Dogs!!!', 'top-10-reasons-to-love-dogs'),
    ('M\u00f6nst\u00e9r M\u00e4gn\u00ebt', 'monster-magnet'),
    ('a  -  b', 'a-b'),
    ('', ''),
])
def test_slugify_builds_slug_when_string_check_is_bypassed(text, expected):
    assert manipulation.slugify(text) == expected


@pytest.mark.usefixtures('string_check_bypassed')
def test_slugify_uses_custom_separator():
    assert manipulation.slugify('Hello World', separator='_') == 'hello_world'


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', '1', 'yes', 'Yes', 'y', 'Y'])
def test_booleanize_positive_tokens_return_false(value):
    # current behaviour: the membership test is inverted (`not in`)
    assert manipulation.booleanize(value) is False


@pytest.mark.parametrize('value', ['false', '0', 'no', 'n', 'nope', '', ' true'])
def test_booleanize_other_strings_return_true(value):
    assert manipulation.booleanize(value) is True


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_spaces_and_tabs_per_line():
    assert manipulation.strip_margin('    line 1\n\tline 2\n  line 3') == 'line 1\nline 2\nline 3'


def test_strip_margin_keeps_internal_whitespace():
    assert manipulation.strip_margin('  a   b') == 'a   b'


def test_strip_margin_preserves_trailing_newline():
    assert manipulation.strip_margin('  a\n') == 'a\n'


def test_strip_margin_without_margin_is_unchanged():
    assert manipulation.strip_margin('abc') == 'abc'


def test_strip_margin_empty_string_returns_empty_string():
    assert manipulation.strip_margin('') == ''


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

def test_compress_default_matches_zlib_and_base64_pipeline():
    assert manipulation.compress('hello') == _expected_compress('hello')


@pytest.mark.parametrize('level', range(10))
def test_compress_accepts_every_level_from_0_to_9(level):
    text = 'abcabcabc' * 5
    compressed = manipulation.compress(text, compression_level=level)
    assert compressed == _expected_compress(text, level=level)
    assert manipulation.decompress(compressed) == text


def test_compress_decompress_round_trip_utf8():
    text = 'h\u00e9llo w\u00f6rld \u2713'
    assert manipulation.decompress(manipulation.compress(text)) == text


def test_compress_uses_given_encoding():
    text = 'h\u00e9llo'
    compressed = manipulation.compress(text, encoding='latin-1')
    assert compressed == _expected_compress(text, 'latin-1')
    assert manipulation.decompress(compressed, encoding='latin-1') == text


def test_decompress_with_different_encoding_reinterprets_bytes():
    compressed = manipulation.compress('\u00e9')
    assert manipulation.decompress(compressed, encoding='latin-1') == '\u00c3\u00a9'


def test_compress_output_uses_url_safe_base64_alphabet():
    output = manipulation.compress('x' * 200)
    allowed = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_=')
    assert set(output) <= allowed


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        manipulation.compress('')


@pytest.mark.parametrize('level', [-1, 10, '9', None, 9.0])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError):
        manipulation.compress('abc', compression_level=level)


def test_compress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError):
        manipulation.compress('abc', encoding=5)


def test_compress_unknown_encoding_name_raises_lookup_error():
    with pytest.raises(LookupError):
        manipulation.compress('abc', encoding='no-such-codec')


def test_compress_unencodable_character_raises_unicode_encode_error():
    with pytest.raises(UnicodeEncodeError):
        manipulation.compress('\u20ac', encoding='ascii')


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        manipulation.decompress('')


def test_decompress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError):
        manipulation.decompress(manipulation.compress('abc'), encoding=5)


def test_decompress_invalid_base64_raises_value_error():
    # a single base64 character is an invalid length; binascii.Error is a ValueError subclass
    with pytest.raises(ValueError):
        manipulation.decompress('a')


def test_decompress_non_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'not zlib data').decode('ascii')
    with pytest.raises(zlib.error):
        manipulation.decompress(payload)


def test_decompress_only_invalid_base64_characters_raises_zlib_error():
    # non-alphabet characters are discarded, leaving an empty zlib stream
    with pytest.raises(zlib.error):
        manipulation.decompress('!!!')


# ---------------------------------------------------------------------------
# roman_encode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('number, expected', [
    (1, 'I'),
    (3, 'III'),
    (4, 'IV'),
    (5, 'V'),
    (9, 'IX'),
    (10, 'X'),
    (14, 'XIV'),
    (37, 'XXXVII'),  # the docstring's 'XXXVIII' is for 38; 37 encodes as XXXVII
    (40, 'XL'),
    (58, 'LVIII'),
    (90, 'XC'),
    (400, 'CD'),
    (444, 'CDXLIV'),
    (900, 'CM'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_known_values(number, expected):
    assert manipulation.roman_encode(number) == expected


def test_roman_encode_accepts_numeric_string():
    assert manipulation.roman_encode('2020') == 'MMXX'
    assert manipulation.roman_encode('1') == 'I'


@pytest.mark.parametrize('value', [0, -1, 4000, '0', '4000', '', 'abc', 3.5, '3.5', None, True])
def test_roman_encode_rejects_out_of_range_or_invalid_input(value):
    with pytest.raises(ValueError):
        manipulation.roman_encode(value)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text, expected', [
    ('I', 1),
    ('IV', 4),
    ('IX', 9),
    ('XIV', 14),
    ('XL', 40),
    ('VII', 7),
    ('MMXX', 2020),
    ('MCMXCIV', 1994),
    ('MMMCMXCIX', 3999),
    ('iv', 4),
    ('MmXx', 2020),
    ('IIII', 4),  # non-canonical input is accepted
])
def test_roman_decode_known_values(text, expected):
    assert manipulation.roman_decode(text) == expected


def test_roman_decode_round_trip_covers_full_range():
    mismatches = [
        n for n in range(1, 4000)
        if manipulation.roman_decode(manipulation.roman_encode(n)) != n
    ]
    assert mismatches == []


@pytest.mark.parametrize('value', ['', '   ', None, 5])
def test_roman_decode_rejects_empty_or_non_string(value):
    with pytest.raises(ValueError):
        manipulation.roman_decode(value)


@pytest.mark.parametrize('text', ['Z', 'ABC', 'X I', 'IXQ'])
def test_roman_decode_rejects_invalid_tokens(text):
    with pytest.raises(ValueError):
        manipulation.roman_decode(text)


# ---------------------------------------------------------------------------
# roman private helpers
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('index, value, expected', [
    (0, 0, ''), (0, 1, 'I'), (0, 2, 'II'), (0, 3, 'III'), (0, 4, 'IV'),
    (0, 5, 'V'), (0, 6, 'VI'), (0, 7, 'VII'), (0, 8, 'VIII'), (0, 9, 'IX'),
    (1, 1, 'X'), (1, 2, 'XX'), (1, 3, 'XXX'), (1, 4, 'XL'), (1, 5, 'L'),
    (1, 6, 'LX'), (1, 7, 'LXX'), (1, 8, 'LXXX'), (1, 9, 'XC'),
    (2, 1, 'C'), (2, 2, 'CC'), (2, 3, 'CCC'), (2, 4, 'CD'), (2, 5, 'D'),
    (2, 6, 'DC'), (2, 7, 'DCC'), (2, 8, 'DCCC'), (2, 9, 'CM'),
    (3, 0, ''), (3, 1, 'M'), (3, 2, 'MM'), (3, 3, 'MMM'),
])
def test_roman_encode_digit_maps_digit_to_sign_sequence(index, value, expected):
    assert _encode_digit(index, value) == expected


def test_roman_encode_digit_thousands_nine_overflows_mapping():
    # there is no mapping level above thousands
    with pytest.raises(IndexError):
        _encode_digit(3, 9)


@pytest.mark.parametrize('sign, expected', [
    ('I', 0), ('V', 0), ('X', 1), ('L', 1), ('C', 2), ('D', 2), ('M', 3),
])
def test_roman_index_for_sign_maps_sign_to_level(sign, expected):
    assert _index_for_sign(sign) == expected


def test_roman_index_for_sign_rejects_unknown_token():
    with pytest.raises(ValueError, match='Invalid token found'):
        _index_for_sign('Q')

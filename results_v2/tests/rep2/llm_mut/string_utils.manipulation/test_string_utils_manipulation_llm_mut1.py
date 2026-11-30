"""Mutation-killing tests for string_utils.manipulation.

Each test asserts an exact message, default, or behaviour that the surviving
mutants change. Expectations match the original implementation.
"""

import base64
import zlib

import pytest

import string_utils.manipulation as manipulation
from string_utils.manipulation import (
    compress,
    decompress,
    prettify,
    roman_decode,
    roman_encode,
    slugify,
)


class _FakeMatch:
    """Minimal stand-in for re.Match exposing only the supplied groups."""

    def __init__(self, groups):
        self._groups = groups
        self.requested = []

    def group(self, index=0):
        self.requested.append(index)
        return self._groups[index]


def _message(exc_info):
    return str(exc_info.value)


def _expected_compressed(text, encoding='utf-8', level=9):
    raw = zlib.compress(text.encode(encoding), level)
    return base64.urlsafe_b64encode(raw).decode(encoding)


def _compressor():
    return getattr(manipulation, '__StringCompressor')


def _formatter(text='unused'):
    return getattr(manipulation, '__StringFormatter')(text)


# ---------------------------------------------------------------------------
# Exact error messages for roman numerals
# ---------------------------------------------------------------------------

def test_roman_encode_invalid_input_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        roman_encode('abc')
    assert _message(exc_info) == 'Invalid input, only strings or integers are allowed'


def test_roman_encode_out_of_range_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        roman_encode(0)
    assert _message(exc_info) == 'Input must be >= 1 and <= 3999'


def test_roman_decode_invalid_token_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        roman_decode('ABC')
    assert _message(exc_info) == 'Invalid token found: "B"'


def test_roman_decode_empty_input_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        roman_decode('')
    assert _message(exc_info) == 'Input must be a non empty string'


# ---------------------------------------------------------------------------
# Exact error messages for compression helpers
# ---------------------------------------------------------------------------

def test_compress_empty_input_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        compress('')
    assert _message(exc_info) == 'Input string cannot be empty'


def test_decompress_empty_input_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        decompress('')
    assert _message(exc_info) == 'Input string cannot be empty'


def test_compress_invalid_encoding_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        compress('abc', encoding=None)
    assert _message(exc_info) == 'Invalid encoding'


def test_decompress_invalid_encoding_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        decompress('x', encoding=None)
    assert _message(exc_info) == 'Invalid encoding'


def test_compress_invalid_level_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        compress('abc', compression_level=10)
    assert _message(exc_info) == 'Invalid compression_level: it must be an "int" between 0 and 9'


# ---------------------------------------------------------------------------
# Private __StringCompressor default arguments
# ---------------------------------------------------------------------------

def test_string_compressor_compress_default_encoding_is_utf8():
    text = 'h\u00e9llo'
    assert _compressor().compress(text) == _expected_compressed(text, 'utf-8', 9)


def test_string_compressor_compress_default_level_is_nine():
    # a default level of 10 would be rejected by validation, so this must succeed
    assert _compressor().compress('abc') == _expected_compressed('abc', 'utf-8', 9)


def test_string_compressor_decompress_default_encoding_is_utf8():
    text = 'h\u00e9llo'
    assert _compressor().decompress(_expected_compressed(text)) == text


# ---------------------------------------------------------------------------
# __remove_duplicates keeps the first character of the matched group
# ---------------------------------------------------------------------------

def test_remove_duplicates_returns_first_char_of_group():
    callback = getattr(_formatter(), '_StringFormatter__remove_duplicates')
    match = _FakeMatch({1: 'ab'})
    assert callback(match) == 'a'
    assert match.requested == [1]


def test_remove_duplicates_repeated_punctuation_collapses_to_single_char():
    callback = getattr(_formatter(), '_StringFormatter__remove_duplicates')
    assert callback(_FakeMatch({1: '!!!'})) == '!'


# ---------------------------------------------------------------------------
# Placeholder key format
# ---------------------------------------------------------------------------

def test_placeholder_key_is_dollar_wrapped_32_hex_chars():
    key = getattr(_formatter().__class__, '_StringFormatter__placeholder_key')()
    assert len(key) == 34
    assert key[0] == '$'
    assert key[-1] == '$'
    assert set(key[1:-1]) <= set('0123456789abcdef')


def test_placeholder_keys_are_unique_per_call():
    make_key = getattr(_formatter().__class__, '_StringFormatter__placeholder_key')
    assert make_key() != make_key()


# ---------------------------------------------------------------------------
# Repeated values are fully restored by prettify
# ---------------------------------------------------------------------------

def test_prettify_restores_each_occurrence_of_repeated_email():
    text = 'contact john.doe@example.com or john.doe@example.com'
    result = prettify(text)
    assert result == 'Contact john.doe@example.com or john.doe@example.com'
    assert '$' not in result


# ---------------------------------------------------------------------------
# slugify collapses runs of an alphanumeric separator
# ---------------------------------------------------------------------------

def test_slugify_collapses_run_of_alphanumeric_separator():
    # 'ax y' becomes 'axxy' after joining; the run 'xx' must collapse to one 'x'
    assert slugify('ax y', separator='x') == 'axy'

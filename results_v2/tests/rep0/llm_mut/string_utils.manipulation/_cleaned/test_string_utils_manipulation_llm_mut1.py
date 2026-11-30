"""
Tests that kill the surviving mutants reported for string_utils.manipulation.

Mutants intentionally NOT covered by this file (behaviour identical to the original):
  - mutant 91 (line 161): dropping @staticmethod from
    __StringCompressor.__require_valid_input_and_encoding. Under Python 3,
    accessing a plain function through the class returns the plain function, so
    `cls.__require_valid_input_and_encoding(a, b)` behaves the same.
  - mutant 172 (line 275): changing the restore-loop count from 1 to 2. Each
    placeholder key occurs exactly once in the string at that point, so
    replacing up to 2 occurrences is the same as replacing 1.
  - mutants 146 and 149 (line 248): changing the placeholder key prefix or
    suffix. The key is restored exactly either way, and the altered characters
    (uppercase 'XX') do not interact with the prettify rules that match
    lowercase letters or punctuation. I did not find a deterministic input that
    distinguishes them without knowing the exact PRETTIFY_RE patterns, so they
    are left unkilled rather than guessed at.
"""

import base64
import re
import zlib

import pytest

import string_utils.manipulation
from string_utils.manipulation import (
    compress,
    decompress,
    prettify,
    roman_decode,
    roman_encode,
    slugify,
)


def _private_class(name):
    """Fetch a module-level private class such as __StringCompressor."""
    return getattr(string_utils.manipulation, name)


def _raised_message(func, *args, exc=ValueError, **kwargs):
    """Call func, assert the expected exception is raised, and return its exact message."""
    with pytest.raises(exc) as info:
        func(*args, **kwargs)
    return str(info.value)


def _expected_payload(text, encoding='utf-8', level=9):
    """Independent reference implementation of the compress pipeline."""
    return base64.urlsafe_b64encode(zlib.compress(text.encode(encoding), level)).decode(encoding)


# ------------------------------------------------ exact error messages (exact str equality)

def test_roman_encode_non_integer_message_is_exact():
    assert _raised_message(roman_encode, 'abc') == 'Invalid input, only strings or integers are allowed'


def test_roman_encode_upper_bound_message_is_exact():
    assert _raised_message(roman_encode, 4000) == 'Input must be >= 1 and <= 3999'


def test_roman_encode_zero_message_is_exact():
    assert _raised_message(roman_encode, 0) == 'Input must be >= 1 and <= 3999'


def test_roman_decode_invalid_token_message_is_exact():
    assert _raised_message(roman_decode, 'ABC') == 'Invalid token found: "B"'


def test_roman_decode_empty_message_is_exact():
    assert _raised_message(roman_decode, '') == 'Input must be a non empty string'


def test_compress_empty_message_is_exact():
    assert _raised_message(compress, '') == 'Input string cannot be empty'


def test_compress_invalid_encoding_message_is_exact():
    assert _raised_message(compress, 'x', encoding=None) == 'Invalid encoding'


def test_compress_invalid_compression_level_message_is_exact():
    assert _raised_message(compress, 'x', compression_level=10) == (
        'Invalid compression_level: it must be an "int" between 0 and 9'
    )


# ----------------------------------- defaults of the private __StringCompressor methods

def test_compressor_compress_default_encoding_is_utf8():
    compressor = _private_class('__StringCompressor')
    text = 'caf\u00e9'
    assert compressor.compress(text) == _expected_payload(text, 'utf-8', 9)


def test_compressor_compress_default_compression_level_is_nine():
    compressor = _private_class('__StringCompressor')
    assert compressor.compress('abc') == _expected_payload('abc', 'utf-8', 9)


def test_compressor_decompress_default_encoding_is_utf8():
    compressor = _private_class('__StringCompressor')
    payload = _expected_payload('caf\u00e9', 'utf-8', 9)
    assert compressor.decompress(payload) == 'caf\u00e9'


# ------------------------------------------- private __StringFormatter.__remove_duplicates

def test_formatter_remove_duplicates_returns_first_char_of_group():
    formatter = _private_class('__StringFormatter')('text')
    method = getattr(formatter, '_StringFormatter__remove_duplicates')
    match = re.search(r'(.+)', 'ab')
    assert method(match) == 'a'


def test_formatter_remove_duplicates_first_char_of_longer_run():
    formatter = _private_class('__StringFormatter')('text')
    method = getattr(formatter, '_StringFormatter__remove_duplicates')
    match = re.search(r'(.+)', ',;')
    assert method(match) == ','


# ------------------------------------------ prettify restoring a placeholder used twice

def test_prettify_restores_url_repeated_twice_in_both_positions():
    source = 'see https://example.com/path and https://example.com/path'
    assert prettify(source) == 'See https://example.com/path and https://example.com/path'


# ------------------------------------------------------ slugify separator de-duplication

def test_slugify_collapses_repeated_alphanumeric_separator():
    # the separator '1' is a digit, so it survives the non-alnum cleanup and
    # consecutive copies must be merged back into a single '1'
    assert slugify('a 1 b', separator='1') == 'a1b'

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


# Private classes are module-level names, so they are not name-mangled and can be
# fetched by their literal names. Their methods are reached through the normal class
# attribute, or through "_ClassName__method" for double-underscore methods.
_StringCompressor = getattr(string_utils.manipulation, '__StringCompressor')
_StringFormatter = getattr(string_utils.manipulation, '__StringFormatter')


def _expected_compress(text, encoding='utf-8', level=9):
    raw = zlib.compress(text.encode(encoding), level)
    return base64.urlsafe_b64encode(raw).decode(encoding)


# ---------------------------------------------------------------------------
# exact error messages (str() equality, so decorated messages are rejected)
# ---------------------------------------------------------------------------

def test_roman_encode_non_integer_exact_message():
    with pytest.raises(ValueError) as exc_info:
        roman_encode('abc')
    assert str(exc_info.value) == 'Invalid input, only strings or integers are allowed'


def test_roman_encode_out_of_range_exact_message():
    with pytest.raises(ValueError) as exc_info:
        roman_encode(0)
    assert str(exc_info.value) == 'Input must be >= 1 and <= 3999'


def test_roman_decode_invalid_token_exact_message():
    with pytest.raises(ValueError) as exc_info:
        roman_decode('ABC')
    assert str(exc_info.value) == 'Invalid token found: "B"'


def test_roman_decode_empty_input_exact_message():
    with pytest.raises(ValueError) as exc_info:
        roman_decode('')
    assert str(exc_info.value) == 'Input must be a non empty string'


def test_compress_empty_input_exact_message():
    with pytest.raises(ValueError) as exc_info:
        compress('')
    assert str(exc_info.value) == 'Input string cannot be empty'


def test_decompress_empty_input_exact_message():
    with pytest.raises(ValueError) as exc_info:
        decompress('')
    assert str(exc_info.value) == 'Input string cannot be empty'


def test_compress_none_encoding_exact_message():
    with pytest.raises(ValueError) as exc_info:
        compress('abc', encoding=None)
    assert str(exc_info.value) == 'Invalid encoding'


def test_compress_invalid_level_exact_message():
    with pytest.raises(ValueError) as exc_info:
        compress('abc', compression_level=10)
    assert str(exc_info.value) == 'Invalid compression_level: it must be an "int" between 0 and 9'


# ---------------------------------------------------------------------------
# private compressor defaults (public API always passes these explicitly)
# ---------------------------------------------------------------------------

def test_string_compressor_compress_default_encoding_is_utf8():
    text = 'h\u00e9llo'
    assert _StringCompressor.compress(text) == _expected_compress(text, encoding='utf-8')


def test_string_compressor_compress_default_level_is_nine():
    assert _StringCompressor.compress('abc') == _expected_compress('abc', level=9)


def test_string_compressor_decompress_default_encoding_is_utf8():
    text = 'h\u00e9llo'
    packed = compress(text)
    assert _StringCompressor.decompress(packed) == text


# ---------------------------------------------------------------------------
# private formatter helper
# ---------------------------------------------------------------------------

def test_formatter_remove_duplicates_returns_first_char_of_group():
    formatter = _StringFormatter('unused')
    match = re.compile(r'(\S+)').match('xyz')
    assert formatter._StringFormatter__remove_duplicates(match) == 'x'


# ---------------------------------------------------------------------------
# prettify: placeholder handling for URLs and repeated emails
# ---------------------------------------------------------------------------

def test_prettify_preserves_url_verbatim():
    assert prettify('visit https://example.com today') == 'Visit https://example.com today'


def test_prettify_restores_every_occurrence_of_repeated_email():
    text = 'john@example.com met john@example.com'
    assert prettify(text) == 'john@example.com met john@example.com'


# ---------------------------------------------------------------------------
# slugify: duplicate-separator normalisation with an alphanumeric separator
# ---------------------------------------------------------------------------

def test_slugify_collapses_repeated_alphanumeric_separator():
    assert slugify('axxb', separator='x') == 'axb'

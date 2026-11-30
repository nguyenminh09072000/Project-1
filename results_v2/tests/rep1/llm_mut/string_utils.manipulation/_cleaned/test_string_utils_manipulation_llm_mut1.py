import inspect
import re

import pytest

import string_utils.manipulation as manipulation
from string_utils.manipulation import compress, decompress, prettify, roman_decode, roman_encode, slugify


class _StubMatch:
    """Minimal stand-in for re.Match exposing only group(1)."""

    def __init__(self, captured):
        self._captured = captured

    def group(self, index=0):
        assert index == 1, 'helper must only read group(1)'
        return self._captured


def _formatter():
    return getattr(manipulation, '__StringFormatter')('placeholder text')


def _compressor_cls():
    return getattr(manipulation, '__StringCompressor')


def _message(exc_info):
    return str(exc_info.value)


# ---------------------------------------------------------------- exact error messages

def test_roman_encode_non_integer_text_error_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        roman_encode('abc')
    assert _message(exc_info) == 'Invalid input, only strings or integers are allowed'


def test_roman_encode_out_of_range_error_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        roman_encode(4000)
    assert _message(exc_info) == 'Input must be >= 1 and <= 3999'


def test_roman_decode_invalid_token_error_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        roman_decode('ABC')
    assert _message(exc_info) == 'Invalid token found: "B"'


def test_roman_decode_empty_input_error_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        roman_decode('')
    assert _message(exc_info) == 'Input must be a non empty string'


def test_compress_empty_input_error_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        compress('')
    assert _message(exc_info) == 'Input string cannot be empty'


def test_compress_invalid_encoding_error_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        compress('abc', encoding=None)
    assert _message(exc_info) == 'Invalid encoding'


def test_compress_invalid_level_error_message_is_exact():
    with pytest.raises(ValueError) as exc_info:
        compress('abc', compression_level=10)
    assert _message(exc_info) == 'Invalid compression_level: it must be an "int" between 0 and 9'


# ---------------------------------------------------------------- default argument values

def test_compress_public_signature_defaults():
    params = inspect.signature(compress).parameters
    assert params['encoding'].default == 'utf-8'
    assert params['compression_level'].default == 9


def test_decompress_public_signature_defaults():
    params = inspect.signature(decompress).parameters
    assert params['encoding'].default == 'utf-8'


def test_string_compressor_compress_default_encoding_is_utf8():
    params = inspect.signature(_compressor_cls().compress).parameters
    assert params['encoding'].default == 'utf-8'


def test_string_compressor_compress_default_level_is_nine():
    params = inspect.signature(_compressor_cls().compress).parameters
    assert params['compression_level'].default == 9


def test_string_compressor_decompress_default_encoding_is_utf8():
    params = inspect.signature(_compressor_cls().decompress).parameters
    assert params['encoding'].default == 'utf-8'


def test_string_compressor_compress_without_optional_args_uses_level_nine():
    expected = compress('abc', 'utf-8', 9)
    assert _compressor_cls().compress('abc') == expected


def test_string_compressor_compress_without_encoding_handles_non_ascii_utf8():
    text = '\u00e9t\u00e9'
    result = _compressor_cls().compress(text)
    assert decompress(result, 'utf-8') == text


def test_string_compressor_decompress_without_encoding_restores_non_ascii_utf8():
    text = '\u00e9t\u00e9'
    payload = compress(text, 'utf-8', 9)
    assert _compressor_cls().decompress(payload) == text


# ---------------------------------------------------------------- __remove_duplicates (direct)

def test_remove_duplicates_returns_first_char_of_capture():
    helper = getattr(_formatter(), '_StringFormatter__remove_duplicates')
    assert helper(_StubMatch('.x')) == '.'


def test_remove_duplicates_returns_first_char_of_repeated_run():
    helper = getattr(_formatter(), '_StringFormatter__remove_duplicates')
    assert helper(_StubMatch('!!')) == '!'


# ---------------------------------------------------------------- placeholder key format

def test_placeholder_key_matches_dollar_uuid_dollar_format():
    key = getattr(_formatter().__class__, '_StringFormatter__placeholder_key')()
    assert re.fullmatch(r'\$[0-9a-f]{32}\$', key) is not None


def test_placeholder_keys_are_unique_across_calls():
    cls = _formatter().__class__
    make_key = getattr(cls, '_StringFormatter__placeholder_key')
    assert make_key() != make_key()


# ---------------------------------------------------------------- placeholder handling in prettify

def test_prettify_duplicate_emails_are_both_restored():
    text = 'mail user@example.com or user@example.com'
    assert prettify(text) == 'Mail user@example.com or user@example.com'


def test_prettify_url_is_protected_when_url_regex_has_empty_second_group(monkeypatch):
    url_pattern = re.compile(r'(https?://\S+)()')
    monkeypatch.setattr(manipulation, 'URLS_RE', url_pattern)
    assert prettify('visit http://example.com now') == 'Visit http://example.com now'


# ---------------------------------------------------------------- slugify separator normalisation

def test_slugify_normalises_runs_of_separator_letter():
    # 'ee ab' -> 'ee' + 'e' + 'ab' = 'eeeab'; the run of 'e' must collapse to a single 'e'
    assert slugify('ee ab', 'e') == 'eab'


# ---------------------------------------------------------------- equivalent mutants (not tested)
# Mutant on line 91 (removing @staticmethod from __require_valid_input_and_encoding):
#   the helper is called as cls.__require...(input, encoding) through the class object, where a
#   plain function needs no binding, so behaviour is identical.
# Mutant on line 172 (restoration replace count 1 -> 2):
#   each placeholder is inserted exactly once, so a count of 2 never changes which occurrences
#   are restored, and placeholder keys cannot appear twice in the text.

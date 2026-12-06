import re
import uuid

import pytest

import string_utils.validation as validation
from string_utils.errors import InvalidInputError


# ---------------------------------------------------------------------------
# __all__ / exports
# ---------------------------------------------------------------------------

EXPECTED_EXPORTS = {
    'is_string', 'is_full_string', 'is_number', 'is_integer', 'is_decimal',
    'is_url', 'is_email', 'is_credit_card', 'is_camel_case', 'is_snake_case',
    'is_json', 'is_uuid', 'is_ip_v4', 'is_ip_v6', 'is_ip', 'is_isbn_10',
    'is_isbn_13', 'is_isbn', 'is_palindrome', 'is_pangram', 'is_isogram',
    'is_slug', 'contains_html', 'words_count',
}


def test_all_lists_exactly_the_public_api():
    assert set(validation.__all__) == EXPECTED_EXPORTS
    assert len(validation.__all__) == 24


@pytest.mark.parametrize('name', sorted(EXPECTED_EXPORTS))
def test_all_exports_are_callable(name):
    assert callable(getattr(validation, name))


# ---------------------------------------------------------------------------
# is_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['foo', '', ' ', 'üñí'])
def test_is_string_true_for_str(value):
    assert validation.is_string(value) is True


@pytest.mark.parametrize('value', [b'foo', None, 1, 1.0, ['a'], ('a',), {'a': 1}])
def test_is_string_false_for_non_str(value):
    assert validation.is_string(value) is False


# ---------------------------------------------------------------------------
# is_full_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['hello', 'a', ' a ', '0'])
def test_is_full_string_true(value):
    assert validation.is_full_string(value) is True


@pytest.mark.parametrize('value', ['', ' ', '\t\n ', None, 0, b'foo', ['a']])
def test_is_full_string_false(value):
    assert validation.is_full_string(value) is False


# ---------------------------------------------------------------------------
# is_number / is_integer / is_decimal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '+1', '1e3', '-3.3'])
def test_is_number_true(value):
    assert validation.is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', '', 'abc', '1.2.3', '1e'])
def test_is_number_false(value):
    assert validation.is_number(value) is False


@pytest.mark.parametrize('value', [None, 42, 4.2, b'42'])
def test_is_number_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.is_number(value)


@pytest.mark.parametrize('value', ['42', '-7', '+1', '1e3'])
def test_is_integer_true(value):
    assert validation.is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '1.5', 'abc', '', '1.2.3'])
def test_is_integer_false(value):
    assert validation.is_integer(value) is False


def test_is_integer_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_integer(None)


@pytest.mark.parametrize('value', ['42.0', '-9.12', '19.99'])
def test_is_decimal_true(value):
    assert validation.is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', '1e3', 'abc', '', '1.2.3'])
def test_is_decimal_false(value):
    assert validation.is_decimal(value) is False


def test_is_decimal_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_decimal(None)


# ---------------------------------------------------------------------------
# is_url
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_true_without_scheme_restriction(value):
    assert validation.is_url(value) is True


@pytest.mark.parametrize('value', ['.mysite.com', '', '   ', None, 123])
def test_is_url_false_for_invalid(value):
    assert validation.is_url(value) is False


def test_is_url_allowed_schemes_matching_scheme_true():
    assert validation.is_url('http://www.mysite.com', ['http']) is True


def test_is_url_allowed_schemes_multiple_one_matches():
    assert validation.is_url('http://www.mysite.com', ['https', 'http']) is True


def test_is_url_allowed_schemes_no_match_false():
    assert validation.is_url('http://www.mysite.com', ['https']) is False


def test_is_url_allowed_schemes_empty_list_means_any_scheme():
    assert validation.is_url('http://www.mysite.com', []) is True


def test_is_url_invalid_url_with_allowed_schemes_false():
    assert validation.is_url('.mysite.com', ['http']) is False


# ---------------------------------------------------------------------------
# is_email
# ---------------------------------------------------------------------------
# NOTE: the pre-check in is_email is `if is_full_string(...) or ...`, so every
# non-empty string returns False before any real validation happens. These
# tests pin that current behaviour.

@pytest.mark.parametrize('value', ['', '   '])
def test_is_email_empty_or_blank_is_false(value):
    assert validation.is_email(value) is False


@pytest.mark.parametrize('value', ['my.email@the-provider.com', '@gmail.com', 'a@b.com'])
def test_is_email_non_empty_strings_currently_false(value):
    assert validation.is_email(value) is False


@pytest.mark.parametrize('value', [None, 123])
def test_is_email_non_string_raises_type_error(value):
    with pytest.raises(TypeError):
        validation.is_email(value)


@pytest.fixture
def bypass_precheck(monkeypatch):
    """Force the fast pre-check to pass so the real email logic is exercised."""
    monkeypatch.setattr(validation, 'is_full_string', lambda _value: False)


def test_is_email_core_logic_valid(bypass_precheck):
    assert validation.is_email('my.email@the-provider.com') is True


def test_is_email_core_logic_simple(bypass_precheck):
    assert validation.is_email('a@x.com') is True


def test_is_email_core_logic_leading_dot_rejected(bypass_precheck):
    assert validation.is_email('.a@x.com') is False


def test_is_email_core_logic_missing_domain(bypass_precheck):
    assert validation.is_email('a@') is False


def test_is_email_core_logic_head_too_long(bypass_precheck):
    assert validation.is_email('a' * 65 + '@x.com') is False


def test_is_email_core_logic_head_at_limit(bypass_precheck):
    assert validation.is_email('a' * 64 + '@x.com') is True


def test_is_email_core_logic_tail_too_long(bypass_precheck):
    assert validation.is_email('a@' + 'b' * 256) is False


def test_is_email_core_logic_head_ends_with_dot(bypass_precheck):
    assert validation.is_email('a.@x.com') is False


def test_is_email_core_logic_consecutive_dots_in_head(bypass_precheck):
    assert validation.is_email('a..b@x.com') is False


def test_is_email_core_logic_quoted_head_with_spaces(bypass_precheck):
    assert validation.is_email('"a b"@x.com') is True


def test_is_email_core_logic_quoted_escaped_space(bypass_precheck):
    assert validation.is_email('"a\\ b"@x.com') is True


class _EscapedAtStub:
    """Stub for ESCAPED_AT_SIGN that only 'matches' the marker string '  '."""

    def search(self, value):
        return object() if value == '  ' else None

    def sub(self, repl, value):
        return 'x'


def test_is_email_escaped_at_branch_recurses_and_returns_result(monkeypatch):
    monkeypatch.setattr(validation, 'ESCAPED_AT_SIGN', _EscapedAtStub())
    # '  ' has no '@' -> ValueError on unpack -> escaped-at search matches ->
    # sub returns 'x' -> is_email('x') is False (pre-check).
    assert validation.is_email('  ') is False


def test_is_email_value_error_without_escaped_at_is_false():
    # Real ESCAPED_AT_SIGN finds nothing in a blank string.
    assert validation.is_email('  ') is False


# ---------------------------------------------------------------------------
# is_credit_card
# ---------------------------------------------------------------------------

CARD_NUMBERS = {
    'VISA': '4111111111111111',
    'MASTERCARD': '5555555555554444',
    'AMERICAN_EXPRESS': '378282246310005',
    'DINERS_CLUB': '30569309025904',
    'DISCOVER': '6011111111111117',
    'JCB': '3530111333300000',
}


@pytest.mark.parametrize('card_type', sorted(CARD_NUMBERS))
def test_is_credit_card_matches_specific_type(card_type):
    assert validation.is_credit_card(CARD_NUMBERS[card_type], card_type) is True


@pytest.mark.parametrize('card_type', sorted(CARD_NUMBERS))
def test_is_credit_card_any_type_accepts_known_numbers(card_type):
    assert validation.is_credit_card(CARD_NUMBERS[card_type]) is True


def test_is_credit_card_wrong_type_is_false():
    assert validation.is_credit_card(CARD_NUMBERS['VISA'], 'MASTERCARD') is False


def test_is_credit_card_mastercard_is_not_visa():
    assert validation.is_credit_card(CARD_NUMBERS['MASTERCARD'], 'VISA') is False


def test_is_credit_card_empty_card_type_means_any():
    assert validation.is_credit_card(CARD_NUMBERS['VISA'], '') is True


def test_is_credit_card_unknown_card_type_raises_key_error():
    with pytest.raises(KeyError, match='Invalid card type'):
        validation.is_credit_card(CARD_NUMBERS['VISA'], 'NOPE')


def test_is_credit_card_lowercase_card_type_raises_key_error():
    with pytest.raises(KeyError):
        validation.is_credit_card(CARD_NUMBERS['VISA'], 'visa')


def test_is_credit_card_invalid_type_not_checked_for_blank_input():
    # Blank input short-circuits before the card type is validated.
    assert validation.is_credit_card('', 'BOGUS') is False
    assert validation.is_credit_card('   ', 'NOPE') is False


@pytest.mark.parametrize('value', ['', '   ', None, 4111111111111111, 'abc', '1234'])
def test_is_credit_card_invalid_input_is_false(value):
    assert validation.is_credit_card(value) is False


# ---------------------------------------------------------------------------
# is_camel_case
# ---------------------------------------------------------------------------
# NOTE: the body is `is_full_string(...) or regex.match(...)`, so any
# non-blank string returns True. Pinned as current behaviour.

@pytest.mark.parametrize('value', ['MyString', 'mystring', '123', 'a b'])
def test_is_camel_case_any_non_blank_string_is_true(value):
    assert validation.is_camel_case(value) is True


def test_is_camel_case_non_string_raises_type_error():
    with pytest.raises(TypeError):
        validation.is_camel_case(None)


# ---------------------------------------------------------------------------
# is_snake_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['foo_bar_baz', 'foo_bar'])
def test_is_snake_case_true_default_separator(value):
    assert validation.is_snake_case(value) is True


@pytest.mark.parametrize('value', ['foo', 'foo-bar-baz', 'foo bar'])
def test_is_snake_case_false_default_separator(value):
    assert validation.is_snake_case(value) is False


def test_is_snake_case_dash_separator_true():
    assert validation.is_snake_case('foo-bar-baz', '-') is True


def test_is_snake_case_dash_separator_rejects_underscore():
    assert validation.is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_true():
    assert validation.is_snake_case('foo.bar', '.') is True


def test_is_snake_case_custom_separator_false_without_separator():
    assert validation.is_snake_case('foo', '.') is False


def test_is_snake_case_custom_separator_rejects_space():
    assert validation.is_snake_case('foo bar', '.') is False


@pytest.mark.parametrize('value', ['', '   ', None, 123])
def test_is_snake_case_non_full_string_is_true(value):
    # Non-full strings skip the check and return True.
    assert validation.is_snake_case(value) is True


def test_is_snake_case_empty_separator_raises_re_error():
    # Empty separator produces an invalid regex template ('|+...').
    with pytest.raises(re.error):
        validation.is_snake_case('foo_bar', '')


def test_is_snake_case_empty_separator_skipped_for_blank_input():
    # The template is only compiled for full strings.
    assert validation.is_snake_case('', '') is True


# ---------------------------------------------------------------------------
# is_json
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '{"name": "Peter"}',
    '[1, 2, 3]',
    '[]',
    '{}',
    '  {"a": 1}  ',
    '{"a": [1, {"b": null}]}',
])
def test_is_json_true(value):
    assert validation.is_json(value) is True


@pytest.mark.parametrize('value', [
    '{nope}',
    '"string"',
    '123',
    'null',
    'true',
    '[1,]',
    '{"a": 1',
    '[',
    '{',
    '',
    '   ',
    None,
    123,
])
def test_is_json_false(value):
    assert validation.is_json(value) is False


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

UUID_STR = '6f8aa2f9-686c-4ac3-8766-5712354a04cf'
UUID_HEX = '6f8aa2f9686c4ac387665712354a04cf'


def test_is_uuid_hyphenated_true():
    assert validation.is_uuid(UUID_STR) is True


def test_is_uuid_hex_false_by_default():
    assert validation.is_uuid(UUID_HEX) is False


def test_is_uuid_hex_true_when_allowed():
    assert validation.is_uuid(UUID_HEX, allow_hex=True) is True


def test_is_uuid_hyphenated_true_when_hex_allowed():
    assert validation.is_uuid(UUID_STR, allow_hex=True) is True


def test_is_uuid_accepts_uuid_object():
    assert validation.is_uuid(uuid.UUID(UUID_STR)) is True


def test_is_uuid_hex_object_string_false_by_default():
    assert validation.is_uuid(uuid.UUID(UUID_STR).hex) is False


@pytest.mark.parametrize('value', [
    '6f8aa2f9-686c-4ac3-8766-5712354a04c',    # one char short
    '6f8aa2f9-686c-4ac3-8766-5712354a04cff',  # one char long
    '6f8aa2f9-686c-4ac3-8766-5712354a04cz',   # invalid char
    '',
    'nope',
])
def test_is_uuid_invalid_strings_false(value):
    assert validation.is_uuid(value) is False
    assert validation.is_uuid(value, allow_hex=True) is False


def test_is_uuid_none_is_false():
    # str(None) == 'None', which is not a UUID.
    assert validation.is_uuid(None) is False


# ---------------------------------------------------------------------------
# is_ip_v4
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255', '1.2.3.4'])
def test_is_ip_v4_true(value):
    assert validation.is_ip_v4(value) is True


@pytest.mark.parametrize('value', [
    'nope',
    '255.200.100.999',
    '256.0.0.0',
    '1.2.3.256',
    '1.2.3',
    '1.2.3.4.5',
    'a.b.c.d',
    '',
    '   ',
    None,
    12345,
])
def test_is_ip_v4_false(value):
    assert validation.is_ip_v4(value) is False


# ---------------------------------------------------------------------------
# is_ip_v6
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '2001:db8:85a3:0000:0000:8a2e:370:7334',
    '::1',
])
def test_is_ip_v6_true(value):
    assert validation.is_ip_v6(value) is True


@pytest.mark.parametrize('value', [
    '2001:db8:85a3:0000:0000:8a2e:370:?',
    '1.2.3.4',
    'nope',
    '',
    None,
])
def test_is_ip_v6_false(value):
    assert validation.is_ip_v6(value) is False


# ---------------------------------------------------------------------------
# is_ip
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '255.200.100.75',
    '2001:db8:85a3:0000:0000:8a2e:370:7334',
])
def test_is_ip_true_for_v4_or_v6(value):
    assert validation.is_ip(value) is True


@pytest.mark.parametrize('value', ['1.2.3', 'nope', '', None])
def test_is_ip_false(value):
    assert validation.is_ip(value) is False


# ---------------------------------------------------------------------------
# ISBN checker (private helper, exercised directly)
# ---------------------------------------------------------------------------

_ISBNChecker = getattr(validation, '__ISBNChecker')


def test_isbn_checker_normalize_strips_hyphens():
    checker = _ISBNChecker('978-0312498580')
    assert checker.input_string == '9780312498580'


def test_isbn_checker_no_normalize_keeps_hyphens():
    checker = _ISBNChecker('978-0312498580', normalize=False)
    assert checker.input_string == '978-0312498580'


def test_isbn_checker_non_string_raises():
    with pytest.raises(InvalidInputError):
        _ISBNChecker(9780312498580)


def test_isbn_checker_isbn13_on_wrong_length_is_false():
    assert _ISBNChecker('12345').is_isbn_13() is False


def test_isbn_checker_isbn10_on_wrong_length_is_false():
    assert _ISBNChecker('12345').is_isbn_10() is False


# ---------------------------------------------------------------------------
# is_isbn_10
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['1506715214', '150-6715214'])
def test_is_isbn_10_true(value):
    assert validation.is_isbn_10(value) is True


def test_is_isbn_10_hyphen_rejected_without_normalize():
    assert validation.is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_digits_only_true_without_normalize():
    assert validation.is_isbn_10('1506715214', normalize=False) is True


@pytest.mark.parametrize('value', [
    '1506715215',    # bad check digit
    '150671521',     # 9 digits
    '15067152145',   # 11 digits
    '150671521A',    # non-digit
    '080442957X',    # 'X' check digit is not supported by the implementation
    '',
    '-',
])
def test_is_isbn_10_false(value):
    assert validation.is_isbn_10(value) is False


def test_is_isbn_10_none_raises():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(None)


# ---------------------------------------------------------------------------
# is_isbn_13
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['9780312498580', '978-0312498580'])
def test_is_isbn_13_true(value):
    assert validation.is_isbn_13(value) is True


def test_is_isbn_13_hyphen_rejected_without_normalize():
    assert validation.is_isbn_13('978-0312498580', normalize=False) is False


@pytest.mark.parametrize('value', [
    '9780312498581',    # bad check digit
    '978031249858',     # 12 digits
    '97803124985801',   # 14 digits
    '97803124985A0',    # non-digit
    '1506715214',       # ISBN-10 length
    '',
])
def test_is_isbn_13_false(value):
    assert validation.is_isbn_13(value) is False


def test_is_isbn_13_none_raises():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_13(None)


# ---------------------------------------------------------------------------
# is_isbn
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '9780312498580',
    '978-0312498580',
    '1506715214',
    '150-6715214',
])
def test_is_isbn_true_for_either_format(value):
    assert validation.is_isbn(value) is True


def test_is_isbn_hyphen_rejected_without_normalize():
    assert validation.is_isbn('150-6715214', normalize=False) is False
    assert validation.is_isbn('978-0312498580', normalize=False) is False


def test_is_isbn_digits_only_true_without_normalize():
    assert validation.is_isbn('1506715214', normalize=False) is True
    assert validation.is_isbn('9780312498580', normalize=False) is True


@pytest.mark.parametrize('value', ['9780312498581', '1506715215', '', '-'])
def test_is_isbn_false(value):
    assert validation.is_isbn(value) is False


def test_is_isbn_none_raises():
    with pytest.raises(InvalidInputError):
        validation.is_isbn(None)


# ---------------------------------------------------------------------------
# is_palindrome
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['LOL', 'otto', 'a', 'aa', 'a b a'])
def test_is_palindrome_true(value):
    assert validation.is_palindrome(value) is True


@pytest.mark.parametrize('value', ['Lol', 'ROTFL', 'ab', 'a b'])
def test_is_palindrome_false_default(value):
    assert validation.is_palindrome(value) is False


def test_is_palindrome_ignore_case_true():
    assert validation.is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_ignore_case_still_false_for_non_palindrome():
    assert validation.is_palindrome('ROTFL', ignore_case=True) is False


def test_is_palindrome_spaces_matter_by_default():
    assert validation.is_palindrome('i topi non avevano nipoti') is False


def test_is_palindrome_ignore_spaces_true():
    assert validation.is_palindrome('i topi non avevano nipoti', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_and_case_together():
    assert validation.is_palindrome('Race car', ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_ignore_spaces_only_removes_spaces_not_letters():
    assert validation.is_palindrome('a b', ignore_spaces=True) is False


@pytest.mark.parametrize('value', ['', ' ', '   ', None, 123])
def test_is_palindrome_invalid_input_is_false(value):
    assert validation.is_palindrome(value) is False


def test_is_palindrome_blank_with_ignore_spaces_is_false():
    assert validation.is_palindrome(' ', ignore_spaces=True) is False


# ---------------------------------------------------------------------------
# is_pangram
# ---------------------------------------------------------------------------

def test_is_pangram_classic_sentence_true():
    assert validation.is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_all_lowercase_alphabet_true():
    assert validation.is_pangram('abcdefghijklmnopqrstuvwxyz') is True


def test_is_pangram_missing_letter_false():
    assert validation.is_pangram('abcdefghijklmnopqrstuvwxy') is False


def test_is_pangram_uppercase_only_false():
    # Check is case-sensitive: uppercase letters do not count.
    assert validation.is_pangram('ABCDEFGHIJKLMNOPQRSTUVWXYZ') is False


def test_is_pangram_hello_world_false():
    assert validation.is_pangram('hello world') is False


@pytest.mark.parametrize('value', ['', ' ', None, 123])
def test_is_pangram_invalid_input_false(value):
    assert validation.is_pangram(value) is False


# ---------------------------------------------------------------------------
# is_isogram
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['dermatoglyphics', 'a', 'abc', 'Aa'])
def test_is_isogram_true(value):
    assert validation.is_isogram(value) is True


@pytest.mark.parametrize('value', ['hello', 'aa', ''])
def test_is_isogram_false(value):
    assert validation.is_isogram(value) is False


@pytest.mark.parametrize('value', [None, '   ', 123])
def test_is_isogram_invalid_input_false(value):
    assert validation.is_isogram(value) is False


# ---------------------------------------------------------------------------
# is_slug
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['my-blog-post-title', 'a', '123', 'abc-123', 'a--b'])
def test_is_slug_true_default_separator(value):
    assert validation.is_slug(value) is True


@pytest.mark.parametrize('value', [
    'My blog post title',
    'my blog',
    'My-blog',
    'my-',
    '-a',
    'my_blog',
    '',
    '   ',
])
def test_is_slug_false_default_separator(value):
    assert validation.is_slug(value) is False


def test_is_slug_custom_separator_true():
    assert validation.is_slug('my_blog', '_') is True


def test_is_slug_custom_separator_rejects_default_hyphen():
    assert validation.is_slug('my-blog', '_') is False


def test_is_slug_none_is_false():
    assert validation.is_slug(None) is False


# ---------------------------------------------------------------------------
# contains_html
# ---------------------------------------------------------------------------
# NOTE: the body is `if is_string(x): raise InvalidInputError(x)`, which is
# inverted. Any str input raises; non-str input is passed to the regex, which
# raises TypeError. Pinned as current behaviour.

@pytest.mark.parametrize('value', [
    'my string is <strong>bold</strong>',
    'my string is not bold',
    '',
])
def test_contains_html_str_input_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        validation.contains_html(value)


@pytest.mark.parametrize('value', [None, 123, b'<b>x</b>'])
def test_contains_html_non_str_input_raises_type_error(value):
    with pytest.raises(TypeError):
        validation.contains_html(value)


# ---------------------------------------------------------------------------
# words_count
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value, expected', [
    ('hello world', 2),
    ('one,two,three.stop', 4),
    ('one two  three', 3),
    ('abc 123', 2),
    ('! @ # % ... []', 0),
    ('', 0),
    ('   ', 0),
])
def test_words_count_values(value, expected):
    assert validation.words_count(value) == expected


@pytest.mark.parametrize('value', [None, 123, b'hello world', ['hello']])
def test_words_count_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        validation.words_count(value)

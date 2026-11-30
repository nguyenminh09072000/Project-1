import uuid

import pytest

import string_utils.validation as validation
from string_utils.errors import InvalidInputError


# ---------------------------------------------------------------------------
# is_string
# ---------------------------------------------------------------------------

def test_is_string_returns_true_for_plain_str():
    assert validation.is_string('foo') is True


def test_is_string_returns_true_for_empty_str():
    assert validation.is_string('') is True


def test_is_string_returns_false_for_bytes():
    assert validation.is_string(b'foo') is False


@pytest.mark.parametrize('obj', [None, 42, 3.5, ['a'], {'a': 1}])
def test_is_string_returns_false_for_non_strings(obj):
    assert validation.is_string(obj) is False


# ---------------------------------------------------------------------------
# is_full_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['hello', '  hi  ', 'a', '0'])
def test_is_full_string_true_for_non_blank_strings(value):
    assert validation.is_full_string(value) is True


@pytest.mark.parametrize('value', ['', ' ', '\t\n ', '   '])
def test_is_full_string_false_for_empty_or_blank_strings(value):
    assert validation.is_full_string(value) is False


def test_is_full_string_false_for_none():
    assert validation.is_full_string(None) is False


def test_is_full_string_false_for_non_string_number():
    assert validation.is_full_string(42) is False


# ---------------------------------------------------------------------------
# is_number
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '+1', '1e3'])
def test_is_number_true_for_valid_numbers(value):
    assert validation.is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', 'abc', ''])
def test_is_number_false_for_invalid_numbers(value):
    assert validation.is_number(value) is False


# ---------------------------------------------------------------------------
# is_integer
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '-7', '0', '1e3'])
def test_is_integer_true_for_integers(value):
    assert validation.is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '3.14', 'abc', ''])
def test_is_integer_false_for_non_integers(value):
    assert validation.is_integer(value) is False


# ---------------------------------------------------------------------------
# is_decimal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42.0', '-9.12', '19.99'])
def test_is_decimal_true_for_decimals(value):
    assert validation.is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', '1e3', 'abc', ''])
def test_is_decimal_false_for_non_decimals(value):
    assert validation.is_decimal(value) is False


# ---------------------------------------------------------------------------
# is_url
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_true_for_valid_urls(value):
    assert validation.is_url(value) is True


@pytest.mark.parametrize('value', ['.mysite.com', '', ' ', None])
def test_is_url_false_for_invalid_or_empty_input(value):
    assert validation.is_url(value) is False


def test_is_url_respects_allowed_schemes_when_scheme_matches():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=['http']) is True


def test_is_url_rejects_scheme_not_in_allowed_schemes():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=['ftp']) is False


def test_is_url_empty_allowed_schemes_accepts_any_scheme():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=[]) is True


# ---------------------------------------------------------------------------
# is_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    'my.email@the-provider.com',
    'john@example.com',
    'a' * 64 + '@example.com',
])
def test_is_email_true_for_valid_addresses(value):
    assert validation.is_email(value) is True


@pytest.mark.parametrize('value', [
    '@gmail.com',
    '',
    ' ',
    '.leading@example.com',
    'a..b@example.com',
    'john.@example.com',
    'a' * 65 + '@example.com',
    'a@' + 'b' * 252 + '.com',
    'a' * 321,
    'a@b@c.com',
    'john..doe@example.com',
])
def test_is_email_false_for_invalid_addresses(value):
    assert validation.is_email(value) is False


def test_is_email_accepts_quoted_local_part_with_space():
    assert validation.is_email('"john doe"@example.com') is True


def test_is_email_accepts_quoted_local_part_with_at_sign():
    assert validation.is_email('"john@doe"@example.com') is True


# ---------------------------------------------------------------------------
# is_credit_card
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '4111111111111111',   # VISA
    '378282246310005',    # AMERICAN_EXPRESS
    '5555555555554444',   # MASTERCARD
])
def test_is_credit_card_true_for_known_card_numbers_any_type(value):
    assert validation.is_credit_card(value) is True


@pytest.mark.parametrize('value', ['abc', '1234', '', ' '])
def test_is_credit_card_false_for_invalid_numbers_any_type(value):
    assert validation.is_credit_card(value) is False


def test_is_credit_card_true_when_matching_requested_type():
    assert validation.is_credit_card('4111111111111111', 'VISA') is True


def test_is_credit_card_false_when_not_matching_requested_type():
    assert validation.is_credit_card('4111111111111111', 'AMERICAN_EXPRESS') is False


def test_is_credit_card_false_for_invalid_number_with_type():
    assert validation.is_credit_card('abc', 'VISA') is False


def test_is_credit_card_unknown_type_raises_key_error():
    with pytest.raises(KeyError, match='Invalid card type'):
        validation.is_credit_card('4111111111111111', 'NOT_A_CARD')


# ---------------------------------------------------------------------------
# is_camel_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['MyString', 'myString'])
def test_is_camel_case_true_for_camel_strings(value):
    assert validation.is_camel_case(value) is True


@pytest.mark.parametrize('value', ['mystring', 'MYSTRING', 'My String', '1MyString', ''])
def test_is_camel_case_false_for_non_camel_strings(value):
    assert validation.is_camel_case(value) is False


# ---------------------------------------------------------------------------
# is_snake_case
# ---------------------------------------------------------------------------

def test_is_snake_case_true_with_default_underscore_separator():
    assert validation.is_snake_case('foo_bar_baz') is True


@pytest.mark.parametrize('value', ['foo', 'foo-bar', ''])
def test_is_snake_case_false_with_default_separator(value):
    assert validation.is_snake_case(value) is False


def test_is_snake_case_true_with_dash_separator():
    assert validation.is_snake_case('foo-bar', separator='-') is True


def test_is_snake_case_false_when_wrong_separator_used():
    assert validation.is_snake_case('foo_bar', separator='-') is False


def test_is_snake_case_true_with_custom_separator():
    assert validation.is_snake_case('foo.bar', separator='.') is True


def test_is_snake_case_false_custom_separator_missing():
    assert validation.is_snake_case('foo_bar', separator='.') is False


# ---------------------------------------------------------------------------
# is_json
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '{"name": "Peter"}',
    '[1, 2, 3]',
    '{}',
    '[]',
])
def test_is_json_true_for_object_or_array_json(value):
    assert validation.is_json(value) is True


@pytest.mark.parametrize('value', [
    '{nope}',
    '42',
    '"text"',
    '{"a": 1',
    '',
])
def test_is_json_false_for_invalid_or_non_container_json(value):
    assert validation.is_json(value) is False


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

UUID_TEXT = '6f8aa2f9-686c-4ac3-8766-5712354a04cf'


def test_is_uuid_true_for_hyphenated_uuid_string():
    assert validation.is_uuid(UUID_TEXT) is True


def test_is_uuid_true_for_uuid_object():
    assert validation.is_uuid(uuid.UUID(UUID_TEXT)) is True


def test_is_uuid_false_for_hex_without_allow_hex():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_true_for_hex_when_allow_hex():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


@pytest.mark.parametrize('value', ['not-a-uuid', '', None])
def test_is_uuid_false_for_invalid_input(value):
    assert validation.is_uuid(value) is False


# ---------------------------------------------------------------------------
# is_ip_v4
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255'])
def test_is_ip_v4_true_for_valid_addresses(value):
    assert validation.is_ip_v4(value) is True


@pytest.mark.parametrize('value', [
    'nope',
    '255.200.100.999',
    '256.0.0.1',
    '1.2.3',
    '1.2.3.4.5',
    '',
])
def test_is_ip_v4_false_for_invalid_addresses(value):
    assert validation.is_ip_v4(value) is False


# ---------------------------------------------------------------------------
# is_ip_v6
# ---------------------------------------------------------------------------

IPV6_VALID = '2001:db8:85a3:0000:0000:8a2e:370:7334'


def test_is_ip_v6_true_for_valid_address():
    assert validation.is_ip_v6(IPV6_VALID) is True


def test_is_ip_v6_false_for_address_with_invalid_character():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


@pytest.mark.parametrize('value', ['nope', ''])
def test_is_ip_v6_false_for_non_ip_strings(value):
    assert validation.is_ip_v6(value) is False


# ---------------------------------------------------------------------------
# is_ip
# ---------------------------------------------------------------------------

def test_is_ip_true_for_ipv4():
    assert validation.is_ip('255.200.100.75') is True


def test_is_ip_true_for_ipv6():
    assert validation.is_ip(IPV6_VALID) is True


@pytest.mark.parametrize('value', ['1.2.3', 'nope', ''])
def test_is_ip_false_for_non_ip(value):
    assert validation.is_ip(value) is False


# ---------------------------------------------------------------------------
# is_palindrome
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['LOL', 'otto', 'a'])
def test_is_palindrome_true_for_palindromes(value):
    assert validation.is_palindrome(value) is True


@pytest.mark.parametrize('value', ['Lol', 'ROTFL', 'ab', 'Racecar'])
def test_is_palindrome_false_for_non_palindromes_case_sensitive(value):
    assert validation.is_palindrome(value) is False


def test_is_palindrome_ignore_case_makes_mixed_case_palindrome():
    assert validation.is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_ignore_case_racecar():
    assert validation.is_palindrome('Racecar', ignore_case=True) is True


def test_is_palindrome_spaces_matter_by_default():
    assert validation.is_palindrome('i topi non avevano nipoti') is False


def test_is_palindrome_ignore_spaces_accepts_phrase():
    assert validation.is_palindrome('i topi non avevano nipoti', ignore_spaces=True) is True


@pytest.mark.parametrize('value', ['', ' ', '   '])
def test_is_palindrome_false_for_empty_or_blank(value):
    assert validation.is_palindrome(value) is False


# ---------------------------------------------------------------------------
# is_pangram
# ---------------------------------------------------------------------------

def test_is_pangram_true_for_classic_pangram():
    assert validation.is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_false_for_missing_letter():
    assert validation.is_pangram('the quick brown fox jumps over the lazy do') is False


@pytest.mark.parametrize('value', ['hello world', '', ' '])
def test_is_pangram_false_for_non_pangrams(value):
    assert validation.is_pangram(value) is False


# ---------------------------------------------------------------------------
# is_isogram
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['dermatoglyphics', 'abc', 'a'])
def test_is_isogram_true_for_isograms(value):
    assert validation.is_isogram(value) is True


@pytest.mark.parametrize('value', ['hello', 'aa', ''])
def test_is_isogram_false_for_non_isograms_or_empty(value):
    assert validation.is_isogram(value) is False


# ---------------------------------------------------------------------------
# is_slug
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['my-blog-post-title', 'my-blog', 'a'])
def test_is_slug_true_for_slugs(value):
    assert validation.is_slug(value) is True


@pytest.mark.parametrize('value', ['My blog post title', 'my_blog', 'my-blog-', 'Abc', 'my blog', ''])
def test_is_slug_false_for_non_slugs(value):
    assert validation.is_slug(value) is False


def test_is_slug_true_with_custom_separator():
    assert validation.is_slug('my_blog_post', separator='_') is True


# ---------------------------------------------------------------------------
# contains_html
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    'my string is <strong>bold</strong>',
    '<script>alert(1)</script>',
    'line<br/>break',
])
def test_contains_html_true_when_tags_present(value):
    assert validation.contains_html(value) is True


@pytest.mark.parametrize('value', ['my string is not bold', ''])
def test_contains_html_false_when_no_tags(value):
    assert validation.contains_html(value) is False


@pytest.mark.parametrize('value', [None, 42])
def test_contains_html_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.contains_html(value)


# ---------------------------------------------------------------------------
# words_count
# ---------------------------------------------------------------------------

def test_words_count_simple_sentence():
    assert validation.words_count('hello world') == 2


def test_words_count_punctuation_separates_words():
    assert validation.words_count('one,two,three.stop') == 4


def test_words_count_only_symbols_is_zero():
    assert validation.words_count('! @ # % ... []') == 0


def test_words_count_empty_string_is_zero():
    assert validation.words_count('') == 0


def test_words_count_multiple_spaces_between_words():
    assert validation.words_count('hello   world') == 2


def test_words_count_counts_alphanumeric_tokens():
    assert validation.words_count('abc123 def') == 2


@pytest.mark.parametrize('value', [None, 42])
def test_words_count_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.words_count(value)


# ---------------------------------------------------------------------------
# __ISBNChecker (private helper, accessed without name mangling)
# ---------------------------------------------------------------------------

def _isbn_checker_cls():
    return getattr(validation, '__ISBNChecker')


def test_isbn_checker_normalize_removes_hyphens():
    checker = _isbn_checker_cls()('978-0312498580')
    assert checker.input_string == '9780312498580'


def test_isbn_checker_no_normalize_keeps_hyphens():
    checker = _isbn_checker_cls()('978-0312498580', normalize=False)
    assert checker.input_string == '978-0312498580'


def test_isbn_checker_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        _isbn_checker_cls()(None)


def test_isbn_checker_is_isbn_13_true_for_valid_13():
    checker = _isbn_checker_cls()('9780312498580')
    assert checker.is_isbn_13() is True


def test_isbn_checker_is_isbn_13_false_for_wrong_length():
    checker = _isbn_checker_cls()('1506715214')
    assert checker.is_isbn_13() is False


def test_isbn_checker_is_isbn_13_false_for_bad_checksum():
    checker = _isbn_checker_cls()('9780312498581')
    assert checker.is_isbn_13() is False


def test_isbn_checker_is_isbn_13_false_for_non_digits():
    checker = _isbn_checker_cls()('978031249858X')
    assert checker.is_isbn_13() is False


def test_isbn_checker_is_isbn_10_true_for_valid_10():
    checker = _isbn_checker_cls()('1506715214')
    assert checker.is_isbn_10() is True


def test_isbn_checker_is_isbn_10_false_for_wrong_length():
    checker = _isbn_checker_cls()('9780312498580')
    assert checker.is_isbn_10() is False


def test_isbn_checker_is_isbn_10_false_for_bad_checksum():
    checker = _isbn_checker_cls()('1506715215')
    assert checker.is_isbn_10() is False


def test_isbn_checker_is_isbn_10_false_for_non_digits():
    checker = _isbn_checker_cls()('abcdefghij')
    assert checker.is_isbn_10() is False


# ---------------------------------------------------------------------------
# is_isbn_10
# ---------------------------------------------------------------------------

def test_is_isbn_10_true_for_valid_isbn():
    assert validation.is_isbn_10('1506715214') is True


def test_is_isbn_10_true_with_hyphens_when_normalized():
    assert validation.is_isbn_10('150-6715214') is True


def test_is_isbn_10_false_with_hyphens_when_not_normalized():
    assert validation.is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_true_digits_only_when_not_normalized():
    assert validation.is_isbn_10('1506715214', normalize=False) is True


def test_is_isbn_10_false_for_bad_checksum():
    assert validation.is_isbn_10('1506715215') is False


def test_is_isbn_10_false_for_too_short():
    assert validation.is_isbn_10('150671521') is False


def test_is_isbn_10_false_for_empty_string():
    assert validation.is_isbn_10('') is False


def test_is_isbn_10_accepts_x_check_digit():
    assert validation.is_isbn_10('080442957X') is True


def test_is_isbn_10_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(1506715214)


# ---------------------------------------------------------------------------
# is_isbn_13
# ---------------------------------------------------------------------------

def test_is_isbn_13_true_for_valid_isbn():
    assert validation.is_isbn_13('9780312498580') is True


def test_is_isbn_13_true_with_hyphens_when_normalized():
    assert validation.is_isbn_13('978-0312498580') is True


def test_is_isbn_13_false_with_hyphens_when_not_normalized():
    assert validation.is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_false_for_bad_checksum():
    assert validation.is_isbn_13('9780312498581') is False


def test_is_isbn_13_false_for_too_short():
    assert validation.is_isbn_13('978031249858') is False


def test_is_isbn_13_false_for_non_digits():
    assert validation.is_isbn_13('978031249858X') is False


def test_is_isbn_13_false_for_empty_string():
    assert validation.is_isbn_13('') is False


def test_is_isbn_13_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_13(None)


# ---------------------------------------------------------------------------
# is_isbn
# ---------------------------------------------------------------------------

def test_is_isbn_true_for_valid_isbn_13():
    assert validation.is_isbn('9780312498580') is True


def test_is_isbn_true_for_valid_isbn_10():
    assert validation.is_isbn('1506715214') is True


def test_is_isbn_true_with_hyphens_when_normalized():
    assert validation.is_isbn('150-6715214') is True


def test_is_isbn_false_with_hyphens_when_not_normalized():
    assert validation.is_isbn('150-6715214', normalize=False) is False


def test_is_isbn_true_digits_only_when_not_normalized():
    assert validation.is_isbn('1506715214', normalize=False) is True


@pytest.mark.parametrize('value', ['1234567890', '9780312498581', '1234567890123', ''])
def test_is_isbn_false_for_invalid_values(value):
    assert validation.is_isbn(value) is False


def test_is_isbn_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_isbn(42)

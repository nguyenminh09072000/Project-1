import uuid

import pytest

import string_utils.validation
from string_utils.errors import InvalidInputError
from string_utils.validation import (
    is_string,
    is_full_string,
    is_number,
    is_integer,
    is_decimal,
    is_url,
    is_email,
    is_credit_card,
    is_camel_case,
    is_snake_case,
    is_json,
    is_uuid,
    is_ip_v4,
    is_ip_v6,
    is_ip,
    is_isbn_10,
    is_isbn_13,
    is_isbn,
    is_palindrome,
    is_pangram,
    is_isogram,
    is_slug,
    contains_html,
    words_count,
)

validation = string_utils.validation
# Private helper, looked up by name (no class body here, so no name mangling applies).
ISBNChecker = getattr(validation, "__ISBNChecker")


# ---------------------------------------------------------------------------
# __all__
# ---------------------------------------------------------------------------

def test_all_exports_exact_public_names():
    expected = {
        'is_string', 'is_full_string', 'is_number', 'is_integer', 'is_decimal',
        'is_url', 'is_email', 'is_credit_card', 'is_camel_case', 'is_snake_case',
        'is_json', 'is_uuid', 'is_ip_v4', 'is_ip_v6', 'is_ip', 'is_isbn_10',
        'is_isbn_13', 'is_isbn', 'is_palindrome', 'is_pangram', 'is_isogram',
        'is_slug', 'contains_html', 'words_count',
    }
    assert set(validation.__all__) == expected


def test_all_exported_names_resolve_to_callables():
    for name in validation.__all__:
        assert callable(getattr(validation, name)), name


# ---------------------------------------------------------------------------
# is_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('obj', ['foo', '', ' '])
def test_is_string_returns_true_for_str(obj):
    assert is_string(obj) is True


@pytest.mark.parametrize('obj', [b'foo', None, 1, ['a'], {'a': 1}])
def test_is_string_returns_false_for_non_str(obj):
    assert is_string(obj) is False


# ---------------------------------------------------------------------------
# is_full_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['hello', ' a ', '0'])
def test_is_full_string_true_for_non_blank(value):
    assert is_full_string(value) is True


@pytest.mark.parametrize('value', [None, '', ' ', '\t\n', 0, b'x'])
def test_is_full_string_false_for_empty_blank_or_non_str(value):
    assert is_full_string(value) is False


# ---------------------------------------------------------------------------
# is_number
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '+1', '-9.12', '19.99', '1e3', '-3.3', '1e5'])
def test_is_number_true_for_valid_numbers(value):
    assert is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', '', 'abc', '--1', '1e', 'one'])
def test_is_number_false_for_invalid_numbers(value):
    assert is_number(value) is False


@pytest.mark.parametrize('value', [None, 42, 4.2, b'1'])
def test_is_number_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        is_number(value)


# ---------------------------------------------------------------------------
# is_integer
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '-7', '+3', '1e3'])
def test_is_integer_true_for_integers_including_scientific(value):
    assert is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '1.5', 'abc', '', '1 2'])
def test_is_integer_false_for_non_integers(value):
    assert is_integer(value) is False


def test_is_integer_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_integer(None)


# ---------------------------------------------------------------------------
# is_decimal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42.0', '-9.12', '1.5e3'])
def test_is_decimal_true_for_decimals(value):
    assert is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', '1e3', 'abc', ''])
def test_is_decimal_false_for_non_decimals(value):
    assert is_decimal(value) is False


def test_is_decimal_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_decimal(None)


# ---------------------------------------------------------------------------
# is_url
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_true_for_valid_urls(value):
    assert is_url(value) is True


@pytest.mark.parametrize('value', ['.mysite.com', '', '   ', None, 42])
def test_is_url_false_for_invalid_or_empty(value):
    assert is_url(value) is False


def test_is_url_allowed_scheme_matches():
    assert is_url('http://www.mysite.com', allowed_schemes=['http']) is True


def test_is_url_allowed_scheme_second_entry_matches():
    assert is_url('https://mysite.com', allowed_schemes=['ftp', 'https']) is True


def test_is_url_disallowed_scheme_returns_false():
    assert is_url('http://www.mysite.com', allowed_schemes=['https']) is False


def test_is_url_https_not_allowed_when_only_http_listed():
    # 'https' must not satisfy an allow-list containing only 'http'.
    assert is_url('https://mysite.com', allowed_schemes=['http']) is False


def test_is_url_empty_allowed_schemes_accepts_any_scheme():
    assert is_url('http://www.mysite.com', allowed_schemes=[]) is True


# ---------------------------------------------------------------------------
# is_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    'my.email@the-provider.com',
    'user@example.com',
    '"john doe"@example.com',
    '"john\\ doe"@example.com',
    'a' * 64 + '@example.com',
    '"a@b"@example.com',
])
def test_is_email_true_for_valid_addresses(value):
    assert is_email(value) is True


@pytest.mark.parametrize('value', [
    '@gmail.com',
    'user@',
    '.user@example.com',
    'user.@example.com',
    'us..er@example.com',
    'a' * 65 + '@example.com',
    'user@' + 'a' * 256,
    'a@b@c.com',
    'john doe@example.com',
    'a' * 321,
    '',
    '   ',
])
def test_is_email_false_for_invalid_addresses(value):
    assert is_email(value) is False


def test_is_email_none_returns_false():
    assert is_email(None) is False


def test_is_email_int_returns_false():
    assert is_email(123) is False


# ---------------------------------------------------------------------------
# is_credit_card
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '4111111111111111',
    '5555555555554444',
    '378282246310005',
    '6011111111111117',
    '3530111333300000',
])
def test_is_credit_card_any_type_accepts_known_numbers(value):
    assert is_credit_card(value) is True


@pytest.mark.parametrize('value, card_type', [
    ('4111111111111111', 'VISA'),
    ('5555555555554444', 'MASTERCARD'),
    ('378282246310005', 'AMERICAN_EXPRESS'),
    ('6011111111111117', 'DISCOVER'),
    ('3530111333300000', 'JCB'),
])
def test_is_credit_card_matching_type_true(value, card_type):
    assert is_credit_card(value, card_type) is True


def test_is_credit_card_visa_number_rejected_as_mastercard():
    assert is_credit_card('4111111111111111', 'MASTERCARD') is False


def test_is_credit_card_amex_number_rejected_as_visa():
    assert is_credit_card('378282246310005', 'VISA') is False


def test_is_credit_card_unknown_type_raises_key_error():
    with pytest.raises(KeyError):
        is_credit_card('4111111111111111', 'NOT_A_CARD')


@pytest.mark.parametrize('value', ['hello', '1234', '4111'])
def test_is_credit_card_non_card_string_without_type_false(value):
    assert is_credit_card(value) is False


@pytest.mark.parametrize('value', ['', None, 4111111111111111])
def test_is_credit_card_empty_or_non_string_false(value):
    assert is_credit_card(value) is False


def test_is_credit_card_empty_with_type_false():
    assert is_credit_card(None, 'VISA') is False


# ---------------------------------------------------------------------------
# is_camel_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['MyString', 'myString', 'MyString1'])
def test_is_camel_case_true(value):
    assert is_camel_case(value) is True


@pytest.mark.parametrize('value', [
    'mystring', 'MYSTRING', 'My String', 'My_String', '1MyString', '', None,
])
def test_is_camel_case_false(value):
    assert is_camel_case(value) is False


# ---------------------------------------------------------------------------
# is_snake_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['foo_bar_baz', 'foo_bar1'])
def test_is_snake_case_default_separator_true(value):
    assert is_snake_case(value) is True


@pytest.mark.parametrize('value', ['foo', '', None, '1foo_bar', 'foo-bar'])
def test_is_snake_case_default_separator_false(value):
    assert is_snake_case(value) is False


def test_is_snake_case_default_rejects_trailing_invalid_char():
    assert is_snake_case('foo_bar!') is False


def test_is_snake_case_dash_separator_true():
    assert is_snake_case('foo-bar-baz', '-') is True


def test_is_snake_case_dash_separator_rejects_underscore_string():
    assert is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_true():
    assert is_snake_case('foo.bar.baz', '.') is True


def test_is_snake_case_custom_separator_missing_separator_false():
    assert is_snake_case('foo_bar', '.') is False


def test_is_snake_case_custom_separator_rejects_trailing_invalid_char():
    assert is_snake_case('foo.bar!', '.') is False


# ---------------------------------------------------------------------------
# is_json
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '{"name": "Peter"}',
    '[1, 2, 3]',
    '{}',
    '[]',
    '{"a": [1, {"b": null}]}',
])
def test_is_json_true_for_objects_and_arrays(value):
    assert is_json(value) is True


@pytest.mark.parametrize('value', [
    '{nope}',
    '{"a": 1',
    '{"a": 1,}',
    '"hello"',
    '42',
    'null',
    'true',
    '',
    '   ',
    None,
    123,
    b'[]',
])
def test_is_json_false_for_invalid_or_scalar(value):
    assert is_json(value) is False


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

def test_is_uuid_hyphenated_true():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_uuid_object_true():
    assert is_uuid(uuid.UUID('6f8aa2f9-686c-4ac3-8766-5712354a04cf')) is True


def test_is_uuid_hex_rejected_by_default():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


@pytest.mark.parametrize('value', ['nope', '', None, '6f8aa2f9686c-4ac3-8766-5712354a04cf'])
def test_is_uuid_invalid_false(value):
    assert is_uuid(value) is False


def test_is_uuid_allow_hex_accepts_plain_hex():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_allow_hex_still_accepts_hyphenated():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf', allow_hex=True) is True


def test_is_uuid_allow_hex_rejects_short_hex():
    assert is_uuid('6f8aa2f9686c4ac3876657', allow_hex=True) is False


def test_is_uuid_allow_hex_rejects_non_uuid():
    assert is_uuid('nope', allow_hex=True) is False


# ---------------------------------------------------------------------------
# is_ip_v4
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255'])
def test_is_ip_v4_true(value):
    assert is_ip_v4(value) is True


@pytest.mark.parametrize('value', [
    'nope', '256.0.0.0', '255.200.100.999', '1.2.3', '1.2.3.4.5', '', None, 12345,
])
def test_is_ip_v4_false(value):
    assert is_ip_v4(value) is False


# ---------------------------------------------------------------------------
# is_ip_v6
# ---------------------------------------------------------------------------

def test_is_ip_v6_true():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize('value', [
    '2001:db8:85a3:0000:0000:8a2e:370:?', '1.2.3.4', '', None, 'nope',
])
def test_is_ip_v6_false(value):
    assert is_ip_v6(value) is False


# ---------------------------------------------------------------------------
# is_ip
# ---------------------------------------------------------------------------

def test_is_ip_accepts_v4():
    assert is_ip('255.200.100.75') is True


def test_is_ip_accepts_v6():
    assert is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize('value', ['1.2.3', 'nope', '', None])
def test_is_ip_false(value):
    assert is_ip(value) is False


# ---------------------------------------------------------------------------
# ISBN checker (private helper)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [None, 123, b'1506715214'])
def test_isbn_checker_constructor_rejects_non_string(value):
    with pytest.raises(InvalidInputError):
        ISBNChecker(value)


def test_isbn_checker_normalize_removes_hyphens():
    assert ISBNChecker('978-0312498580').input_string == '9780312498580'


def test_isbn_checker_no_normalize_keeps_hyphens():
    assert ISBNChecker('978-0312498580', normalize=False).input_string == '978-0312498580'


def test_isbn_checker_is_isbn_13_true_without_normalize():
    assert ISBNChecker('9780312498580', normalize=False).is_isbn_13() is True


def test_isbn_checker_is_isbn_10_true_with_hyphens_normalized():
    assert ISBNChecker('150-6715214').is_isbn_10() is True


def test_isbn_checker_is_isbn_13_false_for_length_10():
    assert ISBNChecker('1506715214').is_isbn_13() is False


def test_isbn_checker_is_isbn_10_false_for_length_13():
    assert ISBNChecker('9780312498580').is_isbn_10() is False


def test_isbn_checker_is_isbn_10_false_for_non_digits():
    assert ISBNChecker('abcdefghij').is_isbn_10() is False


def test_isbn_checker_is_isbn_13_false_for_non_digits():
    assert ISBNChecker('978031249858X').is_isbn_13() is False


# ---------------------------------------------------------------------------
# is_isbn_10
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['1506715214', '150-6715214', '0306406152', '080442957X'])
def test_is_isbn_10_true(value):
    assert is_isbn_10(value) is True


@pytest.mark.parametrize('value', ['1506715215', '', 'abcdefghij', '123456789'])
def test_is_isbn_10_false(value):
    assert is_isbn_10(value) is False


def test_is_isbn_10_hyphen_rejected_without_normalize():
    assert is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_plain_digits_accepted_without_normalize():
    assert is_isbn_10('1506715214', normalize=False) is True


def test_is_isbn_10_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_isbn_10(None)


def test_is_isbn_10_raises_for_int():
    with pytest.raises(InvalidInputError):
        is_isbn_10(1506715214)


# ---------------------------------------------------------------------------
# is_isbn_13
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '9780312498580',
    '978-0312498580',
    '978-0-31-249858-0',
    '9780306406157',
])
def test_is_isbn_13_true(value):
    assert is_isbn_13(value) is True


@pytest.mark.parametrize('value', ['9780312498581', '978031249858', '978031249858A', '', 'abcdefghijklm'])
def test_is_isbn_13_false(value):
    assert is_isbn_13(value) is False


def test_is_isbn_13_hyphen_rejected_without_normalize():
    assert is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_isbn_13(None)


# ---------------------------------------------------------------------------
# is_isbn
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['9780312498580', '1506715214', '978-0312498580', '080442957X'])
def test_is_isbn_true_for_isbn10_or_isbn13(value):
    assert is_isbn(value) is True


@pytest.mark.parametrize('value', ['', 'nope', '9780312498581', '1506715215'])
def test_is_isbn_false_for_invalid(value):
    assert is_isbn(value) is False


def test_is_isbn_hyphen_rejected_without_normalize():
    assert is_isbn('978-0312498580', normalize=False) is False


def test_is_isbn_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_isbn(None)


# ---------------------------------------------------------------------------
# is_palindrome
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['LOL', 'otto', 'a', 'abba'])
def test_is_palindrome_true(value):
    assert is_palindrome(value) is True


@pytest.mark.parametrize('value', ['Lol', 'ROTFL', 'ab', 'abca'])
def test_is_palindrome_false(value):
    assert is_palindrome(value) is False


def test_is_palindrome_ignore_case_true():
    assert is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_ignore_case_mixed_word_true():
    assert is_palindrome('Racecar', ignore_case=True) is True


def test_is_palindrome_case_matters_by_default():
    assert is_palindrome('Racecar') is False


def test_is_palindrome_ignore_spaces_true():
    assert is_palindrome('i topi non avevano nipoti', ignore_spaces=True) is True


def test_is_palindrome_spaces_matter_by_default():
    assert is_palindrome('i topi non avevano nipoti') is False


def test_is_palindrome_ignore_spaces_still_detects_non_palindrome():
    assert is_palindrome('a b', ignore_spaces=True) is False


@pytest.mark.parametrize('value', ['', None])
def test_is_palindrome_empty_or_none_is_true(value):
    assert is_palindrome(value) is True


# ---------------------------------------------------------------------------
# is_pangram
# ---------------------------------------------------------------------------

def test_is_pangram_documented_example_true():
    assert is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_all_lowercase_alphabet_true():
    assert is_pangram('abcdefghijklmnopqrstuvwxyz') is True


def test_is_pangram_missing_letter_false():
    assert is_pangram('abcdefghijklmnopqrstuvwxy') is False


def test_is_pangram_non_pangram_false():
    assert is_pangram('hello world') is False


def test_is_pangram_empty_false():
    assert is_pangram('') is False


def test_is_pangram_none_false():
    assert is_pangram(None) is False


# ---------------------------------------------------------------------------
# is_isogram
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['dermatoglyphics', 'abc', 'a'])
def test_is_isogram_true(value):
    assert is_isogram(value) is True


@pytest.mark.parametrize('value', ['hello', 'aa', '', None])
def test_is_isogram_false(value):
    assert is_isogram(value) is False


# ---------------------------------------------------------------------------
# is_slug
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['my-blog-post-title', 'post-2', 'a', 'abc123'])
def test_is_slug_default_separator_true(value):
    assert is_slug(value) is True


@pytest.mark.parametrize('value', [
    'My blog post title', 'my-blog-', '-my-blog', 'my blog', 'My-blog', '', None,
])
def test_is_slug_default_separator_false(value):
    assert is_slug(value) is False


def test_is_slug_custom_underscore_separator_true():
    assert is_slug('my_blog_post', '_') is True


def test_is_slug_custom_separator_rejects_other_separator():
    assert is_slug('my-blog', '_') is False


def test_is_slug_custom_separator_rejects_underscore_under_dash_default():
    assert is_slug('my_blog', '-') is False


# ---------------------------------------------------------------------------
# contains_html
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['my string is <strong>bold</strong>', '<p>hello</p>'])
def test_contains_html_true(value):
    assert contains_html(value) is True


@pytest.mark.parametrize('value', ['my string is not bold', ''])
def test_contains_html_false(value):
    assert contains_html(value) is False


@pytest.mark.parametrize('value', [None, 123, ['<b>']])
def test_contains_html_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        contains_html(value)


# ---------------------------------------------------------------------------
# words_count
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value, expected', [
    ('hello world', 2),
    ('hello', 1),
    ('one,two,three.stop', 4),
    ('one 2 three', 3),
    ('! @ # % ... []', 0),
    ('   ', 0),
    ('', 0),
])
def test_words_count_values(value, expected):
    assert words_count(value) == expected


@pytest.mark.parametrize('value', [None, 123, ['hello']])
def test_words_count_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        words_count(value)

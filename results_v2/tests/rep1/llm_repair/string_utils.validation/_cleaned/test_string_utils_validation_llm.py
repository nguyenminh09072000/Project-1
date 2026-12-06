import re
import uuid

import pytest

import string_utils.validation as validation_module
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


EXPECTED_ALL = [
    'is_string',
    'is_full_string',
    'is_number',
    'is_integer',
    'is_decimal',
    'is_url',
    'is_email',
    'is_credit_card',
    'is_camel_case',
    'is_snake_case',
    'is_json',
    'is_uuid',
    'is_ip_v4',
    'is_ip_v6',
    'is_ip',
    'is_isbn_10',
    'is_isbn_13',
    'is_isbn',
    'is_palindrome',
    'is_pangram',
    'is_isogram',
    'is_slug',
    'contains_html',
    'words_count',
]


def _isbn_checker(value, normalize=True):
    # Access the private helper by attribute name (no name mangling outside a class body).
    return getattr(validation_module, '__ISBNChecker')(value, normalize)


# ---------------------------------------------------------------- module API

def test_all_exports_exact_public_api():
    assert validation_module.__all__ == EXPECTED_ALL


def test_all_exported_names_are_callable():
    for name in EXPECTED_ALL:
        assert callable(getattr(validation_module, name)), name


# ---------------------------------------------------------------- is_string

@pytest.mark.parametrize('value', ['foo', '', ' ', 'ümlaut'])
def test_is_string_true_for_str(value):
    assert is_string(value) is True


@pytest.mark.parametrize('value', [b'foo', None, 1, 1.5, ['a'], ('a',), {'a': 1}])
def test_is_string_false_for_non_str(value):
    assert is_string(value) is False


# ---------------------------------------------------------------- is_full_string

@pytest.mark.parametrize('value', [None, '', ' ', '\t\n', '   \r\n  ', 123, b'abc', ['a']])
def test_is_full_string_false(value):
    assert is_full_string(value) is False


@pytest.mark.parametrize('value', ['hello', ' a ', 'a', '\tx\n'])
def test_is_full_string_true(value):
    assert is_full_string(value) is True


# ---------------------------------------------------------------- is_number

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '+1', '-2', '1e3', '1e5', '3.3'])
def test_is_number_true(value):
    assert is_number(value) is True


def test_is_number_uppercase_exponent_is_rejected():
    # the number regex only accepts a lowercase 'e' as exponent marker
    assert is_number('1E-3') is False


@pytest.mark.parametrize('value', ['1 2 3', 'abc', '', '+', '-', '1e', '1.2.3', '12a'])
def test_is_number_false(value):
    assert is_number(value) is False


@pytest.mark.parametrize('value', [None, 42, 3.14, b'1', ['1']])
def test_is_number_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        is_number(value)


# ---------------------------------------------------------------- is_integer

@pytest.mark.parametrize('value', ['42', '-7', '+3', '0', '1e5'])
def test_is_integer_true(value):
    assert is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '1.5e3', 'abc', '', '1 2'])
def test_is_integer_false(value):
    assert is_integer(value) is False


@pytest.mark.parametrize('value', [None, 42])
def test_is_integer_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        is_integer(value)


# ---------------------------------------------------------------- is_decimal

@pytest.mark.parametrize('value', ['42.0', '-9.12', '1.5e3', '3.3'])
def test_is_decimal_true(value):
    assert is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', '1e5', 'abc', '', '1 2.0'])
def test_is_decimal_false(value):
    assert is_decimal(value) is False


@pytest.mark.parametrize('value', [None, 42])
def test_is_decimal_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        is_decimal(value)


# ---------------------------------------------------------------- is_url

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_true(value):
    assert is_url(value) is True


@pytest.mark.parametrize('value', ['.mysite.com', '', '   ', None, 123])
def test_is_url_false_for_invalid_or_non_string(value):
    assert is_url(value) is False


def test_is_url_allowed_schemes_matching():
    assert is_url('https://mysite.com', allowed_schemes=['https']) is True


def test_is_url_allowed_schemes_multiple_candidates():
    assert is_url('https://mysite.com', allowed_schemes=['ftp', 'https']) is True


def test_is_url_allowed_schemes_not_matching():
    assert is_url('http://www.mysite.com', allowed_schemes=['https']) is False


def test_is_url_invalid_with_allowed_schemes_is_false():
    assert is_url('.mysite.com', allowed_schemes=['http']) is False


def test_is_url_empty_allowed_schemes_list_means_any_scheme():
    assert is_url('http://www.mysite.com', allowed_schemes=[]) is True


# ---------------------------------------------------------------- is_email

@pytest.mark.parametrize('value', [
    'my.email@the-provider.com',
    'a@example.com',
    'john.doe@example.com',
    'john\\ doe@example.com',
    '"john doe"@example.com',
    '"a@b"@example.com',
    'a' * 64 + '@example.com',
])
def test_is_email_true(value):
    assert is_email(value) is True


@pytest.mark.parametrize('value', [
    None,
    '',
    '   ',
    123,
    '.a@b.com',
    'a..b@x.com',
    'a.@x.com',
    '@gmail.com',
    'user@',
    'no-at-sign',
    'a@b@c.com',
])
def test_is_email_false(value):
    assert is_email(value) is False


def test_is_email_local_part_longer_than_64_is_false():
    assert is_email('a' * 65 + '@example.com') is False


def test_is_email_domain_longer_than_255_is_false():
    assert is_email('a@' + 'b' * 252 + '.com') is False


def test_is_email_total_length_over_320_is_false():
    assert is_email('a' * 321) is False


# ---------------------------------------------------------------- is_credit_card

@pytest.mark.parametrize('number, card_type', [
    ('4111111111111111', 'VISA'),
    ('5555555555554444', 'MASTERCARD'),
    ('378282246310005', 'AMERICAN_EXPRESS'),
    ('30569309025904', 'DINERS_CLUB'),
    ('6011111111111117', 'DISCOVER'),
    ('3530111333300000', 'JCB'),
])
def test_is_credit_card_any_type_accepts_known_numbers(number, card_type):
    assert is_credit_card(number) is True


@pytest.mark.parametrize('number, card_type', [
    ('4111111111111111', 'VISA'),
    ('5555555555554444', 'MASTERCARD'),
    ('378282246310005', 'AMERICAN_EXPRESS'),
    ('6011111111111117', 'DISCOVER'),
])
def test_is_credit_card_matching_specific_type(number, card_type):
    assert is_credit_card(number, card_type) is True


def test_is_credit_card_specific_type_mismatch_is_false():
    assert is_credit_card('4111111111111111', 'MASTERCARD') is False


def test_is_credit_card_amex_number_not_visa():
    assert is_credit_card('378282246310005', 'VISA') is False


def test_is_credit_card_empty_card_type_means_any_type():
    assert is_credit_card('4111111111111111', '') is True


def test_is_credit_card_none_card_type_means_any_type():
    assert is_credit_card('4111111111111111', None) is True


@pytest.mark.parametrize('value', [None, '', '   ', 4111111111111111, 'abc'])
def test_is_credit_card_invalid_input_is_false(value):
    assert is_credit_card(value) is False


def test_is_credit_card_unknown_type_raises_key_error():
    with pytest.raises(KeyError) as exc:
        is_credit_card('4111111111111111', 'NOPE')
    message = exc.value.args[0]
    assert message.startswith('Invalid card type "NOPE".')
    assert 'VISA' in message
    assert 'JCB' in message


@pytest.mark.parametrize('value', [None, '', '   '])
def test_is_credit_card_unknown_type_with_invalid_input_returns_false(value):
    # input validation happens before the card type lookup
    assert is_credit_card(value, 'NOPE') is False


# ---------------------------------------------------------------- is_camel_case

def test_is_camel_case_true():
    assert is_camel_case('MyString') is True


@pytest.mark.parametrize('value', ['mystring', 'My String', 'My_String', '', '   ', None, 123])
def test_is_camel_case_false(value):
    assert is_camel_case(value) is False


# ---------------------------------------------------------------- is_snake_case

def test_is_snake_case_default_separator_true():
    assert is_snake_case('foo_bar_baz') is True


@pytest.mark.parametrize('value', ['foo', '1foo_bar', 'foo-bar', '', '   ', None, 42])
def test_is_snake_case_default_separator_false(value):
    assert is_snake_case(value) is False


def test_is_snake_case_dash_separator_true():
    assert is_snake_case('foo-bar-baz', '-') is True


def test_is_snake_case_dash_separator_rejects_underscore():
    assert is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_true():
    assert is_snake_case('foo.bar.baz', '.') is True
    assert is_snake_case('foo.bar', '.') is True


def test_is_snake_case_custom_separator_requires_separator():
    assert is_snake_case('foo', '.') is False
    assert is_snake_case('foo_bar', '.') is False


def test_is_snake_case_empty_separator_raises_re_error_for_full_string():
    # the custom-separator regex is compiled with an empty separator and becomes invalid
    with pytest.raises(re.error):
        is_snake_case('foo_bar', '')


def test_is_snake_case_empty_separator_with_empty_string_returns_false():
    assert is_snake_case('', '') is False


# ---------------------------------------------------------------- is_json

@pytest.mark.parametrize('value', ['{"name": "Peter"}', '[1, 2, 3]', '{}', '[]'])
def test_is_json_true(value):
    assert is_json(value) is True


@pytest.mark.parametrize('value', [
    '{nope}',
    '[1,]',
    '[1',
    '[1] [2]',
    '"string"',
    '42',
    'null',
    '',
    '   ',
    None,
    123,
])
def test_is_json_false(value):
    assert is_json(value) is False


# ---------------------------------------------------------------- is_uuid

def test_is_uuid_valid_string_true():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_accepts_uuid_object():
    assert is_uuid(uuid.UUID('6f8aa2f9-686c-4ac3-8766-5712354a04cf')) is True


def test_is_uuid_hex_rejected_by_default():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_hex_accepted_when_allowed():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_hyphenated_accepted_when_hex_allowed():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf', allow_hex=True) is True


@pytest.mark.parametrize('value', [
    'not-a-uuid',
    '',
    'zf8aa2f9-686c-4ac3-8766-5712354a04cf',
    None,
])
def test_is_uuid_false(value):
    assert is_uuid(value) is False


def test_is_uuid_invalid_with_hex_allowed_is_false():
    assert is_uuid('not-a-uuid', allow_hex=True) is False


# ---------------------------------------------------------------- is_ip_v4

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255', '1.2.3.4'])
def test_is_ip_v4_true(value):
    assert is_ip_v4(value) is True


@pytest.mark.parametrize('value', [
    '256.0.0.0',
    '255.200.100.999',
    '255.255.255.256',
    '1.2.3',
    '1.2.3.4.5',
    '1.2.3.',
    '-1.0.0.0',
    'nope',
    'a.b.c.d',
    '',
    '   ',
    None,
    123,
])
def test_is_ip_v4_false(value):
    assert is_ip_v4(value) is False


# ---------------------------------------------------------------- is_ip_v6

def test_is_ip_v6_true():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize('value', [
    '2001:db8:85a3:0000:0000:8a2e:370:?',
    '1.2.3.4',
    'nope',
    '',
    '   ',
    None,
])
def test_is_ip_v6_false(value):
    assert is_ip_v6(value) is False


# ---------------------------------------------------------------- is_ip

@pytest.mark.parametrize('value', [
    '255.200.100.75',
    '2001:db8:85a3:0000:0000:8a2e:370:7334',
])
def test_is_ip_true_for_v4_or_v6(value):
    assert is_ip(value) is True


@pytest.mark.parametrize('value', ['1.2.3', 'nope', '', None, 42])
def test_is_ip_false(value):
    assert is_ip(value) is False


# ---------------------------------------------------------------- private __ISBNChecker

def test_isbn_checker_normalize_true_strips_hyphens():
    assert _isbn_checker('15-06', True).input_string == '1506'


def test_isbn_checker_normalize_false_keeps_hyphens():
    assert _isbn_checker('15-06', False).input_string == '15-06'


@pytest.mark.parametrize('value', [None, 123, b'1506715214'])
def test_isbn_checker_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        _isbn_checker(value)


def test_isbn_checker_is_isbn_10_invalid_digit_returns_false():
    assert _isbn_checker('abcdefghij').is_isbn_10() is False


def test_isbn_checker_is_isbn_13_invalid_digit_returns_false():
    assert _isbn_checker('978031249858X').is_isbn_13() is False


def test_isbn_checker_wrong_length_returns_false():
    assert _isbn_checker('150671521').is_isbn_10() is False
    assert _isbn_checker('97803124985800').is_isbn_13() is False


# ---------------------------------------------------------------- is_isbn_10

@pytest.mark.parametrize('value', ['1506715214', '0306406152', '150-6715214', '1-5-0-6-7-1-5-2-1-4'])
def test_is_isbn_10_true_with_normalize(value):
    assert is_isbn_10(value) is True


def test_is_isbn_10_hyphens_rejected_without_normalize():
    assert is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_digits_only_true_without_normalize():
    assert is_isbn_10('1506715214', normalize=False) is True


def test_is_isbn_10_bad_checksum_false():
    assert is_isbn_10('1506715215') is False


def test_is_isbn_10_trailing_x_is_rejected():
    # the implementation does not support the 'X' check digit
    assert is_isbn_10('080442957X') is False


@pytest.mark.parametrize('value', ['', '---', '1506 715214', '150671521', '15067152145'])
def test_is_isbn_10_wrong_length_or_format_false(value):
    assert is_isbn_10(value) is False


def test_is_isbn_10_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        is_isbn_10(None)


# ---------------------------------------------------------------- is_isbn_13

@pytest.mark.parametrize('value', ['9780312498580', '978-0312498580'])
def test_is_isbn_13_true_with_normalize(value):
    assert is_isbn_13(value) is True


def test_is_isbn_13_digits_only_true_without_normalize():
    assert is_isbn_13('9780312498580', normalize=False) is True


def test_is_isbn_13_hyphens_rejected_without_normalize():
    assert is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_bad_checksum_false():
    assert is_isbn_13('9780312498581') is False


def test_is_isbn_13_ten_digit_isbn_is_not_13():
    assert is_isbn_13('1506715214') is False


def test_is_isbn_13_empty_string_false():
    assert is_isbn_13('') is False


def test_is_isbn_13_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        is_isbn_13(9780312498580)


# ---------------------------------------------------------------- is_isbn

@pytest.mark.parametrize('value', ['9780312498580', '1506715214', '978-0312498580', '150-6715214'])
def test_is_isbn_true_for_isbn13_or_isbn10(value):
    assert is_isbn(value) is True


@pytest.mark.parametrize('value', ['9780312498581', '1506715215', '12345', ''])
def test_is_isbn_false(value):
    assert is_isbn(value) is False


def test_is_isbn_normalize_false_rejects_hyphenated():
    assert is_isbn('150-6715214', normalize=False) is False


def test_is_isbn_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        is_isbn(None)


# ---------------------------------------------------------------- is_palindrome

@pytest.mark.parametrize('value, kwargs, expected', [
    ('LOL', {}, True),
    ('Lol', {}, False),
    ('Lol', {'ignore_case': True}, True),
    ('ROTFL', {}, False),
    ('a', {}, True),
    ('ab', {}, False),
    ('otto', {}, True),
    ('12321', {}, True),
    ('123', {}, False),
    ('never odd or even', {}, False),
    ('never odd or even', {'ignore_spaces': True}, True),
    ('ab a', {}, False),
    ('ab a', {'ignore_spaces': True}, True),
    ('Never Odd Or Even', {'ignore_spaces': True}, False),
    ('Never Odd Or Even', {'ignore_spaces': True, 'ignore_case': True}, True),
])
def test_is_palindrome_cases(value, kwargs, expected):
    assert is_palindrome(value, **kwargs) is expected


@pytest.mark.parametrize('value', [None, '', '   ', 123])
def test_is_palindrome_invalid_input_false(value):
    assert is_palindrome(value) is False


# ---------------------------------------------------------------- is_pangram

def test_is_pangram_true():
    assert is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_true_with_punctuation():
    assert is_pangram('The quick brown fox jumps over the lazy dog!') is True


def test_is_pangram_uppercase_only_is_false():
    # no lowercase conversion is performed
    assert is_pangram('THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG') is False


def test_is_pangram_missing_one_letter_false():
    assert is_pangram('the quick brown fox jumps over the lazy do') is False


@pytest.mark.parametrize('value', ['hello world', '', '   ', None, 123])
def test_is_pangram_false(value):
    assert is_pangram(value) is False


# ---------------------------------------------------------------- is_isogram

def test_is_isogram_true():
    assert is_isogram('dermatoglyphics') is True


def test_is_isogram_single_char_true():
    assert is_isogram('a') is True


def test_is_isogram_case_sensitive_true():
    assert is_isogram('Aa') is True


def test_is_isogram_with_space_true():
    assert is_isogram('a b') is True


@pytest.mark.parametrize('value', ['hello', 'aba', '', '   ', None, 123])
def test_is_isogram_false(value):
    assert is_isogram(value) is False


# ---------------------------------------------------------------- is_slug

@pytest.mark.parametrize('value', ['my-blog-post-title', 'a', 'abc123', 'my--blog'])
def test_is_slug_true(value):
    assert is_slug(value) is True


@pytest.mark.parametrize('value', [
    'My blog post title',
    'my-Blog',
    'my-',
    '-my',
    'my_blog',
    '',
    '   ',
    None,
    123,
])
def test_is_slug_false(value):
    assert is_slug(value) is False


def test_is_slug_custom_separator_true():
    assert is_slug('my_blog', '_') is True
    assert is_slug('a.b', '.') is True


def test_is_slug_custom_separator_rejects_other_separator():
    assert is_slug('my-blog', '_') is False


# ---------------------------------------------------------------- contains_html

def test_contains_html_true_for_tag():
    assert contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_true_for_open_tag_only():
    assert contains_html('<p>') is True


def test_contains_html_false_for_plain_text():
    assert contains_html('my string is not bold') is False


def test_contains_html_false_for_less_than_without_closing():
    assert contains_html('5 < 6') is False


def test_contains_html_empty_string_false():
    assert contains_html('') is False


@pytest.mark.parametrize('value', [None, 123, b'<p>'])
def test_contains_html_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        contains_html(value)


# ---------------------------------------------------------------- words_count

@pytest.mark.parametrize('value, expected', [
    ('hello world', 2),
    ('one,two,three.stop', 4),
    ('! @ # % ... []', 0),
    ('', 0),
    ('   ', 0),
    ('hello', 1),
    ('42 is the answer', 4),
])
def test_words_count_values(value, expected):
    assert words_count(value) == expected


@pytest.mark.parametrize('value', [None, 123, b'hello world'])
def test_words_count_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        words_count(value)

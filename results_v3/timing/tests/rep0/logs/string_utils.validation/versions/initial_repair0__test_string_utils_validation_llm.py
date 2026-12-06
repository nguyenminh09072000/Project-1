import uuid

import pytest

import string_utils.validation
from string_utils.errors import InvalidInputError
from string_utils.validation import (
    __all__ as PUBLIC_NAMES,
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

MODULE = string_utils.validation
ISBN_CHECKER = getattr(MODULE, '__ISBNChecker')


# __all__ and module surface

def test_all_has_expected_number_of_exports():
    assert len(PUBLIC_NAMES) == 24


def test_all_names_are_defined_in_module():
    for name in PUBLIC_NAMES:
        assert hasattr(MODULE, name), name


def test_all_contains_exact_expected_names():
    assert list(PUBLIC_NAMES) == [
        'is_string', 'is_full_string', 'is_number', 'is_integer', 'is_decimal',
        'is_url', 'is_email', 'is_credit_card', 'is_camel_case', 'is_snake_case',
        'is_json', 'is_uuid', 'is_ip_v4', 'is_ip_v6', 'is_ip', 'is_isbn_10',
        'is_isbn_13', 'is_isbn', 'is_palindrome', 'is_pangram', 'is_isogram',
        'is_slug', 'contains_html', 'words_count',
    ]


# is_string

def test_is_string_true_for_plain_str():
    assert is_string('foo') is True


def test_is_string_true_for_empty_str():
    assert is_string('') is True


def test_is_string_false_for_bytes():
    assert is_string(b'foo') is False


def test_is_string_false_for_none():
    assert is_string(None) is False


def test_is_string_false_for_int():
    assert is_string(42) is False


# is_full_string

def test_is_full_string_false_for_none():
    assert is_full_string(None) is False


def test_is_full_string_false_for_empty():
    assert is_full_string('') is False


def test_is_full_string_false_for_single_space():
    assert is_full_string(' ') is False


def test_is_full_string_false_for_whitespace_mix():
    assert is_full_string(' \t\n ') is False


def test_is_full_string_true_for_word():
    assert is_full_string('hello') is True


def test_is_full_string_true_for_padded_word():
    assert is_full_string('  hi  ') is True


def test_is_full_string_false_for_non_string_int():
    assert is_full_string(123) is False


def test_is_full_string_false_for_bytes():
    assert is_full_string(b'abc') is False


# is_number

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '+1', '1e3'])
def test_is_number_accepts_valid_numbers(value):
    assert is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', '', 'abc'])
def test_is_number_rejects_invalid_strings(value):
    assert is_number(value) is False


def test_is_number_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_number(None)


def test_is_number_raises_for_int():
    with pytest.raises(InvalidInputError):
        is_number(42)


# is_integer

def test_is_integer_true_for_positive_int_string():
    assert is_integer('42') is True


def test_is_integer_true_for_negative_int_string():
    assert is_integer('-7') is True


def test_is_integer_false_for_decimal_string():
    assert is_integer('42.0') is False


def test_is_integer_true_for_scientific_notation_without_dot():
    assert is_integer('1e3') is True


def test_is_integer_false_for_non_number():
    assert is_integer('abc') is False


def test_is_integer_false_for_empty():
    assert is_integer('') is False


def test_is_integer_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_integer(None)


# is_decimal

def test_is_decimal_true_for_decimal_string():
    assert is_decimal('42.0') is True


def test_is_decimal_true_for_negative_decimal():
    assert is_decimal('-9.12') is True


def test_is_decimal_false_for_integer_string():
    assert is_decimal('42') is False


def test_is_decimal_false_for_non_number():
    assert is_decimal('abc') is False


def test_is_decimal_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_decimal(None)


# is_url

def test_is_url_true_for_http_url():
    assert is_url('http://www.mysite.com') is True


def test_is_url_true_for_https_url():
    assert is_url('https://mysite.com') is True


def test_is_url_false_for_leading_dot():
    assert is_url('.mysite.com') is False


def test_is_url_false_for_plain_text():
    assert is_url('not a url') is False


def test_is_url_false_for_empty_string():
    assert is_url('') is False


def test_is_url_false_for_none():
    assert is_url(None) is False


def test_is_url_false_for_int():
    assert is_url(123) is False


def test_is_url_allowed_scheme_matches():
    assert is_url('http://www.mysite.com', ['http']) is True


def test_is_url_allowed_scheme_mismatch():
    assert is_url('http://www.mysite.com', ['ftp']) is False


def test_is_url_allowed_schemes_any_match():
    assert is_url('http://www.mysite.com', ['https', 'http']) is True


def test_is_url_empty_allowed_schemes_means_any():
    assert is_url('http://www.mysite.com', []) is True


def test_is_url_invalid_url_with_allowed_scheme_still_false():
    assert is_url('.mysite.com', ['http']) is False


# is_email

def test_is_email_true_for_simple_address():
    assert is_email('my.email@the-provider.com') is True


def test_is_email_false_for_missing_local_part():
    assert is_email('@gmail.com') is False


def test_is_email_false_for_leading_dot():
    assert is_email('.john@example.com') is False


def test_is_email_false_for_trailing_dot_in_local_part():
    assert is_email('a.@example.com') is False


def test_is_email_false_for_consecutive_dots_in_local_part():
    assert is_email('a..b@example.com') is False


def test_is_email_false_for_missing_at_sign():
    assert is_email('plainaddress') is False


def test_is_email_false_for_missing_domain():
    assert is_email('john@') is False


def test_is_email_false_for_multiple_unquoted_at_signs():
    assert is_email('a@b@c.com') is False


def test_is_email_local_part_of_64_chars_is_accepted():
    assert is_email('a' * 64 + '@example.com') is True


def test_is_email_local_part_of_65_chars_is_rejected():
    assert is_email('a' * 65 + '@example.com') is False


def test_is_email_domain_of_255_chars_is_accepted():
    tail = 'b' * 251 + '.com'
    assert len(tail) == 255
    assert is_email('a@' + tail) is True


def test_is_email_domain_of_256_chars_is_rejected():
    tail = 'b' * 252 + '.com'
    assert len(tail) == 256
    assert is_email('a@' + tail) is False


def test_is_email_quoted_local_part_with_space_is_accepted():
    assert is_email('"john doe"@example.com') is True


def test_is_email_escaped_space_in_local_part_is_accepted():
    assert is_email('a\\ b@example.com') is True


def test_is_email_quoted_local_part_with_at_sign_returns_false():
    # Current behaviour: the quoted '@' is not handled by the escaped-at-sign
    # fallback, so the address is reported as invalid.
    assert is_email('"a@b"@c.com') is False


def test_is_email_false_for_empty_string():
    assert is_email('') is False


def test_is_email_false_for_none():
    assert is_email(None) is False


def test_is_email_false_for_int():
    assert is_email(123) is False


# is_credit_card

@pytest.mark.parametrize('number, card_type', [
    ('4111111111111111', 'VISA'),
    ('5555555555554444', 'MASTERCARD'),
    ('378282246310005', 'AMERICAN_EXPRESS'),
    ('30569309025904', 'DINERS_CLUB'),
    ('6011111111111117', 'DISCOVER'),
    ('3530111333300000', 'JCB'),
])
def test_is_credit_card_accepts_each_type_with_matching_type(number, card_type):
    assert is_credit_card(number, card_type) is True


def test_is_credit_card_any_type_accepts_visa():
    assert is_credit_card('4111111111111111') is True


def test_is_credit_card_any_type_accepts_amex():
    assert is_credit_card('378282246310005') is True


def test_is_credit_card_empty_card_type_means_any():
    assert is_credit_card('4111111111111111', '') is True


def test_is_credit_card_wrong_type_is_false():
    assert is_credit_card('4111111111111111', 'MASTERCARD') is False


def test_is_credit_card_unknown_number_is_false():
    assert is_credit_card('1234') is False


def test_is_credit_card_empty_string_is_false():
    assert is_credit_card('') is False


def test_is_credit_card_none_is_false():
    assert is_credit_card(None) is False


def test_is_credit_card_none_with_unknown_type_returns_false_before_key_check():
    assert is_credit_card(None, 'NOPE') is False


def test_is_credit_card_empty_with_unknown_type_returns_false_before_key_check():
    assert is_credit_card('', 'NOPE') is False


def test_is_credit_card_unknown_type_raises_key_error():
    with pytest.raises(KeyError):
        is_credit_card('4111111111111111', 'NOPE')


# is_camel_case

def test_is_camel_case_true_for_lower_camel():
    assert is_camel_case('fooBar') is True


def test_is_camel_case_false_for_lowercase_only():
    assert is_camel_case('foo') is False


def test_is_camel_case_false_for_uppercase_only():
    assert is_camel_case('FOO') is False


def test_is_camel_case_false_for_snake_case():
    assert is_camel_case('foo_bar') is False


def test_is_camel_case_false_for_leading_digit():
    assert is_camel_case('1fooBar') is False


def test_is_camel_case_false_for_space_separated():
    assert is_camel_case('foo Bar') is False


def test_is_camel_case_false_for_empty():
    assert is_camel_case('') is False


def test_is_camel_case_false_for_none():
    assert is_camel_case(None) is False


# is_snake_case

def test_is_snake_case_true_for_underscore_default():
    assert is_snake_case('foo_bar_baz') is True


def test_is_snake_case_false_without_separator():
    assert is_snake_case('foo') is False


def test_is_snake_case_false_for_dash_with_default_separator():
    assert is_snake_case('foo-bar') is False


def test_is_snake_case_true_for_dash_separator():
    assert is_snake_case('foo-bar', '-') is True


def test_is_snake_case_false_underscore_with_dash_separator():
    assert is_snake_case('foo_bar', '-') is False


def test_is_snake_case_true_for_custom_dot_separator():
    assert is_snake_case('foo.bar', '.') is True


def test_is_snake_case_false_for_underscore_with_custom_dot_separator():
    assert is_snake_case('foo_bar', '.') is False


def test_is_snake_case_false_for_leading_digit():
    assert is_snake_case('1foo_bar') is False


def test_is_snake_case_false_for_empty():
    assert is_snake_case('') is False


def test_is_snake_case_false_for_none():
    assert is_snake_case(None) is False


# is_json

def test_is_json_true_for_object():
    assert is_json('{"name": "Peter"}') is True


def test_is_json_true_for_array():
    assert is_json('[1, 2, 3]') is True


def test_is_json_true_for_empty_object():
    assert is_json('{}') is True


def test_is_json_true_for_empty_array():
    assert is_json('[]') is True


def test_is_json_false_for_invalid_body():
    assert is_json('{nope}') is False


def test_is_json_false_for_unterminated_object():
    assert is_json('{"a": 1') is False


def test_is_json_false_for_bare_number():
    assert is_json('1') is False


def test_is_json_false_for_quoted_string():
    assert is_json('"text"') is False


def test_is_json_false_for_empty_string():
    assert is_json('') is False


def test_is_json_false_for_none():
    assert is_json(None) is False


def test_is_json_false_for_bytes():
    assert is_json(b'{}') is False


# is_uuid

def test_is_uuid_true_for_hyphenated_uuid():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_true_for_uuid_object():
    assert is_uuid(uuid.UUID('6f8aa2f9-686c-4ac3-8766-5712354a04cf')) is True


def test_is_uuid_false_for_hex_without_allow_hex():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_true_for_hex_with_allow_hex():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_allow_hex_still_accepts_hyphenated():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf', allow_hex=True) is True


def test_is_uuid_allow_hex_rejects_wrong_length():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04c', allow_hex=True) is False


def test_is_uuid_false_for_wrong_length_hyphenated():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04c') is False


def test_is_uuid_false_for_plain_text():
    assert is_uuid('nope') is False


def test_is_uuid_false_for_none_casts_to_none_string():
    assert is_uuid(None) is False


# is_ip_v4

def test_is_ip_v4_true_for_typical_address():
    assert is_ip_v4('255.200.100.75') is True


def test_is_ip_v4_true_for_all_zeros():
    assert is_ip_v4('0.0.0.0') is True


def test_is_ip_v4_true_for_all_max():
    assert is_ip_v4('255.255.255.255') is True


def test_is_ip_v4_false_for_octet_out_of_range():
    assert is_ip_v4('255.200.100.999') is False


def test_is_ip_v4_false_for_octet_256():
    assert is_ip_v4('255.255.255.256') is False


def test_is_ip_v4_false_for_too_few_octets():
    assert is_ip_v4('1.2.3') is False


def test_is_ip_v4_false_for_too_many_octets():
    assert is_ip_v4('1.2.3.4.5') is False


def test_is_ip_v4_false_for_text():
    assert is_ip_v4('nope') is False


def test_is_ip_v4_false_for_empty():
    assert is_ip_v4('') is False


def test_is_ip_v4_false_for_none():
    assert is_ip_v4(None) is False


# is_ip_v6

def test_is_ip_v6_true_for_full_address():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_false_for_invalid_character():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


def test_is_ip_v6_false_for_extra_group():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334:1') is False


def test_is_ip_v6_false_for_ipv4_address():
    assert is_ip_v6('1.2.3.4') is False


def test_is_ip_v6_false_for_empty():
    assert is_ip_v6('') is False


def test_is_ip_v6_false_for_none():
    assert is_ip_v6(None) is False


# is_ip

def test_is_ip_true_for_v4():
    assert is_ip('255.200.100.75') is True


def test_is_ip_true_for_v6():
    assert is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_false_for_short_dotted():
    assert is_ip('1.2.3') is False


def test_is_ip_false_for_text():
    assert is_ip('nope') is False


def test_is_ip_false_for_none():
    assert is_ip(None) is False


# __ISBNChecker (private helper)

def test_isbn_checker_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        ISBN_CHECKER(None)


def test_isbn_checker_normalize_removes_hyphens():
    checker = ISBN_CHECKER('978-0', True)
    assert checker.input_string == '9780'


def test_isbn_checker_without_normalize_keeps_hyphens():
    checker = ISBN_CHECKER('978-0', False)
    assert checker.input_string == '978-0'


def test_isbn_checker_isbn13_false_for_wrong_length():
    checker = ISBN_CHECKER('978031249858', True)
    assert checker.is_isbn_13() is False


def test_isbn_checker_isbn10_false_for_wrong_length():
    checker = ISBN_CHECKER('150671521', True)
    assert checker.is_isbn_10() is False


def test_isbn_checker_isbn13_valid_digits():
    checker = ISBN_CHECKER('9780312498580', True)
    assert checker.is_isbn_13() is True


def test_isbn_checker_isbn13_non_digit_returns_false():
    checker = ISBN_CHECKER('978031249858X', True)
    assert checker.is_isbn_13() is False


def test_isbn_checker_isbn10_non_digit_returns_false():
    checker = ISBN_CHECKER('150671521X', True)
    assert checker.is_isbn_10() is False


# is_isbn_10

def test_is_isbn_10_true_for_valid_digits():
    assert is_isbn_10('1506715214') is True


def test_is_isbn_10_true_with_hyphens_normalized():
    assert is_isbn_10('150-6715214') is True


def test_is_isbn_10_false_with_hyphens_when_not_normalized():
    assert is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_true_for_hyphenated_standard_example():
    assert is_isbn_10('0-306-40615-2') is True


def test_is_isbn_10_true_digits_without_normalize():
    assert is_isbn_10('0306406152', normalize=False) is True


def test_is_isbn_10_false_for_bad_check_digit():
    assert is_isbn_10('1506715215') is False


def test_is_isbn_10_false_for_x_check_digit():
    assert is_isbn_10('150671521X') is False


def test_is_isbn_10_false_for_wrong_length():
    assert is_isbn_10('150671521') is False


def test_is_isbn_10_false_for_empty():
    assert is_isbn_10('') is False


def test_is_isbn_10_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_isbn_10(None)


def test_is_isbn_10_raises_for_int():
    with pytest.raises(InvalidInputError):
        is_isbn_10(1506715214)


# is_isbn_13

def test_is_isbn_13_true_for_valid_digits():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_true_with_hyphens_normalized():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_false_with_hyphens_when_not_normalized():
    assert is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_true_for_hyphenated_standard_example():
    assert is_isbn_13('978-0-312-49858-0') is True


def test_is_isbn_13_false_for_bad_check_digit():
    assert is_isbn_13('9780312498581') is False


def test_is_isbn_13_false_for_x_character():
    assert is_isbn_13('978031249858X') is False


def test_is_isbn_13_false_for_wrong_length():
    assert is_isbn_13('978031249858') is False


def test_is_isbn_13_false_for_empty():
    assert is_isbn_13('') is False


def test_is_isbn_13_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_isbn_13(None)


# is_isbn

def test_is_isbn_true_for_isbn13():
    assert is_isbn('9780312498580') is True


def test_is_isbn_true_for_isbn10():
    assert is_isbn('1506715214') is True


def test_is_isbn_true_for_hyphenated_isbn10():
    assert is_isbn('150-6715214') is True


def test_is_isbn_false_for_invalid_digits():
    assert is_isbn('1234567890') is False


def test_is_isbn_false_for_empty():
    assert is_isbn('') is False


def test_is_isbn_raises_for_none():
    with pytest.raises(InvalidInputError):
        is_isbn(None)


# is_palindrome

def test_is_palindrome_true_for_uppercase_palindrome():
    assert is_palindrome('LOL') is True


def test_is_palindrome_false_when_case_matters():
    assert is_palindrome('Lol') is False


def test_is_palindrome_true_when_ignoring_case():
    assert is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_false_for_non_palindrome():
    assert is_palindrome('ROTFL') is False


def test_is_palindrome_true_for_lowercase_palindrome():
    assert is_palindrome('otto') is True


def test_is_palindrome_single_char_is_palindrome():
    assert is_palindrome('a') is True


def test_is_palindrome_false_with_spaces_by_default():
    assert is_palindrome('race car') is False


def test_is_palindrome_true_when_ignoring_spaces():
    assert is_palindrome('race car', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_still_checks_letters():
    assert is_palindrome('a b', ignore_spaces=True) is False


def test_is_palindrome_ignore_case_and_spaces_combined():
    assert is_palindrome('Race Car', ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_false_for_empty():
    assert is_palindrome('') is False


def test_is_palindrome_false_for_whitespace_only():
    assert is_palindrome('   ') is False


def test_is_palindrome_false_for_none():
    assert is_palindrome(None) is False


# is_pangram

def test_is_pangram_true_for_classic_sentence():
    assert is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_false_for_hello_world():
    assert is_pangram('hello world') is False


def test_is_pangram_true_for_full_alphabet():
    assert is_pangram('abcdefghijklmnopqrstuvwxyz') is True


def test_is_pangram_false_when_one_letter_missing():
    assert is_pangram('abcdefghijklmnopqrstuvwxy') is False


def test_is_pangram_false_for_uppercase_only_alphabet():
    assert is_pangram('THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG') is False


def test_is_pangram_false_for_empty():
    assert is_pangram('') is False


def test_is_pangram_false_for_none():
    assert is_pangram(None) is False


# is_isogram

def test_is_isogram_true_for_long_isogram():
    assert is_isogram('dermatoglyphics') is True


def test_is_isogram_false_for_repeated_letters():
    assert is_isogram('hello') is False


def test_is_isogram_true_for_single_char():
    assert is_isogram('a') is True


def test_is_isogram_is_case_sensitive():
    assert is_isogram('aA') is True


def test_is_isogram_false_for_empty():
    assert is_isogram('') is False


def test_is_isogram_false_for_none():
    assert is_isogram(None) is False


# is_slug

def test_is_slug_true_for_dashed_slug():
    assert is_slug('my-blog-post-title') is True


def test_is_slug_false_for_spaced_title():
    assert is_slug('My blog post title') is False


def test_is_slug_true_for_single_char():
    assert is_slug('a') is True


def test_is_slug_false_for_trailing_dash():
    assert is_slug('a-') is False


def test_is_slug_false_for_leading_dash():
    assert is_slug('-my') is False


def test_is_slug_false_for_uppercase():
    assert is_slug('My-blog') is False


def test_is_slug_true_with_custom_underscore_separator():
    assert is_slug('my_blog', '_') is True


def test_is_slug_false_dash_with_underscore_separator():
    assert is_slug('my-blog', '_') is False


def test_is_slug_true_with_custom_dot_separator():
    assert is_slug('my.blog', '.') is True


def test_is_slug_false_for_empty():
    assert is_slug('') is False


def test_is_slug_false_for_none():
    assert is_slug(None) is False


# contains_html

def test_contains_html_true_for_strong_tag():
    assert contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_true_for_bare_open_tag():
    assert contains_html('<p>') is True


def test_contains_html_false_for_plain_text():
    assert contains_html('my string is not bold') is False


def test_contains_html_false_for_empty():
    assert contains_html('') is False


def test_contains_html_raises_for_none():
    with pytest.raises(InvalidInputError):
        contains_html(None)


def test_contains_html_raises_for_int():
    with pytest.raises(InvalidInputError):
        contains_html(123)


# words_count

def test_words_count_two_words():
    assert words_count('hello world') == 2


def test_words_count_splits_on_punctuation():
    assert words_count('one,two,three.stop') == 4


def test_words_count_zero_for_symbols_only():
    assert words_count('! @ # % ... []') == 0


def test_words_count_zero_for_empty():
    assert words_count('') == 0


def test_words_count_zero_for_whitespace_only():
    assert words_count('   ') == 0


def test_words_count_single_word():
    assert words_count('hello') == 1


def test_words_count_counts_numbers_as_words():
    assert words_count('42 apples') == 2


def test_words_count_raises_for_none():
    with pytest.raises(InvalidInputError):
        words_count(None)


def test_words_count_raises_for_int():
    with pytest.raises(InvalidInputError):
        words_count(5)

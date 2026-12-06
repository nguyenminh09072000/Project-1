import uuid

import pytest

import string_utils.validation as validation
from string_utils.errors import InvalidInputError

# Module-level names are not name-mangled, so the private checker can be fetched by its literal name.
ISBNChecker = getattr(validation, "__ISBNChecker")

EXPECTED_PUBLIC_API = {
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
}


# __all__

def test_all_exports_exact_public_api():
    assert len(validation.__all__) == len(EXPECTED_PUBLIC_API)
    assert set(validation.__all__) == EXPECTED_PUBLIC_API


def test_all_exports_are_callable_attributes():
    for name in validation.__all__:
        assert callable(getattr(validation, name)), name


# is_string

def test_is_string_true_for_str_values():
    assert validation.is_string('foo') is True
    assert validation.is_string('') is True
    assert validation.is_string(' ') is True


def test_is_string_false_for_bytes():
    assert validation.is_string(b'foo') is False


def test_is_string_false_for_non_string_types():
    assert validation.is_string(None) is False
    assert validation.is_string(1) is False
    assert validation.is_string(['a']) is False


# is_full_string

def test_is_full_string_true_for_non_blank_text():
    assert validation.is_full_string('hello') is True
    assert validation.is_full_string(' a ') is True


def test_is_full_string_false_for_empty_string():
    assert validation.is_full_string('') is False


def test_is_full_string_false_for_spaces_only():
    assert validation.is_full_string(' ') is False


def test_is_full_string_false_for_whitespace_mix():
    assert validation.is_full_string(' \t\n ') is False


def test_is_full_string_false_for_none():
    assert validation.is_full_string(None) is False


def test_is_full_string_false_for_non_string_number():
    assert validation.is_full_string(0) is False


def test_is_full_string_false_for_bytes():
    assert validation.is_full_string(b'x') is False


# is_number

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '+1', '1e3', '-1.5e-3', '-3.3'])
def test_is_number_true_for_valid_numbers(value):
    assert validation.is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', 'abc', '', '1.2.3', '--1', '1e'])
def test_is_number_false_for_invalid_strings(value):
    assert validation.is_number(value) is False


@pytest.mark.parametrize('value', [None, 42, 4.2])
def test_is_number_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.is_number(value)


# is_integer

@pytest.mark.parametrize('value', ['42', '-7', '1e3'])
def test_is_integer_true_for_integers_and_scientific(value):
    assert validation.is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '1.5e3', '', 'abc'])
def test_is_integer_false_for_decimals_and_invalid(value):
    assert validation.is_integer(value) is False


def test_is_integer_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_integer(None)


# is_decimal

@pytest.mark.parametrize('value', ['42.0', '-9.12', '1.5e3'])
def test_is_decimal_true_for_decimals(value):
    assert validation.is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', '1e3', 'abc', ''])
def test_is_decimal_false_for_non_decimals(value):
    assert validation.is_decimal(value) is False


def test_is_decimal_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_decimal(None)


# is_url

def test_is_url_true_for_http_url():
    assert validation.is_url('http://www.mysite.com') is True


def test_is_url_true_for_https_url():
    assert validation.is_url('https://mysite.com') is True


def test_is_url_false_for_leading_dot():
    assert validation.is_url('.mysite.com') is False


def test_is_url_false_for_plain_text():
    assert validation.is_url('not a url') is False


def test_is_url_false_for_empty_string():
    assert validation.is_url('') is False


def test_is_url_false_for_none():
    assert validation.is_url(None) is False


def test_is_url_false_for_non_string():
    assert validation.is_url(123) is False


def test_is_url_scheme_filter_rejects_scheme_not_allowed():
    assert validation.is_url('http://www.mysite.com', ['https']) is False


def test_is_url_scheme_filter_accepts_allowed_scheme():
    assert validation.is_url('https://mysite.com', ['http', 'https']) is True


def test_is_url_empty_allowed_schemes_accepts_any_scheme():
    assert validation.is_url('https://mysite.com', []) is True


def test_is_url_scheme_filter_does_not_accept_invalid_url():
    assert validation.is_url('.mysite.com', ['http']) is False


# is_email
# Note: the pre-check in is_email is inverted in the source (it lacks a 'not'),
# so these tests describe the documented behaviour.

def test_is_email_accepts_simple_address():
    assert validation.is_email('my.email@the-provider.com') is True


def test_is_email_accepts_local_part_of_exactly_64_chars():
    assert validation.is_email('a' * 64 + '@example.com') is True


def test_is_email_rejects_empty_string():
    assert validation.is_email('') is False


def test_is_email_rejects_missing_at_sign():
    assert validation.is_email('example.com') is False


def test_is_email_rejects_empty_local_part():
    assert validation.is_email('@gmail.com') is False


def test_is_email_rejects_leading_dot():
    assert validation.is_email('.a@example.com') is False


def test_is_email_rejects_local_part_longer_than_64():
    assert validation.is_email('a' * 65 + '@example.com') is False


def test_is_email_rejects_domain_longer_than_255():
    assert validation.is_email('a@' + 'b' * 256) is False


def test_is_email_rejects_address_longer_than_320():
    assert validation.is_email('a' * 250 + '@' + 'b' * 80 + '.com') is False


def test_is_email_rejects_consecutive_dots_in_local_part():
    assert validation.is_email('a..b@example.com') is False


def test_is_email_rejects_local_part_ending_with_dot():
    assert validation.is_email('a.@example.com') is False


def test_is_email_rejects_multiple_unescaped_at_signs():
    assert validation.is_email('a@b@example.com') is False


# is_credit_card

def test_is_credit_card_visa_any_type():
    assert validation.is_credit_card('4111111111111111') is True


def test_is_credit_card_visa_with_matching_type():
    assert validation.is_credit_card('4111111111111111', 'VISA') is True


def test_is_credit_card_visa_with_wrong_type():
    assert validation.is_credit_card('4111111111111111', 'MASTERCARD') is False


def test_is_credit_card_mastercard():
    assert validation.is_credit_card('5555555555554444', 'MASTERCARD') is True


def test_is_credit_card_american_express():
    assert validation.is_credit_card('378282246310005', 'AMERICAN_EXPRESS') is True


def test_is_credit_card_diners_club():
    assert validation.is_credit_card('30569309025904', 'DINERS_CLUB') is True


def test_is_credit_card_discover():
    assert validation.is_credit_card('6011111111111117', 'DISCOVER') is True


def test_is_credit_card_jcb():
    assert validation.is_credit_card('3530111333300000', 'JCB') is True


def test_is_credit_card_unknown_prefix_rejected():
    assert validation.is_credit_card('1234567890123456') is False


def test_is_credit_card_empty_string_rejected():
    assert validation.is_credit_card('') is False


def test_is_credit_card_none_rejected():
    assert validation.is_credit_card(None) is False


def test_is_credit_card_invalid_card_type_raises_key_error():
    with pytest.raises(KeyError):
        validation.is_credit_card('4111111111111111', 'NOPE')


def test_is_credit_card_lowercase_card_type_raises_key_error():
    with pytest.raises(KeyError):
        validation.is_credit_card('4111111111111111', 'visa')


# is_camel_case
# Note: the source combines the checks with 'or' instead of 'and'.

def test_is_camel_case_true_for_upper_camel():
    assert validation.is_camel_case('MyString') is True


def test_is_camel_case_true_for_lower_camel():
    assert validation.is_camel_case('myString') is True


def test_is_camel_case_true_with_trailing_digits():
    assert validation.is_camel_case('MyString2') is True


def test_is_camel_case_false_for_all_lowercase():
    assert validation.is_camel_case('mystring') is False


def test_is_camel_case_false_for_all_uppercase():
    assert validation.is_camel_case('MYSTRING') is False


def test_is_camel_case_false_when_starting_with_digit():
    assert validation.is_camel_case('1MyString') is False


def test_is_camel_case_false_for_string_with_space():
    assert validation.is_camel_case('My String') is False


def test_is_camel_case_false_for_empty_string():
    assert validation.is_camel_case('') is False


# is_snake_case
# Note: the source returns True for non-full strings, which contradicts the documented rules.

def test_is_snake_case_true_for_default_separator():
    assert validation.is_snake_case('foo_bar_baz') is True


def test_is_snake_case_true_with_trailing_digits():
    assert validation.is_snake_case('foo_bar2') is True


def test_is_snake_case_false_without_separator():
    assert validation.is_snake_case('foo') is False


def test_is_snake_case_false_when_starting_with_digit():
    assert validation.is_snake_case('1_foo') is False


def test_is_snake_case_false_for_empty_string():
    assert validation.is_snake_case('') is False


def test_is_snake_case_false_for_dash_separated_with_default_separator():
    assert validation.is_snake_case('foo-bar') is False


def test_is_snake_case_dash_separator_true():
    assert validation.is_snake_case('foo-bar', '-') is True


def test_is_snake_case_dash_separator_rejects_underscore_string():
    assert validation.is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_true():
    assert validation.is_snake_case('foo.bar', '.') is True


def test_is_snake_case_custom_separator_rejects_other_separator():
    assert validation.is_snake_case('foo_bar', '.') is False


# is_json

def test_is_json_true_for_object():
    assert validation.is_json('{"name": "Peter"}') is True


def test_is_json_true_for_array():
    assert validation.is_json('[1, 2, 3]') is True


def test_is_json_true_for_empty_object():
    assert validation.is_json('{}') is True


def test_is_json_true_for_empty_array():
    assert validation.is_json('[]') is True


def test_is_json_false_for_invalid_content():
    assert validation.is_json('{nope}') is False


def test_is_json_false_for_mismatched_brackets():
    assert validation.is_json('{"a": 1]') is False


def test_is_json_false_for_unclosed_array():
    assert validation.is_json('[1, 2') is False


def test_is_json_false_for_scalar_json_string():
    assert validation.is_json('"text"') is False


def test_is_json_false_for_scalar_number():
    assert validation.is_json('42') is False


def test_is_json_false_for_literal_null():
    assert validation.is_json('null') is False


def test_is_json_false_for_empty_string():
    assert validation.is_json('') is False


def test_is_json_false_for_none():
    assert validation.is_json(None) is False


# is_uuid

def test_is_uuid_true_for_canonical_string():
    assert validation.is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_true_for_uuid_object():
    assert validation.is_uuid(uuid.UUID('6f8aa2f9-686c-4ac3-8766-5712354a04cf')) is True


def test_is_uuid_false_for_hex_without_allow_hex():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_true_for_hex_with_allow_hex():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_true_for_hyphenated_with_allow_hex():
    assert validation.is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf', allow_hex=True) is True


def test_is_uuid_false_for_short_hex_with_allow_hex():
    assert validation.is_uuid('6f8aa2f9686c4ac3876657123', allow_hex=True) is False


def test_is_uuid_false_for_plain_text():
    assert validation.is_uuid('nope') is False


def test_is_uuid_false_for_empty_string():
    assert validation.is_uuid('') is False


def test_is_uuid_false_for_none():
    assert validation.is_uuid(None) is False


# is_ip_v4

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255'])
def test_is_ip_v4_true_for_valid_addresses(value):
    assert validation.is_ip_v4(value) is True


@pytest.mark.parametrize('value', ['nope', '1.2.3', '1.2.3.4.5', 'a.b.c.d', ''])
def test_is_ip_v4_false_for_malformed_addresses(value):
    assert validation.is_ip_v4(value) is False


@pytest.mark.parametrize('value', ['255.200.100.999', '256.1.1.1'])
def test_is_ip_v4_false_for_octet_out_of_range(value):
    assert validation.is_ip_v4(value) is False


def test_is_ip_v4_false_for_none():
    assert validation.is_ip_v4(None) is False


# is_ip_v6

def test_is_ip_v6_true_for_full_address():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_false_for_invalid_character():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


def test_is_ip_v6_false_for_ipv4_address():
    assert validation.is_ip_v6('1.2.3.4') is False


def test_is_ip_v6_false_for_empty_string():
    assert validation.is_ip_v6('') is False


def test_is_ip_v6_false_for_none():
    assert validation.is_ip_v6(None) is False


# is_ip

def test_is_ip_true_for_ipv4():
    assert validation.is_ip('255.200.100.75') is True


def test_is_ip_true_for_ipv6():
    assert validation.is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_false_for_incomplete_ipv4():
    assert validation.is_ip('1.2.3') is False


def test_is_ip_false_for_empty_string():
    assert validation.is_ip('') is False


def test_is_ip_false_for_none():
    assert validation.is_ip(None) is False


# is_isbn_10 / is_isbn_13 / is_isbn

def test_is_isbn_10_true_for_valid_digits():
    assert validation.is_isbn_10('1506715214') is True


def test_is_isbn_10_true_with_hyphens_normalized():
    assert validation.is_isbn_10('150-6715214') is True


def test_is_isbn_10_false_with_hyphens_when_not_normalized():
    assert validation.is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_false_for_bad_check_digit():
    assert validation.is_isbn_10('1506715215') is False


def test_is_isbn_10_accepts_x_check_digit():
    # '080442957X' is a valid ISBN-10 (weighted sum 330 is divisible by 11).
    assert validation.is_isbn_10('080442957X') is True


def test_is_isbn_10_false_for_wrong_length():
    assert validation.is_isbn_10('150671521') is False


def test_is_isbn_10_false_for_empty_string():
    assert validation.is_isbn_10('') is False


def test_is_isbn_10_raises_for_none():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(None)


def test_is_isbn_10_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(1506715214)


def test_is_isbn_13_true_for_valid_digits():
    assert validation.is_isbn_13('9780312498580') is True


def test_is_isbn_13_true_with_hyphens_normalized():
    assert validation.is_isbn_13('978-0312498580') is True


def test_is_isbn_13_false_with_hyphens_when_not_normalized():
    assert validation.is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_false_for_bad_check_digit():
    assert validation.is_isbn_13('9780312498581') is False


def test_is_isbn_13_false_for_non_digit_characters():
    assert validation.is_isbn_13('978031249858a') is False


def test_is_isbn_13_false_for_empty_string():
    assert validation.is_isbn_13('') is False


def test_is_isbn_13_raises_for_none():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_13(None)


def test_is_isbn_true_for_isbn_13():
    assert validation.is_isbn('9780312498580') is True


def test_is_isbn_true_for_isbn_10():
    assert validation.is_isbn('1506715214') is True


def test_is_isbn_true_for_hyphenated_isbn_13():
    assert validation.is_isbn('978-0312498580') is True


def test_is_isbn_true_for_hyphenated_isbn_10():
    assert validation.is_isbn('150-6715214') is True


def test_is_isbn_false_for_bad_check_digit():
    assert validation.is_isbn('9780312498581') is False


def test_is_isbn_false_for_hyphenated_when_not_normalized():
    assert validation.is_isbn('150-6715214', normalize=False) is False


def test_is_isbn_false_for_empty_string():
    assert validation.is_isbn('') is False


def test_is_isbn_raises_for_none():
    with pytest.raises(InvalidInputError):
        validation.is_isbn(None)


# __ISBNChecker (private helper)

def test_isbn_checker_rejects_none():
    with pytest.raises(InvalidInputError):
        ISBNChecker(None)


def test_isbn_checker_rejects_non_string():
    with pytest.raises(InvalidInputError):
        ISBNChecker(9780312498580)


def test_isbn_checker_normalize_removes_hyphens():
    assert ISBNChecker('978-0312', True).input_string == '9780312'


def test_isbn_checker_without_normalize_keeps_hyphens():
    assert ISBNChecker('978-0312', False).input_string == '978-0312'


def test_isbn_checker_is_isbn_13_valid():
    assert ISBNChecker('9780312498580').is_isbn_13() is True


def test_isbn_checker_is_isbn_13_wrong_length():
    assert ISBNChecker('123').is_isbn_13() is False


def test_isbn_checker_is_isbn_13_non_digit_characters():
    assert ISBNChecker('978031249858X').is_isbn_13() is False


def test_isbn_checker_is_isbn_10_valid():
    assert ISBNChecker('1506715214').is_isbn_10() is True


def test_isbn_checker_is_isbn_10_bad_check_digit():
    assert ISBNChecker('1506715215').is_isbn_10() is False


def test_isbn_checker_is_isbn_10_wrong_length():
    assert ISBNChecker('9780312498580').is_isbn_10() is False


def test_isbn_checker_is_isbn_10_non_digit_characters():
    assert ISBNChecker('abcdefghij').is_isbn_10() is False


# is_palindrome

@pytest.mark.parametrize('value', ['LOL', 'a', 'abba', 'a b a'])
def test_is_palindrome_true_for_palindromes(value):
    assert validation.is_palindrome(value) is True


@pytest.mark.parametrize('value', ['Lol', 'ROTFL', 'ab', 'Abba'])
def test_is_palindrome_false_for_non_palindromes(value):
    assert validation.is_palindrome(value) is False


def test_is_palindrome_ignore_case_true():
    assert validation.is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_ignore_case_for_mixed_case_word():
    assert validation.is_palindrome('Abba', ignore_case=True) is True


def test_is_palindrome_spaces_matter_by_default():
    assert validation.is_palindrome('never odd or even') is False


def test_is_palindrome_ignore_spaces_true():
    assert validation.is_palindrome('never odd or even', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_with_surrounding_spaces():
    assert validation.is_palindrome(' a ', ignore_spaces=True) is True


def test_is_palindrome_false_for_empty_string():
    assert validation.is_palindrome('') is False


def test_is_palindrome_false_for_spaces_only():
    assert validation.is_palindrome('   ') is False


def test_is_palindrome_false_for_none():
    assert validation.is_palindrome(None) is False


def test_is_palindrome_false_for_non_string():
    assert validation.is_palindrome(123) is False


# is_pangram

def test_is_pangram_true_for_classic_sentence():
    assert validation.is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_false_when_one_letter_missing():
    assert validation.is_pangram('the quick brown fox jumps over the lazy do') is False


def test_is_pangram_false_for_hello_world():
    assert validation.is_pangram('hello world') is False


def test_is_pangram_false_for_empty_string():
    assert validation.is_pangram('') is False


def test_is_pangram_false_for_spaces_only():
    assert validation.is_pangram('   ') is False


def test_is_pangram_false_for_none():
    assert validation.is_pangram(None) is False


# is_isogram

def test_is_isogram_true_for_long_isogram():
    assert validation.is_isogram('dermatoglyphics') is True


def test_is_isogram_true_for_single_character():
    assert validation.is_isogram('a') is True


def test_is_isogram_false_for_repeated_letters():
    assert validation.is_isogram('hello') is False


def test_is_isogram_false_for_double_letter():
    assert validation.is_isogram('aa') is False


def test_is_isogram_false_for_empty_string():
    assert validation.is_isogram('') is False


def test_is_isogram_false_for_none():
    assert validation.is_isogram(None) is False


# is_slug

def test_is_slug_true_for_hyphenated_words():
    assert validation.is_slug('my-blog-post-title') is True


def test_is_slug_true_for_single_character():
    assert validation.is_slug('a') is True


def test_is_slug_true_with_digits():
    assert validation.is_slug('a1-b2') is True


def test_is_slug_false_for_spaces_and_capitals():
    assert validation.is_slug('My blog post title') is False


def test_is_slug_false_for_trailing_separator():
    assert validation.is_slug('my-blog-') is False


def test_is_slug_false_for_leading_separator():
    assert validation.is_slug('-my-blog') is False


def test_is_slug_custom_separator_true():
    assert validation.is_slug('my_blog_post', '_') is True


def test_is_slug_custom_separator_rejects_other_separator():
    assert validation.is_slug('my-blog', '_') is False


def test_is_slug_false_for_empty_string():
    assert validation.is_slug('') is False


def test_is_slug_false_for_none():
    assert validation.is_slug(None) is False


# contains_html
# Note: the source raises for strings and would pass non-strings to the regex; the documented behaviour is the reverse.

def test_contains_html_true_for_strong_tag():
    assert validation.contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_true_for_script_tag():
    assert validation.contains_html('<script>alert(1)</script>') is True


def test_contains_html_false_for_plain_text():
    assert validation.contains_html('my string is not bold') is False


def test_contains_html_false_for_empty_string():
    assert validation.contains_html('') is False


def test_contains_html_raises_for_none():
    with pytest.raises(InvalidInputError):
        validation.contains_html(None)


def test_contains_html_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.contains_html(123)


# words_count

def test_words_count_simple_sentence():
    assert validation.words_count('hello world') == 2


def test_words_count_punctuation_separates_words():
    assert validation.words_count('one,two,three.stop') == 4


def test_words_count_symbols_only_is_zero():
    assert validation.words_count('! @ # % ... []') == 0


def test_words_count_empty_string_is_zero():
    assert validation.words_count('') == 0


def test_words_count_whitespace_only_is_zero():
    assert validation.words_count('   ') == 0


def test_words_count_multiple_spaces_between_words():
    assert validation.words_count('hello   world') == 2


def test_words_count_leading_and_trailing_spaces():
    assert validation.words_count('  hello world  ') == 2


def test_words_count_raises_for_none():
    with pytest.raises(InvalidInputError):
        validation.words_count(None)


def test_words_count_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.words_count(123)

import uuid

import pytest

import string_utils.validation as validation
from string_utils.errors import InvalidInputError

ISBNChecker = getattr(validation, '__ISBNChecker')

EXPECTED_PUBLIC_API = [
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


# __all__ and module surface

def test_all_exports_exact_public_api():
    assert sorted(validation.__all__) == sorted(EXPECTED_PUBLIC_API)


def test_all_exports_are_callable():
    for name in validation.__all__:
        assert callable(getattr(validation, name)), name


# is_string

def test_is_string_true_for_str():
    assert validation.is_string('foo') is True


def test_is_string_true_for_empty_str():
    assert validation.is_string('') is True


def test_is_string_false_for_bytes():
    assert validation.is_string(b'foo') is False


def test_is_string_false_for_none():
    assert validation.is_string(None) is False


def test_is_string_false_for_int():
    assert validation.is_string(42) is False


# is_full_string

def test_is_full_string_true_for_text():
    assert validation.is_full_string('hello') is True


def test_is_full_string_true_for_padded_text():
    assert validation.is_full_string('  hi  ') is True


def test_is_full_string_true_for_digit_zero():
    assert validation.is_full_string('0') is True


def test_is_full_string_false_for_empty_string():
    assert validation.is_full_string('') is False


def test_is_full_string_false_for_single_space():
    assert validation.is_full_string(' ') is False


def test_is_full_string_false_for_mixed_whitespace():
    assert validation.is_full_string(' \t\n ') is False


def test_is_full_string_false_for_none():
    assert validation.is_full_string(None) is False


# is_number

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '+1', '1e3'])
def test_is_number_true_for_valid_numbers(value):
    assert validation.is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', 'abc', ''])
def test_is_number_false_for_non_numeric_strings(value):
    assert validation.is_number(value) is False


def test_is_number_raises_for_non_string_input():
    with pytest.raises(InvalidInputError):
        validation.is_number(42)


# is_integer

def test_is_integer_true_for_plain_integer():
    assert validation.is_integer('42') is True


def test_is_integer_false_for_decimal_string():
    assert validation.is_integer('42.0') is False


def test_is_integer_false_for_non_numeric_string():
    assert validation.is_integer('abc') is False


# is_decimal

def test_is_decimal_true_for_decimal_string():
    assert validation.is_decimal('42.0') is True


def test_is_decimal_false_for_integer_string():
    assert validation.is_decimal('42') is False


def test_is_decimal_false_for_non_numeric_string():
    assert validation.is_decimal('abc') is False


# is_url

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_true_for_valid_urls(value):
    assert validation.is_url(value) is True


def test_is_url_false_for_leading_dot():
    assert validation.is_url('.mysite.com') is False


def test_is_url_false_for_empty_string():
    assert validation.is_url('') is False


def test_is_url_false_for_none():
    assert validation.is_url(None) is False


def test_is_url_allowed_scheme_matching_is_true():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=['http']) is True


def test_is_url_allowed_scheme_not_listed_is_false():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=['https']) is False


def test_is_url_allowed_scheme_any_of_list_is_true():
    assert validation.is_url('https://mysite.com', allowed_schemes=['ftp', 'https']) is True


def test_is_url_https_is_not_allowed_when_only_http_listed():
    # 'https' must not be accepted when only 'http' is an allowed scheme.
    assert validation.is_url('https://mysite.com', allowed_schemes=['http']) is False


def test_is_url_empty_allowed_schemes_accepts_any_scheme():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=[]) is True


# is_email

def test_is_email_true_for_simple_address():
    assert validation.is_email('my.email@the-provider.com') is True


def test_is_email_false_for_missing_local_part():
    assert validation.is_email('@gmail.com') is False


def test_is_email_false_for_leading_dot():
    assert validation.is_email('.leading@example.com') is False


def test_is_email_false_for_trailing_dot_in_local_part():
    assert validation.is_email('a.@example.com') is False


def test_is_email_false_for_consecutive_dots_in_local_part():
    assert validation.is_email('a..b@example.com') is False


def test_is_email_false_for_missing_at_sign():
    assert validation.is_email('no-at-sign.com') is False


def test_is_email_false_for_empty_domain():
    assert validation.is_email('user@') is False


def test_is_email_false_for_unquoted_space():
    assert validation.is_email('john doe@example.com') is False


def test_is_email_false_for_multiple_unescaped_at_signs():
    assert validation.is_email('a@b@example.com') is False


def test_is_email_true_for_local_part_of_64_chars():
    assert validation.is_email('a' * 64 + '@example.com') is True


def test_is_email_false_for_local_part_of_65_chars():
    assert validation.is_email('a' * 65 + '@example.com') is False


def test_is_email_false_for_domain_part_of_256_chars():
    assert validation.is_email('a@' + 'b' * 256) is False


def test_is_email_false_for_total_length_over_320():
    assert validation.is_email('a' * 321) is False


def test_is_email_true_for_quoted_local_part_with_space():
    assert validation.is_email('"john doe"@example.com') is True


def test_is_email_true_for_escaped_space_in_local_part():
    assert validation.is_email('john\\ doe@example.com') is True


def test_is_email_true_for_escaped_at_sign_inside_quotes():
    assert validation.is_email('"a@b"@example.com') is True


def test_is_email_false_for_empty_string():
    assert validation.is_email('') is False


def test_is_email_false_for_none():
    assert validation.is_email(None) is False


# is_credit_card

def test_is_credit_card_true_for_visa_number_any_type():
    assert validation.is_credit_card('4111111111111111') is True


def test_is_credit_card_true_for_mastercard_number_any_type():
    assert validation.is_credit_card('5555555555554444') is True


def test_is_credit_card_true_for_amex_number_any_type():
    assert validation.is_credit_card('378282246310005') is True


def test_is_credit_card_false_for_unknown_number():
    assert validation.is_credit_card('1234567890123456') is False


def test_is_credit_card_false_for_empty_string():
    assert validation.is_credit_card('') is False


def test_is_credit_card_true_when_number_matches_given_type():
    assert validation.is_credit_card('4111111111111111', 'VISA') is True


def test_is_credit_card_false_when_number_does_not_match_given_type():
    assert validation.is_credit_card('5555555555554444', 'VISA') is False


def test_is_credit_card_raises_key_error_for_unknown_card_type():
    with pytest.raises(KeyError, match='Invalid card type'):
        validation.is_credit_card('4111111111111111', 'NOT_A_CARD')


# is_camel_case

def test_is_camel_case_true_for_pascal_case():
    assert validation.is_camel_case('MyString') is True


def test_is_camel_case_true_for_lower_camel_case():
    assert validation.is_camel_case('myString') is True


def test_is_camel_case_false_for_lowercase_only():
    assert validation.is_camel_case('mystring') is False


def test_is_camel_case_false_for_string_with_space():
    assert validation.is_camel_case('My String') is False


def test_is_camel_case_false_for_uppercase_only():
    assert validation.is_camel_case('UPPER') is False


def test_is_camel_case_false_for_empty_string():
    assert validation.is_camel_case('') is False


# is_snake_case

def test_is_snake_case_true_for_default_separator():
    assert validation.is_snake_case('foo_bar_baz') is True


def test_is_snake_case_true_for_mixed_case_letters():
    assert validation.is_snake_case('Foo_bar') is True


def test_is_snake_case_true_for_explicit_underscore_separator():
    assert validation.is_snake_case('foo_bar', '_') is True


def test_is_snake_case_false_without_separator():
    assert validation.is_snake_case('foo') is False


def test_is_snake_case_false_for_leading_digit():
    assert validation.is_snake_case('1_foo') is False


def test_is_snake_case_false_for_dash_with_default_separator():
    assert validation.is_snake_case('foo-bar') is False


def test_is_snake_case_true_for_dash_separator():
    assert validation.is_snake_case('foo-bar-baz', '-') is True


def test_is_snake_case_true_for_custom_separator():
    assert validation.is_snake_case('foo.bar', '.') is True


def test_is_snake_case_false_when_custom_separator_absent():
    assert validation.is_snake_case('foo_bar', '.') is False


def test_is_snake_case_false_for_empty_string():
    assert validation.is_snake_case('') is False


# is_json

@pytest.mark.parametrize('value', ['{"name": "Peter"}', '[1, 2, 3]', '{}', '[]'])
def test_is_json_true_for_valid_object_or_array(value):
    assert validation.is_json(value) is True


@pytest.mark.parametrize('value', ['{nope}', '{"a":', '42', '"text"', ''])
def test_is_json_false_for_invalid_or_non_container_json(value):
    assert validation.is_json(value) is False


# is_uuid

def test_is_uuid_true_for_hyphenated_uuid():
    assert validation.is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_false_for_hex_without_hyphens_by_default():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_true_for_hex_when_allowed():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_true_for_hyphenated_uuid_when_hex_allowed():
    assert validation.is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf', allow_hex=True) is True


def test_is_uuid_true_for_uuid_object():
    assert validation.is_uuid(uuid.UUID('6f8aa2f9-686c-4ac3-8766-5712354a04cf')) is True


def test_is_uuid_false_for_non_uuid_text():
    assert validation.is_uuid('not-a-uuid') is False


def test_is_uuid_false_for_hex_one_char_short_when_allowed():
    assert validation.is_uuid('a' * 31, allow_hex=True) is False


def test_is_uuid_false_for_none():
    assert validation.is_uuid(None) is False


# is_ip_v4

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255'])
def test_is_ip_v4_true_for_valid_addresses(value):
    assert validation.is_ip_v4(value) is True


@pytest.mark.parametrize('value', ['256.0.0.1', '255.200.100.999'])
def test_is_ip_v4_false_for_octet_out_of_range(value):
    assert validation.is_ip_v4(value) is False


@pytest.mark.parametrize('value', ['nope', '1.2.3', '1.2.3.4.5', ''])
def test_is_ip_v4_false_for_wrong_shape(value):
    assert validation.is_ip_v4(value) is False


# is_ip_v6

def test_is_ip_v6_true_for_valid_address():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_false_for_invalid_character():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


def test_is_ip_v6_false_for_plain_text():
    assert validation.is_ip_v6('nope') is False


def test_is_ip_v6_false_for_empty_string():
    assert validation.is_ip_v6('') is False


# is_ip

def test_is_ip_true_for_v4_address():
    assert validation.is_ip('255.200.100.75') is True


def test_is_ip_true_for_v6_address():
    assert validation.is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_false_for_short_dotted_string():
    assert validation.is_ip('1.2.3') is False


def test_is_ip_false_for_plain_text():
    assert validation.is_ip('nope') is False


def test_is_ip_false_for_empty_string():
    assert validation.is_ip('') is False


# ISBN checker (private helper)

def test_isbn_checker_rejects_non_string_input():
    with pytest.raises(InvalidInputError):
        ISBNChecker(1506715214)


def test_isbn_checker_normalize_removes_hyphens():
    assert ISBNChecker('150-6715214').input_string == '1506715214'


def test_isbn_checker_without_normalize_keeps_hyphens():
    assert ISBNChecker('150-6715214', normalize=False).input_string == '150-6715214'


def test_isbn_checker_is_isbn_10_true_for_valid_checksum():
    assert ISBNChecker('1506715214').is_isbn_10() is True


def test_isbn_checker_is_isbn_13_true_for_valid_checksum():
    assert ISBNChecker('9780312498580').is_isbn_13() is True


def test_isbn_checker_is_isbn_10_false_for_thirteen_digits():
    assert ISBNChecker('9780312498580').is_isbn_10() is False


def test_isbn_checker_is_isbn_13_false_for_ten_digits():
    assert ISBNChecker('1506715214').is_isbn_13() is False


def test_isbn_checker_is_isbn_10_false_for_non_digit_characters():
    assert ISBNChecker('abcdefghij').is_isbn_10() is False


def test_isbn_checker_is_isbn_13_false_for_non_digit_characters():
    assert ISBNChecker('978031249858A').is_isbn_13() is False


# is_isbn_10

def test_is_isbn_10_true_for_valid_isbn():
    assert validation.is_isbn_10('1506715214') is True


def test_is_isbn_10_true_with_hyphens_when_normalized():
    assert validation.is_isbn_10('150-6715214') is True


def test_is_isbn_10_false_with_hyphens_when_not_normalized():
    assert validation.is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_false_for_bad_checksum():
    assert validation.is_isbn_10('1506715215') is False


def test_is_isbn_10_false_for_wrong_length():
    assert validation.is_isbn_10('150671521') is False


def test_is_isbn_10_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(1506715214)


# is_isbn_13

def test_is_isbn_13_true_for_valid_isbn():
    assert validation.is_isbn_13('9780312498580') is True


def test_is_isbn_13_true_with_hyphens_when_normalized():
    assert validation.is_isbn_13('978-0312498580') is True


def test_is_isbn_13_true_with_all_hyphens_when_normalized():
    assert validation.is_isbn_13('978-0-312-49858-0') is True


def test_is_isbn_13_false_with_hyphens_when_not_normalized():
    assert validation.is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_false_for_bad_checksum():
    assert validation.is_isbn_13('9780312498581') is False


def test_is_isbn_13_false_for_non_digit_characters():
    assert validation.is_isbn_13('978031249858A') is False


def test_is_isbn_13_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_13(9780312498580)


# is_isbn

def test_is_isbn_true_for_valid_isbn_13():
    assert validation.is_isbn('9780312498580') is True


def test_is_isbn_true_for_valid_isbn_10():
    assert validation.is_isbn('1506715214') is True


def test_is_isbn_false_for_invalid_checksum():
    assert validation.is_isbn('1506715215') is False


def test_is_isbn_false_for_wrong_length():
    assert validation.is_isbn('12345') is False


def test_is_isbn_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_isbn(None)


# is_palindrome

def test_is_palindrome_true_for_uppercase_palindrome():
    assert validation.is_palindrome('LOL') is True


def test_is_palindrome_true_for_even_length_palindrome():
    assert validation.is_palindrome('otto') is True


def test_is_palindrome_true_for_single_character():
    assert validation.is_palindrome('a') is True


def test_is_palindrome_false_for_mixed_case_by_default():
    assert validation.is_palindrome('Lol') is False


def test_is_palindrome_true_for_mixed_case_when_ignoring_case():
    assert validation.is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_false_for_non_palindrome():
    assert validation.is_palindrome('ROTFL') is False


def test_is_palindrome_false_for_spaces_by_default():
    assert validation.is_palindrome('i topi non avevano nipoti') is False


def test_is_palindrome_true_when_ignoring_spaces():
    assert validation.is_palindrome('i topi non avevano nipoti', ignore_spaces=True) is True


def test_is_palindrome_false_when_ignoring_spaces_still_not_palindrome():
    assert validation.is_palindrome('a b', ignore_spaces=True) is False


def test_is_palindrome_false_for_empty_string():
    assert validation.is_palindrome('') is False


def test_is_palindrome_false_for_whitespace_only():
    assert validation.is_palindrome('   ') is False


# is_pangram

def test_is_pangram_true_for_classic_pangram():
    assert validation.is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_true_for_alphabet_without_spaces():
    assert validation.is_pangram('abcdefghijklmnopqrstuvwxyz') is True


def test_is_pangram_false_when_one_letter_missing():
    assert validation.is_pangram('the quick brown fox jumps over the lazy do') is False


def test_is_pangram_false_for_plain_sentence():
    assert validation.is_pangram('hello world') is False


def test_is_pangram_false_for_empty_string():
    assert validation.is_pangram('') is False


# is_isogram

def test_is_isogram_true_for_isogram_word():
    assert validation.is_isogram('dermatoglyphics') is True


def test_is_isogram_false_for_repeated_letters():
    assert validation.is_isogram('hello') is False


def test_is_isogram_true_for_single_character():
    assert validation.is_isogram('a') is True


def test_is_isogram_false_for_empty_string():
    assert validation.is_isogram('') is False


# is_slug

def test_is_slug_true_for_hyphenated_slug():
    assert validation.is_slug('my-blog-post-title') is True


def test_is_slug_true_for_single_character():
    assert validation.is_slug('a') is True


def test_is_slug_false_for_title_with_spaces_and_capitals():
    assert validation.is_slug('My blog post title') is False


def test_is_slug_false_for_leading_separator():
    assert validation.is_slug('-blog') is False


def test_is_slug_false_for_trailing_separator():
    assert validation.is_slug('blog-') is False


def test_is_slug_false_for_default_separator_used_with_underscore():
    assert validation.is_slug('my_blog') is False


def test_is_slug_true_for_custom_underscore_separator():
    assert validation.is_slug('my_blog_post', '_') is True


def test_is_slug_false_for_hyphen_when_underscore_separator_given():
    assert validation.is_slug('my-blog', '_') is False


def test_is_slug_false_for_empty_string():
    assert validation.is_slug('') is False


# contains_html

def test_contains_html_true_for_strong_tag():
    assert validation.contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_true_for_tag_with_attribute():
    assert validation.contains_html('<div class="x">hi</div>') is True


def test_contains_html_false_for_plain_text():
    assert validation.contains_html('my string is not bold') is False


def test_contains_html_false_for_less_than_comparison():
    assert validation.contains_html('a < b') is False


def test_contains_html_false_for_empty_string():
    assert validation.contains_html('') is False


def test_contains_html_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.contains_html(123)


def test_contains_html_raises_for_none():
    with pytest.raises(InvalidInputError):
        validation.contains_html(None)


# words_count

def test_words_count_two_words_separated_by_space():
    assert validation.words_count('hello world') == 2


def test_words_count_punctuation_separates_words():
    assert validation.words_count('one,two,three.stop') == 4


def test_words_count_zero_for_symbols_only():
    assert validation.words_count('! @ # % ... []') == 0


def test_words_count_counts_digits_as_words():
    assert validation.words_count('a1 b2') == 2


def test_words_count_zero_for_empty_string():
    assert validation.words_count('') == 0


def test_words_count_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.words_count(None)

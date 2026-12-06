import pytest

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
    is_palindrome,
    is_isbn,
    is_isbn_13,
    contains_html,
    words_count,
)


# is_string

def test_is_string_str_input_returns_true():
    assert is_string('foo') is True


def test_is_string_bytes_input_returns_false():
    assert is_string(b'foo') is False


def test_is_string_int_input_returns_false():
    assert is_string(123) is False


def test_is_string_empty_string_returns_true():
    assert is_string('') is True


# is_full_string

def test_is_full_string_none_returns_false():
    assert is_full_string(None) is False


def test_is_full_string_empty_string_returns_false():
    assert is_full_string('') is False


def test_is_full_string_spaces_only_returns_false():
    assert is_full_string(' ') is False


def test_is_full_string_non_space_text_returns_true():
    assert is_full_string('hello') is True


def test_is_full_string_text_with_surrounding_spaces_returns_true():
    assert is_full_string('  a  ') is True


# is_number

def test_is_number_unsigned_integer_returns_true():
    assert is_number('42') is True


def test_is_number_unsigned_decimal_returns_true():
    assert is_number('19.99') is True


def test_is_number_negative_decimal_returns_true():
    assert is_number('-9.12') is True


def test_is_number_positive_signed_integer_returns_true():
    assert is_number('+1') is True


def test_is_number_negative_integer_returns_true():
    assert is_number('-2') is True


def test_is_number_scientific_notation_returns_true():
    assert is_number('1e3') is True


def test_is_number_space_separated_digits_returns_false():
    assert is_number('1 2 3') is False


def test_is_number_letters_returns_false():
    assert is_number('abc') is False


# is_integer

def test_is_integer_unsigned_integer_returns_true():
    assert is_integer('42') is True


def test_is_integer_decimal_returns_false():
    assert is_integer('42.0') is False


def test_is_integer_negative_integer_returns_true():
    assert is_integer('-42') is True


def test_is_integer_positive_signed_integer_returns_true():
    assert is_integer('+7') is True


def test_is_integer_scientific_notation_returns_true():
    assert is_integer('1e3') is True


def test_is_integer_letters_returns_false():
    assert is_integer('abc') is False


# is_decimal

def test_is_decimal_decimal_string_returns_true():
    assert is_decimal('42.0') is True


def test_is_decimal_integer_string_returns_false():
    assert is_decimal('42') is False


def test_is_decimal_negative_decimal_returns_true():
    assert is_decimal('-9.12') is True


def test_is_decimal_letters_returns_false():
    assert is_decimal('abc') is False


# is_url

def test_is_url_http_url_returns_true():
    assert is_url('http://www.mysite.com') is True


def test_is_url_https_url_returns_true():
    assert is_url('https://mysite.com') is True


def test_is_url_leading_dot_domain_returns_false():
    assert is_url('.mysite.com') is False


def test_is_url_allowed_schemes_matching_returns_true():
    assert is_url('https://mysite.com', allowed_schemes=['https']) is True


def test_is_url_allowed_schemes_not_matching_returns_false():
    assert is_url('http://www.mysite.com', allowed_schemes=['https']) is False


# is_email

def test_is_email_valid_address_returns_true():
    assert is_email('my.email@the-provider.com') is True


def test_is_email_missing_local_part_returns_false():
    assert is_email('@gmail.com') is False


# is_credit_card

def test_is_credit_card_visa_number_with_visa_type_returns_true():
    assert is_credit_card('4111111111111111', card_type='VISA') is True


def test_is_credit_card_visa_number_with_mastercard_type_returns_false():
    assert is_credit_card('4111111111111111', card_type='MASTERCARD') is False


def test_is_credit_card_non_numeric_string_returns_false():
    assert is_credit_card('abcd') is False


# is_camel_case

def test_is_camel_case_upper_then_lower_returns_true():
    assert is_camel_case('MyString') is True


def test_is_camel_case_lower_first_returns_true():
    assert is_camel_case('myString') is True


def test_is_camel_case_all_lowercase_returns_false():
    assert is_camel_case('mystring') is False


def test_is_camel_case_all_uppercase_returns_false():
    assert is_camel_case('MYSTRING') is False


def test_is_camel_case_with_digits_after_letters_returns_true():
    assert is_camel_case('myString2') is True


def test_is_camel_case_starts_with_number_returns_false():
    assert is_camel_case('1myString') is False


def test_is_camel_case_contains_space_returns_false():
    assert is_camel_case('My String') is False


# is_snake_case

def test_is_snake_case_underscore_separated_returns_true():
    assert is_snake_case('foo_bar_baz') is True


def test_is_snake_case_no_separator_returns_false():
    assert is_snake_case('foo') is False


def test_is_snake_case_custom_separator_returns_true():
    assert is_snake_case('foo-bar', separator='-') is True


def test_is_snake_case_default_separator_rejects_custom_separator_string():
    assert is_snake_case('foo-bar') is False


def test_is_snake_case_mixed_case_letters_returns_true():
    assert is_snake_case('Foo_Bar') is True


def test_is_snake_case_starts_with_number_returns_false():
    assert is_snake_case('1foo_bar') is False


def test_is_snake_case_contains_space_returns_false():
    assert is_snake_case('foo bar') is False


# is_json

def test_is_json_object_returns_true():
    assert is_json('{"name": "Peter"}') is True


def test_is_json_array_returns_true():
    assert is_json('[1, 2, 3]') is True


def test_is_json_invalid_returns_false():
    assert is_json('{nope}') is False


# is_uuid

def test_is_uuid_hyphenated_uuid_returns_true():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_hex_without_allow_hex_returns_false():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_hex_with_allow_hex_returns_true():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_plain_text_returns_false():
    assert is_uuid('nope') is False


# is_ip_v4

def test_is_ip_v4_valid_address_returns_true():
    assert is_ip_v4('255.200.100.75') is True


def test_is_ip_v4_non_ip_returns_false():
    assert is_ip_v4('nope') is False


def test_is_ip_v4_octet_out_of_range_returns_false():
    assert is_ip_v4('255.200.100.999') is False


# is_ip_v6

def test_is_ip_v6_valid_address_returns_true():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_invalid_character_returns_false():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


# is_palindrome

def test_is_palindrome_uppercase_palindrome_returns_true():
    assert is_palindrome('LOL') is True


def test_is_palindrome_mixed_case_default_returns_false():
    assert is_palindrome('Lol') is False


def test_is_palindrome_mixed_case_ignore_case_returns_true():
    assert is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_non_palindrome_returns_false():
    assert is_palindrome('ROTFL') is False


def test_is_palindrome_spaces_matter_by_default_returns_false():
    assert is_palindrome('ab a') is False


def test_is_palindrome_ignore_spaces_returns_true():
    assert is_palindrome('ab a', ignore_spaces=True) is True


# is_isbn (ISBN-10 documentation)

def test_is_isbn_valid_isbn10_returns_true():
    assert is_isbn('1506715214') is True


def test_is_isbn_hyphenated_isbn10_normalized_returns_true():
    assert is_isbn('150-6715214') is True


def test_is_isbn_hyphenated_isbn10_not_normalized_returns_false():
    assert is_isbn('150-6715214', normalize=False) is False


# is_isbn_13

def test_is_isbn_13_valid_returns_true():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_hyphenated_normalized_returns_true():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_hyphenated_not_normalized_returns_false():
    assert is_isbn_13('978-0312498580', normalize=False) is False


# contains_html

def test_contains_html_with_tags_returns_true():
    assert contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_plain_text_returns_false():
    assert contains_html('my string is not bold') is False


# words_count

def test_words_count_two_words_returns_2():
    assert words_count('hello world') == 2


def test_words_count_punctuation_separated_returns_4():
    assert words_count('one,two,three.stop') == 4


def test_words_count_only_symbols_returns_0():
    assert words_count('! @ # % ... []') == 0

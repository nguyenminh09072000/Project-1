import pytest

from string_utils.validation import (
    contains_html,
    is_camel_case,
    is_decimal,
    is_email,
    is_full_string,
    is_integer,
    is_ip_v4,
    is_ip_v6,
    is_isbn_13,
    is_json,
    is_number,
    is_palindrome,
    is_snake_case,
    is_string,
    is_url,
    is_uuid,
    words_count,
)


# is_string

def test_is_string_str_literal_returns_true():
    assert is_string('foo') is True


def test_is_string_bytes_returns_false():
    assert is_string(b'foo') is False


def test_is_string_empty_string_returns_true():
    assert is_string('') is True


def test_is_string_int_returns_false():
    assert is_string(42) is False


def test_is_string_none_returns_false():
    assert is_string(None) is False


# is_full_string

def test_is_full_string_none_returns_false():
    assert is_full_string(None) is False


def test_is_full_string_empty_returns_false():
    assert is_full_string('') is False


def test_is_full_string_only_spaces_returns_false():
    assert is_full_string(' ') is False


def test_is_full_string_word_returns_true():
    assert is_full_string('hello') is True


def test_is_full_string_surrounded_by_spaces_returns_true():
    assert is_full_string('  x  ') is True


# is_number

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '1e3', '+1', '-2', '3.3'])
def test_is_number_valid_numbers_return_true(value):
    assert is_number(value) is True


def test_is_number_space_separated_digits_returns_false():
    assert is_number('1 2 3') is False


# is_integer

def test_is_integer_plain_digits_returns_true():
    assert is_integer('42') is True


def test_is_integer_decimal_point_returns_false():
    assert is_integer('42.0') is False


def test_is_integer_signed_positive_returns_true():
    assert is_integer('+1') is True


def test_is_integer_signed_negative_returns_true():
    assert is_integer('-3') is True


# is_decimal

def test_is_decimal_with_fraction_returns_true():
    assert is_decimal('42.0') is True


def test_is_decimal_without_fraction_returns_false():
    assert is_decimal('42') is False


def test_is_decimal_signed_returns_true():
    assert is_decimal('-9.12') is True


# is_url

def test_is_url_http_returns_true():
    assert is_url('http://www.mysite.com') is True


def test_is_url_https_returns_true():
    assert is_url('https://mysite.com') is True


def test_is_url_leading_dot_returns_false():
    assert is_url('.mysite.com') is False


def test_is_url_default_schemes_accepts_ftp():
    assert is_url('ftp://example.com') is True


def test_is_url_allowed_schemes_includes_scheme_returns_true():
    assert is_url('ftp://example.com', allowed_schemes=['ftp']) is True


def test_is_url_allowed_schemes_excludes_scheme_returns_false():
    assert is_url('ftp://example.com', allowed_schemes=['http', 'https']) is False


# is_email

def test_is_email_valid_address_returns_true():
    assert is_email('my.email@the-provider.com') is True


def test_is_email_missing_local_part_returns_false():
    assert is_email('@gmail.com') is False


# is_camel_case

def test_is_camel_case_upper_start_returns_true():
    assert is_camel_case('MyString') is True


def test_is_camel_case_lower_start_returns_true():
    assert is_camel_case('myString') is True


def test_is_camel_case_all_lowercase_returns_false():
    assert is_camel_case('mystring') is False


def test_is_camel_case_all_uppercase_returns_false():
    assert is_camel_case('MYSTRING') is False


def test_is_camel_case_trailing_digits_returns_true():
    assert is_camel_case('MyString2') is True


def test_is_camel_case_leading_digit_returns_false():
    assert is_camel_case('1MyString') is False


def test_is_camel_case_contains_space_returns_false():
    assert is_camel_case('My String') is False


# is_snake_case

def test_is_snake_case_underscore_separated_returns_true():
    assert is_snake_case('foo_bar_baz') is True


def test_is_snake_case_no_separator_returns_false():
    assert is_snake_case('foo') is False


def test_is_snake_case_leading_digit_returns_false():
    assert is_snake_case('1foo_bar') is False


def test_is_snake_case_custom_separator_returns_true():
    assert is_snake_case('foo-bar', separator='-') is True


def test_is_snake_case_default_separator_rejects_hyphen():
    assert is_snake_case('foo-bar') is False


def test_is_snake_case_uppercase_letters_returns_true():
    assert is_snake_case('FOO_BAR') is True


def test_is_snake_case_contains_space_returns_false():
    assert is_snake_case('foo bar_baz') is False


# is_json

def test_is_json_object_returns_true():
    assert is_json('{"name": "Peter"}') is True


def test_is_json_array_returns_true():
    assert is_json('[1, 2, 3]') is True


def test_is_json_invalid_returns_false():
    assert is_json('{nope}') is False


# is_uuid

def test_is_uuid_canonical_form_returns_true():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_hex_without_allow_hex_returns_false():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_hex_with_allow_hex_returns_true():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_non_uuid_text_returns_false():
    assert is_uuid('nope') is False


# is_ip_v4

def test_is_ip_v4_valid_address_returns_true():
    assert is_ip_v4('255.200.100.75') is True


def test_is_ip_v4_text_returns_false():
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


def test_is_palindrome_ignore_case_returns_true():
    assert is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_non_palindrome_returns_false():
    assert is_palindrome('ROTFL') is False


def test_is_palindrome_spaces_matter_by_default():
    assert is_palindrome('ab a') is False


def test_is_palindrome_ignore_spaces_returns_true():
    assert is_palindrome('ab a', ignore_spaces=True) is True


# contains_html

def test_contains_html_with_tag_returns_true():
    assert contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_plain_text_returns_false():
    assert contains_html('my string is not bold') is False


# words_count

def test_words_count_two_words_returns_two():
    result = words_count('hello world')
    assert isinstance(result, int)
    assert result == 2


def test_words_count_punctuation_separated_returns_four():
    assert words_count('one,two,three.stop') == 4


def test_words_count_only_symbols_returns_zero():
    assert words_count('! @ # % ... []') == 0


# is_isbn_13

def test_is_isbn_13_plain_digits_returns_true():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_hyphenated_normalized_returns_true():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_hyphenated_not_normalized_returns_false():
    assert is_isbn_13('978-0312498580', normalize=False) is False

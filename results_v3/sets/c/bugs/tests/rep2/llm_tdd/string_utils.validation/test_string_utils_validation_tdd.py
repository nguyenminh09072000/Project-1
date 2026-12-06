import pytest

from string_utils.validation import (
    contains_html,
    is_camel_case,
    is_credit_card,
    is_decimal,
    is_email,
    is_full_string,
    is_integer,
    is_ip,
    is_ip_v4,
    is_ip_v6,
    is_isbn,
    is_isbn_10,
    is_isbn_13,
    is_isogram,
    is_json,
    is_number,
    is_palindrome,
    is_pangram,
    is_slug,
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


def test_is_string_none_returns_false():
    assert is_string(None) is False


def test_is_string_integer_returns_false():
    assert is_string(1) is False


# is_full_string

def test_is_full_string_none_returns_false():
    assert is_full_string(None) is False


def test_is_full_string_empty_returns_false():
    assert is_full_string('') is False


def test_is_full_string_only_space_returns_false():
    assert is_full_string(' ') is False


def test_is_full_string_word_returns_true():
    assert is_full_string('hello') is True


def test_is_full_string_word_with_surrounding_spaces_returns_true():
    assert is_full_string('  hello  ') is True


# is_number

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '1e3', '+1', '-3.3', '3.3', '1e5'])
def test_is_number_valid_numbers_return_true(value):
    assert is_number(value) is True


def test_is_number_separated_digits_returns_false():
    assert is_number('1 2 3') is False


def test_is_number_non_numeric_text_returns_false():
    assert is_number('nope') is False


# is_integer

def test_is_integer_unsigned_integer_returns_true():
    assert is_integer('42') is True


def test_is_integer_signed_integer_returns_true():
    assert is_integer('-42') is True


def test_is_integer_decimal_returns_false():
    assert is_integer('42.0') is False


def test_is_integer_non_numeric_text_returns_false():
    assert is_integer('abc') is False


# is_decimal

def test_is_decimal_decimal_returns_true():
    assert is_decimal('42.0') is True


def test_is_decimal_signed_decimal_returns_true():
    assert is_decimal('-9.12') is True


def test_is_decimal_integer_returns_false():
    assert is_decimal('42') is False


def test_is_decimal_non_numeric_text_returns_false():
    assert is_decimal('abc') is False


# is_url

def test_is_url_http_url_returns_true():
    assert is_url('http://www.mysite.com') is True


def test_is_url_https_url_returns_true():
    assert is_url('https://mysite.com') is True


def test_is_url_missing_scheme_returns_false():
    assert is_url('.mysite.com') is False


def test_is_url_allowed_schemes_matching_returns_true():
    assert is_url('https://mysite.com', allowed_schemes=['https']) is True


def test_is_url_allowed_schemes_not_matching_returns_false():
    assert is_url('http://www.mysite.com', allowed_schemes=['https']) is False


def test_is_url_allowed_schemes_list_containing_scheme_returns_true():
    assert is_url('http://www.mysite.com', allowed_schemes=['http', 'https']) is True


# is_email

def test_is_email_valid_email_returns_true():
    assert is_email('my.email@the-provider.com') is True


def test_is_email_missing_local_part_returns_false():
    assert is_email('@gmail.com') is False


# is_credit_card

def test_is_credit_card_non_numeric_text_returns_false():
    assert is_credit_card('hello') is False


def test_is_credit_card_empty_string_returns_false():
    assert is_credit_card('') is False


# is_camel_case

def test_is_camel_case_upper_initial_returns_true():
    assert is_camel_case('MyString') is True


def test_is_camel_case_lower_initial_returns_true():
    assert is_camel_case('myString') is True


def test_is_camel_case_with_trailing_digits_returns_true():
    assert is_camel_case('MyString2') is True


def test_is_camel_case_only_lowercase_returns_false():
    assert is_camel_case('mystring') is False


def test_is_camel_case_only_uppercase_returns_false():
    assert is_camel_case('MYSTRING') is False


def test_is_camel_case_starting_with_number_returns_false():
    assert is_camel_case('1MyString') is False


def test_is_camel_case_with_underscore_returns_false():
    assert is_camel_case('My_String') is False


# is_snake_case

def test_is_snake_case_lowercase_words_returns_true():
    assert is_snake_case('foo_bar_baz') is True


def test_is_snake_case_mixed_case_words_returns_true():
    assert is_snake_case('Foo_Bar') is True


def test_is_snake_case_with_digits_returns_true():
    assert is_snake_case('foo_1') is True


def test_is_snake_case_without_separator_returns_false():
    assert is_snake_case('foo') is False


def test_is_snake_case_starting_with_number_returns_false():
    assert is_snake_case('1_foo') is False


def test_is_snake_case_with_space_returns_false():
    assert is_snake_case('foo bar') is False


def test_is_snake_case_custom_separator_returns_true():
    assert is_snake_case('foo-bar', separator='-') is True


def test_is_snake_case_default_separator_not_used_returns_false():
    assert is_snake_case('foo-bar') is False


# is_json

def test_is_json_object_returns_true():
    assert is_json('{"name": "Peter"}') is True


def test_is_json_array_returns_true():
    assert is_json('[1, 2, 3]') is True


def test_is_json_invalid_returns_false():
    assert is_json('{nope}') is False


# is_uuid

def test_is_uuid_canonical_uuid_returns_true():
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


def test_is_ip_v4_too_few_octets_returns_false():
    assert is_ip_v4('1.2.3') is False


# is_ip_v6

def test_is_ip_v6_valid_address_returns_true():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_invalid_character_returns_false():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


# is_ip

def test_is_ip_v4_address_returns_true():
    assert is_ip('255.200.100.75') is True


def test_is_ip_v6_address_returns_true():
    assert is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_incomplete_address_returns_false():
    assert is_ip('1.2.3') is False


# is_palindrome

def test_is_palindrome_uppercase_palindrome_returns_true():
    assert is_palindrome('LOL') is True


def test_is_palindrome_mixed_case_returns_false_by_default():
    assert is_palindrome('Lol') is False


def test_is_palindrome_mixed_case_with_ignore_case_returns_true():
    assert is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_non_palindrome_returns_false():
    assert is_palindrome('ROTFL') is False


def test_is_palindrome_with_spaces_ignored_returns_true():
    assert is_palindrome('i topi non avevano nipoti', ignore_spaces=True) is True


def test_is_palindrome_with_spaces_mattering_returns_false_by_default():
    assert is_palindrome('i topi non avevano nipoti') is False


# is_pangram

def test_is_pangram_pangram_returns_true():
    assert is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_non_pangram_returns_false():
    assert is_pangram('hello world') is False


# is_isogram

def test_is_isogram_isogram_returns_true():
    assert is_isogram('dermatoglyphics') is True


def test_is_isogram_repeated_letters_returns_false():
    assert is_isogram('hello') is False


# is_slug

def test_is_slug_valid_slug_returns_true():
    assert is_slug('my-blog-post-title') is True


def test_is_slug_plain_text_returns_false():
    assert is_slug('My blog post title') is False


def test_is_slug_custom_separator_returns_true():
    assert is_slug('my_blog_post', separator='_') is True


def test_is_slug_wrong_separator_returns_false():
    assert is_slug('my-blog', separator='_') is False


# contains_html

def test_contains_html_text_with_tags_returns_true():
    assert contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_plain_text_returns_false():
    assert contains_html('my string is not bold') is False


# words_count

def test_words_count_two_words_returns_two():
    assert words_count('hello world') == 2


def test_words_count_punctuation_separated_returns_four():
    assert words_count('one,two,three.stop') == 4


def test_words_count_only_symbols_returns_zero():
    assert words_count('! @ # % ... []') == 0


def test_words_count_empty_string_returns_zero():
    assert words_count('') == 0


# is_isbn_10

def test_is_isbn_10_digits_returns_true():
    assert is_isbn_10('1506715214') is True


def test_is_isbn_10_hyphenated_normalized_returns_true():
    assert is_isbn_10('150-6715214') is True


def test_is_isbn_10_hyphenated_not_normalized_returns_false():
    assert is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_non_isbn_text_returns_false():
    assert is_isbn_10('nope') is False


# is_isbn_13

def test_is_isbn_13_digits_returns_true():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_hyphenated_normalized_returns_true():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_hyphenated_not_normalized_returns_false():
    assert is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_non_isbn_text_returns_false():
    assert is_isbn_13('nope') is False


# is_isbn

def test_is_isbn_13_digits_returns_true_via_is_isbn():
    assert is_isbn('9780312498580') is True


def test_is_isbn_10_digits_returns_true_via_is_isbn():
    assert is_isbn('1506715214') is True


def test_is_isbn_hyphenated_not_normalized_returns_false():
    assert is_isbn('978-0312498580', normalize=False) is False


def test_is_isbn_non_isbn_text_returns_false():
    assert is_isbn('nope') is False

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


def test_is_string_empty_str_returns_true():
    assert is_string('') is True


def test_is_string_bytes_returns_false():
    assert is_string(b'foo') is False


def test_is_string_int_returns_false():
    assert is_string(42) is False


# is_full_string

def test_is_full_string_none_returns_false():
    assert is_full_string(None) is False


def test_is_full_string_empty_returns_false():
    assert is_full_string('') is False


def test_is_full_string_spaces_only_returns_false():
    assert is_full_string(' ') is False


def test_is_full_string_word_returns_true():
    assert is_full_string('hello') is True


def test_is_full_string_surrounded_by_spaces_returns_true():
    assert is_full_string('  x  ') is True


# is_number

def test_is_number_unsigned_integer_returns_true():
    assert is_number('42') is True


def test_is_number_unsigned_decimal_returns_true():
    assert is_number('19.99') is True


def test_is_number_negative_decimal_returns_true():
    assert is_number('-9.12') is True


def test_is_number_positive_sign_returns_true():
    assert is_number('+1') is True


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


def test_is_integer_negative_returns_true():
    assert is_integer('-42') is True


def test_is_integer_positive_sign_returns_true():
    assert is_integer('+7') is True


def test_is_integer_scientific_notation_returns_true():
    assert is_integer('1e5') is True


def test_is_integer_letters_returns_false():
    assert is_integer('abc') is False


# is_decimal

def test_is_decimal_decimal_returns_true():
    assert is_decimal('42.0') is True


def test_is_decimal_integer_returns_false():
    assert is_decimal('42') is False


def test_is_decimal_negative_decimal_returns_true():
    assert is_decimal('-9.12') is True


def test_is_decimal_letters_returns_false():
    assert is_decimal('abc') is False


# is_url

def test_is_url_http_returns_true():
    assert is_url('http://www.mysite.com') is True


def test_is_url_https_returns_true():
    assert is_url('https://mysite.com') is True


def test_is_url_leading_dot_returns_false():
    assert is_url('.mysite.com') is False


def test_is_url_allowed_schemes_matching_returns_true():
    assert is_url('https://mysite.com', allowed_schemes=['https']) is True


def test_is_url_allowed_schemes_not_matching_returns_false():
    assert is_url('ftp://mysite.com', allowed_schemes=['http', 'https']) is False


# is_email

def test_is_email_valid_address_returns_true():
    assert is_email('my.email@the-provider.com') is True


def test_is_email_missing_local_part_returns_false():
    assert is_email('@gmail.com') is False


# is_palindrome

def test_is_palindrome_lowercase_word_returns_true():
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


# is_json

def test_is_json_object_returns_true():
    assert is_json('{"name": "Peter"}') is True


def test_is_json_array_returns_true():
    assert is_json('[1, 2, 3]') is True


def test_is_json_invalid_returns_false():
    assert is_json('{nope}') is False


# is_camel_case

def test_is_camel_case_pascal_returns_true():
    assert is_camel_case('MyString') is True


def test_is_camel_case_lowercase_returns_false():
    assert is_camel_case('mystring') is False


def test_is_camel_case_lowercase_start_returns_true():
    assert is_camel_case('myString') is True


def test_is_camel_case_trailing_digits_returns_true():
    assert is_camel_case('MyString2') is True


def test_is_camel_case_all_uppercase_returns_false():
    assert is_camel_case('MYSTRING') is False


def test_is_camel_case_starts_with_number_returns_false():
    assert is_camel_case('1MyString') is False


def test_is_camel_case_underscore_returns_false():
    assert is_camel_case('My_String') is False


# is_snake_case

def test_is_snake_case_lowercase_words_returns_true():
    assert is_snake_case('foo_bar_baz') is True


def test_is_snake_case_no_separator_returns_false():
    assert is_snake_case('foo') is False


def test_is_snake_case_uppercase_returns_true():
    assert is_snake_case('FOO_BAR') is True


def test_is_snake_case_starts_with_number_returns_false():
    assert is_snake_case('1_foo') is False


def test_is_snake_case_hyphen_default_separator_returns_false():
    assert is_snake_case('foo-bar') is False


def test_is_snake_case_custom_separator_returns_true():
    assert is_snake_case('foo-bar', separator='-') is True


def test_is_snake_case_non_alphanumeric_returns_false():
    assert is_snake_case('foo_bar!') is False


# is_uuid

def test_is_uuid_hyphenated_returns_true():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_hex_default_returns_false():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_hex_allowed_returns_true():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_not_uuid_returns_false():
    assert is_uuid('not-a-uuid') is False


# is_ip_v4

def test_is_ip_v4_valid_returns_true():
    assert is_ip_v4('255.200.100.75') is True


def test_is_ip_v4_not_ip_returns_false():
    assert is_ip_v4('nope') is False


def test_is_ip_v4_out_of_range_returns_false():
    assert is_ip_v4('255.200.100.999') is False


# is_ip_v6

def test_is_ip_v6_valid_returns_true():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_invalid_character_returns_false():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


# is_ip

def test_is_ip_v4_address_returns_true():
    assert is_ip('255.200.100.75') is True


def test_is_ip_v6_address_returns_true():
    assert is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_too_few_octets_returns_false():
    assert is_ip('1.2.3') is False


# is_slug

def test_is_slug_hyphenated_returns_true():
    assert is_slug('my-blog-post-title') is True


def test_is_slug_spaces_and_capitals_returns_false():
    assert is_slug('My blog post title') is False


def test_is_slug_custom_separator_returns_true():
    assert is_slug('my_blog', separator='_') is True


# is_pangram

def test_is_pangram_true_for_pangram():
    assert is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_false_for_non_pangram():
    assert is_pangram('hello world') is False


# is_isogram

def test_is_isogram_true_for_isogram():
    assert is_isogram('dermatoglyphics') is True


def test_is_isogram_false_for_repeated_letters():
    assert is_isogram('hello') is False


# is_isbn_10

def test_is_isbn_10_valid_returns_true():
    assert is_isbn_10('1506715214') is True


def test_is_isbn_10_hyphens_ignored_by_default_returns_true():
    assert is_isbn_10('150-6715214') is True


def test_is_isbn_10_hyphens_not_ignored_returns_false():
    assert is_isbn_10('150-6715214', normalize=False) is False


# is_isbn_13

def test_is_isbn_13_valid_returns_true():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_hyphens_ignored_by_default_returns_true():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_hyphens_not_ignored_returns_false():
    assert is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_digits_only_with_normalize_false_returns_true():
    assert is_isbn_13('9780312498580', normalize=False) is True


# is_isbn

def test_is_isbn_valid_isbn_13_returns_true():
    assert is_isbn('9780312498580') is True


def test_is_isbn_valid_isbn_10_returns_true():
    assert is_isbn('1506715214') is True


# is_credit_card

def test_is_credit_card_non_numeric_returns_false():
    assert is_credit_card('hello') is False


# contains_html

def test_contains_html_with_tags_returns_true():
    assert contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_plain_text_returns_false():
    assert contains_html('my string is not bold') is False


# words_count

def test_words_count_two_words():
    assert words_count('hello world') == 2


def test_words_count_punctuation_separates_words():
    assert words_count('one,two,three.stop') == 4


def test_words_count_only_symbols_returns_zero():
    assert words_count('! @ # % ... []') == 0


def test_words_count_empty_string_returns_zero():
    assert words_count('') == 0

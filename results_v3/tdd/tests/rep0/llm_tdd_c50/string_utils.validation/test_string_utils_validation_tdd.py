import pytest

from string_utils.validation import (
    contains_html,
    is_camel_case,
    is_decimal,
    is_full_string,
    is_integer,
    is_ip_v6,
    is_isbn_13,
    is_number,
    is_string,
    is_uuid,
    words_count,
)


# is_string

def test_is_string_plain_text_returns_true():
    assert is_string('foo') is True


def test_is_string_empty_string_returns_true():
    assert is_string('') is True


def test_is_string_bytes_returns_false():
    assert is_string(b'foo') is False


def test_is_string_int_returns_false():
    assert is_string(42) is False


def test_is_string_none_returns_false():
    assert is_string(None) is False


# is_full_string

def test_is_full_string_none_returns_false():
    assert is_full_string(None) is False


def test_is_full_string_empty_returns_false():
    assert is_full_string('') is False


def test_is_full_string_single_space_returns_false():
    assert is_full_string(' ') is False


def test_is_full_string_word_returns_true():
    assert is_full_string('hello') is True


def test_is_full_string_padded_word_returns_true():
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


# is_integer

def test_is_integer_unsigned_integer_returns_true():
    assert is_integer('42') is True


def test_is_integer_signed_integer_returns_true():
    assert is_integer('-42') is True


def test_is_integer_decimal_string_returns_false():
    assert is_integer('42.0') is False


# is_decimal

def test_is_decimal_decimal_string_returns_true():
    assert is_decimal('42.0') is True


def test_is_decimal_negative_decimal_returns_true():
    assert is_decimal('-9.12') is True


def test_is_decimal_integer_string_returns_false():
    assert is_decimal('42') is False


# is_camel_case

def test_is_camel_case_upper_start_returns_true():
    assert is_camel_case('MyString') is True


def test_is_camel_case_lowercase_returns_false():
    assert is_camel_case('mystring') is False


def test_is_camel_case_with_trailing_digits_returns_true():
    assert is_camel_case('Version2Beta') is True


def test_is_camel_case_starting_with_digit_returns_false():
    assert is_camel_case('2MyString') is False


def test_is_camel_case_with_underscore_returns_false():
    assert is_camel_case('My_String') is False


def test_is_camel_case_all_uppercase_returns_false():
    assert is_camel_case('MYSTRING') is False


# is_uuid

def test_is_uuid_canonical_form_returns_true():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_hex_without_hyphens_default_returns_false():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_hex_without_hyphens_allowed_returns_true():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


# is_ip_v6

def test_is_ip_v6_valid_address_returns_true():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_invalid_character_returns_false():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


# is_isbn_13

def test_is_isbn_13_digits_only_returns_true():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_with_hyphens_normalized_returns_true():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_with_hyphens_not_normalized_returns_false():
    assert is_isbn_13('978-0312498580', normalize=False) is False


# contains_html

def test_contains_html_with_tag_returns_true():
    assert contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_without_tag_returns_false():
    assert contains_html('my string is not bold') is False


# words_count

def test_words_count_two_words_returns_two():
    assert words_count('hello world') == 2


def test_words_count_punctuation_separated_returns_four():
    assert words_count('one,two,three.stop') == 4


def test_words_count_only_symbols_returns_zero():
    assert words_count('! @ # % ... []') == 0

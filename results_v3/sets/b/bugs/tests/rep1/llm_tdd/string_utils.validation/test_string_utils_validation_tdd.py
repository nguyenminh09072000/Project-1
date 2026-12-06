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


# ---------- is_string ----------

def test_is_string_str_literal_returns_true():
    assert is_string('foo') is True


def test_is_string_bytes_returns_false():
    assert is_string(b'foo') is False


def test_is_string_empty_string_returns_true():
    assert is_string('') is True


def test_is_string_none_returns_false():
    assert is_string(None) is False


def test_is_string_int_returns_false():
    assert is_string(123) is False


# ---------- is_full_string ----------

def test_is_full_string_none_returns_false():
    assert is_full_string(None) is False


def test_is_full_string_empty_returns_false():
    assert is_full_string('') is False


def test_is_full_string_only_spaces_returns_false():
    assert is_full_string(' ') is False


def test_is_full_string_word_returns_true():
    assert is_full_string('hello') is True


def test_is_full_string_surrounded_by_spaces_returns_true():
    assert is_full_string(' hello ') is True


# ---------- is_number ----------

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '1e3', '+1', '-2', '-3.3', '3.3', '1e5'])
def test_is_number_valid_values_return_true(value):
    assert is_number(value) is True


def test_is_number_words_with_spaces_return_false():
    assert is_number('1 2 3') is False


def test_is_number_non_numeric_text_returns_false():
    assert is_number('nope') is False


# ---------- is_integer ----------

@pytest.mark.parametrize('value', ['42', '-7', '+3'])
def test_is_integer_valid_integers_return_true(value):
    assert is_integer(value) is True


def test_is_integer_decimal_with_zero_fraction_returns_false():
    assert is_integer('42.0') is False


def test_is_integer_non_integer_decimal_returns_false():
    assert is_integer('19.99') is False


# ---------- is_decimal ----------

@pytest.mark.parametrize('value', ['42.0', '-9.12'])
def test_is_decimal_valid_decimals_return_true(value):
    assert is_decimal(value) is True


def test_is_decimal_integer_string_returns_false():
    assert is_decimal('42') is False


# ---------- is_url ----------

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_valid_urls_return_true(value):
    assert is_url(value) is True


def test_is_url_leading_dot_domain_returns_false():
    assert is_url('.mysite.com') is False


def test_is_url_any_scheme_allowed_by_default():
    assert is_url('ftp://example.com') is True


def test_is_url_scheme_not_in_allowed_list_returns_false():
    assert is_url('http://www.mysite.com', allowed_schemes=['https']) is False


def test_is_url_scheme_in_allowed_list_returns_true():
    assert is_url('http://www.mysite.com', allowed_schemes=['http', 'https']) is True


def test_is_url_ftp_not_in_allowed_list_returns_false():
    assert is_url('ftp://example.com', allowed_schemes=['http', 'https']) is False


# ---------- is_email ----------

def test_is_email_valid_address_returns_true():
    assert is_email('my.email@the-provider.com') is True


def test_is_email_missing_local_part_returns_false():
    assert is_email('@gmail.com') is False


# ---------- is_credit_card ----------

# The documentation provides no concrete valid card numbers, so only
# documented invalid-input behaviour is asserted here.

def test_is_credit_card_non_numeric_text_returns_false():
    assert is_credit_card('not a card') is False


def test_is_credit_card_letters_returns_false():
    assert is_credit_card('abcdabcdabcdabcd') is False


# ---------- is_camel_case ----------

@pytest.mark.parametrize('value', ['MyString', 'myString', 'Mystring', 'MyString2'])
def test_is_camel_case_valid_values_return_true(value):
    assert is_camel_case(value) is True


def test_is_camel_case_all_lowercase_returns_false():
    assert is_camel_case('mystring') is False


def test_is_camel_case_all_uppercase_returns_false():
    assert is_camel_case('MYSTRING') is False


def test_is_camel_case_starting_with_digit_returns_false():
    assert is_camel_case('2MyString') is False


def test_is_camel_case_with_space_returns_false():
    assert is_camel_case('My String') is False


def test_is_camel_case_with_underscore_returns_false():
    assert is_camel_case('my_string') is False


# ---------- is_snake_case ----------

@pytest.mark.parametrize('value', ['foo_bar_baz', 'foo_bar2', 'Foo_Bar'])
def test_is_snake_case_valid_values_return_true(value):
    assert is_snake_case(value) is True


def test_is_snake_case_without_separator_returns_false():
    assert is_snake_case('foo') is False


def test_is_snake_case_starting_with_digit_returns_false():
    assert is_snake_case('2foo_bar') is False


def test_is_snake_case_hyphen_with_default_separator_returns_false():
    assert is_snake_case('foo-bar') is False


def test_is_snake_case_custom_separator_returns_true():
    assert is_snake_case('foo-bar', separator='-') is True


def test_is_snake_case_underscore_with_custom_separator_returns_false():
    assert is_snake_case('foo_bar', separator='-') is False


# ---------- is_json ----------

@pytest.mark.parametrize('value', ['{"name": "Peter"}', '[1, 2, 3]'])
def test_is_json_valid_json_returns_true(value):
    assert is_json(value) is True


def test_is_json_invalid_json_returns_false():
    assert is_json('{nope}') is False


# ---------- is_uuid ----------

def test_is_uuid_canonical_form_returns_true():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_hex_without_allow_hex_returns_false():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_hex_with_allow_hex_false_returns_false():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=False) is False


def test_is_uuid_hex_with_allow_hex_true_returns_true():
    assert is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


# ---------- is_ip_v4 ----------

def test_is_ip_v4_valid_address_returns_true():
    assert is_ip_v4('255.200.100.75') is True


def test_is_ip_v4_non_ip_text_returns_false():
    assert is_ip_v4('nope') is False


def test_is_ip_v4_octet_out_of_range_returns_false():
    assert is_ip_v4('255.200.100.999') is False


def test_is_ip_v4_too_few_octets_returns_false():
    assert is_ip_v4('1.2.3') is False


# ---------- is_ip_v6 ----------

def test_is_ip_v6_valid_address_returns_true():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_invalid_character_returns_false():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


# ---------- is_ip ----------

def test_is_ip_v4_address_returns_true():
    assert is_ip('255.200.100.75') is True


def test_is_ip_v6_address_returns_true():
    assert is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_incomplete_address_returns_false():
    assert is_ip('1.2.3') is False


# ---------- is_palindrome ----------

def test_is_palindrome_uppercase_palindrome_returns_true():
    assert is_palindrome('LOL') is True


def test_is_palindrome_mixed_case_default_returns_false():
    assert is_palindrome('Lol') is False


def test_is_palindrome_mixed_case_ignore_case_returns_true():
    assert is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_non_palindrome_returns_false():
    assert is_palindrome('ROTFL') is False


def test_is_palindrome_spaces_matter_by_default_returns_false():
    assert is_palindrome('i topi non avevano nipoti') is False


def test_is_palindrome_ignore_spaces_returns_true():
    assert is_palindrome('i topi non avevano nipoti', ignore_spaces=True) is True


# ---------- is_pangram ----------

def test_is_pangram_pangram_returns_true():
    assert is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_non_pangram_returns_false():
    assert is_pangram('hello world') is False


# ---------- is_isogram ----------

def test_is_isogram_isogram_returns_true():
    assert is_isogram('dermatoglyphics') is True


def test_is_isogram_repeated_letters_returns_false():
    assert is_isogram('hello') is False


# ---------- is_slug ----------

def test_is_slug_valid_slug_returns_true():
    assert is_slug('my-blog-post-title') is True


def test_is_slug_with_spaces_and_capitals_returns_false():
    assert is_slug('My blog post title') is False


def test_is_slug_custom_separator_returns_true():
    assert is_slug('my_blog_post', separator='_') is True


def test_is_slug_wrong_separator_returns_false():
    assert is_slug('my-blog-post', separator='_') is False


# ---------- contains_html ----------

def test_contains_html_string_with_tag_returns_true():
    assert contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_plain_text_returns_false():
    assert contains_html('my string is not bold') is False


# ---------- words_count ----------

def test_words_count_two_words_returns_two():
    assert words_count('hello world') == 2


def test_words_count_punctuation_separates_words():
    assert words_count('one,two,three.stop') == 4


def test_words_count_only_symbols_returns_zero():
    assert words_count('! @ # % ... []') == 0


def test_words_count_empty_string_returns_zero():
    assert words_count('') == 0


# ---------- is_isbn_10 ----------

def test_is_isbn_10_digits_only_returns_true():
    assert is_isbn_10('1506715214') is True


def test_is_isbn_10_hyphens_ignored_by_default_returns_true():
    assert is_isbn_10('150-6715214') is True


def test_is_isbn_10_hyphens_with_normalize_false_returns_false():
    assert is_isbn_10('150-6715214', normalize=False) is False


# ---------- is_isbn_13 ----------

def test_is_isbn_13_digits_only_returns_true():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_hyphens_ignored_by_default_returns_true():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_hyphens_with_normalize_false_returns_false():
    assert is_isbn_13('978-0312498580', normalize=False) is False


# ---------- is_isbn ----------

def test_is_isbn_13_digits_only_returns_true():
    assert is_isbn('9780312498580') is True


def test_is_isbn_10_digits_only_returns_true():
    assert is_isbn('1506715214') is True


def test_is_isbn_hyphens_ignored_by_default_returns_true():
    assert is_isbn('978-0312498580') is True


def test_is_isbn_hyphens_with_normalize_false_returns_false():
    assert is_isbn('150-6715214', normalize=False) is False

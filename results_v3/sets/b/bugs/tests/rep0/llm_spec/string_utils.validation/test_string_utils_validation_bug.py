import uuid

import pytest

import string_utils.validation as validation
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
from string_utils.errors import InvalidInputError


def _checker_cls():
    # Private class with a leading double underscore; fetched by name to avoid mangling.
    return getattr(validation, "__ISBNChecker")


# ---------- is_string ----------

def test_is_string_true_for_str():
    assert is_string("foo") is True


def test_is_string_true_for_empty_str():
    assert is_string("") is True


def test_is_string_false_for_bytes():
    assert is_string(b"foo") is False


def test_is_string_false_for_none_and_numbers():
    assert is_string(None) is False
    assert is_string(42) is False


# ---------- is_full_string ----------

def test_is_full_string_true_for_text():
    assert is_full_string("hello") is True


def test_is_full_string_false_for_empty():
    assert is_full_string("") is False


def test_is_full_string_false_for_spaces_only():
    assert is_full_string("   ") is False


def test_is_full_string_false_for_tabs_and_newlines():
    assert is_full_string("\t\n ") is False


def test_is_full_string_true_with_surrounding_spaces():
    assert is_full_string("  x  ") is True


def test_is_full_string_false_for_none():
    assert is_full_string(None) is False


def test_is_full_string_false_for_bytes():
    assert is_full_string(b"foo") is False


# ---------- is_number ----------

@pytest.mark.parametrize("value", ["42", "19.99", "-9.12", "+1", "-3.3", "1e5", "1e3"])
def test_is_number_valid_forms(value):
    assert is_number(value) is True


@pytest.mark.parametrize("value", ["1 2 3", "abc", "", "1.2.3"])
def test_is_number_invalid_forms(value):
    assert is_number(value) is False


def test_is_number_non_string_raises():
    with pytest.raises(InvalidInputError):
        is_number(42)


def test_is_number_none_raises():
    with pytest.raises(InvalidInputError):
        is_number(None)


# ---------- is_integer / is_decimal ----------

@pytest.mark.parametrize("value", ["42", "-42", "+1"])
def test_is_integer_true_for_integers(value):
    assert is_integer(value) is True


def test_is_integer_false_for_decimal_string():
    assert is_integer("42.0") is False


def test_is_integer_false_for_non_number():
    assert is_integer("1 2 3") is False


def test_is_integer_non_string_raises():
    with pytest.raises(InvalidInputError):
        is_integer(42)


def test_is_decimal_true_for_decimal_string():
    assert is_decimal("42.0") is True
    assert is_decimal("-9.12") is True


def test_is_decimal_false_for_integer_string():
    assert is_decimal("42") is False


def test_is_decimal_false_for_non_number():
    assert is_decimal("1 2 3") is False


def test_is_decimal_non_string_raises():
    with pytest.raises(InvalidInputError):
        is_decimal(1.5)


# ---------- is_url ----------

def test_is_url_http_valid():
    assert is_url("http://www.mysite.com") is True


def test_is_url_https_valid():
    assert is_url("https://mysite.com") is True


def test_is_url_leading_dot_invalid():
    assert is_url(".mysite.com") is False


def test_is_url_empty_false():
    assert is_url("") is False


def test_is_url_none_false():
    assert is_url(None) is False


def test_is_url_non_string_false():
    assert is_url(123) is False


def test_is_url_allowed_scheme_matches():
    assert is_url("https://mysite.com", allowed_schemes=["https"]) is True


def test_is_url_allowed_scheme_mismatch():
    assert is_url("http://mysite.com", allowed_schemes=["https"]) is False


def test_is_url_allowed_schemes_any_of_list():
    assert is_url("ftp://mysite.com", allowed_schemes=["http", "ftp"]) is True


def test_is_url_empty_allowed_schemes_accepts_any_scheme():
    assert is_url("ftp://mysite.com", allowed_schemes=[]) is True


def test_is_url_invalid_with_allowed_scheme_false():
    assert is_url("https://", allowed_schemes=["https"]) is False


# ---------- is_email ----------

def test_is_email_valid_address_true():
    assert is_email("my.email@the-provider.com") is True


def test_is_email_head_exactly_64_chars_accepted():
    assert is_email("a" * 64 + "@example.com") is True


def test_is_email_head_over_64_chars_rejected():
    assert is_email("a" * 65 + "@example.com") is False


def test_is_email_length_over_320_rejected():
    assert is_email("a" * 300 + "@" + "b" * 30 + ".com") is False


def test_is_email_empty_false():
    assert is_email("") is False


def test_is_email_missing_at_sign_false():
    assert is_email("example.com") is False


def test_is_email_empty_head_false():
    assert is_email("@gmail.com") is False


def test_is_email_leading_dot_rejected():
    assert is_email(".john@example.com") is False


def test_is_email_head_trailing_dot_rejected():
    assert is_email("john.@example.com") is False


def test_is_email_consecutive_dots_rejected():
    assert is_email("john..doe@example.com") is False


def test_is_email_none_false():
    assert is_email(None) is False


# ---------- is_credit_card ----------

def test_is_credit_card_visa_any_type():
    assert is_credit_card("4111111111111111") is True


def test_is_credit_card_visa_with_matching_type():
    assert is_credit_card("4111111111111111", "VISA") is True


def test_is_credit_card_mastercard_with_matching_type():
    assert is_credit_card("5555555555554444", "MASTERCARD") is True


def test_is_credit_card_amex_with_matching_type():
    assert is_credit_card("378282246310005", "AMERICAN_EXPRESS") is True


def test_is_credit_card_amex_checked_against_visa_false():
    assert is_credit_card("378282246310005", "VISA") is False


def test_is_credit_card_unknown_number_false():
    assert is_credit_card("0000000000000000") is False


def test_is_credit_card_non_digits_false():
    assert is_credit_card("abc") is False


def test_is_credit_card_empty_false():
    assert is_credit_card("") is False


def test_is_credit_card_none_false():
    assert is_credit_card(None) is False


def test_is_credit_card_invalid_type_raises_key_error():
    with pytest.raises(KeyError, match="Invalid card type"):
        is_credit_card("4111111111111111", "NOT_A_CARD")


# ---------- is_camel_case ----------

def test_is_camel_case_pascal_true():
    assert is_camel_case("MyString") is True


def test_is_camel_case_lower_camel_true():
    assert is_camel_case("myString") is True


def test_is_camel_case_all_lowercase_false():
    assert is_camel_case("mystring") is False


def test_is_camel_case_all_uppercase_false():
    assert is_camel_case("ABC") is False


def test_is_camel_case_with_underscore_false():
    assert is_camel_case("my_string") is False


def test_is_camel_case_starting_with_digit_false():
    assert is_camel_case("1MyString") is False


def test_is_camel_case_empty_false():
    assert is_camel_case("") is False


# ---------- is_snake_case ----------

def test_is_snake_case_default_separator_true():
    assert is_snake_case("foo_bar_baz") is True


def test_is_snake_case_no_separator_false():
    assert is_snake_case("foo") is False


def test_is_snake_case_dash_with_default_separator_false():
    assert is_snake_case("foo-bar") is False


def test_is_snake_case_dash_separator_true():
    assert is_snake_case("foo-bar-baz", separator="-") is True


def test_is_snake_case_underscore_with_dash_separator_false():
    assert is_snake_case("foo_bar", separator="-") is False


def test_is_snake_case_custom_separator_true():
    assert is_snake_case("foo.bar", separator=".") is True


def test_is_snake_case_custom_separator_missing_false():
    assert is_snake_case("foo", separator=".") is False


def test_is_snake_case_leading_digit_false():
    assert is_snake_case("1_foo") is False


def test_is_snake_case_empty_string_false():
    assert is_snake_case("") is False


def test_is_snake_case_whitespace_only_false():
    assert is_snake_case("   ") is False


# ---------- is_json ----------

@pytest.mark.parametrize("value", ['{"name": "Peter"}', "[1, 2, 3]", "{}", "[]", '{"a":1}'])
def test_is_json_valid_containers_true(value):
    assert is_json(value) is True


@pytest.mark.parametrize("value", ["{nope}", "[1, 2", '{"a": }', '"string"', "42", "null"])
def test_is_json_invalid_or_scalar_false(value):
    assert is_json(value) is False


def test_is_json_empty_false():
    assert is_json("") is False


def test_is_json_whitespace_false():
    assert is_json("   ") is False


def test_is_json_none_false():
    assert is_json(None) is False


# ---------- is_uuid ----------

def test_is_uuid_hyphenated_true():
    assert is_uuid("6f8aa2f9-686c-4ac3-8766-5712354a04cf") is True


def test_is_uuid_hex_rejected_by_default():
    assert is_uuid("6f8aa2f9686c4ac387665712354a04cf") is False


def test_is_uuid_hex_accepted_when_allowed():
    assert is_uuid("6f8aa2f9686c4ac387665712354a04cf", allow_hex=True) is True


def test_is_uuid_hyphenated_accepted_when_hex_allowed():
    assert is_uuid("6f8aa2f9-686c-4ac3-8766-5712354a04cf", allow_hex=True) is True


def test_is_uuid_uuid_object_input_true():
    value = uuid.UUID("6f8aa2f9-686c-4ac3-8766-5712354a04cf")
    assert is_uuid(value) is True


def test_is_uuid_garbage_false():
    assert is_uuid("nope") is False


def test_is_uuid_none_false():
    assert is_uuid(None) is False


# ---------- is_ip_v4 ----------

def test_is_ip_v4_valid_true():
    assert is_ip_v4("255.200.100.75") is True


def test_is_ip_v4_bounds_true():
    assert is_ip_v4("0.0.0.0") is True
    assert is_ip_v4("255.255.255.255") is True


def test_is_ip_v4_octet_out_of_range_false():
    assert is_ip_v4("255.200.100.999") is False
    assert is_ip_v4("256.1.1.1") is False


def test_is_ip_v4_too_few_octets_false():
    assert is_ip_v4("1.2.3") is False


def test_is_ip_v4_not_an_ip_false():
    assert is_ip_v4("nope") is False


def test_is_ip_v4_empty_false():
    assert is_ip_v4("") is False


def test_is_ip_v4_none_false():
    assert is_ip_v4(None) is False


# ---------- is_ip_v6 ----------

def test_is_ip_v6_valid_true():
    assert is_ip_v6("2001:db8:85a3:0000:0000:8a2e:370:7334") is True


def test_is_ip_v6_invalid_character_false():
    assert is_ip_v6("2001:db8:85a3:0000:0000:8a2e:370:?") is False


def test_is_ip_v6_ipv4_input_false():
    assert is_ip_v6("192.168.0.1") is False


def test_is_ip_v6_empty_false():
    assert is_ip_v6("") is False


def test_is_ip_v6_none_false():
    assert is_ip_v6(None) is False


# ---------- is_ip ----------

def test_is_ip_accepts_ipv4():
    assert is_ip("255.200.100.75") is True


def test_is_ip_accepts_ipv6():
    assert is_ip("2001:db8:85a3:0000:0000:8a2e:370:7334") is True


def test_is_ip_rejects_partial_address():
    assert is_ip("1.2.3") is False


def test_is_ip_empty_false():
    assert is_ip("") is False


def test_is_ip_none_false():
    assert is_ip(None) is False


# ---------- is_palindrome ----------

def test_is_palindrome_uppercase_true():
    assert is_palindrome("LOL") is True


def test_is_palindrome_mixed_case_false_by_default():
    assert is_palindrome("Lol") is False


def test_is_palindrome_mixed_case_true_when_ignore_case():
    assert is_palindrome("Lol", ignore_case=True) is True


def test_is_palindrome_non_palindrome_false():
    assert is_palindrome("ROTFL") is False


def test_is_palindrome_single_char_true():
    assert is_palindrome("a") is True


def test_is_palindrome_spaces_matter_by_default():
    assert is_palindrome("never odd or even") is False


def test_is_palindrome_ignore_spaces_true():
    assert is_palindrome("never odd or even", ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_and_case_true():
    assert is_palindrome("Never Odd Or Even", ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_spaces_only_false():
    assert is_palindrome("   ", ignore_spaces=True) is False


def test_is_palindrome_empty_false():
    assert is_palindrome("") is False


def test_is_palindrome_none_false():
    assert is_palindrome(None) is False


# ---------- is_pangram ----------

def test_is_pangram_classic_true():
    assert is_pangram("The quick brown fox jumps over the lazy dog") is True


def test_is_pangram_full_alphabet_true():
    assert is_pangram("abcdefghijklmnopqrstuvwxyz") is True


def test_is_pangram_missing_letter_false():
    assert is_pangram("abcdefghijklmnopqrstuvwxy") is False


def test_is_pangram_hello_world_false():
    assert is_pangram("hello world") is False


def test_is_pangram_empty_false():
    assert is_pangram("") is False


def test_is_pangram_none_false():
    assert is_pangram(None) is False


# ---------- is_isogram ----------

def test_is_isogram_true():
    assert is_isogram("dermatoglyphics") is True


def test_is_isogram_single_char_true():
    assert is_isogram("a") is True


def test_is_isogram_repeated_letter_false():
    assert is_isogram("hello") is False


def test_is_isogram_empty_false():
    assert is_isogram("") is False


def test_is_isogram_none_false():
    assert is_isogram(None) is False


# ---------- is_slug ----------

def test_is_slug_valid_true():
    assert is_slug("my-blog-post-title") is True


def test_is_slug_with_digits_true():
    assert is_slug("post-2") is True


def test_is_slug_single_char_true():
    assert is_slug("a") is True


def test_is_slug_with_spaces_and_uppercase_false():
    assert is_slug("My blog post title") is False


def test_is_slug_uppercase_false():
    assert is_slug("my-Slug") is False


def test_is_slug_custom_separator_true():
    assert is_slug("my_slug", separator="_") is True


def test_is_slug_wrong_separator_false():
    assert is_slug("my-slug", separator="_") is False


def test_is_slug_trailing_separator_false():
    assert is_slug("my-slug-") is False


def test_is_slug_leading_separator_false():
    assert is_slug("-my-slug") is False


def test_is_slug_empty_false():
    assert is_slug("") is False


def test_is_slug_none_false():
    assert is_slug(None) is False


# ---------- contains_html ----------

def test_contains_html_detects_tag():
    assert contains_html("my string is <strong>bold</strong>") is True


def test_contains_html_plain_text_false():
    assert contains_html("my string is not bold") is False


def test_contains_html_empty_string_false():
    assert contains_html("") is False


def test_contains_html_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        contains_html(123)


def test_contains_html_none_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        contains_html(None)


# ---------- words_count ----------

def test_words_count_two_words():
    assert words_count("hello world") == 2


def test_words_count_punctuation_separates_words():
    assert words_count("one,two,three.stop") == 4


def test_words_count_symbols_only_zero():
    assert words_count("! @ # % ... []") == 0


def test_words_count_empty_zero():
    assert words_count("") == 0


def test_words_count_numbers_are_words():
    assert words_count("abc123 def") == 2


def test_words_count_extra_whitespace_ignored():
    assert words_count("  spaced   out  ") == 2


def test_words_count_non_string_raises():
    with pytest.raises(InvalidInputError):
        words_count(None)


# ---------- ISBN checker (private helper) ----------

def test_isbn_checker_normalize_removes_hyphens():
    checker = _checker_cls()("978-0312498580")
    assert checker.input_string == "9780312498580"


def test_isbn_checker_no_normalize_keeps_hyphens():
    checker = _checker_cls()("978-0312498580", normalize=False)
    assert checker.input_string == "978-0312498580"


def test_isbn_checker_non_string_raises():
    with pytest.raises(InvalidInputError):
        _checker_cls()(9780312498580)


def test_isbn_checker_isbn13_method_valid():
    assert _checker_cls()("9780312498580").is_isbn_13() is True


def test_isbn_checker_isbn13_method_wrong_length_false():
    assert _checker_cls()("1506715214").is_isbn_13() is False


def test_isbn_checker_isbn13_method_bad_checksum_false():
    assert _checker_cls()("9780312498581").is_isbn_13() is False


def test_isbn_checker_isbn13_method_non_digit_false():
    assert _checker_cls()("978031249858X").is_isbn_13() is False


def test_isbn_checker_isbn10_method_valid():
    assert _checker_cls()("1506715214").is_isbn_10() is True


def test_isbn_checker_isbn10_method_wrong_length_false():
    assert _checker_cls()("9780312498580").is_isbn_10() is False


def test_isbn_checker_isbn10_method_non_digit_false():
    assert _checker_cls()("abcdefghij").is_isbn_10() is False


# ---------- is_isbn_10 ----------

def test_is_isbn_10_valid_true():
    assert is_isbn_10("1506715214") is True


def test_is_isbn_10_check_digit_zero_true():
    assert is_isbn_10("0306406152") is True


def test_is_isbn_10_bad_checksum_false():
    assert is_isbn_10("0306406153") is False


def test_is_isbn_10_hyphens_ignored_by_default():
    assert is_isbn_10("150-6715214") is True


def test_is_isbn_10_hyphens_rejected_without_normalize():
    assert is_isbn_10("150-6715214", normalize=False) is False


def test_is_isbn_10_too_short_false():
    assert is_isbn_10("150671521") is False


def test_is_isbn_10_thirteen_digits_false():
    assert is_isbn_10("9780312498580") is False


def test_is_isbn_10_non_digit_false():
    assert is_isbn_10("abcdefghij") is False


def test_is_isbn_10_empty_false():
    assert is_isbn_10("") is False


def test_is_isbn_10_non_string_raises():
    with pytest.raises(InvalidInputError):
        is_isbn_10(1506715214)


# ---------- is_isbn_13 ----------

def test_is_isbn_13_valid_true():
    assert is_isbn_13("9780312498580") is True


def test_is_isbn_13_hyphens_ignored_by_default():
    assert is_isbn_13("978-0312498580") is True


def test_is_isbn_13_multiple_hyphens_ignored_by_default():
    assert is_isbn_13("978-0-312-49858-0") is True


def test_is_isbn_13_hyphens_rejected_without_normalize():
    assert is_isbn_13("978-0312498580", normalize=False) is False


def test_is_isbn_13_bad_checksum_false():
    assert is_isbn_13("9780312498581") is False


def test_is_isbn_13_isbn10_length_false():
    assert is_isbn_13("1506715214") is False


def test_is_isbn_13_non_digit_false():
    assert is_isbn_13("978031249858X") is False


def test_is_isbn_13_empty_false():
    assert is_isbn_13("") is False


def test_is_isbn_13_non_string_raises():
    with pytest.raises(InvalidInputError):
        is_isbn_13(9780312498580)


# ---------- is_isbn ----------

def test_is_isbn_accepts_isbn13():
    assert is_isbn("9780312498580") is True


def test_is_isbn_accepts_isbn10():
    assert is_isbn("1506715214") is True


def test_is_isbn_accepts_hyphenated_isbn10_by_default():
    assert is_isbn("150-6715214") is True


def test_is_isbn_hyphenated_rejected_without_normalize():
    assert is_isbn("150-6715214", normalize=False) is False


def test_is_isbn_invalid_length_false():
    assert is_isbn("12345") is False


def test_is_isbn_bad_checksum_false():
    assert is_isbn("1506715215") is False


def test_is_isbn_empty_false():
    assert is_isbn("") is False


def test_is_isbn_non_string_raises():
    with pytest.raises(InvalidInputError):
        is_isbn(None)

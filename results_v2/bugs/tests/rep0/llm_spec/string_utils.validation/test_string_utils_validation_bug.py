import uuid

import pytest

import string_utils.validation
from string_utils.errors import InvalidInputError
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

VISA_NUMBER = "4111111111111111"
AMEX_NUMBER = "378282246310005"
MASTERCARD_NUMBER = "5555555555554444"
UUID_TEXT = "6f8aa2f9-686c-4ac3-8766-5712354a04cf"
UUID_HEX = "6f8aa2f9686c4ac387665712354a04cf"
IPV6_OK = "2001:db8:85a3:0000:0000:8a2e:370:7334"


def _isbn_checker_cls():
    # private helper class, accessed by its module-level name
    return getattr(string_utils.validation, "__ISBNChecker")


# ---------------------------------------------------------------- module surface

def test_all_exports_are_defined_and_callable():
    for name in string_utils.validation.__all__:
        assert callable(getattr(string_utils.validation, name)), name


# ---------------------------------------------------------------- is_string

def test_is_string_accepts_str_including_empty():
    assert is_string("foo") is True
    assert is_string("") is True


def test_is_string_rejects_bytes():
    assert is_string(b"foo") is False


@pytest.mark.parametrize("obj", [None, 1, 1.5, ["a"], {"a": 1}])
def test_is_string_rejects_non_strings(obj):
    assert is_string(obj) is False


# ---------------------------------------------------------------- is_full_string

@pytest.mark.parametrize("value", ["hello", " a ", "\tx\n"])
def test_is_full_string_true_for_text_with_non_space_chars(value):
    assert is_full_string(value) is True


@pytest.mark.parametrize("value", ["", " ", "\t\n", None, 123])
def test_is_full_string_false_for_empty_blank_or_non_string(value):
    assert is_full_string(value) is False


# ---------------------------------------------------------------- is_number

@pytest.mark.parametrize("value", ["42", "19.99", "-9.12", "+1", "1e3", "-3.3"])
def test_is_number_accepts_valid_numbers(value):
    assert is_number(value) is True


@pytest.mark.parametrize("value", ["1 2 3", "abc", ""])
def test_is_number_rejects_invalid_strings(value):
    assert is_number(value) is False


@pytest.mark.parametrize("value", [42, None])
def test_is_number_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        is_number(value)


# ---------------------------------------------------------------- is_integer

@pytest.mark.parametrize("value", ["42", "-7", "+0", "1e5"])
def test_is_integer_accepts_integers(value):
    assert is_integer(value) is True


@pytest.mark.parametrize("value", ["42.0", "1.5", "abc", ""])
def test_is_integer_rejects_decimals_and_non_numbers(value):
    assert is_integer(value) is False


# ---------------------------------------------------------------- is_decimal

@pytest.mark.parametrize("value", ["42.0", "-9.12", "19.99", "1.5e3"])
def test_is_decimal_accepts_decimals(value):
    assert is_decimal(value) is True


@pytest.mark.parametrize("value", ["42", "abc", "", "1 2.3"])
def test_is_decimal_rejects_integers_and_non_numbers(value):
    assert is_decimal(value) is False


# ---------------------------------------------------------------- is_url

@pytest.mark.parametrize("value", ["http://www.mysite.com", "https://mysite.com"])
def test_is_url_accepts_valid_urls(value):
    assert is_url(value) is True


@pytest.mark.parametrize("value", [".mysite.com", "not a url", "", None])
def test_is_url_rejects_invalid_input(value):
    assert is_url(value) is False


def test_is_url_allowed_scheme_matches():
    assert is_url("http://www.mysite.com", allowed_schemes=["http"]) is True


def test_is_url_allowed_scheme_mismatch_returns_false():
    assert is_url("http://www.mysite.com", allowed_schemes=["https"]) is False


def test_is_url_allowed_schemes_list_any_match():
    assert is_url("https://mysite.com", allowed_schemes=["ftp", "https"]) is True


def test_is_url_empty_allowed_schemes_accepts_any_scheme():
    assert is_url("http://www.mysite.com", allowed_schemes=[]) is True


def test_is_url_invalid_url_with_allowed_scheme_is_false():
    assert is_url(".mysite.com", allowed_schemes=["http"]) is False


# ---------------------------------------------------------------- is_email

@pytest.mark.parametrize(
    "value",
    [
        "my.email@the-provider.com",
        '"john doe"@example.com',
        "john\\ doe@example.com",
        '"a@b"@example.com',
        "a" * 64 + "@example.com",
    ],
)
def test_is_email_accepts_valid_addresses(value):
    assert is_email(value) is True


@pytest.mark.parametrize(
    "value",
    [
        "@gmail.com",
        ".john@example.com",
        "john.@example.com",
        "john..doe@example.com",
        "a@b@c.com",
        "a" * 65 + "@example.com",
        "x@" + "a" * 256 + ".com",
        "a" * 315 + "@x.com",
        "",
    ],
)
def test_is_email_rejects_invalid_addresses(value):
    assert is_email(value) is False


def test_is_email_none_is_false():
    assert is_email(None) is False


# ---------------------------------------------------------------- is_credit_card

@pytest.mark.parametrize(
    "value", [VISA_NUMBER, AMEX_NUMBER, MASTERCARD_NUMBER]
)
def test_is_credit_card_any_type_accepts_known_numbers(value):
    assert is_credit_card(value) is True


@pytest.mark.parametrize(
    "value, card_type",
    [
        (VISA_NUMBER, "VISA"),
        (AMEX_NUMBER, "AMERICAN_EXPRESS"),
        (MASTERCARD_NUMBER, "MASTERCARD"),
    ],
)
def test_is_credit_card_matching_type_is_true(value, card_type):
    assert is_credit_card(value, card_type) is True


@pytest.mark.parametrize(
    "value, card_type",
    [
        (VISA_NUMBER, "MASTERCARD"),
        (AMEX_NUMBER, "VISA"),
    ],
)
def test_is_credit_card_mismatched_type_is_false(value, card_type):
    assert is_credit_card(value, card_type) is False


@pytest.mark.parametrize("value", ["1234", "abc", "", None])
def test_is_credit_card_invalid_input_is_false(value):
    assert is_credit_card(value) is False


def test_is_credit_card_unknown_type_raises_key_error():
    with pytest.raises(KeyError, match="Invalid card type"):
        is_credit_card(VISA_NUMBER, "NOT_A_CARD")


# ---------------------------------------------------------------- is_camel_case

@pytest.mark.parametrize("value", ["MyString", "MyStringValue"])
def test_is_camel_case_accepts_camel_case(value):
    assert is_camel_case(value) is True


@pytest.mark.parametrize(
    "value", ["mystring", "MYSTRING", "1MyString", "My String", "My-String", ""]
)
def test_is_camel_case_rejects_other_formats(value):
    assert is_camel_case(value) is False


# ---------------------------------------------------------------- is_snake_case

@pytest.mark.parametrize("value", ["foo_bar_baz", "FOO_BAR", "foo_1"])
def test_is_snake_case_default_separator_accepts(value):
    assert is_snake_case(value) is True


def test_is_snake_case_explicit_underscore_separator():
    assert is_snake_case("foo_bar_baz", "_") is True


def test_is_snake_case_dash_separator_accepts_dashed_string():
    assert is_snake_case("foo-bar-baz", "-") is True


def test_is_snake_case_custom_separator_accepts():
    assert is_snake_case("foo.bar", ".") is True


@pytest.mark.parametrize("value", ["foo", "1foo_bar", "", "foo bar"])
def test_is_snake_case_default_rejects(value):
    assert is_snake_case(value) is False


def test_is_snake_case_wrong_separator_rejected():
    assert is_snake_case("foo_bar", "-") is False
    assert is_snake_case("foo-bar", "_") is False


def test_is_snake_case_custom_separator_rejects_trailing_symbol():
    assert is_snake_case("foo.bar!", ".") is False


def test_is_snake_case_custom_separator_requires_separator():
    assert is_snake_case("foo", ".") is False


def test_is_snake_case_none_is_false():
    assert is_snake_case(None) is False


# ---------------------------------------------------------------- is_json

@pytest.mark.parametrize(
    "value", ['{"name": "Peter"}', "[1, 2, 3]", "{}", "[]"]
)
def test_is_json_accepts_objects_and_arrays(value):
    assert is_json(value) is True


@pytest.mark.parametrize(
    "value", ["{nope}", "[1, 2", "123", "null", '"string"', "", "   "]
)
def test_is_json_rejects_invalid_or_scalar_json(value):
    assert is_json(value) is False


def test_is_json_none_is_false():
    assert is_json(None) is False


# ---------------------------------------------------------------- is_uuid

def test_is_uuid_accepts_canonical_string():
    assert is_uuid(UUID_TEXT) is True


def test_is_uuid_accepts_uuid_object():
    assert is_uuid(uuid.UUID(UUID_TEXT)) is True


def test_is_uuid_rejects_hex_by_default():
    assert is_uuid(UUID_HEX) is False


def test_is_uuid_allow_hex_accepts_hex_form():
    assert is_uuid(UUID_HEX, allow_hex=True) is True


def test_is_uuid_allow_hex_still_accepts_hyphenated():
    assert is_uuid(UUID_TEXT, allow_hex=True) is True


@pytest.mark.parametrize(
    "value", ["nope", "", "6f8aa2f9-686c-4ac3-8766-5712354a04c"]
)
def test_is_uuid_rejects_invalid_strings(value):
    assert is_uuid(value) is False


def test_is_uuid_short_hex_rejected_even_with_allow_hex():
    assert is_uuid("6f8aa2f9686c4ac3876657", allow_hex=True) is False


def test_is_uuid_none_is_false():
    assert is_uuid(None) is False


# ---------------------------------------------------------------- is_ip_v4

@pytest.mark.parametrize("value", ["255.200.100.75", "0.0.0.0", "255.255.255.255"])
def test_is_ip_v4_accepts_valid_addresses(value):
    assert is_ip_v4(value) is True


@pytest.mark.parametrize(
    "value",
    ["nope", "255.200.100.999", "256.0.0.0", "1.2.3", "1.2.3.4.5", "", None],
)
def test_is_ip_v4_rejects_invalid_addresses(value):
    assert is_ip_v4(value) is False


# ---------------------------------------------------------------- is_ip_v6

def test_is_ip_v6_accepts_valid_address():
    assert is_ip_v6(IPV6_OK) is True


@pytest.mark.parametrize(
    "value",
    ["2001:db8:85a3:0000:0000:8a2e:370:?", "nope", "", "255.200.100.75"],
)
def test_is_ip_v6_rejects_invalid_strings(value):
    assert is_ip_v6(value) is False


def test_is_ip_v6_none_is_false():
    assert is_ip_v6(None) is False


# ---------------------------------------------------------------- is_ip

@pytest.mark.parametrize("value", ["255.200.100.75", IPV6_OK])
def test_is_ip_accepts_v4_or_v6(value):
    assert is_ip(value) is True


@pytest.mark.parametrize("value", ["1.2.3", "nope", ""])
def test_is_ip_rejects_non_ip(value):
    assert is_ip(value) is False


def test_is_ip_none_is_false():
    assert is_ip(None) is False


# ---------------------------------------------------------------- ISBN checker helper

def test_isbn_checker_normalizes_hyphens_by_default():
    checker = _isbn_checker_cls()("978-0312498580")
    assert checker.input_string == "9780312498580"


def test_isbn_checker_keeps_hyphens_without_normalize():
    checker = _isbn_checker_cls()("978-0312498580", normalize=False)
    assert checker.input_string == "978-0312498580"


@pytest.mark.parametrize("value", [123, None, ["9780312498580"]])
def test_isbn_checker_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        _isbn_checker_cls()(value)


def test_isbn_checker_isbn13_empty_string_is_false():
    checker = _isbn_checker_cls()("")
    assert checker.is_isbn_13() is False
    assert checker.is_isbn_10() is False


# ---------------------------------------------------------------- is_isbn_10

@pytest.mark.parametrize("value", ["1506715214", "150-6715214"])
def test_is_isbn_10_accepts_valid(value):
    assert is_isbn_10(value) is True


def test_is_isbn_10_accepts_trailing_x_check_digit():
    # 0-8044-2957-X is a valid ISBN-10 (weighted sum 330, divisible by 11)
    assert is_isbn_10("080442957X") is True


def test_is_isbn_10_accepts_digits_without_normalize():
    assert is_isbn_10("1506715214", normalize=False) is True


@pytest.mark.parametrize(
    "value", ["1506715215", "123456789", "1234567890", "abcdefghij", ""]
)
def test_is_isbn_10_rejects_invalid(value):
    assert is_isbn_10(value) is False


def test_is_isbn_10_hyphens_rejected_without_normalize():
    assert is_isbn_10("150-6715214", normalize=False) is False


def test_is_isbn_10_non_string_raises():
    with pytest.raises(InvalidInputError):
        is_isbn_10(None)


# ---------------------------------------------------------------- is_isbn_13

@pytest.mark.parametrize("value", ["9780312498580", "978-0312498580"])
def test_is_isbn_13_accepts_valid(value):
    assert is_isbn_13(value) is True


@pytest.mark.parametrize(
    "value", ["9780312498581", "123", "978031249858a", ""]
)
def test_is_isbn_13_rejects_invalid(value):
    assert is_isbn_13(value) is False


def test_is_isbn_13_hyphens_rejected_without_normalize():
    assert is_isbn_13("978-0312498580", normalize=False) is False


def test_is_isbn_13_non_string_raises():
    with pytest.raises(InvalidInputError):
        is_isbn_13(123)


# ---------------------------------------------------------------- is_isbn

@pytest.mark.parametrize(
    "value", ["9780312498580", "978-0312498580", "1506715214", "150-6715214"]
)
def test_is_isbn_accepts_isbn10_or_isbn13(value):
    assert is_isbn(value) is True


@pytest.mark.parametrize("value", ["1234567890", "9780312498581", ""])
def test_is_isbn_rejects_invalid(value):
    assert is_isbn(value) is False


def test_is_isbn_hyphens_rejected_without_normalize():
    assert is_isbn("978-0312498580", normalize=False) is False


def test_is_isbn_non_string_raises():
    with pytest.raises(InvalidInputError):
        is_isbn(["9780312498580"])


# ---------------------------------------------------------------- is_palindrome

@pytest.mark.parametrize("value", ["LOL", "a", "otto"])
def test_is_palindrome_accepts_palindromes(value):
    assert is_palindrome(value) is True


def test_is_palindrome_case_sensitive_by_default():
    assert is_palindrome("Lol") is False


def test_is_palindrome_ignore_case():
    assert is_palindrome("Lol", ignore_case=True) is True


def test_is_palindrome_rotfl_is_not_palindrome():
    assert is_palindrome("ROTFL") is False


def test_is_palindrome_spaces_matter_by_default():
    assert is_palindrome("i topi non avevano nipoti") is False


def test_is_palindrome_ignore_spaces():
    assert is_palindrome("i topi non avevano nipoti", ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_small_case():
    assert is_palindrome("ab a") is False
    assert is_palindrome("ab a", ignore_spaces=True) is True


@pytest.mark.parametrize("value", ["", " ", None])
def test_is_palindrome_empty_or_invalid_is_false(value):
    assert is_palindrome(value) is False


def test_is_palindrome_non_palindrome():
    assert is_palindrome("ab") is False


# ---------------------------------------------------------------- is_pangram

@pytest.mark.parametrize(
    "value",
    [
        "The quick brown fox jumps over the lazy dog",
        "abcdefghijklmnopqrstuvwxyz",
    ],
)
def test_is_pangram_accepts_pangrams(value):
    assert is_pangram(value) is True


@pytest.mark.parametrize(
    "value", ["hello world", "abcdefghijklmnopqrstuvwxy", "", "   ", None]
)
def test_is_pangram_rejects_non_pangrams(value):
    assert is_pangram(value) is False


# ---------------------------------------------------------------- is_isogram

@pytest.mark.parametrize("value", ["dermatoglyphics", "a", "abc"])
def test_is_isogram_accepts_isograms(value):
    assert is_isogram(value) is True


@pytest.mark.parametrize("value", ["hello", "", None])
def test_is_isogram_rejects_non_isograms(value):
    assert is_isogram(value) is False


# ---------------------------------------------------------------- is_slug

@pytest.mark.parametrize("value", ["my-blog-post-title", "a", "123", "abc-123"])
def test_is_slug_accepts_slugs(value):
    assert is_slug(value) is True


@pytest.mark.parametrize(
    "value",
    ["My blog post title", "My-slug", "my-", "-my", "my slug", "my_slug", "", None],
)
def test_is_slug_rejects_non_slugs(value):
    assert is_slug(value) is False


def test_is_slug_custom_separator_accepts():
    assert is_slug("my_slug", separator="_") is True


def test_is_slug_custom_separator_rejects_default_separator():
    assert is_slug("my-slug", separator="_") is False


# ---------------------------------------------------------------- contains_html

def test_contains_html_detects_tags():
    assert contains_html("my string is <strong>bold</strong>") is True


def test_contains_html_plain_text_is_false():
    assert contains_html("my string is not bold") is False


def test_contains_html_empty_string_is_false():
    assert contains_html("") is False


@pytest.mark.parametrize("value", [None, 42, b"<b>bold</b>"])
def test_contains_html_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        contains_html(value)


# ---------------------------------------------------------------- words_count

@pytest.mark.parametrize(
    "value, expected",
    [
        ("hello world", 2),
        ("hello", 1),
        ("one,two,three.stop", 4),
        ("! @ # % ... []", 0),
        ("", 0),
        ("   ", 0),
        ("a1 b2", 2),
    ],
)
def test_words_count_counts_words(value, expected):
    assert words_count(value) == expected


@pytest.mark.parametrize("value", [None, 3, b"hello world"])
def test_words_count_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        words_count(value)

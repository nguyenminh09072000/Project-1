import uuid

import pytest

import string_utils.validation
from string_utils.errors import InvalidInputError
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

# Private helper class, accessed as a module attribute (no name mangling outside a class body).
ISBNChecker = string_utils.validation.__ISBNChecker


# ---------------------------------------------------------------- is_string

@pytest.mark.parametrize("value", ["foo", "", " "])
def test_is_string_str_returns_true(value):
    assert is_string(value) is True


@pytest.mark.parametrize("value", [b"foo", None, 42, 1.0, ["a"], ("a",)])
def test_is_string_non_str_returns_false(value):
    assert is_string(value) is False


# ------------------------------------------------------------ is_full_string

@pytest.mark.parametrize("value", ["hello", " a ", "x"])
def test_is_full_string_with_visible_chars_true(value):
    assert is_full_string(value) is True


@pytest.mark.parametrize("value", ["", " ", "\t\n", None, 42, b"foo"])
def test_is_full_string_empty_blank_or_non_str_false(value):
    assert is_full_string(value) is False


# ---------------------------------------------------------------- is_number

@pytest.mark.parametrize("value", ["42", "+1", "-9.12", "19.99", "1e3"])
def test_is_number_valid_numbers_true(value):
    assert is_number(value) is True


@pytest.mark.parametrize("value", ["1 2 3", "abc", "", "--1"])
def test_is_number_invalid_strings_false(value):
    assert is_number(value) is False


@pytest.mark.parametrize("value", [None, 42, 1.5, b"42"])
def test_is_number_non_str_raises(value):
    with pytest.raises(InvalidInputError):
        is_number(value)


# -------------------------------------------------------------- is_integer

@pytest.mark.parametrize("value", ["42", "-7", "+1"])
def test_is_integer_valid_integers_true(value):
    assert is_integer(value) is True


@pytest.mark.parametrize("value", ["42.0", "1 2 3", "abc", ""])
def test_is_integer_non_integers_false(value):
    assert is_integer(value) is False


def test_is_integer_non_str_raises():
    with pytest.raises(InvalidInputError):
        is_integer(42)


# -------------------------------------------------------------- is_decimal

@pytest.mark.parametrize("value", ["42.0", "-9.12"])
def test_is_decimal_valid_decimals_true(value):
    assert is_decimal(value) is True


@pytest.mark.parametrize("value", ["42", "abc", "", "1 2.0"])
def test_is_decimal_non_decimals_false(value):
    assert is_decimal(value) is False


def test_is_decimal_non_str_raises():
    with pytest.raises(InvalidInputError):
        is_decimal(None)


# ------------------------------------------------------------------ is_url

@pytest.mark.parametrize("value", ["http://www.mysite.com", "https://mysite.com"])
def test_is_url_valid_urls_true(value):
    assert is_url(value) is True


@pytest.mark.parametrize("value", [".mysite.com", "", " ", None, 42])
def test_is_url_invalid_or_empty_false(value):
    assert is_url(value) is False


def test_is_url_allowed_schemes_matching_true():
    assert is_url("https://mysite.com", allowed_schemes=["https"]) is True


def test_is_url_allowed_schemes_not_matching_false():
    assert is_url("http://www.mysite.com", allowed_schemes=["https"]) is False


def test_is_url_allowed_schemes_prefix_match_quirk():
    # schemes are matched with str.startswith, so "http" also accepts "https://..."
    assert is_url("https://mysite.com", allowed_schemes=["http"]) is True


def test_is_url_empty_allowed_schemes_list_ignored():
    # an empty list is falsy, so no scheme restriction is applied
    assert is_url("http://www.mysite.com", allowed_schemes=[]) is True


def test_is_url_invalid_url_with_allowed_schemes_false():
    assert is_url(".mysite.com", allowed_schemes=["http", "https"]) is False


# ----------------------------------------------------------------- is_email

@pytest.mark.parametrize(
    "value",
    [
        "my.email@the-provider.com",
        "test@example.com",
        "johndoe@example.com",
        "x" * 64 + "@example.com",  # head length boundary (64) is accepted
    ],
)
def test_is_email_valid_addresses_true(value):
    assert is_email(value) is True


@pytest.mark.parametrize(
    "value",
    [
        "@gmail.com",
        ".john@example.com",
        "john.@example.com",
        "jo..hn@example.com",
        "john@",
        "john",
        "john doe@example.com",
        "a@b@c.com",
        "",
        "   ",
        None,
        42,
    ],
)
def test_is_email_invalid_addresses_false(value):
    assert is_email(value) is False


def test_is_email_head_longer_than_64_false():
    assert is_email("x" * 65 + "@example.com") is False


def test_is_email_tail_longer_than_255_false():
    assert is_email("a@" + "b" * 256) is False


def test_is_email_total_length_over_320_false():
    value = "a" * 315 + "@b.com"  # 321 characters
    assert len(value) == 321
    assert is_email(value) is False


def test_is_email_quoted_local_part_with_space_true():
    assert is_email('"john doe"@example.com') is True


def test_is_email_escaped_space_in_local_part_true():
    assert is_email("john\\ doe@example.com") is True


# ------------------------------------------------------------- is_credit_card

@pytest.mark.parametrize(
    "value, card_type",
    [
        ("4111111111111111", "VISA"),
        ("5555555555554444", "MASTERCARD"),
        ("378282246310005", "AMERICAN_EXPRESS"),
    ],
)
def test_is_credit_card_matching_type_true(value, card_type):
    assert is_credit_card(value, card_type) is True


def test_is_credit_card_wrong_type_false():
    assert is_credit_card("4111111111111111", "MASTERCARD") is False


def test_is_credit_card_any_type_true_for_known_numbers():
    assert is_credit_card("4111111111111111") is True
    assert is_credit_card("5555555555554444") is True
    assert is_credit_card("378282246310005") is True


def test_is_credit_card_empty_card_type_checks_any():
    assert is_credit_card("4111111111111111", "") is True


def test_is_credit_card_unknown_number_false():
    assert is_credit_card("12345") is False


@pytest.mark.parametrize("value", ["", " ", None, 4111111111111111])
def test_is_credit_card_empty_or_non_str_false(value):
    assert is_credit_card(value) is False


def test_is_credit_card_invalid_type_raises_key_error():
    with pytest.raises(KeyError, match="Invalid card type"):
        is_credit_card("4111111111111111", "NOPE")


def test_is_credit_card_invalid_type_with_empty_input_returns_false_first():
    # empty input short-circuits before the card type is validated
    assert is_credit_card("", "NOPE") is False


# ------------------------------------------------------------- is_camel_case

@pytest.mark.parametrize("value", ["myString"])
def test_is_camel_case_valid_true(value):
    assert is_camel_case(value) is True


@pytest.mark.parametrize("value", ["mystring", "my_string", "ABC", "2myString", "", None])
def test_is_camel_case_invalid_false(value):
    assert is_camel_case(value) is False


# ------------------------------------------------------------- is_snake_case

@pytest.mark.parametrize("value", ["foo_bar_baz", "foo_bar"])
def test_is_snake_case_default_separator_true(value):
    assert is_snake_case(value) is True


@pytest.mark.parametrize("value", ["foo", "foo bar", "1foo_bar", "", None])
def test_is_snake_case_default_separator_false(value):
    assert is_snake_case(value) is False


def test_is_snake_case_explicit_underscore_separator_true():
    assert is_snake_case("foo_bar", separator="_") is True


def test_is_snake_case_dash_separator_true():
    assert is_snake_case("foo-bar", separator="-") is True


def test_is_snake_case_dash_separator_rejects_underscore():
    assert is_snake_case("foo_bar", separator="-") is False


def test_is_snake_case_custom_separator_true():
    assert is_snake_case("foo.bar", separator=".") is True


def test_is_snake_case_custom_separator_rejects_other_separator():
    assert is_snake_case("foo_bar", separator=".") is False


# ------------------------------------------------------------------- is_json

@pytest.mark.parametrize("value", ['{"name": "Peter"}', "[1, 2, 3]", "{}", "[]"])
def test_is_json_valid_object_or_array_true(value):
    assert is_json(value) is True


@pytest.mark.parametrize(
    "value",
    ["{nope}", '"string"', "42", "", " ", '{"a": 1', '{"a": 1}extra', None, 42],
)
def test_is_json_invalid_or_non_container_false(value):
    assert is_json(value) is False


# ------------------------------------------------------------------- is_uuid

def test_is_uuid_dashed_form_true():
    assert is_uuid("6f8aa2f9-686c-4ac3-8766-5712354a04cf") is True


def test_is_uuid_hex_form_rejected_by_default():
    assert is_uuid("6f8aa2f9686c4ac387665712354a04cf") is False


def test_is_uuid_hex_form_allowed_when_requested():
    assert is_uuid("6f8aa2f9686c4ac387665712354a04cf", allow_hex=True) is True


def test_is_uuid_uuid_object_input_true():
    assert is_uuid(uuid.UUID("6f8aa2f9-686c-4ac3-8766-5712354a04cf")) is True


@pytest.mark.parametrize("value", ["not-a-uuid", "", None, 12345])
def test_is_uuid_invalid_false(value):
    assert is_uuid(value) is False


# ------------------------------------------------------------------- is_ip_v4

@pytest.mark.parametrize("value", ["255.200.100.75", "0.0.0.0", "255.255.255.255"])
def test_is_ip_v4_valid_true(value):
    assert is_ip_v4(value) is True


@pytest.mark.parametrize(
    "value",
    ["nope", "255.200.100.999", "256.0.0.1", "1.2.3", "1.2.3.4.5", "", None, 42],
)
def test_is_ip_v4_invalid_false(value):
    assert is_ip_v4(value) is False


# ------------------------------------------------------------------- is_ip_v6

def test_is_ip_v6_full_address_true():
    assert is_ip_v6("2001:db8:85a3:0000:0000:8a2e:370:7334") is True


def test_is_ip_v6_compressed_loopback_false():
    # observed behaviour: the IP_V6_RE pattern does not accept the "::1" compressed form
    assert is_ip_v6("::1") is False


@pytest.mark.parametrize(
    "value",
    ["2001:db8:85a3:0000:0000:8a2e:370:?", "1.2.3.4", "not:an:ip", "", None, 42],
)
def test_is_ip_v6_invalid_false(value):
    assert is_ip_v6(value) is False


# --------------------------------------------------------------------- is_ip

def test_is_ip_accepts_v4():
    assert is_ip("255.200.100.75") is True


def test_is_ip_accepts_v6():
    assert is_ip("2001:db8:85a3:0000:0000:8a2e:370:7334") is True


@pytest.mark.parametrize("value", ["1.2.3", "", None])
def test_is_ip_invalid_false(value):
    assert is_ip(value) is False


# ------------------------------------------------------------- is_palindrome

@pytest.mark.parametrize("value", ["LOL", "otto", "abba", "a", " a "])
def test_is_palindrome_true(value):
    assert is_palindrome(value) is True


@pytest.mark.parametrize("value", ["Lol", "ROTFL", "ab", "abca", "taco cat"])
def test_is_palindrome_false(value):
    assert is_palindrome(value) is False


def test_is_palindrome_ignore_case_true():
    assert is_palindrome("Lol", ignore_case=True) is True


def test_is_palindrome_ignore_spaces_true():
    assert is_palindrome("taco cat", ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_and_case_true():
    assert is_palindrome("Taco Cat", ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_ignore_case_alone_keeps_spaces_significant():
    assert is_palindrome("Taco Cat", ignore_case=True) is False


@pytest.mark.parametrize("value", ["", "   ", None, 42])
def test_is_palindrome_empty_or_non_str_false(value):
    assert is_palindrome(value) is False


# ------------------------------------------------------------------- is_pangram

def test_is_pangram_classic_sentence_true():
    assert is_pangram("The quick brown fox jumps over the lazy dog") is True


def test_is_pangram_lowercase_alphabet_no_spaces_true():
    assert is_pangram("abcdefghijklmnopqrstuvwxyz") is True


def test_is_pangram_uppercase_only_false():
    # check is case sensitive: only lowercase ascii letters count
    assert is_pangram("THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG") is False


def test_is_pangram_missing_letter_false():
    assert is_pangram("abcdefghijklmnopqrstuvwxy") is False


@pytest.mark.parametrize("value", ["hello world", "", " ", None, 42])
def test_is_pangram_invalid_false(value):
    assert is_pangram(value) is False


# ------------------------------------------------------------------- is_isogram

@pytest.mark.parametrize("value", ["dermatoglyphics", "a", "Aa", "a b"])
def test_is_isogram_true(value):
    assert is_isogram(value) is True


@pytest.mark.parametrize("value", ["hello", "aa", "", None, 42])
def test_is_isogram_false(value):
    assert is_isogram(value) is False


# ---------------------------------------------------------------------- is_slug

@pytest.mark.parametrize("value", ["my-blog-post-title", "a", "123", "a-1"])
def test_is_slug_valid_true(value):
    assert is_slug(value) is True


@pytest.mark.parametrize(
    "value", ["My blog post title", "-a", "a-", "hello world", "", None, 42]
)
def test_is_slug_invalid_false(value):
    assert is_slug(value) is False


def test_is_slug_custom_separator_true():
    assert is_slug("my_blog_post", separator="_") is True


def test_is_slug_custom_separator_rejects_default_dash():
    assert is_slug("my-blog", separator="_") is False


# ------------------------------------------------------------------ contains_html

@pytest.mark.parametrize(
    "value",
    ["my string is <strong>bold</strong>", "<b>", "<br/>"],
)
def test_contains_html_with_tags_true(value):
    assert contains_html(value) is True


@pytest.mark.parametrize("value", ["my string is not bold", ""])
def test_contains_html_without_tags_false(value):
    assert contains_html(value) is False


@pytest.mark.parametrize("value", [None, 42, b"<b>"])
def test_contains_html_non_str_raises(value):
    with pytest.raises(InvalidInputError):
        contains_html(value)


# ------------------------------------------------------------------ words_count

@pytest.mark.parametrize(
    "value, expected",
    [
        ("hello world", 2),
        ("one,two,three.stop", 4),
        ("one two  three", 3),
        ("42 apples", 2),
        ("1 2 3", 3),
        ("! @ # % ... []", 0),
        ("   ", 0),
        ("", 0),
    ],
)
def test_words_count_returns_expected_count(value, expected):
    assert words_count(value) == expected


@pytest.mark.parametrize("value", [None, 42, ["a"]])
def test_words_count_non_str_raises(value):
    with pytest.raises(InvalidInputError):
        words_count(value)


# ----------------------------------------------------- ISBN checker (private)

def test_isbn_checker_normalize_strips_hyphens():
    assert ISBNChecker("150-6715214").input_string == "1506715214"


def test_isbn_checker_no_normalize_keeps_hyphens():
    assert ISBNChecker("150-6715214", normalize=False).input_string == "150-6715214"


@pytest.mark.parametrize("value", [None, 42, b"1506715214"])
def test_isbn_checker_non_str_raises(value):
    with pytest.raises(InvalidInputError):
        ISBNChecker(value)


def test_isbn_checker_is_isbn_10_valid():
    assert ISBNChecker("1506715214").is_isbn_10() is True


def test_isbn_checker_is_isbn_10_bad_checksum():
    assert ISBNChecker("1506715215").is_isbn_10() is False


def test_isbn_checker_is_isbn_10_non_digit_returns_false():
    assert ISBNChecker("080442957X").is_isbn_10() is False


def test_isbn_checker_is_isbn_10_wrong_length_false():
    assert ISBNChecker("150671521").is_isbn_10() is False


def test_isbn_checker_is_isbn_13_valid():
    assert ISBNChecker("9780312498580").is_isbn_13() is True


def test_isbn_checker_is_isbn_13_bad_checksum():
    assert ISBNChecker("9780312498581").is_isbn_13() is False


def test_isbn_checker_is_isbn_13_non_digit_returns_false():
    assert ISBNChecker("978031249858X").is_isbn_13() is False


def test_isbn_checker_is_isbn_13_wrong_length_false():
    assert ISBNChecker("1506715214").is_isbn_13() is False


# ---------------------------------------------------------------- is_isbn_10

@pytest.mark.parametrize("value", ["1506715214", "150-6715214", "0306406152"])
def test_is_isbn_10_valid_true(value):
    assert is_isbn_10(value) is True


@pytest.mark.parametrize(
    "value", ["1506715215", "080442957X", "123456789", "", "9780312498580"]
)
def test_is_isbn_10_invalid_false(value):
    assert is_isbn_10(value) is False


def test_is_isbn_10_hyphens_rejected_without_normalize():
    assert is_isbn_10("150-6715214", normalize=False) is False


def test_is_isbn_10_digits_only_accepted_without_normalize():
    assert is_isbn_10("1506715214", normalize=False) is True


@pytest.mark.parametrize("value", [None, 42])
def test_is_isbn_10_non_str_raises(value):
    with pytest.raises(InvalidInputError):
        is_isbn_10(value)


# ---------------------------------------------------------------- is_isbn_13

@pytest.mark.parametrize("value", ["9780312498580", "978-0312498580", "9780306406157"])
def test_is_isbn_13_valid_true(value):
    assert is_isbn_13(value) is True


@pytest.mark.parametrize("value", ["9780312498581", "978031249858X", "1506715214", ""])
def test_is_isbn_13_invalid_false(value):
    assert is_isbn_13(value) is False


def test_is_isbn_13_hyphens_rejected_without_normalize():
    assert is_isbn_13("978-0312498580", normalize=False) is False


def test_is_isbn_13_digits_only_accepted_without_normalize():
    assert is_isbn_13("9780312498580", normalize=False) is True


@pytest.mark.parametrize("value", [None, 42])
def test_is_isbn_13_non_str_raises(value):
    with pytest.raises(InvalidInputError):
        is_isbn_13(value)


# -------------------------------------------------------------------- is_isbn

@pytest.mark.parametrize("value", ["9780312498580", "1506715214", "150-6715214", "978-0312498580"])
def test_is_isbn_valid_10_or_13_true(value):
    assert is_isbn(value) is True


@pytest.mark.parametrize("value", ["9780312498581", "1506715215", "", "080442957X"])
def test_is_isbn_invalid_false(value):
    assert is_isbn(value) is False


def test_is_isbn_hyphens_rejected_without_normalize():
    assert is_isbn("150-6715214", normalize=False) is False


@pytest.mark.parametrize("value", [None, 42])
def test_is_isbn_non_str_raises(value):
    with pytest.raises(InvalidInputError):
        is_isbn(value)

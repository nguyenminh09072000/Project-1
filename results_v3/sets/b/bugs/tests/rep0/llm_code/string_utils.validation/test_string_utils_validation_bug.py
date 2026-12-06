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


EXPECTED_ALL = [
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


class _NoStripStr(str):
    """str subclass whose strip() always returns '' so that is_full_string()
    reports False, while len(), startswith() and split() behave normally.
    Used to reach the internal branches of is_email()."""

    def strip(self, chars=None):
        return ''


# ---------------------------------------------------------------- __all__

def test_all_lists_expected_public_names():
    assert string_utils.validation.__all__ == EXPECTED_ALL


def test_all_names_are_defined_and_callable():
    for name in EXPECTED_ALL:
        assert callable(getattr(string_utils.validation, name)), name


# ---------------------------------------------------------------- is_string

@pytest.mark.parametrize('obj', ['foo', '', ' ', '42'])
def test_is_string_true_for_str(obj):
    assert is_string(obj) is True


@pytest.mark.parametrize('obj', [b'foo', 42, 1.5, None, ['foo'], ('a',)])
def test_is_string_false_for_non_str(obj):
    assert is_string(obj) is False


# ---------------------------------------------------------------- is_full_string

@pytest.mark.parametrize('value', ['', ' ', '\t', '\n', ' \t\n '])
def test_is_full_string_false_for_blank(value):
    assert is_full_string(value) is False


@pytest.mark.parametrize('value', [None, 0, b'x', ['a']])
def test_is_full_string_false_for_non_str(value):
    assert is_full_string(value) is False


@pytest.mark.parametrize('value', ['hello', ' a ', '0', 'x\n'])
def test_is_full_string_true_for_non_blank(value):
    assert is_full_string(value) is True


# ---------------------------------------------------------------- is_number

@pytest.mark.parametrize('value', ['42', '+1', '-9.12', '19.99', '1e3'])
def test_is_number_true_for_valid_numbers(value):
    assert is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', 'abc', '', '+', 'e3'])
def test_is_number_false_for_invalid_strings(value):
    assert is_number(value) is False


@pytest.mark.parametrize('value', [42, None, b'42', 4.2])
def test_is_number_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        is_number(value)


# ---------------------------------------------------------------- is_integer

@pytest.mark.parametrize('value', ['42', '-7', '+3', '1e3'])
def test_is_integer_true_for_integers(value):
    assert is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '-9.12', 'abc', ''])
def test_is_integer_false_for_non_integers(value):
    assert is_integer(value) is False


def test_is_integer_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        is_integer(42)


# ---------------------------------------------------------------- is_decimal

@pytest.mark.parametrize('value', ['42.0', '-9.12', '19.99'])
def test_is_decimal_true_for_decimals(value):
    assert is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', '1e3', 'abc', ''])
def test_is_decimal_false_for_non_decimals(value):
    assert is_decimal(value) is False


def test_is_decimal_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        is_decimal(None)


# ---------------------------------------------------------------- is_url

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_true_for_valid_urls(value):
    assert is_url(value) is True


@pytest.mark.parametrize('value', ['.mysite.com', '', 'not a url', None, 42])
def test_is_url_false_for_invalid_input(value):
    assert is_url(value) is False


def test_is_url_allowed_schemes_matching_scheme_true():
    assert is_url('https://mysite.com', ['https']) is True


def test_is_url_allowed_schemes_prefix_match_accepted():
    # startswith('http') also matches 'https://', so this is accepted
    assert is_url('https://mysite.com', ['http']) is True


def test_is_url_allowed_schemes_non_matching_scheme_false():
    assert is_url('http://www.mysite.com', ['https']) is False


def test_is_url_empty_allowed_schemes_list_means_any_scheme():
    assert is_url('http://www.mysite.com', []) is True


def test_is_url_allowed_schemes_with_invalid_url_false():
    assert is_url('.mysite.com', ['http']) is False


def test_is_url_allowed_schemes_with_none_input_false():
    assert is_url(None, ['http']) is False


# ---------------------------------------------------------------- is_email
# NOTE: the precheck in is_email() reads `if is_full_string(...) or ...`
# (no `not`), so every non-empty plain str is rejected before parsing.
# These tests pin that current behaviour.

@pytest.mark.parametrize(
    'value',
    ['my.email@the-provider.com', 'a@b.co', 'x', '@gmail.com', '.abc@x.com'],
)
def test_is_email_plain_non_empty_strings_rejected_by_precheck(value):
    assert is_email(value) is False


def test_is_email_empty_string_false():
    assert is_email('') is False


@pytest.mark.parametrize('value', [None, 42])
def test_is_email_non_str_raises_type_error(value):
    with pytest.raises(TypeError):
        is_email(value)


def test_is_email_simple_address_passes_parsing():
    assert is_email(_NoStripStr('my.email@the-provider.com')) is True


def test_is_email_local_part_of_64_chars_accepted():
    assert is_email(_NoStripStr('a' * 64 + '@example.com')) is True


def test_is_email_local_part_of_65_chars_rejected():
    assert is_email(_NoStripStr('a' * 65 + '@example.com')) is False


def test_is_email_domain_of_255_chars_accepted():
    tail = ('a' * 63 + '.') * 3 + 'a' * 63  # 255 chars
    assert len(tail) == 255
    assert is_email(_NoStripStr('a@' + tail)) is True


def test_is_email_domain_over_255_chars_rejected():
    tail = ('a' * 63 + '.') * 4 + 'com'  # 259 chars
    assert len(tail) > 255
    assert is_email(_NoStripStr('a@' + tail)) is False


def test_is_email_head_ending_with_dot_rejected():
    assert is_email(_NoStripStr('john.@example.com')) is False


def test_is_email_head_with_consecutive_dots_rejected():
    assert is_email(_NoStripStr('john..doe@example.com')) is False


def test_is_email_leading_dot_rejected():
    assert is_email(_NoStripStr('.john@example.com')) is False


def test_is_email_quoted_local_part_with_space_accepted():
    assert is_email(_NoStripStr('"john doe"@example.com')) is True


def test_is_email_escaped_space_in_local_part_accepted():
    assert is_email(_NoStripStr('my\\ name@example.com')) is True


def test_is_email_unquoted_space_in_local_part_rejected():
    assert is_email(_NoStripStr('john doe@example.com')) is False


def test_is_email_domain_without_dot_rejected():
    assert is_email(_NoStripStr('john@localhost')) is False


def test_is_email_multiple_at_signs_rejected():
    assert is_email(_NoStripStr('a@b@c.com')) is False


def test_is_email_empty_wrapped_string_rejected():
    assert is_email(_NoStripStr('')) is False


def test_is_email_longer_than_320_chars_rejected():
    assert is_email(_NoStripStr('a' * 321)) is False


# ---------------------------------------------------------------- is_credit_card

CARD_SAMPLES = {
    'VISA': '4111111111111111',
    'MASTERCARD': '5555555555554444',
    'AMERICAN_EXPRESS': '378282246310005',
    'DINERS_CLUB': '30569309025904',
    'DISCOVER': '6011111111111117',
    'JCB': '3530111333300000',
}


@pytest.mark.parametrize('card_type', sorted(CARD_SAMPLES))
def test_is_credit_card_any_type_accepts_each_sample(card_type):
    assert is_credit_card(CARD_SAMPLES[card_type]) is True


@pytest.mark.parametrize('card_type', sorted(CARD_SAMPLES))
def test_is_credit_card_matching_type_accepts_sample(card_type):
    assert is_credit_card(CARD_SAMPLES[card_type], card_type) is True


def test_is_credit_card_visa_number_rejected_for_mastercard():
    assert is_credit_card(CARD_SAMPLES['VISA'], 'MASTERCARD') is False


def test_is_credit_card_visa_number_rejected_for_amex():
    assert is_credit_card(CARD_SAMPLES['VISA'], 'AMERICAN_EXPRESS') is False


def test_is_credit_card_empty_card_type_means_any_type():
    assert is_credit_card(CARD_SAMPLES['VISA'], '') is True


@pytest.mark.parametrize('value', ['1234', 'abc', '4111'])
def test_is_credit_card_non_card_numbers_false(value):
    assert is_credit_card(value) is False


@pytest.mark.parametrize('value', ['', ' ', None, 4111111111111111])
def test_is_credit_card_blank_or_non_str_false(value):
    assert is_credit_card(value) is False


def test_is_credit_card_unknown_type_raises_key_error():
    with pytest.raises(KeyError):
        is_credit_card(CARD_SAMPLES['VISA'], 'NOPE')


def test_is_credit_card_unknown_type_ignored_for_blank_input():
    assert is_credit_card('', 'NOPE') is False
    assert is_credit_card(None, 'NOPE') is False


# ---------------------------------------------------------------- is_camel_case
# NOTE: the body uses `or` instead of `and`, so any non-blank string passes.

@pytest.mark.parametrize('value', ['MyString', 'mystring', 'ALLCAPS', '123abc', 'x y'])
def test_is_camel_case_any_non_blank_string_true(value):
    assert is_camel_case(value) is True


@pytest.mark.parametrize('value', ['', ' ', '\t'])
def test_is_camel_case_blank_string_false(value):
    assert is_camel_case(value) is False


@pytest.mark.parametrize('value', [None, 5])
def test_is_camel_case_non_str_raises_type_error(value):
    with pytest.raises(TypeError):
        is_camel_case(value)


# ---------------------------------------------------------------- is_snake_case

@pytest.mark.parametrize('value', ['foo_bar_baz', 'foo_bar', 'foo1_bar2'])
def test_is_snake_case_default_separator_true(value):
    assert is_snake_case(value) is True


@pytest.mark.parametrize('value', ['foo', 'foo-bar', '1foo_bar', 'foo bar', 'Foo Bar'])
def test_is_snake_case_default_separator_false(value):
    assert is_snake_case(value) is False


@pytest.mark.parametrize('value', ['', '   ', None, 42])
def test_is_snake_case_non_full_string_returns_true(value):
    assert is_snake_case(value) is True


def test_is_snake_case_dash_separator_true():
    assert is_snake_case('foo-bar-baz', '-') is True


def test_is_snake_case_dash_separator_rejects_underscore():
    assert is_snake_case('foo_bar', '-') is False


def test_is_snake_case_dot_separator_true():
    assert is_snake_case('foo.bar', '.') is True


def test_is_snake_case_dot_separator_rejects_underscore():
    assert is_snake_case('foo_bar', '.') is False


def test_is_snake_case_star_separator_true():
    assert is_snake_case('foo*bar', '*') is True


# ---------------------------------------------------------------- is_json

@pytest.mark.parametrize(
    'value',
    ['{"name": "Peter"}', '[1, 2, 3]', '{}', '[]', '  {"a": 1}  '],
)
def test_is_json_true_for_objects_and_arrays(value):
    assert is_json(value) is True


@pytest.mark.parametrize('value', ['{nope}', '[1, 2', '"string"', '42', 'null'])
def test_is_json_false_for_invalid_or_scalar(value):
    assert is_json(value) is False


@pytest.mark.parametrize('value', ['', '   ', None, 123, b'[]'])
def test_is_json_false_for_blank_or_non_str(value):
    assert is_json(value) is False


# ---------------------------------------------------------------- is_uuid

UUID_DASHED = '6f8aa2f9-686c-4ac3-8766-5712354a04cf'
UUID_HEX = '6f8aa2f9686c4ac387665712354a04cf'


def test_is_uuid_dashed_string_true():
    assert is_uuid(UUID_DASHED) is True


def test_is_uuid_hex_rejected_by_default():
    assert is_uuid(UUID_HEX) is False


def test_is_uuid_hex_accepted_when_allow_hex():
    assert is_uuid(UUID_HEX, allow_hex=True) is True


def test_is_uuid_dashed_accepted_when_allow_hex():
    assert is_uuid(UUID_DASHED, allow_hex=True) is True


def test_is_uuid_short_hex_rejected_with_allow_hex():
    assert is_uuid('6f8aa2f9686c4ac3876657', allow_hex=True) is False


def test_is_uuid_uuid_object_accepted():
    assert is_uuid(uuid.UUID(UUID_DASHED)) is True


@pytest.mark.parametrize('value', ['nope', '', None])
def test_is_uuid_invalid_values_false(value):
    assert is_uuid(value) is False


# ---------------------------------------------------------------- is_ip_v4

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255', '1.2.3.4'])
def test_is_ip_v4_true_for_valid(value):
    assert is_ip_v4(value) is True


@pytest.mark.parametrize('value', ['nope', '1.2.3', '1.2.3.4.5', '255.200.100.999', '256.0.0.0', '1.2.3.256'])
def test_is_ip_v4_false_for_invalid(value):
    assert is_ip_v4(value) is False


@pytest.mark.parametrize('value', ['', None, 42])
def test_is_ip_v4_false_for_blank_or_non_str(value):
    assert is_ip_v4(value) is False


# ---------------------------------------------------------------- is_ip_v6

def test_is_ip_v6_true_for_valid():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_false_for_invalid_character():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


@pytest.mark.parametrize('value', ['', None, 42, '255.200.100.75'])
def test_is_ip_v6_false_for_blank_non_str_or_v4(value):
    assert is_ip_v6(value) is False


# ---------------------------------------------------------------- is_ip

def test_is_ip_accepts_v4():
    assert is_ip('255.200.100.75') is True


def test_is_ip_accepts_v6():
    assert is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize('value', ['1.2.3', 'nope', '', None])
def test_is_ip_false_for_invalid(value):
    assert is_ip(value) is False


# ---------------------------------------------------------------- is_isbn_13 / is_isbn_10 / is_isbn

def test_is_isbn_13_valid_digits_only():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_valid_with_hyphens_normalized():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_hyphens_rejected_without_normalize():
    assert is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_bad_check_digit_false():
    assert is_isbn_13('9780312498581') is False


def test_is_isbn_13_all_zeros_true():
    assert is_isbn_13('0000000000000') is True


def test_is_isbn_13_non_digit_char_false():
    assert is_isbn_13('978031249858X') is False


def test_is_isbn_13_wrong_length_false():
    assert is_isbn_13('978031249858') is False
    assert is_isbn_13('97803124985800') is False


def test_is_isbn_13_non_str_raises():
    with pytest.raises(InvalidInputError):
        is_isbn_13(9780312498580)


def test_is_isbn_10_valid_digits_only():
    assert is_isbn_10('1506715214') is True


def test_is_isbn_10_valid_with_hyphens_normalized():
    assert is_isbn_10('150-6715214') is True


def test_is_isbn_10_hyphens_rejected_without_normalize():
    assert is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_bad_check_digit_false():
    assert is_isbn_10('1506715215') is False


def test_is_isbn_10_all_zeros_true():
    assert is_isbn_10('0000000000') is True


def test_is_isbn_10_x_check_digit_currently_false():
    # 'X' makes int() raise ValueError, which is swallowed and returns False
    assert is_isbn_10('097522980X') is False


def test_is_isbn_10_non_digit_middle_false():
    assert is_isbn_10('15067a5214') is False


def test_is_isbn_10_wrong_length_false():
    assert is_isbn_10('150671521') is False
    assert is_isbn_10('15067152140') is False


def test_is_isbn_10_non_str_raises():
    with pytest.raises(InvalidInputError):
        is_isbn_10(None)


def test_is_isbn_valid_13_via_combined():
    assert is_isbn('9780312498580') is True


def test_is_isbn_valid_10_via_combined():
    assert is_isbn('1506715214') is True


def test_is_isbn_valid_with_hyphens_via_combined():
    assert is_isbn('978-0-312-49858-0') is True


def test_is_isbn_invalid_false():
    assert is_isbn('1234567890') is False
    assert is_isbn('9780312498581') is False


def test_is_isbn_empty_false():
    assert is_isbn('') is False


def test_is_isbn_non_str_raises():
    with pytest.raises(InvalidInputError):
        is_isbn(None)


def test_isbn_checker_rejects_non_string():
    with pytest.raises(InvalidInputError):
        string_utils.validation.__ISBNChecker(123)


def test_isbn_checker_normalize_strips_hyphens():
    checker = string_utils.validation.__ISBNChecker('978-0312', normalize=True)
    assert checker.input_string == '9780312'


def test_isbn_checker_no_normalize_keeps_hyphens():
    checker = string_utils.validation.__ISBNChecker('978-0312', normalize=False)
    assert checker.input_string == '978-0312'


# ---------------------------------------------------------------- is_palindrome

@pytest.mark.parametrize('value', ['LOL', 'otto', 'a', 'aba'])
def test_is_palindrome_true_default(value):
    assert is_palindrome(value) is True


@pytest.mark.parametrize('value', ['Lol', 'ROTFL', 'ab'])
def test_is_palindrome_false_default(value):
    assert is_palindrome(value) is False


def test_is_palindrome_ignore_case_true():
    assert is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_ignore_case_still_checks_chars():
    assert is_palindrome('Abc', ignore_case=True) is False


def test_is_palindrome_spaces_matter_by_default():
    assert is_palindrome('i topi non avevano nipoti') is False


def test_is_palindrome_ignore_spaces_true():
    assert is_palindrome('i topi non avevano nipoti', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_plain_pair_false():
    assert is_palindrome('a b', ignore_spaces=True) is False


def test_is_palindrome_ignore_spaces_pair_true():
    assert is_palindrome('a a', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_and_case_true():
    assert is_palindrome('Ab a Ba', ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_ignore_spaces_without_case_false():
    assert is_palindrome('Ab a Ba', ignore_spaces=True) is False


@pytest.mark.parametrize('value', ['', ' ', None, 12321])
def test_is_palindrome_blank_or_non_str_false(value):
    assert is_palindrome(value) is False


# ---------------------------------------------------------------- is_pangram

def test_is_pangram_true_for_classic_sentence():
    assert is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_true_for_alphabet():
    assert is_pangram('abcdefghijklmnopqrstuvwxyz') is True


def test_is_pangram_false_when_missing_letter():
    assert is_pangram('abcdefghijklmnopqrstuvwxy') is False


def test_is_pangram_false_for_uppercase_only():
    assert is_pangram('THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG') is False


def test_is_pangram_false_for_hello_world():
    assert is_pangram('hello world') is False


@pytest.mark.parametrize('value', ['', ' ', None, 42])
def test_is_pangram_blank_or_non_str_false(value):
    assert is_pangram(value) is False


# ---------------------------------------------------------------- is_isogram

@pytest.mark.parametrize('value', ['dermatoglyphics', 'abc', 'aA', 'a b'])
def test_is_isogram_true(value):
    assert is_isogram(value) is True


@pytest.mark.parametrize('value', ['hello', 'aa'])
def test_is_isogram_false_for_repeated_chars(value):
    assert is_isogram(value) is False


@pytest.mark.parametrize('value', ['', ' ', None, 42])
def test_is_isogram_blank_or_non_str_false(value):
    assert is_isogram(value) is False


# ---------------------------------------------------------------- is_slug

@pytest.mark.parametrize(
    'value',
    ['my-blog-post-title', 'a', 'a-b', '1-2', 'a--b'],
)
def test_is_slug_true_for_valid_slugs(value):
    assert is_slug(value) is True


@pytest.mark.parametrize(
    'value',
    ['My blog post title', '-a', 'a-', 'my_slug', 'A-b'],
)
def test_is_slug_false_for_invalid_slugs(value):
    assert is_slug(value) is False


def test_is_slug_custom_separator_true():
    assert is_slug('my_slug', '_') is True


def test_is_slug_custom_separator_rejects_default_dash():
    assert is_slug('my-slug', '_') is False


@pytest.mark.parametrize('value', ['', ' ', None, 42])
def test_is_slug_blank_or_non_str_false(value):
    assert is_slug(value) is False


# ---------------------------------------------------------------- contains_html
# NOTE: the guard reads `if is_string(...): raise`, so every str raises
# and non-str input falls through to the regex and raises TypeError.

@pytest.mark.parametrize(
    'value',
    ['', 'plain text', 'my string is <strong>bold</strong>'],
)
def test_contains_html_raises_for_any_str(value):
    with pytest.raises(InvalidInputError):
        contains_html(value)


@pytest.mark.parametrize('value', [None, 42, b'<b>x</b>'])
def test_contains_html_non_str_raises_type_error(value):
    with pytest.raises(TypeError):
        contains_html(value)


# ---------------------------------------------------------------- words_count

@pytest.mark.parametrize(
    'value, expected',
    [
        ('hello world', 2),
        ('one,two,three.stop', 4),
        ('! @ # % ... []', 0),
        ('', 0),
        ('42 apples', 2),
        ('  spaced   out  ', 2),
    ],
)
def test_words_count_returns_expected(value, expected):
    assert words_count(value) == expected


@pytest.mark.parametrize('value', [None, 42, b'hello', ['hello']])
def test_words_count_non_str_raises(value):
    with pytest.raises(InvalidInputError):
        words_count(value)

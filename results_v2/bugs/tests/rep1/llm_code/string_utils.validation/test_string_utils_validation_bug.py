import uuid

import pytest

import string_utils.validation as validation
from string_utils.errors import InvalidInputError


class _Blank:
    """Non-str object whose strip() returns '', so is_full_string() evaluates to False."""

    def strip(self):
        return ''


class _Padded:
    """Non-str object whose strip() returns non-empty text, so is_full_string() evaluates to True."""

    def strip(self):
        return 'x'


# ---------------------------------------------------------------------------
# __all__
# ---------------------------------------------------------------------------

def test_all_exports_expected_public_names():
    assert validation.__all__ == [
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


def test_all_names_resolve_to_callables():
    for name in validation.__all__:
        assert callable(getattr(validation, name)), name


# ---------------------------------------------------------------------------
# is_string
# ---------------------------------------------------------------------------

def test_is_string_nonempty_str_true():
    assert validation.is_string('foo') is True


def test_is_string_empty_str_true():
    assert validation.is_string('') is True


def test_is_string_str_subclass_true():
    class MyStr(str):
        pass

    assert validation.is_string(MyStr('x')) is True


def test_is_string_bytes_false():
    assert validation.is_string(b'foo') is False


def test_is_string_none_false():
    assert validation.is_string(None) is False


def test_is_string_int_false():
    assert validation.is_string(42) is False


def test_is_string_list_false():
    assert validation.is_string(['a']) is False


# ---------------------------------------------------------------------------
# is_full_string
# Note: the implementation is `is_string(x) or x.strip() != ''`, so every
# str (including '' and whitespace-only) returns True.
# ---------------------------------------------------------------------------

def test_is_full_string_empty_str_is_true_current_behaviour():
    assert validation.is_full_string('') is True


def test_is_full_string_whitespace_only_is_true_current_behaviour():
    assert validation.is_full_string(' ') is True


def test_is_full_string_plain_text_true():
    assert validation.is_full_string('hello') is True


def test_is_full_string_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_full_string(None)


def test_is_full_string_int_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_full_string(42)


def test_is_full_string_list_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_full_string([])


def test_is_full_string_non_str_with_blank_strip_false():
    assert validation.is_full_string(_Blank()) is False


def test_is_full_string_non_str_with_nonblank_strip_true():
    assert validation.is_full_string(_Padded()) is True


# ---------------------------------------------------------------------------
# is_number
# Note: the implementation raises InvalidInputError for every str input
# (the isinstance check is inverted relative to the docstring). Non-str
# inputs reach re.match and raise TypeError.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '1e3', '1 2 3', ''])
def test_is_number_str_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        validation.is_number(value)


def test_is_number_none_raises_type_error():
    with pytest.raises(TypeError):
        validation.is_number(None)


def test_is_number_int_raises_type_error():
    with pytest.raises(TypeError):
        validation.is_number(42)


def test_is_number_bytes_raises_type_error():
    with pytest.raises(TypeError):
        validation.is_number(b'42')


# ---------------------------------------------------------------------------
# is_integer / is_decimal
# Both delegate to is_number first, so any str raises InvalidInputError.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '42.0', '-1', ''])
def test_is_integer_str_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        validation.is_integer(value)


def test_is_integer_non_str_raises_type_error():
    with pytest.raises(TypeError):
        validation.is_integer(42)


@pytest.mark.parametrize('value', ['42.0', '42', '-9.12', ''])
def test_is_decimal_str_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        validation.is_decimal(value)


def test_is_decimal_non_str_raises_type_error():
    with pytest.raises(TypeError):
        validation.is_decimal(1.5)


# ---------------------------------------------------------------------------
# is_url
# ---------------------------------------------------------------------------

def test_is_url_http_true():
    assert validation.is_url('http://www.mysite.com') is True


def test_is_url_https_true():
    assert validation.is_url('https://mysite.com') is True


def test_is_url_leading_dot_false():
    assert validation.is_url('.mysite.com') is False


def test_is_url_plain_word_false():
    assert validation.is_url('nope') is False


def test_is_url_empty_string_false():
    assert validation.is_url('') is False


def test_is_url_non_string_without_content_false():
    assert validation.is_url(_Blank()) is False


def test_is_url_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_url(None)


def test_is_url_allowed_schemes_none_accepts_any_valid():
    assert validation.is_url('https://mysite.com', allowed_schemes=None) is True


def test_is_url_allowed_schemes_matching_true():
    assert validation.is_url('https://mysite.com', ['https']) is True


def test_is_url_allowed_schemes_prefix_match_true():
    assert validation.is_url('https://mysite.com', ['http']) is True


def test_is_url_allowed_schemes_one_of_many_true():
    assert validation.is_url('https://mysite.com', ['ftp', 'https']) is True


def test_is_url_allowed_schemes_not_matching_false():
    assert validation.is_url('http://www.mysite.com', ['ftp']) is False


def test_is_url_allowed_schemes_empty_list_ignored():
    assert validation.is_url('https://mysite.com', []) is True


def test_is_url_invalid_with_allowed_schemes_false():
    assert validation.is_url('nope', ['http']) is False


# ---------------------------------------------------------------------------
# is_email
# ---------------------------------------------------------------------------

def test_is_email_valid_address_true():
    assert validation.is_email('my.email@the-provider.com') is True


def test_is_email_missing_local_part_false():
    assert validation.is_email('@gmail.com') is False


def test_is_email_empty_string_false():
    assert validation.is_email('') is False


def test_is_email_non_string_without_content_false():
    assert validation.is_email(_Blank()) is False


def test_is_email_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_email(None)


def test_is_email_leading_dot_false():
    assert validation.is_email('.user@example.com') is False


def test_is_email_head_ends_with_dot_false():
    assert validation.is_email('user.@example.com') is False


def test_is_email_consecutive_dots_in_head_false():
    assert validation.is_email('us..er@example.com') is False


def test_is_email_head_length_65_false():
    assert validation.is_email('a' * 65 + '@example.com') is False


def test_is_email_head_length_64_true():
    assert validation.is_email('a' * 64 + '@example.com') is True


def test_is_email_tail_length_256_false():
    assert validation.is_email('user@' + 'b' * 256) is False


def test_is_email_overlong_without_at_false():
    assert validation.is_email('a' * 321) is False


def test_is_email_no_at_sign_false():
    assert validation.is_email('nope') is False


def test_is_email_multiple_at_signs_unquoted_false():
    assert validation.is_email('a@b@example.com') is False


def test_is_email_escaped_space_in_head_true():
    assert validation.is_email('a\\ b@example.com') is True


def test_is_email_quoted_head_with_space_true():
    assert validation.is_email('"john doe"@example.com') is True


def test_is_email_quoted_head_with_escaped_at_sign_true():
    # Multiple '@' signs, but the extra one is inside quotes: recursion path.
    assert validation.is_email('"a@b"@example.com') is True


# ---------------------------------------------------------------------------
# is_credit_card
# Note: when a card_type is given, the implementation returns
# `match(...) is None`, i.e. the result is inverted.
# ---------------------------------------------------------------------------

def test_is_credit_card_visa_any_type_true():
    assert validation.is_credit_card('4111111111111111') is True


def test_is_credit_card_mastercard_any_type_true():
    assert validation.is_credit_card('5555555555554444') is True


def test_is_credit_card_amex_any_type_true():
    assert validation.is_credit_card('378282246310005') is True


def test_is_credit_card_discover_any_type_true():
    assert validation.is_credit_card('6011111111111117') is True


def test_is_credit_card_jcb_any_type_true():
    assert validation.is_credit_card('3530111333300000') is True


def test_is_credit_card_diners_any_type_true():
    assert validation.is_credit_card('30569309025904') is True


def test_is_credit_card_unknown_number_false():
    assert validation.is_credit_card('1234567890123456') is False


def test_is_credit_card_empty_string_any_type_false():
    assert validation.is_credit_card('') is False


def test_is_credit_card_non_string_without_content_false():
    assert validation.is_credit_card(_Blank()) is False


def test_is_credit_card_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_credit_card(None)


def test_is_credit_card_invalid_type_raises_key_error():
    with pytest.raises(KeyError, match=r'Invalid card type "NOPE"'):
        validation.is_credit_card('4111111111111111', 'NOPE')


def test_is_credit_card_invalid_type_not_checked_for_blank_input():
    # The empty-content guard returns before the card type is validated.
    assert validation.is_credit_card(_Blank(), 'NOPE') is False


def test_is_credit_card_empty_type_falls_back_to_any_type():
    assert validation.is_credit_card('4111111111111111', '') is True


def test_is_credit_card_typed_matching_visa_returns_false_current_behaviour():
    assert validation.is_credit_card('4111111111111111', 'VISA') is False


def test_is_credit_card_typed_nonmatching_type_returns_true_current_behaviour():
    assert validation.is_credit_card('4111111111111111', 'MASTERCARD') is True


def test_is_credit_card_typed_matching_mastercard_returns_false_current_behaviour():
    assert validation.is_credit_card('5555555555554444', 'MASTERCARD') is False


def test_is_credit_card_typed_matching_amex_returns_false_current_behaviour():
    assert validation.is_credit_card('378282246310005', 'AMERICAN_EXPRESS') is False


def test_is_credit_card_typed_nonmatching_input_returns_true_current_behaviour():
    assert validation.is_credit_card('not a card', 'VISA') is True


def test_is_credit_card_typed_empty_string_returns_true_current_behaviour():
    assert validation.is_credit_card('', 'VISA') is True


# ---------------------------------------------------------------------------
# is_camel_case
# ---------------------------------------------------------------------------

def test_is_camel_case_true():
    assert validation.is_camel_case('MyString') is True


def test_is_camel_case_lowercase_only_false():
    assert validation.is_camel_case('mystring') is False


def test_is_camel_case_empty_false():
    assert validation.is_camel_case('') is False


def test_is_camel_case_whitespace_false():
    assert validation.is_camel_case('My String') is False


def test_is_camel_case_hyphen_false():
    assert validation.is_camel_case('My-String') is False


def test_is_camel_case_leading_digit_false():
    assert validation.is_camel_case('1MyString') is False


def test_is_camel_case_non_string_without_content_false():
    assert validation.is_camel_case(_Blank()) is False


def test_is_camel_case_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_camel_case(None)


# ---------------------------------------------------------------------------
# is_snake_case
# ---------------------------------------------------------------------------

def test_is_snake_case_true_default_separator():
    assert validation.is_snake_case('foo_bar_baz') is True


def test_is_snake_case_no_separator_false():
    assert validation.is_snake_case('foo') is False


def test_is_snake_case_empty_false():
    assert validation.is_snake_case('') is False


def test_is_snake_case_hyphen_with_default_separator_false():
    assert validation.is_snake_case('foo-bar') is False


def test_is_snake_case_hyphen_separator_true():
    assert validation.is_snake_case('foo-bar', '-') is True


def test_is_snake_case_underscore_with_hyphen_separator_false():
    assert validation.is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_true():
    assert validation.is_snake_case('foo.bar', '.') is True


def test_is_snake_case_custom_separator_absent_false():
    assert validation.is_snake_case('foo_bar', '.') is False


def test_is_snake_case_non_string_without_content_false():
    assert validation.is_snake_case(_Blank()) is False


def test_is_snake_case_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_snake_case(None)


# ---------------------------------------------------------------------------
# is_json
# ---------------------------------------------------------------------------

def test_is_json_object_true():
    assert validation.is_json('{"name": "Peter"}') is True


def test_is_json_array_true():
    assert validation.is_json('[1, 2, 3]') is True


def test_is_json_empty_object_true():
    assert validation.is_json('{}') is True


def test_is_json_empty_array_true():
    assert validation.is_json('[]') is True


def test_is_json_invalid_body_false():
    assert validation.is_json('{nope}') is False


def test_is_json_trailing_comma_false():
    assert validation.is_json('{"a": 1, }') is False


def test_is_json_unclosed_bracket_false():
    assert validation.is_json('[') is False


def test_is_json_scalar_string_false():
    assert validation.is_json('"text"') is False


def test_is_json_number_false():
    assert validation.is_json('42') is False


def test_is_json_empty_string_false():
    assert validation.is_json('') is False


def test_is_json_non_string_without_content_false():
    assert validation.is_json(_Blank()) is False


def test_is_json_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_json(None)


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

UUID_HYPHENATED = '6f8aa2f9-686c-4ac3-8766-5712354a04cf'
UUID_HEX = '6f8aa2f9686c4ac387665712354a04cf'


def test_is_uuid_hyphenated_true():
    assert validation.is_uuid(UUID_HYPHENATED) is True


def test_is_uuid_hex_default_false():
    assert validation.is_uuid(UUID_HEX) is False


def test_is_uuid_hex_allowed_true():
    assert validation.is_uuid(UUID_HEX, allow_hex=True) is True


def test_is_uuid_hyphenated_allowed_hex_true():
    assert validation.is_uuid(UUID_HYPHENATED, allow_hex=True) is True


def test_is_uuid_uuid_object_true():
    assert validation.is_uuid(uuid.UUID(UUID_HYPHENATED)) is True


def test_is_uuid_uuid_object_hex_default_still_hyphenated_true():
    assert validation.is_uuid(uuid.UUID(UUID_HYPHENATED), allow_hex=False) is True


def test_is_uuid_uuid_hex_string_allowed_true():
    assert validation.is_uuid(uuid.UUID(UUID_HYPHENATED).hex, allow_hex=True) is True


def test_is_uuid_too_short_false():
    assert validation.is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04c') is False


def test_is_uuid_too_short_hex_allowed_false():
    assert validation.is_uuid('6f8aa2f9686c4ac38766571235', allow_hex=True) is False


def test_is_uuid_empty_string_false():
    assert validation.is_uuid('') is False


def test_is_uuid_none_is_cast_to_string_false():
    assert validation.is_uuid(None) is False


def test_is_uuid_int_is_cast_to_string_false():
    assert validation.is_uuid(123) is False


# ---------------------------------------------------------------------------
# is_ip_v4
# ---------------------------------------------------------------------------

def test_is_ip_v4_typical_true():
    assert validation.is_ip_v4('255.200.100.75') is True


def test_is_ip_v4_all_zero_true():
    assert validation.is_ip_v4('0.0.0.0') is True


def test_is_ip_v4_all_max_true():
    assert validation.is_ip_v4('255.255.255.255') is True


def test_is_ip_v4_octet_out_of_range_false():
    assert validation.is_ip_v4('256.0.0.1') is False


def test_is_ip_v4_last_octet_out_of_range_false():
    assert validation.is_ip_v4('255.200.100.999') is False


def test_is_ip_v4_three_parts_false():
    assert validation.is_ip_v4('1.2.3') is False


def test_is_ip_v4_five_parts_false():
    assert validation.is_ip_v4('1.2.3.4.5') is False


def test_is_ip_v4_word_false():
    assert validation.is_ip_v4('nope') is False


def test_is_ip_v4_empty_string_false():
    assert validation.is_ip_v4('') is False


def test_is_ip_v4_non_string_without_content_false():
    assert validation.is_ip_v4(_Blank()) is False


def test_is_ip_v4_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_ip_v4(None)


# ---------------------------------------------------------------------------
# is_ip_v6
# Note: is_ip_v6 is `is_full_string(x) or IP_V6_RE.match(x) is not None`, so
# every non-empty str returns True.
# ---------------------------------------------------------------------------

def test_is_ip_v6_valid_address_true():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_invalid_text_returns_true_current_behaviour():
    assert validation.is_ip_v6('nope') is True


def test_is_ip_v6_empty_string_returns_true_current_behaviour():
    assert validation.is_ip_v6('') is True


def test_is_ip_v6_non_string_without_content_raises_type_error():
    with pytest.raises(TypeError):
        validation.is_ip_v6(_Blank())


def test_is_ip_v6_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_ip_v6(None)


# ---------------------------------------------------------------------------
# is_ip
# ---------------------------------------------------------------------------

def test_is_ip_v4_address_true():
    assert validation.is_ip('255.200.100.75') is True


def test_is_ip_v6_address_true():
    assert validation.is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_incomplete_v4_returns_true_current_behaviour():
    assert validation.is_ip('1.2.3') is True


def test_is_ip_empty_string_returns_true_current_behaviour():
    assert validation.is_ip('') is True


def test_is_ip_non_string_without_content_raises_type_error():
    with pytest.raises(TypeError):
        validation.is_ip(_Blank())


# ---------------------------------------------------------------------------
# __ISBNChecker (private helper, tested directly)
# ---------------------------------------------------------------------------

def test_isbn_checker_rejects_non_string():
    with pytest.raises(InvalidInputError):
        validation.__ISBNChecker(123)


def test_isbn_checker_normalize_removes_hyphens():
    checker = validation.__ISBNChecker('978-0-31', normalize=True)
    assert checker.input_string == '978031'


def test_isbn_checker_no_normalize_keeps_hyphens():
    checker = validation.__ISBNChecker('978-0-31', normalize=False)
    assert checker.input_string == '978-0-31'


def test_isbn_checker_isbn13_wrong_length_false():
    assert validation.__ISBNChecker('123', normalize=False).is_isbn_13() is False


def test_isbn_checker_isbn10_wrong_length_false():
    assert validation.__ISBNChecker('12345678901', normalize=False).is_isbn_10() is False


def test_isbn_checker_isbn13_non_digit_false():
    assert validation.__ISBNChecker('abcdefghijklm', normalize=False).is_isbn_13() is False


def test_isbn_checker_isbn10_non_digit_false():
    assert validation.__ISBNChecker('abcdefghij', normalize=False).is_isbn_10() is False


# ---------------------------------------------------------------------------
# is_isbn_10
# ---------------------------------------------------------------------------

def test_is_isbn_10_valid_true():
    assert validation.is_isbn_10('1506715214') is True


def test_is_isbn_10_valid_with_hyphens_normalized_true():
    assert validation.is_isbn_10('150-6715214') is True


def test_is_isbn_10_hyphens_not_normalized_false():
    assert validation.is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_digits_only_not_normalized_true():
    assert validation.is_isbn_10('1506715214', normalize=False) is True


def test_is_isbn_10_bad_checksum_false():
    assert validation.is_isbn_10('1506715215') is False


def test_is_isbn_10_x_check_digit_unsupported_false():
    assert validation.is_isbn_10('080442957X') is False


def test_is_isbn_10_too_short_false():
    assert validation.is_isbn_10('150671521') is False


def test_is_isbn_10_too_long_false():
    assert validation.is_isbn_10('15067152144') is False


def test_is_isbn_10_empty_false():
    assert validation.is_isbn_10('') is False


def test_is_isbn_10_none_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(None)


def test_is_isbn_10_int_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(1506715214)


# ---------------------------------------------------------------------------
# is_isbn_13
# ---------------------------------------------------------------------------

def test_is_isbn_13_valid_true():
    assert validation.is_isbn_13('9780312498580') is True


def test_is_isbn_13_valid_with_hyphens_normalized_true():
    assert validation.is_isbn_13('978-0312498580') is True


def test_is_isbn_13_hyphens_not_normalized_false():
    assert validation.is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_bad_checksum_false():
    assert validation.is_isbn_13('9780312498581') is False


def test_is_isbn_13_too_short_false():
    assert validation.is_isbn_13('978031249858') is False


def test_is_isbn_13_empty_false():
    assert validation.is_isbn_13('') is False


def test_is_isbn_13_none_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_13(None)


# ---------------------------------------------------------------------------
# is_isbn
# ---------------------------------------------------------------------------

def test_is_isbn_valid_13_true():
    assert validation.is_isbn('9780312498580') is True


def test_is_isbn_valid_10_true():
    assert validation.is_isbn('1506715214') is True


def test_is_isbn_valid_10_hyphenated_true():
    assert validation.is_isbn('150-6715214') is True


def test_is_isbn_hyphenated_not_normalized_false():
    assert validation.is_isbn('150-6715214', normalize=False) is False


def test_is_isbn_invalid_false():
    assert validation.is_isbn('1234567890') is False


def test_is_isbn_empty_false():
    assert validation.is_isbn('') is False


def test_is_isbn_none_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.is_isbn(None)


# ---------------------------------------------------------------------------
# is_palindrome
# ---------------------------------------------------------------------------

def test_is_palindrome_uppercase_true():
    assert validation.is_palindrome('LOL') is True


def test_is_palindrome_mixed_case_false_by_default():
    assert validation.is_palindrome('Lol') is False


def test_is_palindrome_mixed_case_ignore_case_true():
    assert validation.is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_non_palindrome_false():
    assert validation.is_palindrome('ROTFL') is False


def test_is_palindrome_lowercase_true():
    assert validation.is_palindrome('otto') is True


def test_is_palindrome_single_char_true():
    assert validation.is_palindrome('a') is True


def test_is_palindrome_two_different_chars_false():
    assert validation.is_palindrome('ab') is False


def test_is_palindrome_empty_string_true_current_behaviour():
    assert validation.is_palindrome('') is True


def test_is_palindrome_single_space_true():
    assert validation.is_palindrome(' ') is True


def test_is_palindrome_spaces_matter_by_default():
    assert validation.is_palindrome('ab a') is False


def test_is_palindrome_ignore_spaces_true():
    assert validation.is_palindrome('ab a', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_and_case_true():
    assert validation.is_palindrome('A b a', ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_only_spaces_ignored_becomes_empty_true():
    assert validation.is_palindrome('   ', ignore_spaces=True) is True


def test_is_palindrome_non_string_without_content_false():
    assert validation.is_palindrome(_Blank()) is False


def test_is_palindrome_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_palindrome(None)


# ---------------------------------------------------------------------------
# is_pangram
# ---------------------------------------------------------------------------

def test_is_pangram_classic_sentence_true():
    assert validation.is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_alphabet_true():
    assert validation.is_pangram('abcdefghijklmnopqrstuvwxyz') is True


def test_is_pangram_missing_last_letter_false():
    assert validation.is_pangram('abcdefghijklmnopqrstuvwxy') is False


def test_is_pangram_uppercase_alphabet_false():
    assert validation.is_pangram('ABCDEFGHIJKLMNOPQRSTUVWXYZ') is False


def test_is_pangram_hello_world_false():
    assert validation.is_pangram('hello world') is False


def test_is_pangram_empty_string_false():
    assert validation.is_pangram('') is False


def test_is_pangram_non_string_without_content_false():
    assert validation.is_pangram(_Blank()) is False


def test_is_pangram_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_pangram(None)


# ---------------------------------------------------------------------------
# is_isogram
# ---------------------------------------------------------------------------

def test_is_isogram_true():
    assert validation.is_isogram('dermatoglyphics') is True


def test_is_isogram_repeated_letter_false():
    assert validation.is_isogram('hello') is False


def test_is_isogram_single_char_true():
    assert validation.is_isogram('a') is True


def test_is_isogram_repeated_char_false():
    assert validation.is_isogram('aa') is False


def test_is_isogram_case_sensitive_true():
    assert validation.is_isogram('Aa') is True


def test_is_isogram_empty_string_true():
    assert validation.is_isogram('') is True


def test_is_isogram_non_string_without_content_false():
    assert validation.is_isogram(_Blank()) is False


def test_is_isogram_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_isogram(None)


# ---------------------------------------------------------------------------
# is_slug
# ---------------------------------------------------------------------------

def test_is_slug_hyphenated_true():
    assert validation.is_slug('my-blog-post-title') is True


def test_is_slug_title_case_sentence_false():
    assert validation.is_slug('My blog post title') is False


def test_is_slug_single_char_true():
    assert validation.is_slug('a') is True


def test_is_slug_empty_string_false():
    assert validation.is_slug('') is False


def test_is_slug_trailing_separator_false():
    assert validation.is_slug('my-') is False


def test_is_slug_leading_separator_false():
    assert validation.is_slug('-my') is False


def test_is_slug_uppercase_false():
    assert validation.is_slug('Abc') is False


def test_is_slug_underscore_with_default_separator_false():
    assert validation.is_slug('my_blog') is False


def test_is_slug_underscore_with_custom_separator_true():
    assert validation.is_slug('my_blog', '_') is True


def test_is_slug_dot_separator_true():
    assert validation.is_slug('a.b', separator='.') is True


def test_is_slug_hyphen_with_dot_separator_false():
    assert validation.is_slug('a-b', separator='.') is False


def test_is_slug_non_string_without_content_false():
    assert validation.is_slug(_Blank()) is False


def test_is_slug_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_slug(None)


# ---------------------------------------------------------------------------
# contains_html
# ---------------------------------------------------------------------------

def test_contains_html_with_tags_true():
    assert validation.contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_plain_text_false():
    assert validation.contains_html('my string is not bold') is False


def test_contains_html_empty_string_false():
    assert validation.contains_html('') is False


def test_contains_html_none_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.contains_html(None)


def test_contains_html_bytes_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.contains_html(b'<a>')


# ---------------------------------------------------------------------------
# words_count
# ---------------------------------------------------------------------------

def test_words_count_two_words():
    assert validation.words_count('hello world') == 2


def test_words_count_punctuation_separated():
    assert validation.words_count('one,two,three.stop') == 4


def test_words_count_single_word():
    assert validation.words_count('hello') == 1


def test_words_count_symbols_only_zero():
    assert validation.words_count('! @ # % ... []') == 0


def test_words_count_empty_string_zero():
    assert validation.words_count('') == 0


def test_words_count_whitespace_only_zero():
    assert validation.words_count('   ') == 0


def test_words_count_letters_and_digits_counted():
    assert validation.words_count('abc 123') == 2


def test_words_count_repeated_spaces_ignored():
    assert validation.words_count('one two  three') == 3


def test_words_count_none_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.words_count(None)


def test_words_count_bytes_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.words_count(b'hello')

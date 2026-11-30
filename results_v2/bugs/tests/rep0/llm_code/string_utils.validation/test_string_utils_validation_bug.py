import uuid

import pytest

import string_utils.validation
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

MODULE = string_utils.validation
InvalidInputError = string_utils.validation.InvalidInputError
ISBNChecker = getattr(string_utils.validation, '__ISBNChecker')


class _StripsToEmpty:
    """Non-str object whose strip() returns '' so that is_full_string() returns False."""

    def strip(self):
        return ''


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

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


def test_all_lists_exact_public_api():
    assert MODULE.__all__ == EXPECTED_ALL


def test_all_names_resolve_to_callables():
    for name in MODULE.__all__:
        assert callable(getattr(MODULE, name)), name


def test_private_isbn_checker_is_defined_at_module_level():
    assert callable(ISBNChecker)


# ---------------------------------------------------------------------------
# is_string
# ---------------------------------------------------------------------------

def test_is_string_true_for_plain_string():
    assert is_string('foo') is True


def test_is_string_true_for_empty_string():
    assert is_string('') is True


def test_is_string_true_for_str_subclass():
    class Sub(str):
        pass

    assert is_string(Sub('x')) is True


def test_is_string_false_for_bytes():
    assert is_string(b'foo') is False


def test_is_string_false_for_bytearray():
    assert is_string(bytearray(b'foo')) is False


def test_is_string_false_for_none():
    assert is_string(None) is False


def test_is_string_false_for_int():
    assert is_string(1) is False


def test_is_string_false_for_list():
    assert is_string(['a']) is False


# ---------------------------------------------------------------------------
# is_full_string
# ---------------------------------------------------------------------------

def test_is_full_string_true_for_word():
    assert is_full_string('hello') is True


def test_is_full_string_true_for_empty_string_due_to_short_circuit():
    # is_string('') is True, so the `or` short-circuits before the strip check.
    assert is_full_string('') is True


def test_is_full_string_true_for_whitespace_only_due_to_short_circuit():
    assert is_full_string('   ') is True


def test_is_full_string_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_full_string(None)


def test_is_full_string_raises_attribute_error_for_int():
    with pytest.raises(AttributeError):
        is_full_string(5)


def test_is_full_string_false_when_non_str_strips_to_empty():
    assert is_full_string(_StripsToEmpty()) is False


# ---------------------------------------------------------------------------
# is_number / is_integer / is_decimal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '1e3', '', '1 2 3'])
def test_is_number_raises_invalid_input_for_any_str(value):
    with pytest.raises(InvalidInputError):
        is_number(value)


def test_is_number_raises_type_error_for_int():
    with pytest.raises(TypeError):
        is_number(42)


def test_is_number_raises_type_error_for_none():
    with pytest.raises(TypeError):
        is_number(None)


@pytest.mark.parametrize('value', ['42', '42.0', ''])
def test_is_integer_raises_invalid_input_for_any_str(value):
    with pytest.raises(InvalidInputError):
        is_integer(value)


def test_is_integer_raises_type_error_for_int():
    with pytest.raises(TypeError):
        is_integer(42)


@pytest.mark.parametrize('value', ['42.0', '42', ''])
def test_is_decimal_raises_invalid_input_for_any_str(value):
    with pytest.raises(InvalidInputError):
        is_decimal(value)


def test_is_decimal_raises_type_error_for_none():
    with pytest.raises(TypeError):
        is_decimal(None)


# ---------------------------------------------------------------------------
# is_url
# ---------------------------------------------------------------------------

def test_is_url_true_for_http_url():
    assert is_url('http://www.mysite.com') is True


def test_is_url_true_for_https_url():
    assert is_url('https://mysite.com') is True


def test_is_url_false_for_leading_dot():
    assert is_url('.mysite.com') is False


def test_is_url_false_for_non_full_string_object():
    assert is_url(_StripsToEmpty()) is False


def test_is_url_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_url(None)


def test_is_url_raises_attribute_error_for_int():
    with pytest.raises(AttributeError):
        is_url(5)


def test_is_url_allowed_schemes_matching():
    assert is_url('http://www.mysite.com', allowed_schemes=['http']) is True


def test_is_url_allowed_schemes_not_matching():
    assert is_url('http://www.mysite.com', allowed_schemes=['ftp']) is False


def test_is_url_allowed_schemes_any_of_list_matches():
    assert is_url('http://www.mysite.com', allowed_schemes=['ftp', 'http']) is True


def test_is_url_allowed_schemes_https_rejected_for_http_only():
    assert is_url('http://www.mysite.com', allowed_schemes=['https']) is False


def test_is_url_allowed_schemes_prefix_quirk_https_matches_http():
    # 'https://...' starts with 'http', so startswith-based check accepts it.
    assert is_url('https://mysite.com', allowed_schemes=['http']) is True


def test_is_url_allowed_schemes_invalid_url_stays_false():
    assert is_url('.mysite.com', allowed_schemes=['http']) is False


def test_is_url_empty_allowed_schemes_list_ignored():
    assert is_url('http://www.mysite.com', allowed_schemes=[]) is True


def test_is_url_none_allowed_schemes_ignored():
    assert is_url('http://www.mysite.com', allowed_schemes=None) is True


# ---------------------------------------------------------------------------
# is_email
# ---------------------------------------------------------------------------

def test_is_email_true_for_simple_address():
    assert is_email('my.email@the-provider.com') is True


def test_is_email_true_for_multi_label_domain():
    assert is_email('john.doe@example.co.uk') is True


def test_is_email_false_for_missing_local_part():
    assert is_email('@gmail.com') is False


def test_is_email_false_for_missing_domain():
    assert is_email('user@') is False


def test_is_email_false_for_leading_dot_in_whole_input():
    assert is_email('.a@example.com') is False


def test_is_email_false_for_trailing_dot_in_local_part():
    assert is_email('a.@example.com') is False


def test_is_email_false_for_consecutive_dots_in_local_part():
    assert is_email('a..b@example.com') is False


def test_is_email_local_part_of_64_chars_accepted():
    assert is_email('a' * 64 + '@example.com') is True


def test_is_email_local_part_of_65_chars_rejected():
    assert is_email('a' * 65 + '@example.com') is False


def test_is_email_tail_longer_than_255_rejected():
    assert is_email('a@' + 'b' * 256) is False


def test_is_email_overall_long_input_rejected():
    assert is_email('a' * 100 + '@' + 'b' * 230 + '.com') is False


def test_is_email_quoted_local_part_with_spaces_accepted():
    assert is_email('"john doe"@example.com') is True


def test_is_email_escaped_space_in_local_part_accepted():
    assert is_email('john\\ doe@example.com') is True


def test_is_email_multiple_unquoted_at_signs_rejected():
    assert is_email('a@b@example.com') is False


def test_is_email_quoted_at_sign_is_escaped_and_accepted():
    assert is_email('"a@b"@example.com') is True


def test_is_email_whitespace_only_rejected():
    assert is_email('   ') is False


def test_is_email_empty_string_rejected():
    assert is_email('') is False


def test_is_email_non_full_string_object_rejected():
    assert is_email(_StripsToEmpty()) is False


def test_is_email_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_email(None)


# ---------------------------------------------------------------------------
# is_credit_card
# ---------------------------------------------------------------------------

def test_is_credit_card_any_type_accepts_visa_number():
    assert is_credit_card('4111111111111111') is True


def test_is_credit_card_any_type_accepts_mastercard_number():
    assert is_credit_card('5555555555554444') is True


def test_is_credit_card_any_type_accepts_amex_number():
    assert is_credit_card('378282246310005') is True


def test_is_credit_card_any_type_accepts_discover_number():
    assert is_credit_card('6011111111111117') is True


def test_is_credit_card_any_type_accepts_jcb_number():
    assert is_credit_card('3530111333300000') is True


def test_is_credit_card_any_type_rejects_unknown_number():
    assert is_credit_card('1234') is False


def test_is_credit_card_empty_string_any_type_rejected():
    assert is_credit_card('') is False


def test_is_credit_card_empty_card_type_treated_as_any():
    assert is_credit_card('4111111111111111', '') is True


def test_is_credit_card_with_type_returns_false_when_matching():
    # Inverted logic in the implementation: a match for the given type yields False.
    assert is_credit_card('4111111111111111', 'VISA') is False


def test_is_credit_card_with_type_returns_true_when_not_matching():
    # Inverted logic: a non-match for the given type yields True.
    assert is_credit_card('5555555555554444', 'VISA') is True


def test_is_credit_card_with_mastercard_type_on_mastercard_number_is_false():
    assert is_credit_card('5555555555554444', 'MASTERCARD') is False


def test_is_credit_card_with_type_on_empty_string_is_true():
    assert is_credit_card('', 'VISA') is True


def test_is_credit_card_invalid_type_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        is_credit_card('4111111111111111', 'BAD')
    message = excinfo.value.args[0]
    assert message.startswith('Invalid card type "BAD". Valid types are: ')
    for name in ('VISA', 'MASTERCARD', 'AMERICAN_EXPRESS', 'DINERS_CLUB', 'DISCOVER', 'JCB'):
        assert name in message


def test_is_credit_card_type_lookup_is_case_sensitive():
    with pytest.raises(KeyError):
        is_credit_card('4111111111111111', 'visa')


def test_is_credit_card_non_full_string_object_returns_false():
    assert is_credit_card(_StripsToEmpty()) is False


def test_is_credit_card_non_full_string_object_with_type_returns_false():
    assert is_credit_card(_StripsToEmpty(), 'VISA') is False


def test_is_credit_card_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_credit_card(None)


# ---------------------------------------------------------------------------
# is_camel_case
# ---------------------------------------------------------------------------

def test_is_camel_case_true_for_pascal_word():
    assert is_camel_case('MyString') is True


def test_is_camel_case_false_for_all_lowercase():
    assert is_camel_case('mystring') is False


def test_is_camel_case_false_for_underscore_separated():
    assert is_camel_case('my_string') is False


def test_is_camel_case_false_for_empty_string():
    assert is_camel_case('') is False


def test_is_camel_case_false_for_non_full_string_object():
    assert is_camel_case(_StripsToEmpty()) is False


def test_is_camel_case_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_camel_case(None)


# ---------------------------------------------------------------------------
# is_snake_case
# ---------------------------------------------------------------------------

def test_is_snake_case_true_default_separator():
    assert is_snake_case('foo_bar_baz') is True


def test_is_snake_case_false_without_separator():
    assert is_snake_case('foo') is False


def test_is_snake_case_false_for_spaces():
    assert is_snake_case('foo bar') is False


def test_is_snake_case_false_for_empty_string():
    assert is_snake_case('') is False


def test_is_snake_case_dash_separator_accepts_dash_form():
    assert is_snake_case('foo-bar', '-') is True


def test_is_snake_case_dash_separator_rejects_underscore_form():
    assert is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_accepts_matching_form():
    assert is_snake_case('foo.bar', '.') is True


def test_is_snake_case_custom_separator_rejects_other_separator():
    assert is_snake_case('foo_bar', '.') is False


def test_is_snake_case_non_full_string_object_returns_false():
    assert is_snake_case(_StripsToEmpty()) is False


def test_is_snake_case_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_snake_case(None)


# ---------------------------------------------------------------------------
# is_json
# ---------------------------------------------------------------------------

def test_is_json_true_for_object():
    assert is_json('{"name": "Peter"}') is True


def test_is_json_true_for_array():
    assert is_json('[1, 2, 3]') is True


def test_is_json_true_for_empty_object():
    assert is_json('{}') is True


def test_is_json_true_for_empty_array():
    assert is_json('[]') is True


def test_is_json_false_for_invalid_body_with_valid_wrapper():
    assert is_json('{nope}') is False


def test_is_json_false_for_unterminated_array():
    assert is_json('[1, 2') is False


def test_is_json_false_for_bare_scalar_string():
    assert is_json('"x"') is False


def test_is_json_false_for_bare_number():
    assert is_json('123') is False


def test_is_json_false_for_empty_string():
    assert is_json('') is False


def test_is_json_false_for_whitespace_only():
    assert is_json('   ') is False


def test_is_json_false_for_non_full_string_object():
    assert is_json(_StripsToEmpty()) is False


def test_is_json_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_json(None)


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

UUID_CANON = '6f8aa2f9-686c-4ac3-8766-5712354a04cf'
UUID_HEX = '6f8aa2f9686c4ac387665712354a04cf'


def test_is_uuid_true_for_canonical_form():
    assert is_uuid(UUID_CANON) is True


def test_is_uuid_false_for_hex_form_by_default():
    assert is_uuid(UUID_HEX) is False


def test_is_uuid_true_for_hex_form_when_allowed():
    assert is_uuid(UUID_HEX, allow_hex=True) is True


def test_is_uuid_true_for_uuid_object_input():
    assert is_uuid(uuid.UUID(UUID_CANON)) is True


def test_is_uuid_false_for_too_short_canonical():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04c') is False


def test_is_uuid_false_for_non_hex_character():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cg') is False


def test_is_uuid_false_for_empty_string():
    assert is_uuid('') is False


def test_is_uuid_false_for_empty_string_with_allow_hex():
    assert is_uuid('', allow_hex=True) is False


def test_is_uuid_none_is_stringified_and_rejected():
    assert is_uuid(None) is False


def test_is_uuid_int_is_stringified_and_rejected():
    assert is_uuid(12345) is False


def test_is_uuid_hex_form_with_allow_hex_still_rejects_garbage():
    assert is_uuid('not-a-uuid', allow_hex=True) is False


# ---------------------------------------------------------------------------
# is_ip_v4
# ---------------------------------------------------------------------------

def test_is_ip_v4_true_for_typical_address():
    assert is_ip_v4('255.200.100.75') is True


def test_is_ip_v4_true_for_all_zeros():
    assert is_ip_v4('0.0.0.0') is True


def test_is_ip_v4_true_for_upper_bound():
    assert is_ip_v4('255.255.255.255') is True


def test_is_ip_v4_false_for_octet_above_255():
    assert is_ip_v4('256.0.0.1') is False


def test_is_ip_v4_false_for_999_octet():
    assert is_ip_v4('255.200.100.999') is False


def test_is_ip_v4_false_for_plain_word():
    assert is_ip_v4('nope') is False


def test_is_ip_v4_false_for_three_octets():
    assert is_ip_v4('1.2.3') is False


def test_is_ip_v4_false_for_five_octets():
    assert is_ip_v4('1.2.3.4.5') is False


def test_is_ip_v4_false_for_empty_string():
    assert is_ip_v4('') is False


def test_is_ip_v4_false_for_leading_space():
    assert is_ip_v4(' 1.2.3.4') is False


def test_is_ip_v4_false_for_non_full_string_object():
    assert is_ip_v4(_StripsToEmpty()) is False


def test_is_ip_v4_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_ip_v4(None)


# ---------------------------------------------------------------------------
# is_ip_v6 / is_ip
# ---------------------------------------------------------------------------

def test_is_ip_v6_true_for_valid_address():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_true_for_invalid_text_due_to_short_circuit():
    # is_full_string() is True for any str, so the regex is never consulted.
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is True


def test_is_ip_v6_true_for_plain_word_due_to_short_circuit():
    assert is_ip_v6('nope') is True


def test_is_ip_v6_true_for_empty_string_due_to_short_circuit():
    assert is_ip_v6('') is True


def test_is_ip_v6_raises_type_error_for_non_full_string_object():
    # Falls through to IP_V6_RE.match on a non-string object.
    with pytest.raises(TypeError):
        is_ip_v6(_StripsToEmpty())


def test_is_ip_v6_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_ip_v6(None)


def test_is_ip_true_for_v4_address():
    assert is_ip('255.200.100.75') is True


def test_is_ip_true_for_v6_address():
    assert is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_true_for_invalid_text_due_to_v6_short_circuit():
    assert is_ip('1.2.3') is True


def test_is_ip_true_for_plain_word_due_to_v6_short_circuit():
    assert is_ip('nope') is True


def test_is_ip_raises_type_error_for_non_full_string_object():
    with pytest.raises(TypeError):
        is_ip(_StripsToEmpty())


def test_is_ip_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_ip(None)


# ---------------------------------------------------------------------------
# __ISBNChecker (private helper)
# ---------------------------------------------------------------------------

def test_isbn_checker_normalize_removes_hyphens():
    checker = ISBNChecker('150-6715214')
    assert checker.input_string == '1506715214'


def test_isbn_checker_no_normalize_keeps_hyphens():
    checker = ISBNChecker('150-6715214', False)
    assert checker.input_string == '150-6715214'


def test_isbn_checker_rejects_non_string():
    with pytest.raises(InvalidInputError):
        ISBNChecker(12345)


def test_isbn_checker_rejects_none():
    with pytest.raises(InvalidInputError):
        ISBNChecker(None)


def test_isbn_checker_is_isbn_10_valid():
    assert ISBNChecker('1506715214').is_isbn_10() is True


def test_isbn_checker_is_isbn_10_invalid_checksum():
    assert ISBNChecker('1506715215').is_isbn_10() is False


def test_isbn_checker_is_isbn_10_wrong_length_returns_false():
    assert ISBNChecker('150671521').is_isbn_10() is False


def test_isbn_checker_is_isbn_10_non_digit_returns_false():
    assert ISBNChecker('097522980X').is_isbn_10() is False


def test_isbn_checker_is_isbn_13_valid():
    assert ISBNChecker('9780312498580').is_isbn_13() is True


def test_isbn_checker_is_isbn_13_invalid_checksum():
    assert ISBNChecker('9780312498581').is_isbn_13() is False


def test_isbn_checker_is_isbn_13_wrong_length_returns_false():
    assert ISBNChecker('978031249858').is_isbn_13() is False


def test_isbn_checker_is_isbn_13_non_digit_returns_false():
    assert ISBNChecker('978031249858A').is_isbn_13() is False


# ---------------------------------------------------------------------------
# is_isbn_10
# ---------------------------------------------------------------------------

def test_is_isbn_10_true_for_plain_digits():
    assert is_isbn_10('1506715214') is True


def test_is_isbn_10_true_for_hyphenated_by_default():
    assert is_isbn_10('150-6715214') is True


def test_is_isbn_10_false_for_hyphenated_without_normalize():
    assert is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_true_for_second_known_valid_value():
    assert is_isbn_10('0306406152') is True


def test_is_isbn_10_false_for_bad_checksum():
    assert is_isbn_10('1506715215') is False


def test_is_isbn_10_false_for_x_check_digit():
    # The 'X' check digit makes int() raise ValueError, which is swallowed.
    assert is_isbn_10('097522980X') is False


def test_is_isbn_10_false_for_nine_digits():
    assert is_isbn_10('150671521') is False


def test_is_isbn_10_false_for_thirteen_digits():
    assert is_isbn_10('9780312498580') is False


def test_is_isbn_10_false_for_empty_string():
    assert is_isbn_10('') is False


def test_is_isbn_10_raises_invalid_input_for_int():
    with pytest.raises(InvalidInputError):
        is_isbn_10(1506715214)


def test_is_isbn_10_raises_invalid_input_for_none():
    with pytest.raises(InvalidInputError):
        is_isbn_10(None)


# ---------------------------------------------------------------------------
# is_isbn_13
# ---------------------------------------------------------------------------

def test_is_isbn_13_true_for_plain_digits():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_true_for_hyphenated_by_default():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_false_for_hyphenated_without_normalize():
    assert is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_true_for_second_known_valid_value():
    assert is_isbn_13('9780306406157') is True


def test_is_isbn_13_true_for_hyphen_grouped_value():
    assert is_isbn_13('978-0-306-40615-7') is True


def test_is_isbn_13_false_for_bad_checksum():
    assert is_isbn_13('9780312498581') is False


def test_is_isbn_13_false_for_non_digit_character():
    assert is_isbn_13('978031249858A') is False


def test_is_isbn_13_false_for_twelve_digits():
    assert is_isbn_13('978031249858') is False


def test_is_isbn_13_false_for_fourteen_digits():
    assert is_isbn_13('97803124985801') is False


def test_is_isbn_13_false_for_ten_digit_isbn():
    assert is_isbn_13('1506715214') is False


def test_is_isbn_13_raises_invalid_input_for_int():
    with pytest.raises(InvalidInputError):
        is_isbn_13(9780312498580)


def test_is_isbn_13_raises_invalid_input_for_none():
    with pytest.raises(InvalidInputError):
        is_isbn_13(None)


# ---------------------------------------------------------------------------
# is_isbn
# ---------------------------------------------------------------------------

def test_is_isbn_true_for_isbn_13():
    assert is_isbn('9780312498580') is True


def test_is_isbn_true_for_isbn_10():
    assert is_isbn('1506715214') is True


def test_is_isbn_true_for_hyphenated_isbn_10():
    assert is_isbn('0-306-40615-2') is True


def test_is_isbn_false_for_hyphenated_without_normalize():
    assert is_isbn('978-0312498580', normalize=False) is False


def test_is_isbn_false_for_invalid_checksum_13():
    assert is_isbn('9780312498581') is False


def test_is_isbn_false_for_invalid_checksum_10():
    assert is_isbn('1506715215') is False


def test_is_isbn_false_for_x_check_digit():
    assert is_isbn('097522980X') is False


def test_is_isbn_false_for_empty_string():
    assert is_isbn('') is False


def test_is_isbn_false_for_non_digit_13_chars():
    assert is_isbn('abcdefghijklm') is False


def test_is_isbn_raises_invalid_input_for_none():
    with pytest.raises(InvalidInputError):
        is_isbn(None)


def test_is_isbn_raises_invalid_input_for_bytes():
    with pytest.raises(InvalidInputError):
        is_isbn(b'9780312498580')


# ---------------------------------------------------------------------------
# is_palindrome
# ---------------------------------------------------------------------------

def test_is_palindrome_true_for_uppercase_palindrome():
    assert is_palindrome('LOL') is True


def test_is_palindrome_false_for_mixed_case_without_ignore_case():
    assert is_palindrome('Lol') is False


def test_is_palindrome_true_for_mixed_case_with_ignore_case():
    assert is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_false_for_non_palindrome():
    assert is_palindrome('ROTFL') is False


def test_is_palindrome_true_for_lowercase_word():
    assert is_palindrome('otto') is True


def test_is_palindrome_single_character_is_palindrome():
    assert is_palindrome('a') is True


def test_is_palindrome_two_different_characters_false():
    assert is_palindrome('ab') is False


def test_is_palindrome_spaces_matter_by_default():
    assert is_palindrome('never odd or even') is False


def test_is_palindrome_ignore_spaces_true():
    assert is_palindrome('never odd or even', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_and_case_together():
    assert is_palindrome('A man a plan a canal Panama', ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_ignore_spaces_alone_keeps_case_sensitivity():
    assert is_palindrome('A man a plan a canal Panama', ignore_spaces=True) is False


def test_is_palindrome_empty_string_is_palindrome_due_to_short_circuit():
    assert is_palindrome('') is True


def test_is_palindrome_whitespace_only_with_ignore_spaces_is_palindrome():
    assert is_palindrome('   ', ignore_spaces=True) is True


def test_is_palindrome_non_full_string_object_returns_false():
    assert is_palindrome(_StripsToEmpty()) is False


def test_is_palindrome_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_palindrome(None)


# ---------------------------------------------------------------------------
# is_pangram
# ---------------------------------------------------------------------------

def test_is_pangram_true_for_classic_sentence():
    assert is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_false_for_hello_world():
    assert is_pangram('hello world') is False


def test_is_pangram_false_when_one_letter_missing():
    # 'g' is missing.
    assert is_pangram('the quick brown fox jumps over the lazy do') is False


def test_is_pangram_false_for_uppercase_only_sentence():
    # Only lowercase letters are checked, so an all-caps pangram fails.
    assert is_pangram('THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG') is False


def test_is_pangram_false_for_empty_string():
    assert is_pangram('') is False


def test_is_pangram_false_for_whitespace_only():
    assert is_pangram('   ') is False


def test_is_pangram_false_for_non_full_string_object():
    assert is_pangram(_StripsToEmpty()) is False


def test_is_pangram_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_pangram(None)


# ---------------------------------------------------------------------------
# is_isogram
# ---------------------------------------------------------------------------

def test_is_isogram_true_for_dermatoglyphics():
    assert is_isogram('dermatoglyphics') is True


def test_is_isogram_false_for_repeated_letter():
    assert is_isogram('hello') is False


def test_is_isogram_false_for_double_letter():
    assert is_isogram('aa') is False


def test_is_isogram_true_for_single_character():
    assert is_isogram('a') is True


def test_is_isogram_case_sensitive_distinct_cases_true():
    assert is_isogram('Aa') is True


def test_is_isogram_empty_string_is_isogram_due_to_short_circuit():
    assert is_isogram('') is True


def test_is_isogram_non_full_string_object_returns_false():
    assert is_isogram(_StripsToEmpty()) is False


def test_is_isogram_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_isogram(None)


# ---------------------------------------------------------------------------
# is_slug
# ---------------------------------------------------------------------------

def test_is_slug_true_for_hyphenated_words():
    assert is_slug('my-blog-post-title') is True


def test_is_slug_false_for_sentence_with_spaces_and_caps():
    assert is_slug('My blog post title') is False


def test_is_slug_true_for_single_word():
    assert is_slug('a') is True


def test_is_slug_true_for_digits():
    assert is_slug('123') is True


def test_is_slug_false_for_trailing_dash():
    assert is_slug('a-') is False


def test_is_slug_false_for_leading_dash():
    assert is_slug('-a') is False


def test_is_slug_true_for_repeated_dashes():
    assert is_slug('my--blog') is True


def test_is_slug_false_for_uppercase_letter():
    assert is_slug('My') is False


def test_is_slug_false_for_empty_string():
    assert is_slug('') is False


def test_is_slug_custom_separator_accepted():
    assert is_slug('my_blog', separator='_') is True


def test_is_slug_custom_separator_rejects_default_dash():
    assert is_slug('my-blog', separator='_') is False


def test_is_slug_non_full_string_object_returns_false():
    assert is_slug(_StripsToEmpty()) is False


def test_is_slug_raises_attribute_error_for_none():
    with pytest.raises(AttributeError):
        is_slug(None)


# ---------------------------------------------------------------------------
# contains_html
# ---------------------------------------------------------------------------

def test_contains_html_true_for_strong_tag():
    assert contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_true_for_script_tag():
    assert contains_html('<script>alert(1)</script>') is True


def test_contains_html_false_for_plain_text():
    assert contains_html('my string is not bold') is False


def test_contains_html_false_for_empty_string():
    assert contains_html('') is False


def test_contains_html_raises_for_none():
    with pytest.raises(InvalidInputError):
        contains_html(None)


def test_contains_html_raises_for_bytes():
    with pytest.raises(InvalidInputError):
        contains_html(b'<b>bold</b>')


# ---------------------------------------------------------------------------
# words_count
# ---------------------------------------------------------------------------

def test_words_count_two_words():
    assert words_count('hello world') == 2


def test_words_count_punctuation_separates_words():
    assert words_count('one,two,three.stop') == 4


def test_words_count_only_punctuation_is_zero():
    assert words_count('! @ # % ... []') == 0


def test_words_count_empty_string_is_zero():
    assert words_count('') == 0


def test_words_count_digits_count_as_words():
    assert words_count('abc 123') == 2


def test_words_count_multiple_spaces_do_not_add_words():
    assert words_count('one  two   three') == 3


def test_words_count_raises_for_none():
    with pytest.raises(InvalidInputError):
        words_count(None)


def test_words_count_raises_for_int():
    with pytest.raises(InvalidInputError):
        words_count(42)

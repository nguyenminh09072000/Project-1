import uuid

import pytest

import string_utils.validation as validation
from string_utils.errors import InvalidInputError


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

EXPECTED_ALL = [
    'is_string', 'is_full_string', 'is_number', 'is_integer', 'is_decimal',
    'is_url', 'is_email', 'is_credit_card', 'is_camel_case', 'is_snake_case',
    'is_json', 'is_uuid', 'is_ip_v4', 'is_ip_v6', 'is_ip', 'is_isbn_10',
    'is_isbn_13', 'is_isbn', 'is_palindrome', 'is_pangram', 'is_isogram',
    'is_slug', 'contains_html', 'words_count',
]


def test_all_lists_exact_public_api():
    assert validation.__all__ == EXPECTED_ALL


@pytest.mark.parametrize('name', EXPECTED_ALL)
def test_all_names_are_defined_and_callable(name):
    assert callable(getattr(validation, name))


# ---------------------------------------------------------------------------
# is_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('obj', ['', 'foo', ' ', '0'])
def test_is_string_true_for_str(obj):
    assert validation.is_string(obj) is True


@pytest.mark.parametrize('obj', [b'foo', None, 1, 1.5, ['a'], ('a',), {}])
def test_is_string_false_for_non_str(obj):
    assert validation.is_string(obj) is False


def test_is_string_true_for_str_subclass():
    class MyStr(str):
        pass

    assert validation.is_string(MyStr('x')) is True


# ---------------------------------------------------------------------------
# is_full_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['hello', ' hello ', '0', 'a b'])
def test_is_full_string_true(value):
    assert validation.is_full_string(value) is True


@pytest.mark.parametrize('value', [None, '', ' ', '\t\n  ', 123, b'hello'])
def test_is_full_string_false(value):
    assert validation.is_full_string(value) is False


# ---------------------------------------------------------------------------
# is_number / is_integer / is_decimal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '+1', '-2', '-3.3', '1e3', '1e5'])
def test_is_number_true(value):
    assert validation.is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', '', 'abc', '12a', '--1'])
def test_is_number_false(value):
    assert validation.is_number(value) is False


@pytest.mark.parametrize('value', [None, 42, b'42', ['42']])
def test_is_number_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.is_number(value)


@pytest.mark.parametrize('value', ['42', '-7', '+3', '1e3'])
def test_is_integer_true(value):
    assert validation.is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '19.99', 'abc', '', '1 2 3', '1.5e3'])
def test_is_integer_false(value):
    assert validation.is_integer(value) is False


def test_is_integer_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_integer(None)
    with pytest.raises(InvalidInputError):
        validation.is_integer(42)


@pytest.mark.parametrize('value', ['42.0', '-9.12', '19.99', '-3.3'])
def test_is_decimal_true(value):
    assert validation.is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', '1e3', 'abc', '', '1 2 3'])
def test_is_decimal_false(value):
    assert validation.is_decimal(value) is False


def test_is_decimal_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        validation.is_decimal(None)


# ---------------------------------------------------------------------------
# is_url
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_true(value):
    assert validation.is_url(value) is True


@pytest.mark.parametrize('value', ['.mysite.com', '', '   ', None, 123])
def test_is_url_false(value):
    assert validation.is_url(value) is False


def test_is_url_allowed_schemes_match():
    assert validation.is_url('http://www.mysite.com', ['http']) is True


def test_is_url_allowed_schemes_mismatch():
    assert validation.is_url('http://www.mysite.com', ['https']) is False


def test_is_url_allowed_schemes_any_of_list():
    assert validation.is_url('http://www.mysite.com', ['ftp', 'http']) is True


def test_is_url_allowed_schemes_prefix_quirk():
    # scheme check is a plain startswith, so 'https' also satisfies 'http'
    assert validation.is_url('https://mysite.com', ['http']) is True


def test_is_url_empty_allowed_schemes_means_any():
    assert validation.is_url('http://www.mysite.com', []) is True


def test_is_url_none_allowed_schemes_means_any():
    assert validation.is_url('http://www.mysite.com', None) is True


def test_is_url_invalid_url_with_allowed_schemes_is_false():
    assert validation.is_url('.mysite.com', ['http']) is False


# ---------------------------------------------------------------------------
# is_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    'my.email@the-provider.com',
    'user@example.com',
    '"a b"@example.com',          # quoted local part, spaces removed
    'a\\ b@example.com',          # escaped space removed
    '"a@b"@example.com',          # escaped @ inside quotes (recursive path)
    'a' * 64 + '@example.com',    # head length boundary (64)
])
def test_is_email_true(value):
    assert validation.is_email(value) is True


@pytest.mark.parametrize('value', [
    '',
    None,
    '@gmail.com',
    '.a@example.com',             # leading dot
    'a..b@example.com',           # consecutive dots in head
    'a.@example.com',             # head ends with dot
    'a@b@c.com',                  # multiple @ without escaping
    'a' * 65 + '@example.com',    # head length > 64
    'a@' + 'b' * 256,             # tail length > 255
    'a' * 315 + '@b.com',         # total length > 320
])
def test_is_email_false(value):
    assert validation.is_email(value) is False


# ---------------------------------------------------------------------------
# is_credit_card
# ---------------------------------------------------------------------------

def test_is_credit_card_any_type_visa():
    assert validation.is_credit_card('4111111111111111') is True


def test_is_credit_card_any_type_amex():
    assert validation.is_credit_card('378282246310005') is True


def test_is_credit_card_specific_type_visa_match():
    assert validation.is_credit_card('4111111111111111', 'VISA') is True


def test_is_credit_card_specific_type_visa_number_not_mastercard():
    assert validation.is_credit_card('4111111111111111', 'MASTERCARD') is False


def test_is_credit_card_specific_type_mastercard_match():
    assert validation.is_credit_card('5555555555554444', 'MASTERCARD') is True


def test_is_credit_card_specific_type_amex_match():
    assert validation.is_credit_card('378282246310005', 'AMERICAN_EXPRESS') is True


def test_is_credit_card_specific_type_amex_number_not_visa():
    assert validation.is_credit_card('378282246310005', 'VISA') is False


def test_is_credit_card_empty_card_type_means_any():
    assert validation.is_credit_card('4111111111111111', '') is True


@pytest.mark.parametrize('value', ['1234', 'abc', '', '   ', None, 4111111111111111])
def test_is_credit_card_false_for_invalid_input(value):
    assert validation.is_credit_card(value) is False


def test_is_credit_card_invalid_input_skips_card_type_check():
    # the empty-input early return happens before the card type lookup
    assert validation.is_credit_card('', 'NOPE') is False


@pytest.mark.parametrize('card_type', ['NOPE', 'visa'])
def test_is_credit_card_unknown_card_type_raises_key_error(card_type):
    with pytest.raises(KeyError, match='Invalid card type'):
        validation.is_credit_card('4111111111111111', card_type)


# ---------------------------------------------------------------------------
# is_camel_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['MyString', 'myString'])
def test_is_camel_case_true(value):
    assert validation.is_camel_case(value) is True


@pytest.mark.parametrize('value', [
    'mystring', 'HELLO', 'My String', '1MyString', 'My_String', '', '   ', None, 123,
])
def test_is_camel_case_false(value):
    assert validation.is_camel_case(value) is False


# ---------------------------------------------------------------------------
# is_snake_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['foo_bar_baz', 'foo_bar'])
def test_is_snake_case_default_separator_true(value):
    assert validation.is_snake_case(value) is True


@pytest.mark.parametrize('value', ['foo', 'foo-bar', '1foo_bar', '', '   ', None])
def test_is_snake_case_default_separator_false(value):
    assert validation.is_snake_case(value) is False


def test_is_snake_case_dash_separator_true():
    assert validation.is_snake_case('foo-bar-baz', '-') is True


def test_is_snake_case_dash_separator_rejects_underscore():
    assert validation.is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_true():
    assert validation.is_snake_case('foo.bar', '.') is True


def test_is_snake_case_custom_separator_leading_separator_true():
    assert validation.is_snake_case('.foo', '.') is True


def test_is_snake_case_custom_separator_missing_separator_false():
    assert validation.is_snake_case('foo', '.') is False


def test_is_snake_case_custom_separator_wrong_separator_false():
    assert validation.is_snake_case('foo_bar', '.') is False


# ---------------------------------------------------------------------------
# is_json
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['{"name": "Peter"}', '[1, 2, 3]', '{}', '[]'])
def test_is_json_true(value):
    assert validation.is_json(value) is True


@pytest.mark.parametrize('value', [
    '{nope}',
    '[1,]',          # wrapper matches but json.loads fails
    '{"a":1',        # unterminated
    '42',            # valid json but not dict/list
    '"text"',
    'null',
    '',
    '   ',
    None,
    123,
])
def test_is_json_false(value):
    assert validation.is_json(value) is False


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

UUID_STR = '6f8aa2f9-686c-4ac3-8766-5712354a04cf'
UUID_HEX = '6f8aa2f9686c4ac387665712354a04cf'


def test_is_uuid_hyphenated_true():
    assert validation.is_uuid(UUID_STR) is True


def test_is_uuid_accepts_uuid_object():
    assert validation.is_uuid(uuid.UUID(UUID_STR)) is True


def test_is_uuid_hex_rejected_by_default():
    assert validation.is_uuid(UUID_HEX) is False


def test_is_uuid_hex_accepted_when_allow_hex():
    assert validation.is_uuid(UUID_HEX, allow_hex=True) is True


def test_is_uuid_hyphenated_accepted_when_allow_hex():
    assert validation.is_uuid(UUID_STR, allow_hex=True) is True


def test_is_uuid_hex_from_uuid_object_allow_hex():
    assert validation.is_uuid(uuid.UUID(UUID_STR).hex, allow_hex=True) is True


@pytest.mark.parametrize('value', [
    'not-a-uuid',
    '',
    None,
    '6f8aa2f9-686c-4ac3-8766-5712354a04c',   # one character short
])
def test_is_uuid_false(value):
    assert validation.is_uuid(value) is False


def test_is_uuid_allow_hex_rejects_garbage():
    assert validation.is_uuid('xyz', allow_hex=True) is False


# ---------------------------------------------------------------------------
# is_ip_v4 / is_ip_v6 / is_ip
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255', '1.2.3.4'])
def test_is_ip_v4_true(value):
    assert validation.is_ip_v4(value) is True


@pytest.mark.parametrize('value', ['nope', '1.2.3', '255.200.100.999', '256.1.1.1', '', '   ', None])
def test_is_ip_v4_false(value):
    assert validation.is_ip_v4(value) is False


IPV6_FULL = '2001:db8:85a3:0000:0000:8a2e:370:7334'


def test_is_ip_v6_true():
    assert validation.is_ip_v6(IPV6_FULL) is True


@pytest.mark.parametrize('value', ['2001:db8:85a3:0000:0000:8a2e:370:?', 'nope', '', None])
def test_is_ip_v6_false(value):
    assert validation.is_ip_v6(value) is False


@pytest.mark.parametrize('value', ['255.200.100.75', IPV6_FULL])
def test_is_ip_true_for_v4_and_v6(value):
    assert validation.is_ip(value) is True


@pytest.mark.parametrize('value', ['1.2.3', 'nope', '', None])
def test_is_ip_false(value):
    assert validation.is_ip(value) is False


# ---------------------------------------------------------------------------
# is_palindrome
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['LOL', 'a', 'otto', 'aba'])
def test_is_palindrome_true(value):
    assert validation.is_palindrome(value) is True


@pytest.mark.parametrize('value', ['Lol', 'ROTFL', 'ab', '', '   ', None])
def test_is_palindrome_false(value):
    assert validation.is_palindrome(value) is False


def test_is_palindrome_ignore_case_true():
    assert validation.is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_ignore_case_still_false_when_different():
    assert validation.is_palindrome('ROTFL', ignore_case=True) is False


def test_is_palindrome_spaces_matter_by_default():
    assert validation.is_palindrome('ab a') is False


def test_is_palindrome_ignore_spaces_true():
    assert validation.is_palindrome('ab a', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_and_case_sentence():
    text = 'A man a plan a canal Panama'
    assert validation.is_palindrome(text, ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_sentence_fails_without_ignore_case():
    text = 'A man a plan a canal Panama'
    assert validation.is_palindrome(text, ignore_spaces=True) is False


# ---------------------------------------------------------------------------
# is_pangram
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    'The quick brown fox jumps over the lazy dog',
    'the quick brown fox jumps over the lazy dog',
    'abcdefghijklmnopqrstuvwxyz',
])
def test_is_pangram_true(value):
    assert validation.is_pangram(value) is True


@pytest.mark.parametrize('value', [
    'hello world',
    'THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG',   # letter check is case sensitive
    'The quick brown fox jumps over the lazy do',    # missing 'g'
    '',
    '   ',
    None,
])
def test_is_pangram_false(value):
    assert validation.is_pangram(value) is False


# ---------------------------------------------------------------------------
# is_isogram
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['dermatoglyphics', 'a', 'aA', 'a b'])
def test_is_isogram_true(value):
    assert validation.is_isogram(value) is True


@pytest.mark.parametrize('value', ['hello', 'aa', '', '   ', None, 123])
def test_is_isogram_false(value):
    assert validation.is_isogram(value) is False


# ---------------------------------------------------------------------------
# is_slug
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['my-blog-post-title', 'a', 'abc123', 'a--b'])
def test_is_slug_true(value):
    assert validation.is_slug(value) is True


@pytest.mark.parametrize('value', [
    'My blog post title',
    'my-Blog',
    'my-',
    '-my',
    'my slug',
    '',
    '   ',
    None,
])
def test_is_slug_false(value):
    assert validation.is_slug(value) is False


def test_is_slug_underscore_separator_true():
    assert validation.is_slug('my_slug', '_') is True


def test_is_slug_underscore_separator_rejects_dash():
    assert validation.is_slug('my-slug', '_') is False


def test_is_slug_default_separator_rejects_underscore():
    assert validation.is_slug('my_slug') is False


# ---------------------------------------------------------------------------
# contains_html
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '<strong>bold</strong>',
    '<script>alert(1)</script>',
    'my string is <strong>bold</strong>',
])
def test_contains_html_true(value):
    assert validation.contains_html(value) is True


@pytest.mark.parametrize('value', ['my string is not bold', '', 'hello world'])
def test_contains_html_false(value):
    assert validation.contains_html(value) is False


@pytest.mark.parametrize('value', [None, 123, b'<b>bold</b>'])
def test_contains_html_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.contains_html(value)


# ---------------------------------------------------------------------------
# words_count
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value, expected', [
    ('hello world', 2),
    ('one,two,three.stop', 4),
    ('! @ # % ... []', 0),
    ('', 0),
    ('hello   world', 2),
    ('a', 1),
    ('   ', 0),
])
def test_words_count_values(value, expected):
    assert validation.words_count(value) == expected


@pytest.mark.parametrize('value', [None, 123, b'hello'])
def test_words_count_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.words_count(value)


# ---------------------------------------------------------------------------
# __ISBNChecker (private helper, reached via module attribute)
# ---------------------------------------------------------------------------

ISBNChecker = getattr(validation, '__ISBNChecker')


def test_isbn_checker_rejects_non_string():
    with pytest.raises(InvalidInputError):
        ISBNChecker(None)


def test_isbn_checker_normalize_strips_hyphens():
    assert ISBNChecker('978-0312-498580').input_string == '9780312498580'


def test_isbn_checker_no_normalize_keeps_hyphens():
    assert ISBNChecker('978-0', normalize=False).input_string == '978-0'


def test_isbn_checker_is_isbn_13_method_true():
    assert ISBNChecker('9780312498580').is_isbn_13() is True


def test_isbn_checker_is_isbn_13_method_wrong_length_false():
    assert ISBNChecker('1506715214').is_isbn_13() is False


def test_isbn_checker_is_isbn_10_method_true():
    assert ISBNChecker('1506715214').is_isbn_10() is True


def test_isbn_checker_is_isbn_10_method_wrong_length_false():
    assert ISBNChecker('9780312498580').is_isbn_10() is False


# ---------------------------------------------------------------------------
# is_isbn_10
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '1506715214',
    '150-6715214',
    '1-5-0-6-7-1-5-2-1-4',
    '0000000000',
])
def test_is_isbn_10_true(value):
    assert validation.is_isbn_10(value) is True


@pytest.mark.parametrize('value', [
    '1506715215',       # bad checksum
    '150671521X',       # 'X' check digit is not supported
    '080442957X',
    '150671521',        # too short
    '15067152144',      # too long
    '',
    'abcdefghij',
    '150 6715214',      # space is not a digit
])
def test_is_isbn_10_false(value):
    assert validation.is_isbn_10(value) is False


def test_is_isbn_10_no_normalize_rejects_hyphens():
    assert validation.is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_no_normalize_accepts_plain_digits():
    assert validation.is_isbn_10('1506715214', normalize=False) is True


@pytest.mark.parametrize('value', [None, 1506715214])
def test_is_isbn_10_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(value)


# ---------------------------------------------------------------------------
# is_isbn_13
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '9780312498580',
    '978-0312498580',
    '0000000000000',
])
def test_is_isbn_13_true(value):
    assert validation.is_isbn_13(value) is True


@pytest.mark.parametrize('value', [
    '9780312498581',     # bad checksum
    '978031249858',      # too short
    '97803124985800',    # too long
    'abcdefghijklm',
    '1506715214',        # ISBN-10 length
    '',
])
def test_is_isbn_13_false(value):
    assert validation.is_isbn_13(value) is False


def test_is_isbn_13_no_normalize_rejects_hyphens():
    assert validation.is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_no_normalize_accepts_plain_digits():
    assert validation.is_isbn_13('9780312498580', normalize=False) is True


@pytest.mark.parametrize('value', [None, 9780312498580])
def test_is_isbn_13_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.is_isbn_13(value)


# ---------------------------------------------------------------------------
# is_isbn (either 10 or 13)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '9780312498580',
    '978-0312498580',
    '1506715214',
    '150-6715214',
    '0000000000',
])
def test_is_isbn_true(value):
    assert validation.is_isbn(value) is True


@pytest.mark.parametrize('value', [
    '9780312498581',
    '1506715215',
    '080442957X',
    '',
    'abc',
])
def test_is_isbn_false(value):
    assert validation.is_isbn(value) is False


def test_is_isbn_no_normalize_rejects_hyphenated_13():
    assert validation.is_isbn('978-0312498580', normalize=False) is False


def test_is_isbn_no_normalize_rejects_hyphenated_10():
    assert validation.is_isbn('150-6715214', normalize=False) is False


def test_is_isbn_no_normalize_accepts_plain_13():
    assert validation.is_isbn('9780312498580', normalize=False) is True


@pytest.mark.parametrize('value', [None, 42])
def test_is_isbn_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        validation.is_isbn(value)

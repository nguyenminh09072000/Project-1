import pytest

import string_utils.validation as validation

# Mutants intentionally not targeted, because their behaviour is identical to the original:
#  - ISBN-13 and ISBN-10 `product -= ...` (mutants 17 and 29): (-S) % m == 0 exactly when S % m == 0.
#  - is_email `len(input_string) > 321` (mutant 56): a string of length 321 can only pass the
#    split checks if head <= 64 and tail <= 255, which totals at most 320. The escaped-@
#    recursion keeps the length unchanged, so the result is still False.
#  - is_pangram `'XXXX'` replacement (mutant 151): only whitespace is affected, and the
#    superset check depends only on lowercase ASCII letters.


# ---------------------------------------------------------------------------
# Helpers: long but valid email domain parts
# ---------------------------------------------------------------------------

# 4 labels of 63 chars joined by dots -> exactly 255 chars
TAIL_255 = '.'.join(['b' * 63] * 4)
# 5 labels (50, 50, 50, 51, 51) joined by dots -> exactly 256 chars
TAIL_256 = '.'.join(['b' * 50, 'c' * 50, 'd' * 50, 'e' * 51, 'f' * 51])

EXPECTED_CARD_TYPES = {
    'VISA', 'MASTERCARD', 'AMERICAN_EXPRESS', 'DINERS_CLUB', 'DISCOVER', 'JCB',
}


# ---------------------------------------------------------------------------
# ISBN-13 checksum: the running sum must be accumulated, not overwritten
# ---------------------------------------------------------------------------

def test_is_isbn_13_bad_checksum_ending_in_zero_is_rejected():
    # weighted sum is 123 (mod 10 = 3); only the last digit (weight 1) is 0,
    # so an implementation that keeps only the last term would wrongly accept it
    assert validation.is_isbn_13('9780312498590') is False


def test_is_isbn_bad_checksum_ending_in_zero_is_rejected():
    assert validation.is_isbn('9780312498590') is False


# ---------------------------------------------------------------------------
# is_email: pre-check length boundary (320) and head/tail length boundaries
# ---------------------------------------------------------------------------

def test_is_email_length_exactly_320_is_accepted():
    local = 'a' * 64
    email = local + '@' + TAIL_255
    assert len(email) == 320
    assert validation.is_email(email) is True


def test_is_email_tail_exactly_255_is_accepted():
    email = 'a@' + TAIL_255
    assert len(TAIL_255) == 255
    assert validation.is_email(email) is True


def test_is_email_tail_256_is_rejected():
    email = 'a@' + TAIL_256
    assert len(TAIL_256) == 256
    assert validation.is_email(email) is False


# ---------------------------------------------------------------------------
# is_email: escaped space removal (head.replace('\\ ', ''))
# ---------------------------------------------------------------------------

def test_is_email_escaped_space_is_removed_not_replaced():
    # removing the escape yields a quoted '"a"' head, which unquotes to 'a'
    assert validation.is_email('\\ "a"@example.com') is True


# ---------------------------------------------------------------------------
# is_email: quoted-head detection needs BOTH quotes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['"abc@example.com', 'abc"@example.com'])
def test_is_email_head_with_only_one_quote_is_rejected(value):
    assert validation.is_email(value) is False


# ---------------------------------------------------------------------------
# is_email: quoted-head space stripping and slicing
# ---------------------------------------------------------------------------

def test_is_email_quoted_head_spaces_are_removed_before_unquoting():
    # original: '"a. .b"' -> '"a..b"' -> 'a..b' -> rejected by EMAIL_RE
    assert validation.is_email('"a. .b"@example.com') is False


def test_is_email_quoted_single_char_head_is_accepted():
    # slicing [1:-1] must strip exactly one quote on each side
    assert validation.is_email('"a"@example.com') is True


def test_is_email_quoted_two_char_head_is_accepted():
    assert validation.is_email('"ab"@example.com') is True


# ---------------------------------------------------------------------------
# is_email: escaped-@ recursion must not change head length
# ---------------------------------------------------------------------------

def test_is_email_escaped_at_replacement_keeps_head_length_limit():
    # after replacing the inner '@' with 'a' the head is exactly 64 chars (accepted);
    # any replacement that adds characters pushes the head over the limit
    head_inner_a = 'a' * 30
    head_inner_b = 'b' * 31
    email = '"' + head_inner_a + '@' + head_inner_b + '"@example.com'
    assert validation.is_email(email) is True


# ---------------------------------------------------------------------------
# is_credit_card: exact KeyError message
# ---------------------------------------------------------------------------

def test_is_credit_card_invalid_type_message_prefix_exact():
    with pytest.raises(KeyError) as exc_info:
        validation.is_credit_card('4111111111111111', 'NOPE')
    message = exc_info.value.args[0]
    prefix = 'Invalid card type "NOPE". Valid types are: '
    assert message.startswith(prefix)


def test_is_credit_card_invalid_type_message_lists_exact_types():
    with pytest.raises(KeyError) as exc_info:
        validation.is_credit_card('4111111111111111', 'NOPE')
    message = exc_info.value.args[0]
    prefix = 'Invalid card type "NOPE". Valid types are: '
    names = message[len(prefix):].split(', ')
    assert len(names) == len(EXPECTED_CARD_TYPES)
    assert set(names) == EXPECTED_CARD_TYPES


# ---------------------------------------------------------------------------
# is_snake_case: the dict keys must be exactly '_' and '-'
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['foo_bar baz', 'foo_bar!', 'foo_bar.'])
def test_is_snake_case_underscore_rejects_trailing_garbage(value):
    # the dedicated underscore regex is anchored; the generic template is not
    assert validation.is_snake_case(value) is False


@pytest.mark.parametrize('value', ['foo-bar baz', 'foo-bar!', 'foo-bar.'])
def test_is_snake_case_dash_rejects_trailing_garbage(value):
    assert validation.is_snake_case(value, '-') is False


def test_is_snake_case_underscore_valid_plain_still_true():
    assert validation.is_snake_case('foo_bar') is True


def test_is_snake_case_dash_valid_plain_still_true():
    assert validation.is_snake_case('foo-bar', '-') is True

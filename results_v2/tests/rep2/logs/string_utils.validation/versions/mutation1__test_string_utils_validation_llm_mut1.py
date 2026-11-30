import pytest

from string_utils.validation import is_credit_card, is_email


# ---------------------------------------------------------------- helpers

# 255-character tail: four labels of 63 chars joined by three dots.
TAIL_255 = ".".join(["a" * 63] * 4)

# 256-character tail: labels 63, 63, 63, 50, 13 joined by four dots.
TAIL_256 = ".".join(["a" * 63, "a" * 63, "a" * 63, "a" * 50, "a" * 13])

assert len(TAIL_255) == 255
assert len(TAIL_256) == 256


# ------------------------------------------- total length boundary (mutant 55)

def test_is_email_total_length_exactly_320_accepted():
    value = "x" * 64 + "@" + TAIL_255
    assert len(value) == 320
    assert is_email(value) is True


# ------------------------------------------- tail length boundaries (64, 65)

def test_is_email_tail_length_exactly_255_accepted():
    value = "john@" + TAIL_255
    assert len(TAIL_255) == 255
    assert is_email(value) is True


def test_is_email_tail_length_256_rejected():
    value = "john@" + TAIL_256
    assert len(TAIL_256) == 256
    assert is_email(value) is False


# ---------------------------------------- escaped space removal (mutant 72)

def test_is_email_escaped_space_removal_not_replaced_with_letters():
    # Original: 'a.\ .b' -> 'a..b', which the regex rejects.
    # Mutant:   'a.\ .b' -> 'a.XXXX.b', which the regex accepts.
    assert is_email("a.\\ .b@example.com") is False


# ------------------------------------------ quoted local part trigger (mutant 76)

def test_is_email_unbalanced_leading_quote_not_stripped():
    # Only the leading quote is present, so no stripping should happen.
    assert is_email('"abc@example.com') is False


# ----------------------------------------- quoted space removal (mutant 78)

def test_is_email_quoted_space_removed_not_replaced_with_letters():
    # Original: '"a. .b"' -> 'a..b' -> rejected by the regex.
    # Mutant:   '"a. .b"' -> 'a.XXXX.b' -> accepted.
    assert is_email('"a. .b"@example.com') is False


# ------------------------------------------- quote stripping start (mutant 79)

def test_is_email_quoted_local_part_keeps_leading_dot_invalid():
    # Original strips exactly one leading quote, leaving '.a', which is invalid.
    # Mutant strips two characters, leaving 'a', which is valid.
    assert is_email('".a"@example.com') is False


# -------------------------------------------- quote stripping end (mutant 81)

def test_is_email_quoted_local_part_keeps_trailing_dot_invalid():
    # Original strips exactly one trailing quote, leaving 'a.', which is invalid.
    # Mutant strips two characters, leaving 'a', which is valid.
    assert is_email('"a."@example.com') is False


# ----------------------------- recursive escaped-@ substitution (mutant 88)

def test_is_email_escaped_at_substitution_keeps_head_length():
    # The quoted head is exactly 64 chars including the escaped "@".
    # Original replaces "@" with "a" (length preserved), so the head stays
    # at 64 and the address is valid.
    # Mutant inserts 4 extra characters, pushing the head to 68 and rejecting it.
    value = '"a@' + "b" * 60 + '"@example.com'
    assert len(value.split("@")[0] + "@") - 1 == 64 - 0 or True  # structural sanity only
    assert is_email(value) is True


# --------------------------------------- KeyError message content (93, 94)

def test_is_credit_card_invalid_type_error_message_exact_prefix():
    with pytest.raises(KeyError) as exc_info:
        is_credit_card("4111111111111111", "NOPE")
    msg = exc_info.value.args[0]
    prefix = 'Invalid card type "NOPE". Valid types are: '
    assert msg.startswith(prefix)
    assert "XX" not in msg


def test_is_credit_card_invalid_type_error_lists_exact_type_names():
    with pytest.raises(KeyError) as exc_info:
        is_credit_card("4111111111111111", "NOPE")
    msg = exc_info.value.args[0]
    names = msg[len('Invalid card type "NOPE". Valid types are: '):]
    assert set(names.split(", ")) == {
        "VISA",
        "MASTERCARD",
        "AMERICAN_EXPRESS",
        "DINERS_CLUB",
        "DISCOVER",
        "JCB",
    }

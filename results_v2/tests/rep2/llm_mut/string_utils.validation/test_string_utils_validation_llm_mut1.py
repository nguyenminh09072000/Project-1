import pytest

from string_utils.validation import is_credit_card, is_email


# ---------------------------------------------------------------- helpers

# 255-character tail: four labels of 63 chars joined by three dots.
TAIL_255 = ".".join(["a" * 63] * 4)

# 256-character tail: labels 63, 63, 63, 50, 13 joined by four dots.
TAIL_256 = ".".join(["a" * 63, "a" * 63, "a" * 63, "a" * 50, "a" * 13])

assert len(TAIL_255) == 255
assert len(TAIL_256) == 256


# ------------------------------------------- tail length boundary (mutant 65)

def test_is_email_tail_length_256_rejected():
    value = "john@" + TAIL_256
    assert len(TAIL_256) == 256
    assert is_email(value) is False


# ---------------------------------------- escaped space removal (mutant 72)

def test_is_email_escaped_space_removal_not_replaced_with_letters():
    # Original: '"\ "' -> '""' -> empty local part -> rejected.
    # Mutant:   '"\ "' -> '"XXXX"' -> 'XXXX' -> accepted.
    assert is_email('"\\ "@example.com') is False


# ----------------------------------------- quoted space removal (mutant 78)

def test_is_email_quoted_space_removed_not_replaced_with_letters():
    # Original: '" "' -> '""' -> empty local part -> rejected.
    # Mutant:   '" "' -> '"XXXX"' -> 'XXXX' -> accepted.
    assert is_email('" "@example.com') is False


# ------------------------------------- quote stripping offsets (mutants 79, 81)

def test_is_email_single_char_quoted_local_part_accepted():
    # Original strips exactly one quote from each side, leaving 'a' -> accepted.
    # Mutant 79 ([2:-1]) and mutant 81 ([1:-2]) both leave '' -> rejected.
    assert is_email('"a"@example.com') is True


# ----------------------------------- recursive escaped-@ substitution (mutant 88)

def test_is_email_escaped_at_substitution_keeps_head_length():
    # The quoted head is exactly 64 chars including the escaped "@".
    # Original replaces "@" with "a" (length preserved), so the head stays
    # at 64 and the address is valid.
    # Mutant inserts 4 extra characters, pushing the head to 68 and rejecting it.
    value = '"a@' + "b" * 60 + '"@example.com'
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

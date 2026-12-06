import pytest

from boltons.mathutils import Bits, ceil, clamp, floor


# These tests compare the full exception text with ==, not a regex search.
# pytest's `match=` uses re.search, so it passes when the message merely
# contains the expected text. Exact comparison catches any added prefix or
# suffix, which is what the surviving mutants add.

def _raised_message(exc_info):
    return str(exc_info.value)


# ---------------------------------------------------------------------------
# clamp: exact message for upper < lower (line 67)
# ---------------------------------------------------------------------------

def test_clamp_error_message_is_exact_for_integer_bounds():
    with pytest.raises(ValueError) as exc:
        clamp(1, 5, 0)
    assert _raised_message(exc) == "expected upper bound (0) >= lower bound (5)"


def test_clamp_error_message_is_exact_for_float_bounds():
    with pytest.raises(ValueError) as exc:
        clamp(1.0, 2.5, 1.5)
    assert _raised_message(exc) == "expected upper bound (1.5) >= lower bound (2.5)"


def test_clamp_error_message_uses_repr_of_negative_infinity_bound():
    with pytest.raises(ValueError) as exc:
        clamp(0, lower=3, upper=float('-inf'))
    assert _raised_message(exc) == "expected upper bound (-inf) >= lower bound (3)"


# ---------------------------------------------------------------------------
# ceil: exact message when no option is >= x (line 93)
# ---------------------------------------------------------------------------

def test_ceil_error_message_is_exact_for_float_value():
    with pytest.raises(ValueError) as exc:
        ceil(50.1, options=[1.5, 2.5, 4, 6, 10, 25, 35, 50])
    assert _raised_message(exc) == "no ceil options greater than or equal to: 50.1"


def test_ceil_error_message_is_exact_for_integer_value():
    with pytest.raises(ValueError) as exc:
        ceil(7, options=[1, 2, 3])
    assert _raised_message(exc) == "no ceil options greater than or equal to: 7"


def test_ceil_error_message_is_exact_for_negative_value():
    with pytest.raises(ValueError) as exc:
        ceil(-2, options=[])
    assert _raised_message(exc) == "no ceil options greater than or equal to: -2"


# ---------------------------------------------------------------------------
# floor: exact message when no option is <= x (line 120)
# ---------------------------------------------------------------------------

def test_floor_error_message_is_exact_for_float_value():
    with pytest.raises(ValueError) as exc:
        floor(1.4, options=[1.5, 2.5, 4, 6, 10, 25, 35, 50])
    assert _raised_message(exc) == "no floor options less than or equal to: 1.4"


def test_floor_error_message_is_exact_for_integer_value():
    with pytest.raises(ValueError) as exc:
        floor(0, options=[1, 2, 3])
    assert _raised_message(exc) == "no floor options less than or equal to: 0"


def test_floor_error_message_is_exact_for_negative_value():
    with pytest.raises(ValueError) as exc:
        floor(-1, options=[0, 1])
    assert _raised_message(exc) == "no floor options less than or equal to: -1"


# ---------------------------------------------------------------------------
# Bits.__init__: exact TypeError for unsupported type (line 159)
# ---------------------------------------------------------------------------

def test_bits_bad_type_message_is_exact_for_float():
    with pytest.raises(TypeError) as exc:
        Bits(1.0)
    assert _raised_message(exc) == "initialized with bad type: float"


def test_bits_bad_type_message_is_exact_for_none():
    with pytest.raises(TypeError) as exc:
        Bits(None)
    assert _raised_message(exc) == "initialized with bad type: NoneType"


def test_bits_bad_type_message_is_exact_for_bool():
    with pytest.raises(TypeError) as exc:
        Bits(False)
    assert _raised_message(exc) == "initialized with bad type: bool"


# ---------------------------------------------------------------------------
# Bits.__init__: exact ValueError for negative values (line 161)
# ---------------------------------------------------------------------------

def test_bits_negative_message_is_exact_for_int():
    with pytest.raises(ValueError) as exc:
        Bits(-1)
    assert _raised_message(exc) == "Bits cannot represent negative values"


def test_bits_negative_message_is_exact_for_negative_binary_string():
    with pytest.raises(ValueError) as exc:
        Bits('-101')
    assert _raised_message(exc) == "Bits cannot represent negative values"


def test_bits_negative_message_is_exact_when_length_given():
    with pytest.raises(ValueError) as exc:
        Bits(-8, 8)
    assert _raised_message(exc) == "Bits cannot represent negative values"


# ---------------------------------------------------------------------------
# Bits.__init__: exact ValueError for values too wide (line 165)
# ---------------------------------------------------------------------------

def test_bits_too_wide_message_is_exact_for_int():
    with pytest.raises(ValueError) as exc:
        Bits(5, 2)
    assert _raised_message(exc) == "value 5 cannot be represented with 2 bits"


def test_bits_too_wide_message_is_exact_for_hex_string():
    with pytest.raises(ValueError) as exc:
        Bits('0xff', 4)
    assert _raised_message(exc) == "value 255 cannot be represented with 4 bits"


def test_bits_too_wide_message_is_exact_for_zero_length():
    with pytest.raises(ValueError) as exc:
        Bits(2, 0)
    assert _raised_message(exc) == "value 2 cannot be represented with 0 bits"

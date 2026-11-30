import pytest

from boltons.mathutils import Bits, ceil, clamp, floor


VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# clamp: upper/lower bound error message (exact text, no decoration)

def test_clamp_error_message_exact_text_int_bounds():
    with pytest.raises(ValueError) as exc:
        clamp(1, 5, 0)
    assert str(exc.value) == 'expected upper bound (0) >= lower bound (5)'


def test_clamp_error_message_has_no_extra_prefix_or_suffix():
    with pytest.raises(ValueError) as exc:
        clamp(1, 5, 0)
    msg = str(exc.value)
    assert not msg.startswith('XX')
    assert not msg.endswith('XX')
    assert msg.startswith('expected upper bound')
    assert msg.endswith('lower bound (5)')


def test_clamp_error_message_uses_repr_of_float_bounds():
    with pytest.raises(ValueError) as exc:
        clamp(2, 2.5, 1.5)
    assert str(exc.value) == 'expected upper bound (1.5) >= lower bound (2.5)'


def test_clamp_error_message_uses_repr_of_strings():
    with pytest.raises(ValueError) as exc:
        clamp('m', 'z', 'a')
    assert str(exc.value) == "expected upper bound ('a') >= lower bound ('z')"


# ceil: no-option-found error message

def test_ceil_error_message_exact_text_for_integer_input():
    with pytest.raises(ValueError) as exc:
        ceil(51, options=VALID_CABLE_CSA)
    assert str(exc.value) == 'no ceil options greater than or equal to: 51'


def test_ceil_error_message_exact_text_for_float_input():
    with pytest.raises(ValueError) as exc:
        ceil(50.5, options=VALID_CABLE_CSA)
    assert str(exc.value) == 'no ceil options greater than or equal to: 50.5'


def test_ceil_error_message_exact_text_for_empty_options():
    with pytest.raises(ValueError) as exc:
        ceil(7, options=[])
    assert str(exc.value) == 'no ceil options greater than or equal to: 7'


def test_ceil_error_message_has_no_decoration():
    with pytest.raises(ValueError) as exc:
        ceil(51, options=VALID_CABLE_CSA)
    msg = str(exc.value)
    assert not msg.startswith('XX')
    assert not msg.endswith('XX')


# floor: no-option-found error message

def test_floor_error_message_exact_text_for_float_input():
    with pytest.raises(ValueError) as exc:
        floor(1.0, options=VALID_CABLE_CSA)
    assert str(exc.value) == 'no floor options less than or equal to: 1.0'


def test_floor_error_message_exact_text_for_integer_input():
    with pytest.raises(ValueError) as exc:
        floor(0, options=[])
    assert str(exc.value) == 'no floor options less than or equal to: 0'


def test_floor_error_message_exact_text_for_negative_input():
    with pytest.raises(ValueError) as exc:
        floor(-2.5, options=VALID_CABLE_CSA)
    assert str(exc.value) == 'no floor options less than or equal to: -2.5'


def test_floor_error_message_has_no_decoration():
    with pytest.raises(ValueError) as exc:
        floor(1.0, options=VALID_CABLE_CSA)
    msg = str(exc.value)
    assert not msg.startswith('XX')
    assert not msg.endswith('XX')


# Bits.__init__: bad type error message

def test_bits_bad_type_message_exact_text_for_float():
    with pytest.raises(TypeError) as exc:
        Bits(5.0)
    assert str(exc.value) == 'initialized with bad type: float'


def test_bits_bad_type_message_exact_text_for_none():
    with pytest.raises(TypeError) as exc:
        Bits(None)
    assert str(exc.value) == 'initialized with bad type: NoneType'


def test_bits_bad_type_message_exact_text_for_tuple():
    with pytest.raises(TypeError) as exc:
        Bits((1, 0))
    assert str(exc.value) == 'initialized with bad type: tuple'


def test_bits_bad_type_message_exact_text_for_bool():
    with pytest.raises(TypeError) as exc:
        Bits(False)
    assert str(exc.value) == 'initialized with bad type: bool'


def test_bits_bad_type_message_has_no_decoration():
    with pytest.raises(TypeError) as exc:
        Bits(5.0)
    msg = str(exc.value)
    assert not msg.startswith('XX')
    assert not msg.endswith('XX')


# Bits.__init__: negative value error message

def test_bits_negative_message_exact_text_no_length():
    with pytest.raises(ValueError) as exc:
        Bits(-1)
    assert str(exc.value) == 'Bits cannot represent negative values'


def test_bits_negative_message_exact_text_with_length():
    with pytest.raises(ValueError) as exc:
        Bits(-5, 8)
    assert str(exc.value) == 'Bits cannot represent negative values'


def test_bits_negative_message_exact_text_from_int_classmethod():
    with pytest.raises(ValueError) as exc:
        Bits.from_int(-3)
    assert str(exc.value) == 'Bits cannot represent negative values'


def test_bits_negative_message_has_no_decoration():
    with pytest.raises(ValueError) as exc:
        Bits(-1)
    msg = str(exc.value)
    assert not msg.startswith('XX')
    assert not msg.endswith('XX')


# Bits.__init__: value too large for length error message

def test_bits_too_large_message_exact_text_string_input():
    with pytest.raises(ValueError) as exc:
        Bits('101', 2)
    assert str(exc.value) == 'value 5 cannot be represented with 2 bits'


def test_bits_too_large_message_exact_text_int_input():
    with pytest.raises(ValueError) as exc:
        Bits(5, 2)
    assert str(exc.value) == 'value 5 cannot be represented with 2 bits'


def test_bits_too_large_message_exact_text_hex_input():
    with pytest.raises(ValueError) as exc:
        Bits('0x1F', 4)
    assert str(exc.value) == 'value 31 cannot be represented with 4 bits'


def test_bits_too_large_message_exact_text_from_int_classmethod():
    with pytest.raises(ValueError) as exc:
        Bits.from_int(9, 3)
    assert str(exc.value) == 'value 9 cannot be represented with 3 bits'


def test_bits_too_large_message_has_no_decoration():
    with pytest.raises(ValueError) as exc:
        Bits(5, 2)
    msg = str(exc.value)
    assert not msg.startswith('XX')
    assert not msg.endswith('XX')

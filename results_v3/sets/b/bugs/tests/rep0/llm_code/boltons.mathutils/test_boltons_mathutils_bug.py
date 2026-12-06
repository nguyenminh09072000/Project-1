import math

import pytest

import boltons.mathutils
from boltons.mathutils import Bits, ceil, clamp, floor


class _SubBits(Bits):
    """Subclass used to check type-identity checks and classmethod return types."""


class _MyInt(int):
    """int subclass: type(val) is not int, so Bits must reject it."""


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_exposes_public_names():
    assert boltons.mathutils.Bits is Bits
    assert boltons.mathutils.clamp is clamp
    assert boltons.mathutils.ceil is ceil
    assert boltons.mathutils.floor is floor


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_inside_range_returns_int_unchanged():
    result = clamp(2, 0, 5)
    assert result == 2
    assert type(result) is int


def test_clamp_inside_range_returns_float_unchanged():
    result = clamp(2.5, 0, 5)
    assert result == 2.5
    assert type(result) is float


def test_clamp_float_inside_range_keeps_float_type():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert type(result) is float


def test_clamp_below_lower_returns_lower_bound_object():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_above_upper_returns_upper_bound_object():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_only_upper_bound_given():
    result = clamp(123, upper=5)
    assert result == 5
    assert type(result) is int


def test_clamp_only_lower_bound_given():
    assert clamp(-5, lower=0) == 0
    assert clamp(7, lower=0) == 7


def test_clamp_no_bounds_returns_value():
    assert clamp(3) == 3
    assert clamp(-1e300) == -1e300
    assert clamp(1e300) == 1e300


def test_clamp_value_equal_to_lower_bound_is_unchanged():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound_is_unchanged():
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_bounds_forces_that_value():
    assert clamp(7, 3, 3) == 3
    assert clamp(-7, 3, 3) == 3


def test_clamp_infinite_value_clamped_to_finite_bounds():
    assert clamp(math.inf, 0, 5) == 5
    assert clamp(-math.inf, 0, 5) == 0


def test_clamp_infinite_lower_bound_allowed_with_default_upper():
    assert clamp(0, lower=math.inf) == math.inf


def test_clamp_nan_value_passes_through():
    # min/max with NaN keep the NaN operand
    assert math.isnan(clamp(math.nan, 0, 5))


def test_clamp_works_with_strings():
    assert clamp('m', 'a', 'z') == 'm'
    assert clamp('zz', 'a', 'm') == 'm'
    assert clamp('0', 'a', 'z') == 'a'


def test_clamp_upper_below_lower_raises_value_error():
    with pytest.raises(ValueError) as exc:
        clamp(1, 5, 0)
    assert str(exc.value) == 'expected upper bound (0) >= lower bound (5)'


def test_clamp_float_bounds_error_message_uses_repr():
    with pytest.raises(ValueError) as exc:
        clamp(1, 5.0, 0.0)
    assert str(exc.value) == 'expected upper bound (0.0) >= lower bound (5.0)'


def test_clamp_bounds_check_happens_before_value_is_used():
    # the bound check runs first, so an unorderable x still gives ValueError
    with pytest.raises(ValueError):
        clamp(None, 5, 0)


# ---------------------------------------------------------------------------
# ceil
# NOTE: with options given, the current code raises ValueError for every x
# that has a valid option (the bisect test is inverted) and IndexError for x
# above all options. Tests record that current behaviour.
# ---------------------------------------------------------------------------

VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


def test_ceil_no_options_rounds_positive_float_up():
    assert ceil(3.2) == 4


def test_ceil_no_options_rounds_negative_float_toward_zero():
    assert ceil(-3.2) == -3


def test_ceil_no_options_integer_unchanged():
    assert ceil(4) == 4


def test_ceil_no_options_returns_int_type():
    assert type(ceil(3.2)) is int


def test_ceil_no_options_zero_and_small_negative():
    assert ceil(0) == 0
    assert ceil(-0.5) == 0


def test_ceil_explicit_none_options_same_as_default():
    assert ceil(3.2, options=None) == 4


def test_ceil_no_options_nan_raises_value_error():
    with pytest.raises(ValueError):
        ceil(math.nan)


def test_ceil_no_options_infinity_raises_overflow_error():
    with pytest.raises(OverflowError):
        ceil(math.inf)


def test_ceil_with_options_value_between_options_raises_value_error():
    with pytest.raises(ValueError) as exc:
        ceil(3.5, options=VALID_CABLE_CSA)
    assert str(exc.value) == 'no ceil options greater than or equal to: 3.5'


def test_ceil_with_options_value_equal_to_option_raises_value_error():
    # docstring promises 4; current code raises instead
    with pytest.raises(ValueError) as exc:
        ceil(4, options=VALID_CABLE_CSA)
    assert str(exc.value) == 'no ceil options greater than or equal to: 4'


def test_ceil_with_options_value_equal_to_max_option_raises_value_error():
    with pytest.raises(ValueError) as exc:
        ceil(50, options=VALID_CABLE_CSA)
    assert str(exc.value) == 'no ceil options greater than or equal to: 50'


def test_ceil_with_options_value_below_min_option_raises_value_error():
    with pytest.raises(ValueError) as exc:
        ceil(0, options=VALID_CABLE_CSA)
    assert str(exc.value) == 'no ceil options greater than or equal to: 0'


def test_ceil_with_options_negative_value_raises_value_error():
    with pytest.raises(ValueError):
        ceil(-10, options=[1, 2])


def test_ceil_with_options_value_above_max_option_raises_index_error():
    with pytest.raises(IndexError):
        ceil(51, options=VALID_CABLE_CSA)


def test_ceil_with_options_far_above_max_raises_index_error():
    with pytest.raises(IndexError):
        ceil(1000, options=[1, 2])


def test_ceil_with_empty_list_options_raises_index_error():
    with pytest.raises(IndexError):
        ceil(5, options=[])


def test_ceil_with_empty_tuple_options_raises_index_error():
    with pytest.raises(IndexError):
        ceil(5, options=())


def test_ceil_with_unsorted_options_does_not_raise_type_error():
    # options are sorted internally; unsorted input is accepted
    with pytest.raises(ValueError):
        ceil(3, options=[10, 1, 4])


# ---------------------------------------------------------------------------
# floor
# NOTE: the options check is inverted. With options given the function returns
# math.floor(x) (ignoring options). Without options it fails in sorted(None).
# ---------------------------------------------------------------------------

def test_floor_with_options_returns_math_floor_of_value():
    result = floor(3.5, options=VALID_CABLE_CSA)
    assert result == 3
    assert type(result) is int


def test_floor_with_options_value_equal_to_option_returns_floor():
    # docstring promises 2.5; current code returns the integer floor
    assert floor(2.5, options=VALID_CABLE_CSA) == 2


def test_floor_with_options_negative_value_floors_downward():
    assert floor(-2.5, options=VALID_CABLE_CSA) == -3


def test_floor_with_options_integer_value_unchanged():
    result = floor(7, options=[1])
    assert result == 7
    assert type(result) is int


def test_floor_with_empty_options_still_uses_math_floor():
    assert floor(7.9, options=()) == 7


def test_floor_with_options_nan_raises_value_error():
    with pytest.raises(ValueError):
        floor(math.nan, options=[1])


def test_floor_without_options_raises_type_error():
    with pytest.raises(TypeError, match='NoneType'):
        floor(3.7)


def test_floor_explicit_none_options_raises_type_error():
    with pytest.raises(TypeError, match='NoneType'):
        floor(3.7, options=None)


# ---------------------------------------------------------------------------
# Bits: __init__
# ---------------------------------------------------------------------------

def test_bits_init_default_is_zero_with_length_one():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_init_int_infers_minimal_length():
    assert Bits(5).len == 3
    assert Bits(1).len == 1
    assert Bits(255).len == 8
    assert Bits(256).len == 9


def test_bits_init_zero_infers_length_one():
    assert Bits(0).len == 1


def test_bits_init_explicit_length_pads_leading_zeros():
    b = Bits(5, 6)
    assert b.val == 5
    assert b.len == 6
    assert b.as_bin() == '000101'


def test_bits_init_value_equal_to_power_of_two_is_accepted():
    # the check is `val > 2 ** len`, so val == 2 ** len is accepted
    b = Bits(4, 2)
    assert b.val == 4
    assert b.len == 2


def test_bits_init_value_exceeding_length_raises_value_error():
    with pytest.raises(ValueError) as exc:
        Bits(5, 2)
    assert str(exc.value) == 'value 5 cannot be represented with 2 bits'


def test_bits_init_nonzero_value_with_zero_length_raises():
    with pytest.raises(ValueError) as exc:
        Bits(2, 0)
    assert str(exc.value) == 'value 2 cannot be represented with 0 bits'


def test_bits_init_value_one_with_zero_length_is_accepted():
    b = Bits(1, 0)
    assert b.val == 1
    assert b.len == 0


def test_bits_init_negative_int_raises_value_error():
    with pytest.raises(ValueError) as exc:
        Bits(-1)
    assert str(exc.value) == 'Bits cannot represent negative values'


def test_bits_init_negative_int_with_length_raises_value_error():
    with pytest.raises(ValueError, match='negative values'):
        Bits(-1, 8)


def test_bits_init_bool_rejected_with_type_error():
    with pytest.raises(TypeError) as exc:
        Bits(True)
    assert str(exc.value) == 'initialized with bad type: bool'


def test_bits_init_float_rejected_with_type_error():
    with pytest.raises(TypeError) as exc:
        Bits(1.0)
    assert str(exc.value) == 'initialized with bad type: float'


def test_bits_init_float_with_length_rejected_with_type_error():
    with pytest.raises(TypeError, match='float'):
        Bits(1.0, 3)


def test_bits_init_none_rejected_with_type_error():
    with pytest.raises(TypeError) as exc:
        Bits(None)
    assert str(exc.value) == 'initialized with bad type: NoneType'


def test_bits_init_tuple_rejected_with_type_error():
    with pytest.raises(TypeError) as exc:
        Bits((1, 0))
    assert str(exc.value) == 'initialized with bad type: tuple'


def test_bits_init_int_subclass_rejected_with_type_error():
    with pytest.raises(TypeError) as exc:
        Bits(_MyInt(5))
    assert str(exc.value) == 'initialized with bad type: _MyInt'


def test_bits_init_binary_string_value_and_length():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_binary_string_keeps_leading_zeros_in_length():
    b = Bits('0011')
    assert b.val == 3
    assert b.len == 4


def test_bits_init_binary_string_single_zero():
    b = Bits('0')
    assert b.val == 0
    assert b.len == 1


def test_bits_init_binary_string_with_explicit_length():
    b = Bits('101', 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_init_binary_string_value_too_big_for_explicit_length():
    with pytest.raises(ValueError) as exc:
        Bits('11', 1)
    assert str(exc.value) == 'value 3 cannot be represented with 1 bits'


def test_bits_init_empty_string_is_zero_length_zero_value():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_init_binary_string_with_0b_prefix_accepted_by_int():
    # int(..., 2) accepts a '0b' prefix, and len counts the prefix characters
    b = Bits('0b101')
    assert b.val == 5
    assert b.len == 5


def test_bits_init_invalid_binary_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_init_negative_binary_string_raises_value_error():
    with pytest.raises(ValueError) as exc:
        Bits('-1')
    assert str(exc.value) == 'Bits cannot represent negative values'


def test_bits_init_hex_string_length_is_four_bits_per_digit():
    b = Bits('0xFF')
    assert b.val == 255
    assert b.len == 8


def test_bits_init_hex_string_lowercase_digits():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_init_hex_string_with_leading_zero_digits_counts_them():
    b = Bits('0x001F')
    assert b.val == 31
    assert b.len == 16


def test_bits_init_hex_zero_digit_gives_length_four():
    b = Bits('0x0')
    assert b.val == 0
    assert b.len == 4


def test_bits_init_hex_string_with_explicit_length():
    b = Bits('0xFF', 16)
    assert b.val == 255
    assert b.len == 16


def test_bits_init_hex_string_value_too_big_for_explicit_length():
    with pytest.raises(ValueError) as exc:
        Bits('0xFF', 4)
    assert str(exc.value) == 'value 255 cannot be represented with 4 bits'


def test_bits_init_hex_prefix_only_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_init_hex_invalid_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits('0xZZ')


def test_bits_init_bytes_binary_text_decoded():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_bytes_hex_text_decoded():
    b = Bits(b'0x1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_init_empty_bytes_is_zero_length_zero_value():
    b = Bits(b'')
    assert b.val == 0
    assert b.len == 0


def test_bits_init_non_ascii_bytes_raise_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


def test_bits_init_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_list_uses_truthiness_of_elements():
    # 1 -> '1', 0 -> '0', 'x' -> '1', None -> '0'
    b = Bits([1, 0, 'x', None])
    assert b.val == 10
    assert b.len == 4


def test_bits_init_empty_list_is_zero_length_zero_value():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_init_all_zero_list_keeps_length():
    b = Bits([0, 0, 0])
    assert b.val == 0
    assert b.len == 3


def test_bits_init_list_with_explicit_length():
    b = Bits([1, 0], 5)
    assert b.val == 2
    assert b.len == 5


def test_bits_init_list_value_too_big_for_explicit_length():
    with pytest.raises(ValueError) as exc:
        Bits([1, 1, 1], 2)
    assert str(exc.value) == 'value 7 cannot be represented with 2 bits'


def test_bits_uses_slots_and_has_no_instance_dict():
    assert Bits.__slots__ == ('val', 'len')
    b = Bits(5)
    assert not hasattr(b, '__dict__')
    with pytest.raises(AttributeError):
        b.extra = 1


# ---------------------------------------------------------------------------
# Bits: __getitem__
# ---------------------------------------------------------------------------

def test_bits_getitem_index_is_msb_first():
    b = Bits(5)  # '101'
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_bits_getitem_returns_bool_type():
    assert type(Bits(5)[0]) is bool
    assert type(Bits(5)[1]) is bool


def test_bits_getitem_mixed_pattern():
    b = Bits(6)  # '110'
    assert b[0] is True
    assert b[1] is True
    assert b[2] is False


def test_bits_getitem_zero_value_all_false():
    b = Bits(0, 4)
    assert [b[i] for i in range(4)] == [False, False, False, False]


def test_bits_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError) as exc:
        Bits(5)[3]
    assert exc.value.args == (3,)


def test_bits_getitem_index_far_past_length_raises_index_error():
    with pytest.raises(IndexError) as exc:
        Bits(5)[10]
    assert exc.value.args == (10,)


def test_bits_getitem_negative_index_does_not_wrap():
    # negative ints are not rejected and do not wrap; they evaluate to False here
    assert Bits(5)[-1] is False
    assert Bits(5)[-2] is False


def test_bits_getitem_slice_returns_bits_instance():
    assert isinstance(Bits(6)[0:2], Bits)


def test_bits_getitem_slice_prefix():
    # '110'[0:2] == '11'
    assert Bits(6)[0:2] == Bits(3, 2)


def test_bits_getitem_slice_suffix():
    # '110'[1:] == '10'
    assert Bits(6)[1:] == Bits(2, 2)


def test_bits_getitem_slice_single_char():
    assert Bits(6)[:1] == Bits(1, 1)


def test_bits_getitem_slice_reversed_string():
    # '110'[::-1] == '011'
    result = Bits(6)[::-1]
    assert result == Bits(3, 3)
    assert result.len == 3


def test_bits_getitem_slice_with_step():
    # '110'[::2] == '10'
    assert Bits(6)[::2] == Bits(2, 2)


def test_bits_getitem_slice_negative_start():
    # '110'[-2:] == '10'
    assert Bits(6)[-2:] == Bits(2, 2)


def test_bits_getitem_full_slice_equals_original():
    assert Bits(5)[:] == Bits(5)


def test_bits_getitem_empty_slice_gives_zero_length():
    result = Bits(5)[1:1]
    assert result.len == 0
    assert result.val == 0


def test_bits_getitem_slice_length_matches_slice_size():
    assert len(Bits(5)[0:2]) == 2


def test_bits_getitem_string_key_raises_type_error_with_type():
    with pytest.raises(TypeError) as exc:
        Bits(5)['a']
    assert exc.value.args == (str,)


def test_bits_getitem_float_key_raises_type_error_with_type():
    with pytest.raises(TypeError) as exc:
        Bits(5)[1.0]
    assert exc.value.args == (float,)


def test_bits_getitem_bool_key_rejected_as_not_int():
    with pytest.raises(TypeError) as exc:
        Bits(5)[True]
    assert exc.value.args == (bool,)


def test_bits_getitem_none_key_raises_type_error():
    with pytest.raises(TypeError) as exc:
        Bits(5)[None]
    assert exc.value.args == (type(None),)


# ---------------------------------------------------------------------------
# Bits: __len__
# ---------------------------------------------------------------------------

def test_bits_len_returns_length():
    assert len(Bits(5)) == 3
    assert len(Bits(5, 8)) == 8
    assert len(Bits()) == 1


def test_bits_len_empty_is_zero():
    assert len(Bits('')) == 0


# ---------------------------------------------------------------------------
# Bits: __eq__
# ---------------------------------------------------------------------------

def test_bits_eq_same_value_and_length_is_true():
    assert Bits(5) == Bits(5)
    assert Bits(5, 6) == Bits(5, 6)


def test_bits_eq_same_value_different_length_is_false():
    assert (Bits(5, 4) == Bits(5)) is False


def test_bits_eq_different_value_is_false():
    assert (Bits(5) == Bits(4)) is False


def test_bits_eq_equal_from_different_sources():
    assert Bits('101') == Bits([1, 0, 1])
    assert Bits(b'101') == Bits(5)
    assert Bits('0b101') != Bits(5)  # length differs (5 vs 3)


def test_bits_eq_non_bits_operand_returns_not_implemented():
    assert Bits(5).__eq__(5) is NotImplemented


def test_bits_eq_with_int_is_false_and_ne_is_true():
    assert (Bits(5) == 5) is False
    assert (Bits(5) != 5) is True


def test_bits_eq_subclass_instance_is_not_equal():
    assert (_SubBits(5) == Bits(5)) is False
    assert (Bits(5) == _SubBits(5)) is False


def test_bits_eq_zero_length_values_equal():
    assert Bits('') == Bits('')
    assert Bits('') == Bits(0, 0)


# ---------------------------------------------------------------------------
# Bits: __hash__
# ---------------------------------------------------------------------------

def test_bits_hash_is_hash_of_value():
    assert hash(Bits(5)) == hash(5)
    assert hash(Bits(5, 8)) == hash(5)


def test_bits_hash_equal_objects_have_equal_hash():
    assert hash(Bits('101')) == hash(Bits(5))


def test_bits_hash_set_keeps_same_value_different_lengths_distinct():
    s = {Bits(5), Bits(5, 4)}
    assert len(s) == 2


def test_bits_hash_usable_as_dict_key():
    d = {Bits(5): 'x'}
    assert d[Bits('101')] == 'x'


# ---------------------------------------------------------------------------
# Bits: __or__ / __and__
# ---------------------------------------------------------------------------

def test_bits_or_combines_values():
    assert Bits(5) | Bits(2) == Bits(7, 3)


def test_bits_or_uses_max_length():
    result = Bits(1) | Bits(8, 4)
    assert result == Bits(9, 4)
    assert result.len == 4


def test_bits_or_with_zero_length_operand():
    assert Bits('') | Bits(1) == Bits(1, 1)


def test_bits_or_non_bits_operand_returns_not_implemented():
    assert Bits(5).__or__(2) is NotImplemented


def test_bits_or_non_bits_operand_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) | 2


def test_bits_and_masks_values():
    assert Bits(5) & Bits(3) == Bits(1, 3)


def test_bits_and_uses_max_length():
    result = Bits(5) & Bits(1, 1)
    assert result == Bits(1, 3)
    assert result.len == 3


def test_bits_and_with_zero_value_gives_zero_of_max_length():
    result = Bits(5) & Bits(0, 1)
    assert result == Bits(0, 3)
    assert result.len == 3


def test_bits_and_non_bits_operand_returns_not_implemented():
    assert Bits(5).__and__(1) is NotImplemented


def test_bits_and_non_bits_operand_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) & 1


# ---------------------------------------------------------------------------
# Bits: __lshift__ / __rshift__
# ---------------------------------------------------------------------------

def test_bits_lshift_shifts_value_and_grows_length():
    assert Bits(5) << 2 == Bits(20, 5)


def test_bits_lshift_zero_is_identity():
    assert Bits(5) << 0 == Bits(5)


def test_bits_lshift_length_is_len_plus_shift():
    result = Bits(1) << 3
    assert result.val == 8
    assert result.len == 4


def test_bits_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError, match='negative shift count'):
        Bits(5) << -1


def test_bits_lshift_non_int_operand_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) << Bits(1)


def test_bits_rshift_drops_low_bits():
    assert Bits(5) >> 1 == Bits(2, 2)


def test_bits_rshift_to_zero_length():
    result = Bits(5) >> 3
    assert result.val == 0
    assert result.len == 0


def test_bits_rshift_past_length_gives_negative_length():
    # length is not clamped at zero: len - shift goes negative
    result = Bits(5) >> 4
    assert result.val == 0
    assert result.len == -1


def test_bits_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError, match='negative shift count'):
        Bits(5) >> -1


# ---------------------------------------------------------------------------
# Bits: as_list / as_bin / as_hex / as_int / as_bytes
# ---------------------------------------------------------------------------

def test_bits_as_list_msb_first():
    assert Bits(5).as_list() == [True, False, True]


def test_bits_as_list_includes_padding():
    assert Bits(1, 4).as_list() == [False, False, False, True]


def test_bits_as_list_roundtrip_from_list():
    assert Bits([True, False]).as_list() == [True, False]


def test_bits_as_bin_no_padding():
    assert Bits(5).as_bin() == '101'


def test_bits_as_bin_with_padding():
    assert Bits(5, 6).as_bin() == '000101'


def test_bits_as_bin_single_zero():
    assert Bits(0).as_bin() == '0'


def test_bits_as_bin_full_byte():
    assert Bits(255).as_bin() == '11111111'


def test_bits_as_bin_value_equal_to_power_of_two_exceeds_length():
    # Bits(4, 2) is accepted, but its binary form is wider than its length
    b = Bits(4, 2)
    assert b.as_bin() == '100'
    assert len(b) == 2


def test_bits_as_hex_pads_to_whole_byte():
    assert Bits(5).as_hex() == '05'


def test_bits_as_hex_full_byte_uppercase():
    assert Bits(255).as_hex() == 'FF'
    assert Bits(0xab).as_hex() == 'AB'


def test_bits_as_hex_zero_is_one_byte():
    assert Bits(0).as_hex() == '00'


def test_bits_as_hex_nine_bits_is_two_bytes():
    assert Bits(256, 9).as_hex() == '0100'


def test_bits_as_hex_twenty_bits_is_three_bytes():
    assert Bits(0xABCDE, 20).as_hex() == '0ABCDE'


def test_bits_as_hex_leading_zero_digits_preserved():
    assert Bits('0x001F').as_hex() == '001F'


def test_bits_as_int_returns_value():
    result = Bits(5).as_int()
    assert result == 5
    assert type(result) is int


def test_bits_as_bytes_single_byte():
    assert Bits(255).as_bytes() == b'\xff'


def test_bits_as_bytes_pads_to_whole_bytes():
    assert Bits(5).as_bytes() == b'\x05'


def test_bits_as_bytes_multi_byte():
    assert Bits(0x1234, 16).as_bytes() == b'\x12\x34'


def test_bits_as_bytes_leading_zero_byte():
    assert Bits('0x001F').as_bytes() == b'\x00\x1f'


def test_bits_as_bytes_nine_bits_gives_two_bytes():
    assert Bits(256, 9).as_bytes() == b'\x01\x00'


# ---------------------------------------------------------------------------
# Bits: classmethod constructors
# ---------------------------------------------------------------------------

def test_bits_from_list():
    assert Bits.from_list([True, False, True]) == Bits(5)


def test_bits_from_list_single_true():
    b = Bits.from_list([True])
    assert b.val == 1
    assert b.len == 1


def test_bits_from_list_empty():
    b = Bits.from_list([])
    assert b.val == 0
    assert b.len == 0


def test_bits_from_bin_string():
    assert Bits.from_bin('101') == Bits(5)


def test_bits_from_bin_bytes():
    assert Bits.from_bin(b'101') == Bits(5)


def test_bits_from_bin_empty_string():
    b = Bits.from_bin('')
    assert b.val == 0
    assert b.len == 0


def test_bits_from_hex_without_prefix_adds_it():
    b = Bits.from_hex('1F')
    assert b == Bits(31, 8)
    assert b.len == 8


def test_bits_from_hex_with_prefix_not_doubled():
    assert Bits.from_hex('0x1F') == Bits(31, 8)


def test_bits_from_hex_bytes_input():
    assert Bits.from_hex(b'FF') == Bits(255, 8)


def test_bits_from_hex_lowercase_digits():
    assert Bits.from_hex('ff') == Bits(255, 8)


def test_bits_from_hex_empty_raises_value_error():
    # '' becomes '0x', which int() rejects
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_bits_from_hex_uppercase_prefix_is_not_recognised():
    # '0X1F' does not start with '0x', so '0x' is prepended and parsing fails
    with pytest.raises(ValueError):
        Bits.from_hex('0X1F')


def test_bits_from_int_no_length():
    assert Bits.from_int(5) == Bits(5)


def test_bits_from_int_with_length():
    b = Bits.from_int(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_from_int_negative_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_int(-1)


def test_bits_from_int_too_large_for_length_raises_value_error():
    with pytest.raises(ValueError) as exc:
        Bits.from_int(9, 3)
    assert str(exc.value) == 'value 9 cannot be represented with 3 bits'


def test_bits_from_bytes_single_byte():
    b = Bits.from_bytes(b'\x1f')
    assert b == Bits(31, 8)
    assert b.len == 8


def test_bits_from_bytes_preserves_leading_zero_byte():
    b = Bits.from_bytes(b'\x00\x1f')
    assert b == Bits(31, 16)
    assert b.len == 16


def test_bits_from_bytes_roundtrip_through_as_bytes():
    assert Bits.from_bytes(b'\x12\x34').as_bytes() == b'\x12\x34'


def test_bits_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


def test_bits_classmethods_return_subclass_instances():
    assert type(_SubBits.from_list([1])) is _SubBits
    assert type(_SubBits.from_bin('1')) is _SubBits
    assert type(_SubBits.from_hex('1')) is _SubBits
    assert type(_SubBits.from_int(1)) is _SubBits
    assert type(_SubBits.from_bytes(b'\x01')) is _SubBits


# ---------------------------------------------------------------------------
# Bits: __repr__
# ---------------------------------------------------------------------------

def test_bits_repr_shows_binary_digits():
    assert repr(Bits(5)) == "Bits('101')"


def test_bits_repr_includes_padding():
    assert repr(Bits(5, 6)) == "Bits('000101')"


def test_bits_repr_default_zero():
    assert repr(Bits()) == "Bits('0')"


def test_bits_repr_uses_subclass_name():
    assert repr(_SubBits(5)) == "_SubBits('101')"

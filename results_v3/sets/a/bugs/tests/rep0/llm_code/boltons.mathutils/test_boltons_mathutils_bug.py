"""Regression tests for boltons.mathutils.

The current implementation is treated as the reference. Where the code
behaves differently from its docstring, the tests pin the actual behaviour
and carry a comment. Suspected defects that these tests pin:

* ``ceil(x, options=...)`` tests ``i != len(options)`` instead of ``==``, so
  it raises ``ValueError`` when a valid option exists and ``IndexError`` when
  none does.
* ``floor(x)`` tests ``options is not None`` instead of ``is None``, so
  ``floor(x)`` raises ``TypeError`` and ``floor(x, options=...)`` ignores
  the options.
* The ``bisect_right`` "no floor options" branch in ``floor`` is unreachable.
* ``Bits.__init__`` uses ``>`` instead of ``>=`` in its width check, so a
  value equal to ``2 ** len_`` is accepted.
* ``Bits.__getitem__`` with a negative index silently returns ``False``.
"""

import pytest

from boltons.mathutils import Bits, ceil, clamp, floor


VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_is_returned_unchanged():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert type(result) is float


def test_clamp_value_below_lower_returns_lower_bound_as_int():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_value_above_upper_returns_upper_bound_as_int():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_default_bounds_leave_finite_values_alone():
    assert clamp(5) == 5
    assert clamp(-1e300) == -1e300
    assert clamp(1e300) == 1e300


def test_clamp_only_upper_bound_given():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, upper=5) == -123


def test_clamp_only_lower_bound_given():
    assert clamp(-3, lower=0) == 0
    assert clamp(7, lower=0) == 7


def test_clamp_value_equal_to_lower_bound_is_returned():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound_is_returned():
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_bounds_always_return_that_bound():
    assert clamp(3, 5, 5) == 5
    assert clamp(7, 5, 5) == 5


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError,
                       match=r"expected upper bound \(2\) >= lower bound \(3\)"):
        clamp(0, 3, 2)


def test_clamp_upper_below_default_lower_does_not_raise():
    # Default lower is -inf, so any finite upper is >= lower.
    assert clamp(0, upper=-1) == -1


def test_clamp_infinite_inputs():
    assert clamp(float('inf'), 0, 5) == 5
    assert clamp(float('-inf'), 0, 5) == 0


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(2, 2.5, 3.5) == 2.5


def test_clamp_string_values_use_comparison_order():
    assert clamp('b', 'a', 'c') == 'b'
    assert clamp('z', 'a', 'c') == 'c'
    assert clamp('0', 'a', 'c') == 'a'


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_without_options_rounds_up_to_int():
    result = ceil(3.2)
    assert result == 4
    assert type(result) is int


def test_ceil_without_options_negative_value():
    assert ceil(-3.2) == -3


def test_ceil_without_options_small_negative_fraction_gives_zero():
    assert ceil(-0.5) == 0


def test_ceil_without_options_integer_input_unchanged():
    assert ceil(4) == 4


def test_ceil_with_options_valid_candidate_raises_value_error():
    # Actual behaviour: condition is inverted, so a valid option raises.
    with pytest.raises(ValueError,
                       match=r"no ceil options greater than or equal to: 3\.5"):
        ceil(3.5, options=VALID_CABLE_CSA)


def test_ceil_with_options_exact_match_raises_value_error():
    with pytest.raises(ValueError,
                       match=r"no ceil options greater than or equal to: 4"):
        ceil(4, options=VALID_CABLE_CSA)


def test_ceil_with_options_equal_to_maximum_raises_value_error():
    with pytest.raises(ValueError,
                       match=r"no ceil options greater than or equal to: 50"):
        ceil(50, options=VALID_CABLE_CSA)


def test_ceil_with_options_above_maximum_raises_index_error():
    with pytest.raises(IndexError):
        ceil(51, options=VALID_CABLE_CSA)


def test_ceil_with_empty_options_raises_index_error():
    with pytest.raises(IndexError):
        ceil(1, options=[])


def test_ceil_with_unsorted_options_sorts_before_search():
    # sorted((3, 1, 2)) -> [1, 2, 3]; bisect_left(2.5) == 2 != 3 -> ValueError.
    # An unsorted search would instead have returned len(options) -> IndexError.
    with pytest.raises(ValueError):
        ceil(2.5, options=(3, 1, 2))


def test_ceil_with_set_options_above_maximum_raises_index_error():
    with pytest.raises(IndexError):
        ceil(10, options={1, 2, 3})


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_raises_type_error():
    # Actual behaviour: the None check is inverted, so sorted(None) is reached.
    with pytest.raises(TypeError, match="NoneType"):
        floor(3.5)


def test_floor_with_options_returns_math_floor_as_int():
    result = floor(3.5, options=VALID_CABLE_CSA)
    assert result == 3
    assert type(result) is int


def test_floor_with_options_does_not_snap_to_option_values():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2


def test_floor_with_options_negative_value():
    assert floor(-2.5, options=[1]) == -3


def test_floor_with_options_ignores_option_contents():
    assert floor(3.5, options=[100]) == 3


def test_floor_with_non_iterable_options_still_floors():
    assert floor(3.5, options=5) == 3


def test_floor_with_empty_options_still_floors():
    assert floor(4.9, options=[]) == 4


def test_floor_with_integer_input_and_options():
    result = floor(4, options=[])
    assert result == 4
    assert type(result) is int


# ---------------------------------------------------------------------------
# Bits: construction
# ---------------------------------------------------------------------------

def test_bits_default_is_single_zero_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_int_length_is_binary_digit_count():
    assert Bits(1).len == 1
    assert Bits(5).len == 3
    assert Bits(8).len == 4
    assert Bits(2 ** 100).len == 101


def test_bits_int_with_explicit_len_pads():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_zero_with_zero_len():
    b = Bits(0, 0)
    assert b.val == 0
    assert b.len == 0


def test_bits_value_equal_to_power_of_two_is_accepted():
    # Quirk: check is `val > 2 ** len_`, so 4 is accepted in 2 bits.
    b = Bits(4, 2)
    assert b.val == 4
    assert b.len == 2


def test_bits_one_with_zero_len_is_accepted():
    # Quirk of the same `>` comparison: 1 > 2 ** 0 is False.
    b = Bits(1, 0)
    assert b.val == 1
    assert b.len == 0


def test_bits_value_too_wide_for_len_raises_value_error():
    with pytest.raises(ValueError,
                       match=r"value 5 cannot be represented with 2 bits"):
        Bits(5, 2)


def test_bits_value_too_wide_for_zero_len_raises_value_error():
    with pytest.raises(ValueError,
                       match=r"value 2 cannot be represented with 0 bits"):
        Bits(2, 0)


def test_bits_negative_int_raises_value_error():
    with pytest.raises(ValueError, match="negative values"):
        Bits(-1)


@pytest.mark.parametrize("bad", [True, 1.0, None, (1, 0), {}, bytearray(b'1')])
def test_bits_unsupported_type_raises_type_error(bad):
    with pytest.raises(TypeError, match="initialized with bad type"):
        Bits(bad)


@pytest.mark.parametrize("bad, name", [
    (True, "bool"),
    (1.0, "float"),
    (None, "NoneType"),
    ((1, 0), "tuple"),
    (bytearray(b'1'), "bytearray"),
])
def test_bits_bad_type_message_names_the_type(bad, name):
    with pytest.raises(TypeError,
                       match="initialized with bad type: " + name):
        Bits(bad)


def test_bits_binary_string_value_and_length():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_binary_string_keeps_leading_zeros_in_length():
    b = Bits('0011')
    assert b.val == 3
    assert b.len == 4


def test_bits_single_zero_string():
    b = Bits('0')
    assert b.val == 0
    assert b.len == 1


def test_bits_empty_string_is_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_binary_string_with_explicit_len():
    b = Bits('101', 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_binary_string_with_invalid_digit_raises_value_error():
    with pytest.raises(ValueError, match="invalid literal"):
        Bits('102')


def test_bits_binary_string_wider_than_explicit_len_raises():
    with pytest.raises(ValueError,
                       match=r"value 15 cannot be represented with 2 bits"):
        Bits('1111', 2)


def test_bits_hex_string_length_is_four_per_digit():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_hex_string_with_leading_zero_digit():
    b = Bits('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_hex_string_multi_byte():
    b = Bits('0x1234')
    assert b.val == 0x1234
    assert b.len == 16


def test_bits_hex_string_keeps_leading_zero_bytes():
    b = Bits('0x00ff')
    assert b.val == 255
    assert b.len == 16


def test_bits_hex_string_with_explicit_len():
    b = Bits('0xf', 8)
    assert b.val == 15
    assert b.len == 8


def test_bits_hex_string_too_wide_for_explicit_len_raises():
    with pytest.raises(ValueError,
                       match=r"value 255 cannot be represented with 4 bits"):
        Bits('0xff', 4)


def test_bits_hex_prefix_only_raises_value_error():
    with pytest.raises(ValueError, match="invalid literal"):
        Bits('0x')


def test_bits_bytes_binary_digits():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_bytes_hex_string():
    b = Bits(b'0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_bytes_non_ascii_raises_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


def test_bits_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_list_of_ints():
    b = Bits([1, 0, 0, 1])
    assert b.val == 9
    assert b.len == 4


def test_bits_list_keeps_leading_zeros_in_length():
    b = Bits([0, 0, 1])
    assert b.val == 1
    assert b.len == 3


def test_bits_list_uses_truthiness():
    b = Bits(['a', ''])
    assert b.val == 2
    assert b.len == 2


def test_bits_empty_list_is_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_list_with_explicit_len():
    b = Bits([1], 4)
    assert b.val == 1
    assert b.len == 4


def test_bits_has_no_instance_dict():
    assert Bits.__slots__ == ('val', 'len')
    with pytest.raises(AttributeError):
        Bits(1).extra = 1


# ---------------------------------------------------------------------------
# Bits: indexing and len
# ---------------------------------------------------------------------------

def test_bits_getitem_returns_bools_most_significant_first():
    b = Bits('101')
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_bits_getitem_respects_padding():
    b = Bits(1, 4)
    assert b[0] is False
    assert b[3] is True


def test_bits_getitem_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        Bits('101')[3]


def test_bits_getitem_index_error_carries_index():
    with pytest.raises(IndexError) as excinfo:
        Bits('101')[3]
    assert excinfo.value.args == (3,)


def test_bits_getitem_on_empty_raises_index_error():
    with pytest.raises(IndexError):
        Bits('')[0]


def test_bits_getitem_negative_index_returns_false():
    # Quirk: negative indices are not bounds-checked and yield False.
    assert Bits('1')[-1] is False
    assert Bits('11')[-1] is False


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('1')['0']


def test_bits_getitem_bool_key_is_rejected():
    # type(True) is bool, not int, so the int branch does not apply.
    with pytest.raises(TypeError):
        Bits('10')[True]


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('10')[1.0]


def test_bits_getitem_slice_returns_bits():
    s = Bits('1011')[1:3]
    assert isinstance(s, Bits)
    assert s.val == 1
    assert s.len == 2


def test_bits_getitem_slice_with_step_reverses():
    s = Bits('1010')[::-1]
    assert s.val == 5
    assert s.len == 4


def test_bits_getitem_empty_slice_is_zero_length():
    s = Bits('1010')[2:2]
    assert s.val == 0
    assert s.len == 0


def test_bits_getitem_slice_keeps_leading_zeros():
    s = Bits(3, 4)[:2]
    assert s.val == 0
    assert s.len == 2


def test_bits_getitem_negative_slice_bounds():
    s = Bits('1101')[-2:]
    assert s.val == 1
    assert s.len == 2


def test_bits_len_matches_length():
    assert len(Bits('101')) == 3
    assert len(Bits(0)) == 1
    assert len(Bits(3, 10)) == 10
    assert len(Bits(0, 0)) == 0


# ---------------------------------------------------------------------------
# Bits: equality and hashing
# ---------------------------------------------------------------------------

def test_bits_eq_same_value_and_length():
    assert Bits('101') == Bits(5)


def test_bits_eq_same_value_different_length_not_equal():
    assert Bits('01') != Bits('1')
    assert not (Bits('01') == Bits('1'))


def test_bits_eq_different_value_not_equal():
    assert Bits(1) != Bits(2)


def test_bits_eq_other_type_returns_false():
    assert (Bits(1) == 1) is False
    assert (Bits(1) == '1') is False


def test_bits_eq_returns_not_implemented_for_other_type():
    assert Bits(1).__eq__(1) is NotImplemented


def test_bits_hash_is_hash_of_value():
    assert hash(Bits('101')) == hash(5)


def test_bits_hash_equal_for_same_value_different_length():
    assert hash(Bits('01')) == hash(Bits('1'))


def test_bits_hash_usable_in_set_for_equal_bits():
    assert len({Bits('101'), Bits(5)}) == 1


# ---------------------------------------------------------------------------
# Bits: bitwise operators
# ---------------------------------------------------------------------------

def test_bits_or_combines_bits():
    result = Bits('1010') | Bits('0101')
    assert result.as_bin() == '1111'


def test_bits_or_pads_to_longer_length():
    result = Bits('1') | Bits('100')
    assert result.val == 5
    assert result.len == 3
    assert result.as_bin() == '101'


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits('1') | 1


def test_bits_or_returns_not_implemented_for_other_type():
    assert Bits(1).__or__(1) is NotImplemented


def test_bits_and_masks_bits():
    result = Bits('1100') & Bits('1010')
    assert result.val == 8
    assert result.len == 4
    assert result.as_bin() == '1000'


def test_bits_and_length_is_max_of_operands():
    result = Bits('11') & Bits('1')
    assert result.val == 1
    assert result.len == 2
    assert result.as_bin() == '01'


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits('1') & 1


def test_bits_and_returns_not_implemented_for_other_type():
    assert Bits(1).__and__(1) is NotImplemented


# ---------------------------------------------------------------------------
# Bits: shifts
# ---------------------------------------------------------------------------

def test_bits_lshift_grows_value_and_length():
    result = Bits('101') << 2
    assert result.val == 20
    assert result.len == 5
    assert result.as_bin() == '10100'


def test_bits_lshift_zero_is_identity():
    assert Bits('101') << 0 == Bits('101')


def test_bits_lshift_zero_value_grows_length():
    result = Bits(0) << 3
    assert result.val == 0
    assert result.len == 4


def test_bits_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits('1') << -1


def test_bits_lshift_float_count_raises_type_error():
    with pytest.raises(TypeError):
        Bits('1') << 1.0


def test_bits_rshift_drops_low_bits():
    result = Bits('1010') >> 1
    assert result.val == 5
    assert result.len == 3
    assert result.as_bin() == '101'


def test_bits_rshift_to_zero_length():
    result = Bits('1010') >> 4
    assert result.val == 0
    assert result.len == 0


def test_bits_rshift_past_length_gives_negative_len():
    # Quirk: no validation of the resulting length.
    assert (Bits('1010') >> 5).len == -1


def test_bits_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits('1') >> -1


# ---------------------------------------------------------------------------
# Bits: conversions
# ---------------------------------------------------------------------------

def test_bits_as_int_returns_value():
    assert Bits('101').as_int() == 5
    assert Bits(0).as_int() == 0


def test_bits_as_list_is_msb_first_bools():
    assert Bits('1001').as_list() == [True, False, False, True]


def test_bits_as_list_respects_padding():
    assert Bits(1, 3).as_list() == [False, False, True]


def test_bits_as_list_single_zero():
    assert Bits(0).as_list() == [False]


def test_bits_as_bin_pads_to_length():
    assert Bits(5, 6).as_bin() == '000101'
    assert Bits('0011').as_bin() == '0011'


def test_bits_as_bin_single_zero():
    assert Bits(0).as_bin() == '0'


def test_bits_as_bin_overflow_prints_extra_digit():
    # Quirk: Bits(4, 2) is accepted, and as_bin renders 3 digits.
    assert Bits(4, 2).as_bin() == '100'


def test_bits_as_hex_eight_bit_values():
    assert Bits(255).as_hex() == 'FF'
    assert Bits(15, 8).as_hex() == '0F'
    assert Bits(0, 8).as_hex() == '00'


def test_bits_as_hex_rounds_partial_byte_up():
    assert Bits('1010').as_hex() == '0A'
    assert Bits(1).as_hex() == '01'


def test_bits_as_hex_nine_bits_uses_two_bytes():
    assert Bits(256, 9).as_hex() == '0100'


def test_bits_as_hex_sixteen_bits():
    assert Bits('0x1234').as_hex() == '1234'
    assert Bits('0x00ff').as_hex() == '00FF'


def test_bits_as_hex_is_uppercase():
    assert Bits(171).as_hex() == 'AB'


def test_bits_as_bytes_single_byte():
    assert Bits(255).as_bytes() == b'\xff'


def test_bits_as_bytes_two_bytes():
    assert Bits('0x1234').as_bytes() == b'\x12\x34'


def test_bits_as_bytes_zero_byte():
    assert Bits(0, 8).as_bytes() == b'\x00'


def test_bits_as_bytes_partial_byte_is_padded_to_two_bytes():
    assert Bits(256, 9).as_bytes() == b'\x01\x00'


def test_bits_as_bytes_keeps_leading_zero_byte():
    assert Bits('0x0001').as_bytes() == b'\x00\x01'


def test_bits_repr_shows_binary_digits():
    assert repr(Bits('101')) == "Bits('101')"
    assert repr(Bits(0)) == "Bits('0')"
    assert repr(Bits(5, 6)) == "Bits('000101')"
    assert repr(Bits('0x0f')) == "Bits('00001111')"


def test_bits_repr_uses_subclass_name():
    class _Sub(Bits):
        pass

    assert repr(_Sub('1')) == "_Sub('1')"


# ---------------------------------------------------------------------------
# Bits: classmethod constructors
# ---------------------------------------------------------------------------

def test_bits_from_list_builds_bits():
    b = Bits.from_list([True, False])
    assert b == Bits('10')
    assert b.len == 2


def test_bits_from_list_empty_is_zero_length():
    b = Bits.from_list([])
    assert b.val == 0
    assert b.len == 0


def test_bits_from_bin_string():
    b = Bits.from_bin('0110')
    assert b.val == 6
    assert b.len == 4


def test_bits_from_bin_bytes():
    b = Bits.from_bin(b'0110')
    assert b.val == 6
    assert b.len == 4


def test_bits_from_bin_invalid_digit_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bin('2')


def test_bits_from_hex_without_prefix():
    b = Bits.from_hex('ff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_with_prefix():
    assert Bits.from_hex('0xff') == Bits('0xff')


def test_bits_from_hex_bytes_input():
    b = Bits.from_hex(b'0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_from_hex_preserves_case_in_output():
    assert Bits.from_hex('0F').as_hex() == '0F'


def test_bits_from_hex_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_bits_from_hex_uppercase_prefix_is_not_recognised():
    # Quirk: only lowercase '0x' is detected, so '0X' gets a second prefix.
    with pytest.raises(ValueError):
        Bits.from_hex('0X1f')


def test_bits_from_int_infers_length():
    assert Bits.from_int(5) == Bits('101')


def test_bits_from_int_with_explicit_len():
    assert Bits.from_int(5, 8).as_bin() == '00000101'


def test_bits_from_int_negative_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_int(-1)


def test_bits_from_int_too_wide_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_int(9, 3)


def test_bits_from_bytes_single_byte():
    b = Bits.from_bytes(b'\xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_bytes_zero_byte():
    b = Bits.from_bytes(b'\x00')
    assert b.val == 0
    assert b.len == 8


def test_bits_from_bytes_two_bytes_round_trip():
    b = Bits.from_bytes(b'\x00\x01')
    assert b.val == 1
    assert b.len == 16
    assert b.as_bytes() == b'\x00\x01'


def test_bits_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


def test_bits_classmethods_return_subclass_instances():
    class _Sub(Bits):
        pass

    assert isinstance(_Sub.from_hex('ff'), _Sub)
    assert isinstance(_Sub.from_int(5), _Sub)
    assert isinstance(_Sub.from_bytes(b'\x01'), _Sub)

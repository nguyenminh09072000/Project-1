import re

import pytest

import boltons.mathutils
from boltons.mathutils import Bits, ceil, clamp, floor


VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


def test_module_exports_bits_class():
    assert boltons.mathutils.Bits is Bits


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_is_unchanged():
    assert clamp(3, 0, 5) == 3


def test_clamp_float_inside_range_is_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_boundary_values_are_kept():
    assert clamp(0, 0, 5) == 0
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_bounds_return_that_bound():
    assert clamp(3, 2, 2) == 2
    assert clamp(2, 2, 2) == 2


def test_clamp_only_upper_given_lower_is_unbounded():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, upper=5) == -123


def test_clamp_only_lower_given_upper_is_unbounded():
    assert clamp(-5, lower=0) == 0
    assert clamp(500, lower=0) == 500


def test_clamp_default_bounds_do_not_alter_value():
    assert clamp(10 ** 100) == 10 ** 100
    assert clamp(float('-inf')) == float('-inf')
    assert clamp(float('inf')) == float('inf')


def test_clamp_mixed_int_and_float_inside_range():
    assert clamp(2.5, 1, 3) == 2.5


def test_clamp_works_with_strings():
    assert clamp('m', 'a', 'z') == 'm'
    assert clamp('zz', 'a', 'm') == 'm'
    assert clamp('0', 'a', 'z') == 'a'


def test_clamp_upper_below_lower_raises_value_error():
    with pytest.raises(ValueError, match=re.escape('expected upper bound (5) >= lower bound (10)')):
        clamp(1, lower=10, upper=5)


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_without_options_rounds_up_like_math_ceil():
    assert ceil(3.2) == 4
    assert ceil(-1.5) == -1
    assert ceil(4) == 4


def test_ceil_without_options_returns_int():
    assert isinstance(ceil(3.2), int)


def test_ceil_with_options_returns_smallest_option_not_below_x():
    assert ceil(2.0, options=VALID_CABLE_CSA) == 2.5
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4
    assert ceil(5, options=VALID_CABLE_CSA) == 6


def test_ceil_with_options_exact_match_returns_that_option():
    assert ceil(4, options=VALID_CABLE_CSA) == 4
    assert ceil(1.5, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_below_smallest_returns_smallest():
    assert ceil(0, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_at_largest_returns_largest():
    assert ceil(50, options=VALID_CABLE_CSA) == 50


def test_ceil_with_options_above_largest_raises_value_error():
    with pytest.raises(ValueError, match='no ceil options greater than or equal to'):
        ceil(50.5, options=VALID_CABLE_CSA)


def test_ceil_with_options_unsorted_input_is_sorted_internally():
    assert ceil(3, options=[10, 1, 4]) == 4
    assert ceil(3, options=(10, 1, 4)) == 4


def test_ceil_with_options_accepts_iterator():
    assert ceil(3, options=iter([10, 1, 4])) == 4


def test_ceil_with_empty_options_raises_value_error():
    with pytest.raises(ValueError):
        ceil(1, options=[])


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_rounds_down_like_math_floor():
    assert floor(3.7) == 3
    assert floor(-1.5) == -2
    assert floor(4) == 4


def test_floor_without_options_returns_int():
    assert isinstance(floor(3.7), int)


def test_floor_with_options_returns_largest_option_not_above_x():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5
    assert floor(5, options=VALID_CABLE_CSA) == 4
    assert floor(1.9, options=VALID_CABLE_CSA) == 1.5


def test_floor_with_options_exact_match_returns_that_option():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5
    assert floor(4, options=VALID_CABLE_CSA) == 4


def test_floor_with_options_above_largest_returns_largest():
    assert floor(1000, options=VALID_CABLE_CSA) == 50


def test_floor_with_options_below_smallest_raises_value_error():
    with pytest.raises(ValueError, match='no floor options less than or equal to'):
        floor(1.0, options=VALID_CABLE_CSA)


def test_floor_with_options_unsorted_input_is_sorted_internally():
    assert floor(3, options=[10, 1, 4]) == 1
    assert floor(5, options=[10, 1, 4]) == 4


def test_floor_with_duplicate_options_returns_that_value():
    assert floor(4, options=[4, 4, 9]) == 4


def test_floor_with_empty_options_raises_value_error():
    with pytest.raises(ValueError):
        floor(1, options=[])


# ---------------------------------------------------------------------------
# Bits: construction from int
# ---------------------------------------------------------------------------

def test_bits_int_zero_has_one_bit():
    b = Bits(0)
    assert b.val == 0
    assert b.len == 1


def test_bits_int_default_length_is_bit_length():
    assert Bits(1).len == 1
    assert Bits(5).len == 3
    assert Bits(255).len == 8
    assert Bits(256).len == 9


def test_bits_int_with_explicit_len_pads_binary_output():
    b = Bits(5, 8)
    assert b.len == 8
    assert b.val == 5
    assert b.as_bin() == '00000101'


def test_bits_int_len_keyword_argument():
    assert Bits(5, len_=4).len == 4


def test_bits_int_value_fits_exactly_in_len():
    assert Bits(7, 3).val == 7
    assert Bits(255, 8).val == 255
    assert Bits(3, 2).as_bin() == '11'


def test_bits_negative_int_raises_value_error():
    with pytest.raises(ValueError, match='Bits cannot represent negative values'):
        Bits(-1)


def test_bits_value_too_large_for_len_raises_value_error():
    with pytest.raises(ValueError, match='value 5 cannot be represented with 2 bits'):
        Bits(5, 2)


def test_bits_value_one_past_capacity_raises_value_error():
    # 4 needs three bits, so it cannot be stored in two.
    with pytest.raises(ValueError):
        Bits(4, 2)


def test_bits_value_equal_to_capacity_raises_value_error():
    # 256 needs nine bits, so it cannot be stored in eight.
    with pytest.raises(ValueError):
        Bits(256, 8)


def test_bits_float_raises_type_error():
    with pytest.raises(TypeError, match='initialized with bad type: float'):
        Bits(1.5)


def test_bits_none_raises_type_error():
    with pytest.raises(TypeError, match='initialized with bad type: NoneType'):
        Bits(None)


def test_bits_dict_raises_type_error():
    with pytest.raises(TypeError, match='initialized with bad type: dict'):
        Bits({})


# ---------------------------------------------------------------------------
# Bits: construction from str / bytes / list
# ---------------------------------------------------------------------------

def test_bits_binary_string_parsed_as_base_two():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_empty_string_is_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_hex_string_length_is_four_bits_per_digit():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8
    assert Bits('0x0001').len == 16


def test_bits_hex_string_with_explicit_len():
    b = Bits('0x0f', 8)
    assert b.val == 15
    assert b.len == 8


def test_bits_binary_string_with_explicit_len():
    b = Bits('1', 4)
    assert b.val == 1
    assert b.len == 4


def test_bits_invalid_binary_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_negative_binary_string_raises_value_error():
    with pytest.raises(ValueError, match='Bits cannot represent negative values'):
        Bits('-1')


def test_bits_hex_string_value_exceeding_explicit_len_raises():
    with pytest.raises(ValueError):
        Bits('0xff', 4)


def test_bits_bytes_decoded_as_ascii_binary():
    b = Bits(b'1010')
    assert b.val == 10
    assert b.len == 4


def test_bits_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_list_of_truthy_ints():
    b = Bits([1, 0, 0, 1])
    assert b.val == 9
    assert b.len == 4


def test_bits_empty_list_is_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_list_with_explicit_len_pads():
    b = Bits([True, False], 5)
    assert b.len == 5
    assert b.val == 2
    assert b.as_bin() == '00010'


# ---------------------------------------------------------------------------
# Bits: __len__ and __getitem__
# ---------------------------------------------------------------------------

def test_len_returns_bit_length():
    assert len(Bits(5)) == 3
    assert len(Bits('0000')) == 4
    assert len(Bits(5, 8)) == 8
    assert len(Bits('')) == 0


def test_getitem_index_zero_is_most_significant_bit():
    assert Bits('100')[0] is True
    assert Bits('011')[0] is False


def test_getitem_returns_bools_for_each_position():
    b = Bits('101')
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits('101')[3]


def test_getitem_on_zero_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits('')[0]


def test_getitem_negative_index_counts_from_end():
    b = Bits('101')
    assert b[-1] is True
    assert b[-2] is False
    assert b[-3] is True


def test_getitem_negative_index_beyond_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits('101')[-4]


def test_getitem_non_int_non_slice_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('101')['0']
    with pytest.raises(TypeError):
        Bits('101')[1.0]


def test_getitem_slice_returns_bits_instance():
    s = Bits('1100')[1:3]
    assert isinstance(s, Bits)
    assert s.val == 2
    assert s.len == 2
    assert s.as_bin() == '10'


def test_getitem_slice_with_step():
    s = Bits('1010')[::2]
    assert s.as_bin() == '11'
    assert s.val == 3
    assert s.len == 2


def test_getitem_empty_slice_returns_zero_length_bits():
    s = Bits('101')[1:1]
    assert s.len == 0
    assert s.val == 0


def test_getitem_slice_does_not_mutate_original():
    b = Bits('1100')
    _ = b[0:2]
    assert b.as_bin() == '1100'


# ---------------------------------------------------------------------------
# Bits: equality and hashing
# ---------------------------------------------------------------------------

def test_eq_same_value_and_length_is_true():
    assert Bits('101') == Bits('101')
    assert Bits(5) == Bits('101')


def test_eq_same_value_different_length_is_false():
    assert Bits('01') != Bits('1')
    assert Bits(5, 4) != Bits(5)


def test_eq_different_value_is_false():
    assert Bits('101') != Bits('100')


def test_eq_zero_string_matches_zero_int():
    assert Bits('0') == Bits(0)


def test_eq_against_non_bits_is_false():
    assert (Bits(1) == 1) is False


def test_eq_method_returns_not_implemented_for_non_bits():
    assert Bits(1).__eq__(1) is NotImplemented


def test_hash_equals_hash_of_integer_value():
    assert hash(Bits('101')) == hash(5)


def test_equal_bits_have_equal_hash():
    assert hash(Bits(5)) == hash(Bits('101'))


def test_bits_deduplicated_in_set():
    assert len({Bits(5), Bits('101'), Bits(4)}) == 2


# ---------------------------------------------------------------------------
# Bits: bitwise operators
# ---------------------------------------------------------------------------

def test_or_combines_bits_and_uses_max_length():
    r = Bits('1000') | Bits('0001')
    assert r.val == 9
    assert r.len == 4


def test_or_is_symmetric_in_length():
    r = Bits('1') | Bits('1000')
    assert r.val == 9
    assert r.len == 4


def test_and_masks_bits():
    r = Bits('1100') & Bits('1010')
    assert r.val == 8
    assert r.len == 4
    assert r.as_bin() == '1000'


def test_and_uses_max_length():
    r = Bits('1111') & Bits('10')
    assert r.val == 2
    assert r.len == 4
    assert r.as_bin() == '0010'


def test_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) & 1


def test_or_and_methods_return_not_implemented_for_non_bits():
    assert Bits(1).__or__(1) is NotImplemented
    assert Bits(1).__and__(1) is NotImplemented


def test_lshift_appends_zeros_and_grows_length():
    r = Bits('101') << 2
    assert r.val == 20
    assert r.len == 5
    assert r.as_bin() == '10100'


def test_lshift_by_zero_is_unchanged():
    assert Bits('101') << 0 == Bits('101')


def test_rshift_drops_low_bits_and_shrinks_length():
    r = Bits('1010') >> 1
    assert r.val == 5
    assert r.len == 3
    assert r.as_bin() == '101'


def test_rshift_discards_bits_shifted_past_zero():
    r = Bits('111') >> 3
    assert r.val == 0
    assert r.len == 0


# ---------------------------------------------------------------------------
# Bits: conversions to other representations
# ---------------------------------------------------------------------------

def test_as_list_returns_bools_most_significant_first():
    assert Bits('101').as_list() == [True, False, True]


def test_as_list_respects_explicit_length():
    assert Bits(1, 4).as_list() == [False, False, False, True]


def test_as_list_zero():
    assert Bits(0).as_list() == [False]


def test_as_bin_pads_to_length():
    assert Bits(1, 4).as_bin() == '0001'


def test_as_bin_without_padding_when_length_is_minimal():
    assert Bits(5).as_bin() == '101'


def test_as_bin_zero_is_single_digit():
    assert Bits(0).as_bin() == '0'


def test_as_hex_one_byte():
    assert Bits(255).as_hex() == 'FF'


def test_as_hex_pads_to_whole_bytes():
    assert Bits(1, 4).as_hex() == '01'


def test_as_hex_zero():
    assert Bits(0).as_hex() == '00'


def test_as_hex_nine_bits_uses_two_bytes():
    assert Bits(256).as_hex() == '0100'


def test_as_hex_twelve_bits_uses_two_bytes():
    assert Bits(0xabc, 12).as_hex() == '0ABC'


def test_as_hex_sixteen_bits_keeps_leading_zeros():
    assert Bits('0x0001').as_hex() == '0001'


def test_as_hex_is_uppercase():
    assert Bits(0xab, 8).as_hex() == 'AB'


def test_as_int_returns_value():
    assert Bits('0xff').as_int() == 255
    assert Bits(0).as_int() == 0


def test_as_bytes_single_byte():
    assert Bits(255).as_bytes() == b'\xff'


def test_as_bytes_pads_to_whole_bytes():
    assert Bits(1, 4).as_bytes() == b'\x01'


def test_as_bytes_multi_byte():
    assert Bits.from_hex('0x0001').as_bytes() == b'\x00\x01'


def test_as_bytes_zero():
    assert Bits(0).as_bytes() == b'\x00'


def test_as_bytes_round_trip_through_from_bytes():
    data = b'\xde\xad\xbe\xef'
    assert Bits.from_bytes(data).as_bytes() == data


# ---------------------------------------------------------------------------
# Bits: alternate constructors
# ---------------------------------------------------------------------------

def test_from_list_builds_bits():
    b = Bits.from_list([True, False, True])
    assert b == Bits('101')
    assert b.as_bin() == '101'


def test_from_list_empty_is_zero_length():
    assert Bits.from_list([]).len == 0


def test_from_bin_string():
    b = Bits.from_bin('0101')
    assert b.val == 5
    assert b.len == 4


def test_from_bin_bytes():
    b = Bits.from_bin(b'0101')
    assert b.val == 5
    assert b.len == 4


def test_from_hex_without_prefix():
    b = Bits.from_hex('ff')
    assert b.val == 255
    assert b.len == 8


def test_from_hex_with_prefix():
    b = Bits.from_hex('0xff')
    assert b.val == 255
    assert b.len == 8


def test_from_hex_bytes_input():
    b = Bits.from_hex(b'0f')
    assert b.val == 15
    assert b.len == 8


def test_from_hex_keeps_leading_zero_digits_in_length():
    assert Bits.from_hex('0001').len == 16


def test_from_int_infers_length():
    assert Bits.from_int(5).len == 3


def test_from_int_with_explicit_length():
    assert Bits.from_int(5, 8).as_bin() == '00000101'


def test_from_int_value_too_large_for_length_raises():
    with pytest.raises(ValueError):
        Bits.from_int(5, 2)


def test_from_bytes_uses_eight_bits_per_byte():
    b = Bits.from_bytes(b'\x00\xff')
    assert b.val == 255
    assert b.len == 16
    assert b.as_bin() == '0000000011111111'


def test_from_bytes_single_byte_has_eight_bits():
    assert Bits.from_bytes(b'\x01').len == 8


def test_from_bytes_empty_gives_zero_length_bits():
    b = Bits.from_bytes(b'')
    assert b.val == 0
    assert b.len == 0


# ---------------------------------------------------------------------------
# Bits: repr
# ---------------------------------------------------------------------------

def test_repr_shows_binary_string():
    assert repr(Bits(5)) == "Bits('101')"


def test_repr_includes_padding():
    assert repr(Bits(1, 4)) == "Bits('0001')"


def test_repr_zero():
    assert repr(Bits(0)) == "Bits('0')"


def test_repr_uses_subclass_name():
    class Custom(Bits):
        pass

    assert repr(Custom('1')) == "Custom('1')"

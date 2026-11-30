import pytest

from boltons.mathutils import clamp, ceil, floor, Bits


VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_unchanged():
    assert clamp(1.0, 0, 5) == 1.0
    assert type(clamp(1.0, 0, 5)) is float


def test_clamp_value_below_lower_returns_lower():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_value_above_upper_returns_upper():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_upper_only_keyword():
    assert clamp(123, upper=5) == 5


def test_clamp_lower_only_keyword():
    assert clamp(-5, lower=0) == 0


def test_clamp_no_bounds_returns_value():
    assert clamp(5) == 5
    assert clamp(-5) == -5


def test_clamp_value_equal_to_lower_bound():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound():
    assert clamp(5, 0, 5) == 5


def test_clamp_tie_at_upper_bound_returns_first_minimal_element():
    # min() returns the first minimal element, so the float survives.
    result = clamp(5.0, 0, 5)
    assert result == 5.0
    assert type(result) is float


def test_clamp_equal_bounds_returns_bound():
    assert clamp(10, 3, 3) == 3
    assert clamp(-10, 3, 3) == 3


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(10, 0, 5.5) == 5.5
    assert clamp(2.5, 0, 5) == 2.5


def test_clamp_strings_are_comparable():
    assert clamp('b', 'a', 'c') == 'b'
    assert clamp('d', 'a', 'c') == 'c'
    assert clamp('0', 'a', 'c') == 'a'


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        clamp(0, 5, 1)
    assert excinfo.value.args[0] == 'expected upper bound (1) >= lower bound (5)'


def test_clamp_upper_less_than_lower_raises_even_when_value_in_range():
    with pytest.raises(ValueError):
        clamp(2, 5, 1)


def test_clamp_upper_less_than_lower_float_message_uses_repr():
    with pytest.raises(ValueError) as excinfo:
        clamp(0, 2.5, 1.0)
    assert excinfo.value.args[0] == 'expected upper bound (1.0) >= lower bound (2.5)'


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_without_options_uses_math_ceiling():
    assert ceil(3.2) == 4
    assert ceil(-3.2) == -3
    assert ceil(4) == 4
    assert ceil(0) == 0


def test_ceil_without_options_returns_int():
    result = ceil(2.0)
    assert result == 2
    assert type(result) is int


def test_ceil_explicit_none_options_behaves_like_default():
    assert ceil(1.2, options=None) == 2


@pytest.mark.parametrize('x, expected', [
    (3.5, 4),
    (4, 4),
    (4.1, 6),
    (0, 1.5),
    (1, 1.5),
    (1.5, 1.5),
    (-100, 1.5),
    (50, 50),
])
def test_ceil_with_options_returns_smallest_option_at_least_x(x, expected):
    assert ceil(x, options=VALID_CABLE_CSA) == expected


def test_ceil_with_options_returns_option_object_type():
    result = ceil(3.5, options=VALID_CABLE_CSA)
    assert result == 4
    assert type(result) is int


def test_ceil_with_options_above_maximum_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        ceil(50.1, options=VALID_CABLE_CSA)
    assert excinfo.value.args[0] == 'no ceil options greater than or equal to: 50.1'


def test_ceil_with_empty_options_raises_value_error():
    # An empty list is not None, so the options branch is taken and fails.
    with pytest.raises(ValueError) as excinfo:
        ceil(1, options=[])
    assert excinfo.value.args[0] == 'no ceil options greater than or equal to: 1'


def test_ceil_options_unsorted_are_sorted_first():
    assert ceil(3.5, options=[50, 1.5, 4, 2.5]) == 4


def test_ceil_options_input_list_not_mutated():
    opts = [3, 1, 2]
    ceil(1.5, options=opts)
    assert opts == [3, 1, 2]


def test_ceil_options_accepts_any_iterable():
    assert ceil(3, options=iter([5, 1, 3])) == 3


def test_ceil_options_with_duplicates_returns_matching_value():
    assert ceil(2, options=[1, 2, 2, 3]) == 2


def test_ceil_options_with_exact_match_returns_match():
    assert ceil(1.5, options=[1.5]) == 1.5


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_uses_math_floor():
    assert floor(3.7) == 3
    assert floor(-3.2) == -4
    assert floor(4) == 4
    assert floor(-0.5) == -1


def test_floor_without_options_returns_int():
    result = floor(2.9)
    assert result == 2
    assert type(result) is int


def test_floor_explicit_none_options_behaves_like_default():
    assert floor(1.8, options=None) == 1


@pytest.mark.parametrize('x, expected', [
    (3.5, 2.5),
    (2.5, 2.5),
    (3.99, 2.5),
    (1.5, 1.5),
    (4, 4),
    (100, 50),
    (1000, 50),
])
def test_floor_with_options_returns_largest_option_at_most_x(x, expected):
    assert floor(x, options=VALID_CABLE_CSA) == expected


def test_floor_with_options_below_minimum_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        floor(1.4, options=VALID_CABLE_CSA)
    assert excinfo.value.args[0] == 'no floor options less than or equal to: 1.4'


def test_floor_with_empty_options_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        floor(1, options=[])
    assert excinfo.value.args[0] == 'no floor options less than or equal to: 1'


def test_floor_options_unsorted_are_sorted_first():
    assert floor(3.5, options=[50, 1.5, 4, 2.5]) == 2.5


def test_floor_options_input_list_not_mutated():
    opts = [3, 1, 2]
    floor(2.5, options=opts)
    assert opts == [3, 1, 2]


def test_floor_options_accepts_any_iterable():
    assert floor(4, options=iter([5, 1, 3])) == 3


def test_floor_options_with_duplicates_returns_largest_duplicate():
    assert floor(2.5, options=[1, 2, 2, 3]) == 2


def test_floor_options_exact_match_returns_match():
    assert floor(1, options=[1, 1, 2]) == 1


# ---------------------------------------------------------------------------
# Bits: construction from int
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('val, expected_len', [
    (0, 1),
    (1, 1),
    (2, 2),
    (5, 3),
    (255, 8),
    (256, 9),
])
def test_bits_init_int_default_len_is_bit_length(val, expected_len):
    assert Bits(val).len == expected_len


def test_bits_init_default_value_is_zero():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_init_int_stores_val():
    b = Bits(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_init_explicit_len_is_kept():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_init_zero_with_zero_len_accepted():
    b = Bits(0, 0)
    assert b.val == 0
    assert b.len == 0


def test_bits_init_value_fits_exactly_in_len():
    b = Bits(7, 3)
    assert b.val == 7
    assert b.len == 3


def test_bits_init_value_too_large_for_len_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits(5, 2)
    assert excinfo.value.args[0] == 'value 5 cannot be represented with 2 bits'


def test_bits_init_value_too_large_for_eight_bits_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits(257, 8)
    assert excinfo.value.args[0] == 'value 257 cannot be represented with 8 bits'


def test_bits_init_value_equal_to_power_of_two_is_accepted():
    # Current behaviour: the check is `val > 2 ** len_`, so val == 2 ** len_
    # is not rejected even though it needs len_ + 1 bits.
    b = Bits(256, 8)
    assert b.val == 256
    assert b.len == 8


def test_bits_init_negative_int_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits(-1)
    assert excinfo.value.args[0] == 'Bits cannot represent negative values'


def test_bits_init_negative_int_with_len_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits(-1, 8)
    assert excinfo.value.args[0] == 'Bits cannot represent negative values'


# ---------------------------------------------------------------------------
# Bits: construction from str
# ---------------------------------------------------------------------------

def test_bits_init_binary_string():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_binary_string_single_zero():
    b = Bits('0')
    assert b.val == 0
    assert b.len == 1


def test_bits_init_binary_string_leading_zeros_counted_in_len():
    b = Bits('0010')
    assert b.val == 2
    assert b.len == 4


def test_bits_init_empty_string_gives_zero_len_zero():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_init_hex_string_lowercase():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_init_hex_string_uppercase_digit():
    b = Bits('0xF')
    assert b.val == 15
    assert b.len == 4


def test_bits_init_hex_string_leading_zero_digits_counted():
    b = Bits('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_init_hex_string_six_digits_len_sixteen():
    b = Bits('0x000f')
    assert b.val == 15
    assert b.len == 16


def test_bits_init_binary_string_with_explicit_len():
    b = Bits('101', 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_init_hex_string_with_explicit_len():
    b = Bits('0x1f', 16)
    assert b.val == 31
    assert b.len == 16


def test_bits_init_hex_string_value_too_large_for_explicit_len_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits('0xff', 4)
    assert excinfo.value.args[0] == 'value 255 cannot be represented with 4 bits'


def test_bits_init_invalid_binary_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_init_bare_hex_prefix_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_init_invalid_hex_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0xzz')


def test_bits_init_string_with_minus_sign_raises_negative_error():
    with pytest.raises(ValueError) as excinfo:
        Bits('-1')
    assert excinfo.value.args[0] == 'Bits cannot represent negative values'


# ---------------------------------------------------------------------------
# Bits: construction from bytes
# ---------------------------------------------------------------------------

def test_bits_init_bytes_binary_text():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_bytes_hex_text():
    b = Bits(b'0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_init_empty_bytes_gives_zero_len_zero():
    b = Bits(b'')
    assert b.val == 0
    assert b.len == 0


def test_bits_init_non_ascii_bytes_raise_unicode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


# ---------------------------------------------------------------------------
# Bits: construction from list
# ---------------------------------------------------------------------------

def test_bits_init_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_list_of_ints_uses_truthiness():
    b = Bits([1, 0, 1])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_list_all_false_keeps_length():
    b = Bits([False, False])
    assert b.val == 0
    assert b.len == 2


def test_bits_init_empty_list_gives_zero_len_zero():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_init_list_with_explicit_len():
    b = Bits([True], 4)
    assert b.val == 1
    assert b.len == 4


def test_bits_init_list_too_large_for_explicit_len_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits([True] * 9, 8)
    assert excinfo.value.args[0] == 'value 511 cannot be represented with 8 bits'


# ---------------------------------------------------------------------------
# Bits: unsupported constructor types
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('bad, type_name', [
    (1.5, 'float'),
    (None, 'NoneType'),
    (True, 'bool'),
    ((1, 0), 'tuple'),
    (object(), 'object'),
])
def test_bits_init_bad_type_raises_type_error(bad, type_name):
    with pytest.raises(TypeError) as excinfo:
        Bits(bad)
    assert excinfo.value.args[0] == f'initialized with bad type: {type_name}'


# ---------------------------------------------------------------------------
# Bits: attributes
# ---------------------------------------------------------------------------

def test_bits_uses_slots_without_dict():
    assert Bits.__slots__ == ('val', 'len')
    assert not hasattr(Bits(1), '__dict__')


def test_bits_rejects_unknown_attribute():
    b = Bits(1)
    with pytest.raises(AttributeError):
        b.extra = 1


# ---------------------------------------------------------------------------
# Bits: __len__
# ---------------------------------------------------------------------------

def test_bits_len_returns_len_attribute():
    assert len(Bits(5)) == 3
    assert len(Bits(0)) == 1
    assert len(Bits(5, 8)) == 8
    assert len(Bits('')) == 0


# ---------------------------------------------------------------------------
# Bits: __getitem__
# ---------------------------------------------------------------------------

def test_bits_getitem_index_zero_is_most_significant_bit():
    b = Bits(5)  # '101'
    assert b[0] is True


def test_bits_getitem_middle_bit_false():
    b = Bits(5)  # '101'
    assert b[1] is False


def test_bits_getitem_last_index_least_significant_bit():
    b = Bits(5)  # '101'
    assert b[2] is True


def test_bits_getitem_returns_bool_type():
    assert type(Bits(5)[0]) is bool
    assert type(Bits(5)[1]) is bool


def test_bits_getitem_zero_value_single_bit_is_false():
    assert Bits(0)[0] is False


def test_bits_getitem_padded_bits_read_correctly():
    b = Bits(1, 4)  # '0001'
    assert [b[i] for i in range(4)] == [False, False, False, True]


def test_bits_getitem_index_equal_to_len_raises_index_error():
    with pytest.raises(IndexError) as excinfo:
        Bits(5)[3]
    assert excinfo.value.args == (3,)


def test_bits_getitem_index_past_len_raises_index_error():
    with pytest.raises(IndexError) as excinfo:
        Bits(0)[1]
    assert excinfo.value.args == (1,)


def test_bits_getitem_zero_len_index_raises_index_error():
    with pytest.raises(IndexError):
        Bits('')[0]


def test_bits_getitem_negative_int_returns_false():
    # Current behaviour: negative indices are not wrapped; the shift lands
    # beyond the stored bits, so the result is always False.
    b = Bits(5)
    assert b[-1] is False
    assert b[-3] is False


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(5)['0']
    assert excinfo.value.args == (str,)


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(5)[1.0]
    assert excinfo.value.args == (float,)


def test_bits_getitem_bool_key_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(5)[True]
    assert excinfo.value.args == (bool,)


def test_bits_getitem_slice_returns_bits():
    result = Bits(5)[0:2]
    assert isinstance(result, Bits)
    assert result.val == 2
    assert result.len == 2
    assert repr(result) == "Bits('10')"


def test_bits_getitem_slice_tail():
    result = Bits(5)[1:]
    assert result.val == 1
    assert result.len == 2
    assert repr(result) == "Bits('01')"


def test_bits_getitem_slice_reversed_keeps_string_order():
    result = Bits(5)[::-1]
    assert result.val == 5
    assert result.len == 3


def test_bits_getitem_empty_slice_gives_zero_len_zero():
    result = Bits(5)[1:1]
    assert result.val == 0
    assert result.len == 0


# ---------------------------------------------------------------------------
# Bits: equality and hashing
# ---------------------------------------------------------------------------

def test_bits_eq_same_value_and_len_true():
    assert Bits(5) == Bits(5)
    assert Bits(5) == Bits('101')


def test_bits_eq_same_value_different_len_false():
    assert (Bits(5) == Bits(5, 4)) is False
    assert (Bits('0101') == Bits(5)) is False


def test_bits_eq_different_value_false():
    assert (Bits(5) == Bits(4)) is False


def test_bits_eq_non_bits_returns_not_implemented():
    assert Bits(5).__eq__(5) is NotImplemented


def test_bits_eq_with_int_is_false():
    assert (Bits(5) == 5) is False


def test_bits_ne_with_int_is_true():
    assert Bits(5) != 5


def test_bits_eq_subclass_is_not_equal():
    class Sub(Bits):
        pass

    assert (Sub(5) == Bits(5)) is False


def test_bits_hash_matches_int_value_hash():
    assert hash(Bits(5)) == hash(5)


def test_bits_hash_equal_objects_hash_equal():
    assert hash(Bits(5)) == hash(Bits('101'))


def test_bits_hash_allows_set_deduplication():
    assert len({Bits(5), Bits('101')}) == 1


# ---------------------------------------------------------------------------
# Bits: bitwise or / and
# ---------------------------------------------------------------------------

def test_bits_or_value_and_max_len():
    result = Bits(5) | Bits(2)
    assert result.val == 7
    assert result.len == 3


def test_bits_or_uses_longer_length():
    result = Bits(1, 1) | Bits(0, 4)
    assert result.val == 1
    assert result.len == 4


def test_bits_or_with_shorter_left_operand_uses_longer_length():
    result = Bits(5) | Bits(8, 4)
    assert result.val == 13
    assert result.len == 4


def test_bits_or_non_bits_returns_not_implemented():
    assert Bits(5).__or__(5) is NotImplemented


def test_bits_or_with_int_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_bits_and_value_and_max_len():
    result = Bits(5) & Bits(3)
    assert result.val == 1
    assert result.len == 3


def test_bits_and_four_bit_values():
    result = Bits(12) & Bits(10)
    assert result.val == 8
    assert result.len == 4


def test_bits_and_different_lengths_uses_longer():
    result = Bits(1, 1) & Bits(0, 3)
    assert result.val == 0
    assert result.len == 3


def test_bits_and_non_bits_returns_not_implemented():
    assert Bits(5).__and__(5) is NotImplemented


def test_bits_and_with_int_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) & 5


# ---------------------------------------------------------------------------
# Bits: shifts
# ---------------------------------------------------------------------------

def test_bits_lshift_increases_val_and_len():
    result = Bits(1) << 2
    assert result.val == 4
    assert result.len == 3
    assert repr(result) == "Bits('100')"


def test_bits_lshift_zero_shift_keeps_value():
    result = Bits(5) << 0
    assert result.val == 5
    assert result.len == 3


def test_bits_lshift_multi_bit_value():
    result = Bits(5) << 2
    assert result.val == 20
    assert result.len == 5
    assert repr(result) == "Bits('10100')"


def test_bits_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits(5) << -1


def test_bits_lshift_non_int_count_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) << 'a'


def test_bits_rshift_decreases_val_and_len():
    result = Bits(5) >> 1
    assert result.val == 2
    assert result.len == 2
    assert repr(result) == "Bits('10')"


def test_bits_rshift_by_two():
    result = Bits(6) >> 2
    assert result.val == 1
    assert result.len == 1


def test_bits_rshift_to_zero_length():
    result = Bits(4) >> 3
    assert result.val == 0
    assert result.len == 0


def test_bits_rshift_zero_shift_keeps_value():
    result = Bits(5) >> 0
    assert result.val == 5
    assert result.len == 3


def test_bits_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits(5) >> -1


# ---------------------------------------------------------------------------
# Bits: conversions to Python representations
# ---------------------------------------------------------------------------

def test_bits_as_int_returns_val():
    assert Bits(5).as_int() == 5
    assert Bits('0xff').as_int() == 255
    assert Bits(5, 8).as_int() == 5


@pytest.mark.parametrize('bits, expected', [
    (Bits(5), '101'),
    (Bits(0), '0'),
    (Bits(5, 5), '00101'),
    (Bits(0, 3), '000'),
    (Bits(0xAB), '10101011'),
])
def test_bits_as_bin_pads_to_len(bits, expected):
    assert bits.as_bin() == expected


@pytest.mark.parametrize('bits, expected', [
    (Bits(255), 'FF'),
    (Bits(5), '05'),
    (Bits(0), '00'),
    (Bits(0, 16), '0000'),
    (Bits(1, 9), '0001'),
    (Bits(0xABC), '0ABC'),
    (Bits(0x1234), '1234'),
    (Bits('0x0f'), '0F'),
])
def test_bits_as_hex_pads_to_whole_bytes(bits, expected):
    assert bits.as_hex() == expected


def test_bits_as_hex_uses_uppercase_digits():
    assert Bits(0xAB).as_hex() == 'AB'


@pytest.mark.parametrize('bits, expected', [
    (Bits(5), b'\x05'),
    (Bits(0xAB), b'\xab'),
    (Bits(0), b'\x00'),
    (Bits(0, 16), b'\x00\x00'),
    (Bits(0x1234), b'\x12\x34'),
    (Bits('0xff'), b'\xff'),
])
def test_bits_as_bytes(bits, expected):
    assert bits.as_bytes() == expected


def test_bits_as_list_returns_bools():
    result = Bits(5).as_list()
    assert result == [True, False, True]
    assert all(type(e) is bool for e in result)


def test_bits_as_list_with_padding():
    assert Bits(0, 3).as_list() == [False, False, False]
    assert Bits(5, 5).as_list() == [False, False, True, False, True]


def test_bits_as_list_single_zero():
    assert Bits(0).as_list() == [False]


# ---------------------------------------------------------------------------
# Bits: classmethod constructors
# ---------------------------------------------------------------------------

def test_bits_from_list_builds_bits():
    b = Bits.from_list([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_from_list_empty_gives_zero_len_zero():
    b = Bits.from_list([])
    assert b.val == 0
    assert b.len == 0


def test_bits_from_bin_string():
    b = Bits.from_bin('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_bin_bytes():
    b = Bits.from_bin(b'11')
    assert b.val == 3
    assert b.len == 2


def test_bits_from_bin_empty_string():
    b = Bits.from_bin('')
    assert b.val == 0
    assert b.len == 0


def test_bits_from_hex_without_prefix():
    b = Bits.from_hex('ff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_with_prefix():
    b = Bits.from_hex('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_bytes_input():
    b = Bits.from_hex(b'ff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_uppercase_digits():
    b = Bits.from_hex('0F')
    assert b.val == 15
    assert b.len == 8


def test_bits_from_hex_single_digit_len_four():
    b = Bits.from_hex('1')
    assert b.val == 1
    assert b.len == 4


def test_bits_from_hex_four_digits_len_sixteen():
    b = Bits.from_hex('000f')
    assert b.val == 15
    assert b.len == 16


def test_bits_from_hex_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_bits_from_hex_invalid_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('zz')


def test_bits_from_int_default_len():
    b = Bits.from_int(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_from_int_with_len():
    b = Bits.from_int(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_from_int_zero():
    b = Bits.from_int(0)
    assert b.val == 0
    assert b.len == 1


def test_bits_from_int_negative_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_int(-1)


def test_bits_from_int_too_large_for_len_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_int(9, 3)


def test_bits_from_bytes_single_byte():
    b = Bits.from_bytes(b'\xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_bytes_two_bytes():
    b = Bits.from_bytes(b'\x12\x34')
    assert b.val == 0x1234
    assert b.len == 16


def test_bits_from_bytes_zero_byte_keeps_eight_bits():
    b = Bits.from_bytes(b'\x00')
    assert b.val == 0
    assert b.len == 8


def test_bits_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


@pytest.mark.parametrize('raw', [b'\x00', b'\x05', b'\xab\xcd', b'\x12\x34\x56'])
def test_bits_from_bytes_round_trip(raw):
    assert Bits.from_bytes(raw).as_bytes() == raw


def test_bits_classmethods_return_subclass_instances():
    class Sub(Bits):
        pass

    assert isinstance(Sub.from_int(5), Sub)
    assert isinstance(Sub.from_bin('101'), Sub)
    assert isinstance(Sub.from_hex('ff'), Sub)
    assert isinstance(Sub.from_bytes(b'\x01'), Sub)
    assert isinstance(Sub.from_list([True]), Sub)


# ---------------------------------------------------------------------------
# Bits: repr
# ---------------------------------------------------------------------------

def test_bits_repr_shows_binary_string():
    assert repr(Bits(5)) == "Bits('101')"


def test_bits_repr_zero():
    assert repr(Bits(0)) == "Bits('0')"


def test_bits_repr_includes_padding():
    assert repr(Bits(5, 5)) == "Bits('00101')"


def test_bits_repr_uses_subclass_name():
    class Sub(Bits):
        pass

    assert repr(Sub(5)) == "Sub('101')"

import pytest

from boltons.mathutils import Bits


# as_hex pads to 2 * ceil(len / 8) hex digits. The mutant divides by 9
# instead of 8, so it under-pads for lengths of 8 and from 16 onward.

def test_as_hex_eight_bits_small_value_is_two_digits():
    # Original: 8 bits -> 1 byte -> '%02X' -> '05'.
    # Mutant:   8 // 9 == 0 -> '%00X' -> '5'.
    assert Bits(5, 8).as_hex() == '05'


def test_as_hex_sixteen_bits_small_value_is_four_digits():
    # Original: 16 bits -> 2 bytes -> '0005'.
    # Mutant:   16 // 9 == 1 -> '05'.
    assert Bits(5, 16).as_hex() == '0005'


def test_as_hex_seventeen_bits_small_value_is_six_digits():
    # Original: 17 bits -> 3 bytes -> '000005'.
    # Mutant:   17 // 9 == 1, plus 1 partial byte -> '0005'.
    assert Bits(5, 17).as_hex() == '000005'


def test_as_hex_twenty_four_bits_small_value_is_six_digits():
    # Original: 24 bits -> 3 bytes -> '000005'.
    # Mutant:   24 // 9 == 2 -> '0005'.
    assert Bits(5, 24).as_hex() == '000005'


def test_as_hex_thirty_two_bits_small_value_is_eight_digits():
    # Original: 32 bits -> 4 bytes -> '00000005'.
    # Mutant:   32 // 9 == 3 -> '000005'.
    assert Bits(5, 32).as_hex() == '00000005'


def test_as_hex_forty_bits_small_value_is_ten_digits():
    # Original: 40 bits -> 5 bytes -> '0000000005'.
    # Mutant:   40 // 9 == 4 -> '00000005'.
    assert Bits(5, 40).as_hex() == '0000000005'


def test_as_hex_thirty_two_bits_full_value_unchanged():
    # Value already fills the width, so padding does not matter here.
    assert Bits(0xdeadbeef, 32).as_hex() == 'DEADBEEF'


def test_as_bytes_eight_bits_small_value():
    # Mutant produces the odd-length hex '5', which unhexlify rejects.
    assert Bits(5, 8).as_bytes() == b'\x05'


def test_as_bytes_sixteen_bits_small_value_keeps_leading_zero_byte():
    # Original hex '0005' -> b'\x00\x05'.
    assert Bits(5, 16).as_bytes() == b'\x00\x05'


def test_as_bytes_thirty_two_bits_small_value():
    assert Bits(1, 32).as_bytes() == b'\x00\x00\x00\x01'


def test_as_bytes_from_bytes_round_trip_with_leading_zero_byte():
    b = Bits.from_bytes(b'\x00\x05')
    assert b.len == 16
    assert b.val == 5
    assert b.as_hex() == '0005'
    assert b.as_bytes() == b'\x00\x05'

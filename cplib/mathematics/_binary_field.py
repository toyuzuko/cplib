from __future__ import annotations

from array import array


class BinaryField64Ops:
    """Shared signed arithmetic for the two unsigned public interfaces.

    In PyPy signed 64-bit values stay unboxed, including in FFT buffers.
    XOR preserves their two's-complement bit patterns.
    """

    _mask = (1 << 64) - 1
    _modulus = (1 << 64) | 0x1B
    _products: array[int] = array('H')
    _high: list[int] = []
    _squares: list[int] = []

    @staticmethod
    def _signed(a: int) -> int:
        a &= (1 << 64) - 1
        return a - (1 << 64) if a >= (1 << 63) else a

    @staticmethod
    def _reduce(a: int) -> int:
        while a.bit_length() > 64:
            a ^= BinaryField64Ops._modulus << (a.bit_length() - 65)
        return BinaryField64Ops._signed(a)

    @staticmethod
    def _prepare_products() -> None:
        if BinaryField64Ops._products:
            return
        # One carryless byte-product table. Removing a set bit reduces
        # every entry to a previous row and one shifted copy of the column.
        products = array('H', [0]) * 65536
        for x in range(1, 256):
            bit = x & -x
            shift = bit.bit_length() - 1
            prev = (x ^ bit) << 8
            for y in range(256):
                products[(x << 8) | y] = products[prev | y] ^ (y << shift)
        # The high half of a 64-by-64 carryless product has at most 63
        # bits. Pre-reduce its top four bits to avoid signed overflow.
        BinaryField64Ops._high = [
            BinaryField64Ops._reduce((i << 59) ^ (i << 60) ^ (i << 62) ^ (i << 63))
            for i in range(16)
        ]
        BinaryField64Ops._products = products

    @staticmethod
    def _mul16(a: int, b: int, table: array[int]) -> int:
        # Karatsuba, ignoring all but the low 16 bits of each operand.
        lo = ((a & 255) << 8) | (b & 255)
        hi = (a & 0xff00) | ((b >> 8) & 255)
        x, y = table[lo], table[hi]
        return x ^ (y << 16) ^ ((table[lo ^ hi] ^ x ^ y) << 8)

    @staticmethod
    def _mul32(a: int, b: int, table: array[int]) -> int:
        mul = BinaryField64Ops._mul16
        x = mul(a, b, table)
        y = mul(a >> 16, b >> 16, table)
        z = mul(a ^ (a >> 16), b ^ (b >> 16), table)
        return x ^ (y << 32) ^ ((x ^ y ^ z) << 16)

    @staticmethod
    def _mul(a: int, b: int) -> int:
        mul = BinaryField64Ops._mul32
        table = BinaryField64Ops._products
        x = mul(a, b, table)
        y = mul(a >> 32, b >> 32, table)
        mid = x ^ y ^ mul(a ^ (a >> 32), b ^ (b >> 32), table)
        # Shift just the bottom 32 bits of mid into place. Biasing the
        # shift and flipping the sign bit keeps its result in signed range.
        lo = x ^ (((mid & 0xffffffff) - (1 << 31)) << 32) ^ (-(1 << 63))
        hi = y ^ (mid >> 32)
        # X^64 = X^4 + X^3 + X + 1.
        u = hi & ((1 << 59) - 1)
        return lo ^ u ^ (u << 1) ^ (u << 3) ^ (u << 4) ^ BinaryField64Ops._high[hi >> 59]

    @staticmethod
    def _prepare_squares() -> None:
        if BinaryField64Ops._squares:
            return
        # Squaring is linear over F_2. Each byte contributes independently.
        table = [0] * 2048
        for i in range(0, 2048, 256):
            bits = [BinaryField64Ops._reduce(1 << (i // 16 + 2*j)) for j in range(8)]
            for x in range(1, 256):
                bit = x & -x
                table[i+x] = table[i+(x ^ bit)] ^ bits[bit.bit_length()-1]
        BinaryField64Ops._squares = table

    @staticmethod
    def _square(a: int) -> int:
        t = BinaryField64Ops._squares
        return (t[a & 255] ^ t[256 + ((a >> 8) & 255)] ^ t[512 + ((a >> 16) & 255)]
                ^ t[768 + ((a >> 24) & 255)] ^ t[1024 + ((a >> 32) & 255)]
                ^ t[1280 + ((a >> 40) & 255)] ^ t[1536 + ((a >> 48) & 255)]
                ^ t[1792 + ((a >> 56) & 255)])

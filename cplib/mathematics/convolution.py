#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Callable, Sequence
from copy import copy
from operator import index
from typing import Any, TypeVar, overload

from cplib.mathematics._binary_field import BinaryField64Ops
from cplib.mathematics.finite_field import BinaryField, BinaryField64 as BinaryField64
from cplib.mathematics.modular import chinese_remainder_theorem
from cplib.mathematics.subset import BitwiseXorConvolution


class ConvolutionMod:
    """
    Convolution over a prime modulus using an NTT-style FFT.

    The class stores the modulus and the precomputed roots needed for
    butterfly transforms. ``convolution`` returns the ordinary polynomial
    product of two coefficient arrays, and ``autoconvolution`` returns the
    self-convolution. ``convolution2d`` handles rectangular coefficient arrays,
    and ``middle_product`` returns sliding dot products of two arrays. All
    operations use the modulus selected by ``set_mod``.

    Attributes:
        _mod: Current modulus.
        _rank2: Exponent of the largest power of two dividing ``mod - 1``.
        _root: Primitive root modulo ``_mod``.
        _imag: Principal fourth root used by the radix-4 butterfly, or ``1``
            when only transforms of length one or two are supported.
        _iimag: Inverse of ``_imag``.
        _rate2: Precomputed radix-2 butterfly factors.
        _irate2: Precomputed inverse radix-2 butterfly factors.
        _rate3: Precomputed radix-4 butterfly factors.
        _irate3: Precomputed inverse radix-4 butterfly factors.

    Space Complexity:
        ``O(n + m)`` for the padded working arrays.

    Notes:
        The default modulus ``998244353`` is tuned for fast NTT execution on
        PyPy. ``set_mod`` supports other prime moduli, but they may be slower.

    Examples:
        >>> ConvolutionMod.convolution([1, 2], [3, 4])
        [3, 10, 8]
    """
    _mod = 998244353
    _rank2 = 23 # 998244353 - 1 = 2^23 * 7 * 17
    _root = 3
    _imag = 911660635
    _iimag = 86583718
    _rate2 = (911660635, 509520358, 369330050, 332049552, 983190778, 123842337, 238493703, 975955924, 603855026, 856644456, 131300601, 842657263, 730768835, 942482514, 806263778, 151565301, 510815449, 503497456, 743006876, 741047443, 56250497, 867605899)
    _irate2 = (86583718, 372528824, 373294451, 645684063, 112220581, 692852209, 155456985, 797128860, 90816748, 860285882, 927414960, 354738543, 109331171, 293255632, 535113200, 308540755, 121186627, 608385704, 438932459, 359477183, 824071951, 103369235)
    _rate3 = (372528824, 337190230, 454590761, 816400692, 578227951, 180142363, 83780245, 6597683, 70046822, 623238099, 183021267, 402682409, 631680428, 344509872, 689220186, 365017329, 774342554, 729444058, 102986190, 128751033, 395565204)
    _irate3 = (509520358, 929031873, 170256584, 839780419, 282974284, 395914482, 444904435, 72135471, 638914820, 66769500, 771127074, 985925487, 262319669, 262341272, 625870173, 768022760, 859816005, 914661783, 430819711, 272774365, 530924681)

    @classmethod
    def set_mod(cls, mod: int, primitive_root: int) -> None:
        """
        Set the modulus used by all subsequent transforms.

        Args:
            mod: Known prime modulus. The supported transform length is the
                largest power of two dividing mod - 1.
            primitive_root: Primitive root modulo mod. Use
                set_convolution_mod(mod) to check primality and find a root.

        Returns:
            None.

        Raises:
            ValueError: If mod is below two or even and greater than two, or
                the root does not generate the required power-of-two roots.

        Time Complexity:
            O(log mod) modular operations. O(1) for an unchanged pair.
        """
        if mod == cls._mod and primitive_root == cls._root:
            return
        if mod < 2 or (mod != 2 and mod % 2 == 0):
            raise ValueError('mod must be prime')
        rank2 = ((mod - 1) & -(mod - 1)).bit_length() - 1
        root = [0] * (rank2 + 1)
        iroot = [0] * (rank2 + 1)
        root[rank2] = pow(primitive_root, (mod - 1) >> rank2, mod)
        iroot[rank2] = pow(root[rank2], mod - 2, mod)
        for i in range(rank2 - 1, -1, -1):
            root[i] = root[i + 1] * root[i + 1] % mod
            iroot[i] = iroot[i + 1] * iroot[i + 1] % mod
        if (rank2 and root[1] != mod - 1) or root[0] != 1:
            raise ValueError('primitive_root does not support the required transform length')
        cls._mod = mod
        cls._root = primitive_root
        cls._rank2 = rank2
        cls._imag = root[2] if cls._rank2 >= 2 else 1
        cls._iimag = iroot[2] if cls._rank2 >= 2 else 1
        cls._rate2, cls._irate2 = cls._calculate_rates(root, iroot, 2)
        cls._rate3, cls._irate3 = cls._calculate_rates(root, iroot, 3)

    @classmethod
    def get_mod(cls) -> int:
        """
        Return the current modulus.

        Returns:
            The prime modulus currently used for transforms.

        Time Complexity:
            O(1)
        """
        return cls._mod

    @classmethod
    def get_primitive_root(cls) -> int:
        """Return the primitive root parameter used by the current transforms.

        Returns:
            The value to pass to ``set_mod`` with ``get_mod()`` to restore
            the same frequency order.

        Time Complexity:
            O(1)
        """
        return cls._root

    @classmethod
    def _calculate_rates(cls, root: list[int], iroot: list[int], ofs: int) -> tuple[list[int], list[int]]:
        """Precompute the multiplicative steps used by the butterfly."""
        rate = [0] * max(0, cls._rank2 - (ofs - 1))
        irate = [0] * max(0, cls._rank2 - (ofs - 1))
        prod, iprod = 1, 1
        for i in range(cls._rank2 - (ofs - 1)):
            rate[i] = root[i + ofs] * prod % cls._mod
            irate[i] = iroot[i + ofs] * iprod % cls._mod
            prod *= iroot[i + ofs]
            prod %= cls._mod
            iprod *= root[i + ofs]
            iprod %= cls._mod
        return rate, irate

    @classmethod
    def butterfly(cls, a: list[int]) -> None:
        """
        Apply the forward butterfly transform in-place.

        Args:
            a: Coefficient array. Its length must be a supported power of two,
                or zero (a no-op). Entries may be any integers.

        Returns:
            None. Replaces a with its transform, reduced modulo get_mod().

        Raises:
            ValueError: If the nonzero length is not a supported power of two.

        Notes:
            The forward transform produces bit-reversed frequency order.
            The inverse consumes that order and is unnormalized: applying
            forward and inverse transforms multiplies each entry by len(a).

        Time Complexity:
            O(n log(n + 1)).

        Space Complexity:
            O(1) auxiliary space.
        """
        n = len(a)
        if n == 0:
            return
        if n & (n - 1) or n > 1 << cls._rank2:
            raise ValueError('transform length must be a supported power of two')
        if n == 1:
            a[0] %= cls._mod
            return
        h = (n - 1).bit_length()
        for len_ in range(0, h - 1, 2):
            p = 1 << (h - len_ - 2)
            rot = 1
            for s in range(1 << len_):
                rot2 = rot * rot % cls._mod
                rot3 = rot2 * rot % cls._mod
                offset = s << (h - len_)
                if p == 1:
                    # This is the final forward stage, so normalize its four outputs.
                    a0 = a[offset]
                    a1 = a[offset + 1] * rot % cls._mod
                    a2 = a[offset + 2] * rot2 % cls._mod
                    a3 = a[offset + 3] * rot3 % cls._mod
                    a1na3imag = (a1 - a3) * cls._imag % cls._mod
                    a[offset] = (a0 + a2 + a1 + a3) % cls._mod
                    a[offset + 1] = (a0 + a2 - a1 - a3) % cls._mod
                    a[offset + 2] = (a0 - a2 + a1na3imag) % cls._mod
                    a[offset + 3] = (a0 - a2 - a1na3imag) % cls._mod
                else:
                    # Reducing all four inputs keeps the unreduced sums below 4 * mod in magnitude.
                    for i in range(p):
                        a0 = a[i + offset] % cls._mod
                        a1 = a[i + offset + p] * rot % cls._mod
                        a2 = a[i + offset + p * 2] * rot2 % cls._mod
                        a3 = a[i + offset + p * 3] * rot3 % cls._mod
                        a1na3imag = (a1 - a3) * cls._imag % cls._mod
                        a[i + offset] = a0 + a2 + a1 + a3
                        a[i + offset + p] = a0 + a2 - a1 - a3
                        a[i + offset + p * 2] = a0 - a2 + a1na3imag
                        a[i + offset + p * 3] = a0 - a2 - a1na3imag
                if s + 1 != 1 << len_:
                    rot *= cls._rate3[(~s & -~s).bit_length() - 1]
                    rot %= cls._mod
        if h & 1:
            rot = 1
            for s in range(1 << (h - 1)):
                offset = s << 1
                l = a[offset]
                r = a[offset + 1] * rot % cls._mod
                a[offset] = (l + r) % cls._mod
                a[offset + 1] = (l - r) % cls._mod
                if s + 1 != 1 << (h - 1):
                    rot *= cls._rate2[(~s & -~s).bit_length() - 1]
                    rot %= cls._mod

    @classmethod
    def butterfly_inv(cls, a: list[int]) -> None:
        """
        Apply the inverse butterfly transform in-place.

        Args:
            a: Coefficient array. Its length must be a supported power of two,
                or zero (a no-op). Entries may be any integers.

        Returns:
            None. Replaces a with its transform, reduced modulo get_mod().

        Raises:
            ValueError: If the nonzero length is not a supported power of two.

        Notes:
            The forward transform produces bit-reversed frequency order.
            The inverse consumes that order and is unnormalized: applying
            forward and inverse transforms multiplies each entry by len(a).

        Time Complexity:
            O(n log(n + 1)).

        Space Complexity:
            O(1) auxiliary space.
        """
        n = len(a)
        if n == 0:
            return
        if n & (n - 1) or n > 1 << cls._rank2:
            raise ValueError('transform length must be a supported power of two')
        if n == 1:
            a[0] %= cls._mod
            return
        h = (n - 1).bit_length()

        for len_ in range(h, 1, -2):
            p = 1 << (h - len_)
            irot = 1
            for s in range(1 << (len_ - 2)):
                irot2 = irot * irot % cls._mod
                irot3 = irot2 * irot % cls._mod
                offset = s << (h - len_ + 2)
                if p == 1:
                    a0 = a[offset]
                    a1 = a[offset + 1]
                    a2 = a[offset + 2]
                    a3 = a[offset + 3]
                    a2na3iimag = (a2 - a3) * cls._iimag % cls._mod
                    a[offset] = (a0 + a1 + a2 + a3) % cls._mod
                    a[offset + 1] = (a0 - a1 + a2na3iimag) * irot % cls._mod
                    a[offset + 2] = (a0 + a1 - a2 - a3) * irot2 % cls._mod
                    a[offset + 3] = (a0 - a1 - a2na3iimag) * irot3 % cls._mod
                else:
                    for i in range(p):
                        a0 = a[i + offset]
                        a1 = a[i + offset + p]
                        a2 = a[i + offset + p * 2]
                        a3 = a[i + offset + p * 3]
                        a2na3iimag = (a2 - a3) * cls._iimag % cls._mod
                        a[i + offset] = (a0 + a1 + a2 + a3) % cls._mod
                        a[i + offset + p] = (a0 - a1 + a2na3iimag) * irot % cls._mod
                        a[i + offset + p * 2] = (a0 + a1 - a2 - a3) * irot2 % cls._mod
                        a[i + offset + p * 3] = (a0 - a1 - a2na3iimag) * irot3 % cls._mod
                if s + 1 != (1 << (len_ - 2)):
                    irot *= cls._irate3[(~s & -~s).bit_length() - 1]
                    irot %= cls._mod
        if h & 1:
            p = 1 << (h - 1)
            for i in range(p):
                l = a[i]
                r = a[i + p]
                a[i] = (l + r) % cls._mod
                a[i + p] = (l - r) % cls._mod


    @classmethod
    def _cyclic_product(cls, a: list[int], b: list[int], z: int, start: int, stop: int) -> list[int]:
        """Return coefficients [start, stop) of the product modulo x^z - 1, with both inputs fitting in z."""
        a = a + [0] * (z - len(a))
        b = b + [0] * (z - len(b))
        mod = cls._mod
        cls.butterfly(a)
        cls.butterfly(b)
        for i in range(z):
            a[i] = a[i] * b[i] % mod
        cls.butterfly_inv(a)
        iz = pow(z, -1, mod)
        return [a[i] * iz % mod for i in range(start, stop)]

    @classmethod
    def convolution(cls, a: list[int], b: list[int]) -> list[int]:
        """
        Return the convolution of ``a`` and ``b``.

        Args:
            a: Left coefficient array.
            b: Right coefficient array.

        Returns:
            The product coefficients reduced modulo get_mod(), or [] if
            either input is empty. Neither input is modified.

        Raises:
            ValueError: If the result length exceeds the supported transform
                size.

        Time Complexity:
            ``O((n + m) log (n + m))``
        """
        n, m = len(a), len(b)
        if not n or not m:
            return []
        length = n + m - 1
        if length > (1 << cls._rank2):
            raise ValueError('rank2 of given mod is too small.')
        z = 1 << (length - 1).bit_length()
        half = z // 2
        tail = length - half
        # On PyPy the second NTT pays off for large products with a short tail.
        if half >= 1 << 16 and max(n, m) <= half and tail <= half // 4:
            # Only the last tail coefficients wrap. They depend solely on the input suffixes.
            high_length = 2 * tail - 1
            high_z = 1 << (high_length - 1).bit_length()
            high = cls._cyclic_product(a[-tail:], b[-tail:], high_z, tail - 1, high_length)
            product = cls._cyclic_product(a, b, half, 0, half)
            for i, value in enumerate(high):
                product[i] = (product[i] - value) % cls._mod
            product.extend(high)
            return product
        return cls._cyclic_product(a, b, z, 0, length)

    @classmethod
    def convolution2d(cls, left: list[list[int]], right: list[list[int]]) -> list[list[int]]:
        """Return the two-dimensional convolution under the current modulus.

        Args:
            left: Rectangular coefficient array indexed by row and column.
            right: Rectangular coefficient array indexed by row and column.

        Returns:
            A rectangular array with ``h_left + h_right - 1`` rows and
            ``w_left + w_right - 1`` columns, reduced modulo ``get_mod()``.
            Returns ``[]`` if either input has no rows or no columns.
            Neither input is modified.

        Raises:
            ValueError: If either array has unequal row lengths, or the
                flattened result exceeds the supported transform size.
                Both shapes are checked even when one input is empty.

        Time Complexity:
            O(H W log(H W)), where H and W are the output dimensions.

        Space Complexity:
            O(H W).

        Examples:
            >>> ConvolutionMod.convolution2d([[1, 2], [3, 4]], [[1, 1]])
            [[1, 3, 2], [3, 7, 4]]
        """
        height_left = len(left)
        height_right = len(right)
        width_left = len(left[0]) if height_left else 0
        width_right = len(right[0]) if height_right else 0
        if any(len(row) != width_left for row in left) or any(len(row) != width_right for row in right):
            raise ValueError('coefficient arrays must be rectangular')
        if not height_left or not height_right or not width_left or not width_right:
            return []
        height = height_left + height_right - 1
        width = width_left + width_right - 1
        if height * width > 1 << cls._rank2:
            raise ValueError('rank2 of given mod is too small.')
        flat_left = [0] * ((height_left - 1) * width + width_left)
        flat_right = [0] * ((height_right - 1) * width + width_right)
        for x, row in enumerate(left):
            flat_left[x * width:x * width + width_left] = row
        for x, row in enumerate(right):
            flat_right[x * width:x * width + width_right] = row
        flat = cls.convolution(flat_left, flat_right)
        return [flat[x * width:(x + 1) * width] for x in range(height)]

    @classmethod
    def _xor_rows(cls, rows: list[list[int]]) -> list[list[int]]:
        if not rows:
            return []
        width = len(rows[0])
        if not width or width & (width - 1) or any(len(row) != width for row in rows):
            raise ValueError('expected a rectangular array of power-of-two width')
        if width > 1 and cls._mod == 2:
            raise ValueError('XOR width must be invertible')
        bits = width.bit_length() - 1
        return [BitwiseXorConvolution.hadamard(bits, row, mod=cls._mod) for row in rows]

    @classmethod
    def convolution_add_xor(cls, left: list[list[int]], right: list[list[int]]) -> list[list[int]]:
        """Convolve by adding row indices and XORing column indices.

        The product of entries at (i, a) and (j, b) contributes to
        ``result[i + j][a ^ b]``. Both arrays have the same power-of-two
        width. An empty input gives an empty result.

        Raises:
            ValueError: If a shape is invalid, the width is not invertible or
                the required NTT length is unsupported.

        Time Complexity:
            O(H W log(H W + 1)) for H output rows and W columns.

        Space Complexity:
            O(H W)

        Examples:
            >>> ConvolutionMod.convolution_add_xor([[1, 2], [3, 4]], [[0, 1]])
            [[2, 1], [4, 3]]
        """
        a, b = cls._xor_rows(left), cls._xor_rows(right)
        if not a or not b:
            return []
        width = len(a[0])
        if len(b[0]) != width:
            raise ValueError('XOR widths must agree')
        inv = pow(width, -1, cls._mod)
        columns = [cls.convolution(list(x), list(y)) for x, y in zip(zip(*a), zip(*b))]
        rows = cls._xor_rows([list(row) for row in zip(*columns)])
        return [[x * inv % cls._mod for x in row] for row in rows]

    @classmethod
    def power_add_xor_coefficient(cls, rows: list[list[int]], exponent: int, degree: int) -> list[int]:
        """Return one row of a power under addition and XOR convolution.

        Entry b sums products of exponent entries whose row indices sum to
        degree and whose column indices XOR to b. Supply a nonempty array
        of power-of-two width. The zeroth power has just one unit at (0, 0).

        Raises:
            ValueError: If exponent or degree is negative, the shape is invalid,
                the width is not invertible or the required NTT length is unsupported.

        Time Complexity:
            O(H W log(W + 1) + W Z log(Z + exponent + 1)) for H rows, W
            columns and padded transform length Z.

        Space Complexity:
            O(H W + Z)

        Examples:
            >>> ConvolutionMod.power_add_xor_coefficient([[1, 0], [0, 1]], 2, 1)
            [0, 2]
        """
        if not rows or exponent < 0 or degree < 0:
            raise ValueError('expected rows and nonnegative exponent and degree')
        transformed = cls._xor_rows(rows)
        width = len(rows[0])
        mod = cls._mod
        last = (len(rows) - 1) * exponent
        if degree > last:
            return [0] * width
        if exponent == 0:
            return [1] + [0] * (width - 1)
        if exponent == 1:
            return [x % mod for x in rows[degree]]
        # Work modulo x^z - 1. Only the requested coefficient must be
        # isolated, so neither degree - z nor degree + z may lie in [0, last].
        z = 1 << max(degree, last - degree).bit_length()
        if z > 1 << cls._rank2:
            raise ValueError('unsupported transform length')
        cache: dict[tuple[int, ...], int] = {}
        values: list[int] = []
        for column in zip(*transformed):
            if column not in cache:
                a = list(column) + [0] * (z - len(column))
                cls.butterfly(a)
                for i, x in enumerate(a):
                    a[i] = pow(x, exponent, mod)
                cls.butterfly_inv(a)
                cache[column] = a[degree]
            values.append(cache[column])
        inv = pow(z * width, -1, mod)
        result = BitwiseXorConvolution.hadamard(width.bit_length() - 1, values, mod=mod)
        return [x * inv % mod for x in result]

    @classmethod
    def middle_product(cls, left: list[int], right: list[int]) -> list[int]:
        """Return sliding dot products under the current modulus.

        Args:
            left: Coefficient array of length n.
            right: Coefficient array of length m, with m <= n.

        Returns:
            The n - m + 1 values ``sum(left[i+j] * right[j] for j in
            range(m))``, reduced modulo ``get_mod()``. If right is empty,
            returns n + 1 zeros. Neither input is modified.

        Raises:
            ValueError: If left is shorter than right, or right is nonempty
                and n + m - 1 exceeds the modulus's transform capacity.

        Time Complexity:
            O(n log(n + 1)) for nonempty right, O(n + 1) otherwise.

        Space Complexity:
            O(n + 1).

        Examples:
            >>> ConvolutionMod.middle_product([1, 2, 3, 4], [2, 1])
            [4, 7, 10]
            >>> ConvolutionMod.middle_product([1, 2], [])
            [0, 0, 0]
        """
        n, m = len(left), len(right)
        if n < m:
            raise ValueError('middle_product requires len(left) >= len(right)')
        if not m:
            return [0] * (n + 1)
        if n + m - 1 > 1 << cls._rank2:
            raise ValueError('rank2 of given mod is too small.')
        z = 1 << (n - 1).bit_length()
        # The highest degree n + m - 2 wraps to at most m - 2 since z >= n.
        return cls._cyclic_product(left, right[::-1], z, m - 1, n)

    @classmethod
    def autoconvolution(cls, a: list[int]) -> list[int]:
        """
        Return the self-convolution of ``a``.

        Args:
            a: Coefficients to convolve with themselves; the input is not modified.

        Returns:
            Coefficients of a * a, with length 2 * len(a) - 1, or [] for empty a.

        Examples:
            >>> ConvolutionMod.autoconvolution([1, 2])
            [1, 4, 4]
            >>> ConvolutionMod.autoconvolution([])
            []

        Raises:
            ValueError: If the transform length exceeds the modulus capacity.

        Time Complexity:
            O(n log(n + 1)), where n = len(a).

        Space Complexity:
            O(n) auxiliary space.
        """
        n = len(a)
        if n + n - 1 > (1 << cls._rank2):
            raise ValueError('rank2 of given mod is too small.')
        if n == 0: return []
        length = n + n - 1
        z = 1 << (length - 1).bit_length()
        a = a + [0] * (z - n)
        cls.butterfly(a)
        for i in range(z):
            a[i] *= a[i]
            a[i] %= cls._mod
        cls.butterfly_inv(a)
        iz = pow(z, -1, cls._mod)
        for i in range(length):
            a[i] *= iz
            a[i] %= cls._mod
        return a[:length]


class RelaxedConvolutionMod:
    """Compute a modular convolution online, one coefficient pair at a time.

    Start with two empty sequences. Each call to ``append`` returns the next
    product coefficient, which can be used to choose the next input pair.
    The final length need not be known in advance.

    Notes:
        Keep the modulus and primitive root of ``ConvolutionMod`` unchanged
        while using the stream. The default modulus supports up to ``2**23`` pairs.

    Time Complexity:
        O(n log²(n + 1)) in total for n pairs.

    Space Complexity:
        O(n) for the inputs, pending sums and cached transforms.

    Examples:
        >>> rc = RelaxedConvolutionMod()
        >>> [rc.append(a, b) for a, b in [(1, 4), (2, 5), (3, 6)]]
        [4, 13, 28]
    """

    _BLOCK = 64

    def __init__(self) -> None:
        self._mod = ConvolutionMod.get_mod()
        self._root = ConvolutionMod.get_primitive_root()
        self._a: list[int] = []
        self._b: list[int] = []
        self._pending: list[int] = []
        self._prefix: dict[int, tuple[list[int], list[int]]] = {}

    def append(self, a: int, b: int) -> int:
        """Append two coefficients and return the product coefficient at their index.

        Args:
            a: Next coefficient of the first sequence.
            b: Next coefficient of the second sequence.

        Returns:
            ``sum(a[i] * b[n-i] for i in range(n+1)) % mod`` at zero-based index n.

        Raises:
            ValueError: If the modulus or primitive root changed, or a required
                transform exceeds the supported length. The pair is not added.

        Time Complexity:
            O(log²(n + 2)) amortized, O((n + 1) log(n + 2)) worst case.
        """
        mod = self._mod
        if mod != ConvolutionMod.get_mod() or self._root != ConvolutionMod.get_primitive_root():
            raise ValueError('the convolution modulus and primitive root must match the initial settings')
        a, b = a % mod, b % mod
        left, right = self._a, self._b
        n = len(left)
        offset = n % self._BLOCK
        if n and offset == 0:
            self._accumulate(n)
        left.append(a)
        right.append(b)

        if n < self._BLOCK:
            total = 0
            for i in range(n + 1):
                total = (total + left[i] * right[n - i]) % mod
            return total

        # Only pairs with one index in the current short block remain.
        # The two orientations are disjoint after the first block.
        total = self._pending[n - len(self._pending)]
        for i in range(offset + 1):
            total = (total + left[i] * right[n - i] + right[i] * left[n - i]) % mod
        return total

    def _accumulate(self, n: int) -> None:
        # At the midpoint n of [n-k, n+k), account for all pairs with
        # max(i, j) in the left half and i+j in the right half. Each pair
        # crossing a block boundary has exactly one such dyadic split.
        k = n & -n
        size = 2 * k
        mod = self._mod
        x = self._a[n - k:] + [0] * k
        y = self._b[n - k:] + [0] * k
        ConvolutionMod.butterfly(x)
        ConvolutionMod.butterfly(y)
        if n == k:
            # Both indices are in [0, k). In bit-reversed order the first
            # k frequencies are exactly the length-k NTT of that prefix.
            self._prefix[k] = x[:k], y[:k]
            self._pending = [0] * k  # Covers product coefficients [k, 2k).
            for i in range(size):
                x[i] = x[i] * y[i] % mod
        else:
            # n >= 3k, so the other index is in [0, 2k), disjoint from
            # [n-k, n). Combine both orientations before the inverse NTT.
            a, b = self._prefix[size]
            for i in range(size):
                x[i] = (x[i] * b[i] + y[i] * a[i]) % mod
        ConvolutionMod.butterfly_inv(x)
        # Terms that wrap modulo X^(2k) - 1 land in the unused lower half.
        scale = pow(size, -1, mod)
        pending = self._pending
        start = n - len(pending)
        for i in range(k):
            pending[start + i] += x[k + i] * scale % mod


class SemiRelaxedConvolutionMod:
    """Convolve a stream of coefficients with a fixed sequence modulo a prime.

    Pass the known sequence as ``kernel``, then call ``append`` once per
    coefficient of the other sequence. The kernel is zero outside its range.
    Use ``new_stream()`` to reuse its transforms with independent inputs.

    Notes:
        Keep the modulus and primitive root of ``ConvolutionMod`` fixed.
        Kernels of length at most 64 use direct sums. Longer kernels need
        transforms of at most twice the next power of two covering m - 1,
        where m is the kernel length.

    Time Complexity:
        O(m + n log²(min(m, n) + 2)) for a kernel of length m and n inputs.

    Space Complexity:
        O(m + 1) even if the stream is longer than the kernel.

    Examples:
        >>> rc = SemiRelaxedConvolutionMod([2, 3])
        >>> [rc.append(x) for x in (1, 4, 5, 0)]
        [2, 11, 22, 15]
        >>> rc.new_stream().append(7)
        14
    """

    _BLOCK = 64

    def __init__(self, kernel: Sequence[int]) -> None:
        """
        Args:
            kernel: Fixed coefficients starting at degree zero. Copied on
                construction. An empty kernel gives zero for every input.

        Time Complexity:
            O(m + 1).
        """
        self._mod = ConvolutionMod.get_mod()
        self._root = ConvolutionMod.get_primitive_root()
        self._kernel = [x % self._mod for x in kernel]
        self._spectra: dict[int, list[int]] = {}
        self._values: list[int] = []
        # One window covers every possible positive lag of the kernel.
        m = len(self._kernel)
        width = 1 << (m - 2).bit_length() if m > self._BLOCK else 0
        self._pending = [0] * width

    def new_stream(self) -> SemiRelaxedConvolutionMod:
        """Start an independent stream sharing the kernel and its cached transforms.

        Returns:
            An empty stream with the same kernel and transform settings.

        Time Complexity:
            O(m + 1).
        """
        other = copy(self)
        other._values = []
        other._pending = [0] * len(self._pending)
        return other

    def append(self, value: int) -> int:
        """Append one input coefficient and return the next product coefficient.

        Args:
            value: Next coefficient of the input sequence x.

        Returns:
            The sum of ``kernel[j] * x[n-j]`` over valid indices j, modulo
            the initial prime, at zero-based input index n.

        Raises:
            ValueError: If the modulus or primitive root changed, or a required
                transform exceeds the supported length. The input is not added.

        Time Complexity:
            O(log²(m + 2)) amortized, O((m + 1) log(m + 2)) worst case.
        """
        mod = self._mod
        if mod != ConvolutionMod.get_mod() or self._root != ConvolutionMod.get_primitive_root():
            raise ValueError('the convolution modulus and primitive root must match the initial settings')
        value %= mod
        kernel, values, pending = self._kernel, self._values, self._pending
        if not pending:
            values.append(value)
            if len(values) > len(kernel):
                values.pop(0)
            count = len(values)
            total = 0
        else:
            n = len(values)
            if n and n % self._BLOCK == 0:
                self._accumulate(n)
                if n == len(pending):
                    # All contributions to the next window are now in pending.
                    values.clear()
                    n = 0
            values.append(value)
            total = pending[n]
            pending[n] = 0
            count = n % self._BLOCK + 1
        for j in range(count):
            total = (total + kernel[j] * values[-1 - j]) % mod
        return total

    def _accumulate(self, n: int) -> None:
        # Transfer inputs [n-k, n) to outputs [n, n+k) once, at the
        # midpoint of their dyadic interval. Only lags below 2k occur.
        k = n & -n
        size = 2 * k
        mod = self._mod
        spectrum = self._spectra.get(size)
        if spectrum is None:
            spectrum = self._kernel[:size]
            spectrum.extend([0] * (size - len(spectrum)))
            ConvolutionMod.butterfly(spectrum)
            scale = pow(size, -1, mod)
            for i in range(size):
                spectrum[i] = spectrum[i] * scale % mod
            self._spectra[size] = spectrum

        x = self._values[n - k:] + [0] * k
        ConvolutionMod.butterfly(x)
        for i in range(size):
            x[i] = x[i] * spectrum[i] % mod
        ConvolutionMod.butterfly_inv(x)
        # The upper half is free of cyclic wraparound. At a full window
        # boundary the next window reuses the slots already consumed.
        pending = self._pending
        start = n % len(pending)
        for i in range(k):
            pending[start + i] += x[k + i]


def set_convolution_mod(mod: int) -> None:
    """Configure ConvolutionMod from a prime modulus, finding its primitive root.

    Args:
        mod: Prime modulus. Above 64 bits the primality test is probabilistic.

    Raises:
        ValueError: If the primality test rejects the modulus.

    Time Complexity:
        O(1) for the active modulus. Otherwise, O(log mod) modular operations
        for root tables plus the cost of primality testing and root search.

    Examples:
        >>> previous = ConvolutionMod.get_mod()
        >>> set_convolution_mod(17)
        >>> ConvolutionMod.convolution([3, 4], [5, 6])
        [15, 4, 7]
        >>> set_convolution_mod(previous)
    """
    if mod == ConvolutionMod.get_mod():
        return
    if mod == 998244353:
        ConvolutionMod.set_mod(mod, 3)
        return
    from cplib.mathematics.factorization import PrimeFactor

    if not PrimeFactor.is_prime(mod):
        raise ValueError('mod must be prime')
    ConvolutionMod.set_mod(mod, PrimeFactor.primitive_root(mod))


class _ConvolutionMod0(ConvolutionMod):
    _mod = 998244353
    _rank2 = 23
    _root = 3
    _imag = 911660635
    _iimag = 86583718
    _rate2 = (911660635, 509520358, 369330050, 332049552, 983190778, 123842337, 238493703, 975955924, 603855026, 856644456, 131300601, 842657263, 730768835, 942482514, 806263778, 151565301, 510815449, 503497456, 743006876, 741047443, 56250497, 867605899)
    _irate2 = (86583718, 372528824, 373294451, 645684063, 112220581, 692852209, 155456985, 797128860, 90816748, 860285882, 927414960, 354738543, 109331171, 293255632, 535113200, 308540755, 121186627, 608385704, 438932459, 359477183, 824071951, 103369235)
    _rate3 = (372528824, 337190230, 454590761, 816400692, 578227951, 180142363, 83780245, 6597683, 70046822, 623238099, 183021267, 402682409, 631680428, 344509872, 689220186, 365017329, 774342554, 729444058, 102986190, 128751033, 395565204)
    _irate3 = (509520358, 929031873, 170256584, 839780419, 282974284, 395914482, 444904435, 72135471, 638914820, 66769500, 771127074, 985925487, 262319669, 262341272, 625870173, 768022760, 859816005, 914661783, 430819711, 272774365, 530924681)


class _ConvolutionMod1(ConvolutionMod):
    _mod = 943718401
    _rank2 = 22
    _root = 7
    _imag = 30720
    _iimag = 943687681
    _rate2 = (30720, 531145428, 579552750, 341274881, 413422744, 267973095, 868515140, 683174150, 563998511, 57476836, 364347547, 617349545, 552773608, 669433986, 664244695, 331636124, 134138688, 258224669, 372790325, 183461426, 281105696)
    _irate2 = (943687681, 840113271, 779281113, 200828821, 768609966, 610479896, 122004786, 254823485, 153081227, 868471187, 927847274, 360815246, 890644352, 336083225, 526085830, 892831155, 189796213, 210621636, 677915858, 836272781, 488822660)
    _rate3 = (840113271, 612845135, 196627611, 728173423, 77866477, 922186129, 700086562, 308133961, 934992050, 256407980, 13035904, 880048567, 444373729, 517763978, 421590485, 465956594, 708671275, 95987865, 48715948, 543611970)
    _irate3 = (531145428, 732605208, 569524618, 136237500, 573377953, 462462852, 910395496, 837217144, 428050031, 602326524, 671981026, 633106753, 746353341, 764637926, 458525064, 696336419, 780417737, 402515508, 546198103, 758799913)


class _ConvolutionMod2(ConvolutionMod):
    _mod = 918552577
    _rank2 = 22
    _root = 5
    _imag = 109585714
    _iimag = 808966863
    _rate2 = (109585714, 495845309, 277035987, 288518669, 507595846, 269036312, 746017139, 213526687, 431178988, 483769052, 612425765, 54024469, 750333289, 84012807, 134157507, 43834559, 581071819, 839889356, 69313940, 766106220, 174694484)
    _irate2 = (808966863, 328441654, 665310863, 28647852, 771705471, 294621512, 689248837, 141866308, 460257477, 762107064, 493717808, 55387233, 617637154, 874411986, 756877493, 464918429, 288190349, 635205505, 457124114, 662233583, 635127911)
    _rate3 = (328441654, 501668940, 372305510, 14351082, 450568404, 27097147, 644756765, 822650257, 418357789, 266224134, 744953423, 883761368, 562807356, 808846395, 15920197, 825043506, 850019262, 467832019, 640394198, 716140614)
    _irate3 = (495845309, 758681881, 613791500, 73657050, 491687210, 185834819, 82052628, 603769954, 23803293, 46795228, 822719472, 398635061, 396560775, 424409110, 871107154, 23426457, 384260597, 19564573, 314170945, 536947424)


class _ConvolutionMod3(ConvolutionMod):
    _mod = 985661441
    _rank2 = 22
    _root = 3
    _imag = 787252466
    _iimag = 198408975
    _rate2 = (787252466, 911296116, 239809280, 927176693, 414885346, 572452974, 646518941, 341831141, 807184077, 545666936, 934943586, 125391471, 19120990, 943004163, 75113924, 191745559, 224896516, 544972411, 452343381, 747827792, 260357423)
    _irate2 = (198408975, 347485208, 354499514, 971597575, 911596184, 204219699, 341924872, 382643016, 649959398, 948752296, 759541610, 646013041, 819248392, 90092732, 661600015, 104651474, 127320746, 657437541, 792717939, 858342966, 289526282)
    _rate3 = (347485208, 871864152, 486029718, 831587864, 358571220, 352250843, 942602674, 199623573, 807411488, 744620642, 369949444, 361373315, 809205263, 214783057, 48485127, 567287823, 403014358, 974543864, 947934590, 116786890)
    _irate3 = (911296116, 460456839, 445259240, 900127251, 189491988, 640287145, 975721816, 320670505, 98289101, 64897625, 365802333, 206410903, 805450301, 333795439, 549996505, 527697008, 56145015, 791290883, 597468121, 894096203)


class _ConvolutionMod4(ConvolutionMod):
    _mod = 935329793
    _rank2 = 22
    _root = 3
    _imag = 148466132
    _iimag = 786863661
    _rate2 = (148466132, 935180463, 626826959, 412805007, 132705663, 270674439, 783228934, 421278482, 32497708, 892199196, 315281398, 115921717, 304624838, 412729842, 59358337, 806045073, 463542814, 185136303, 647878495, 811180905, 461232800)
    _irate2 = (786863661, 609921712, 7626888, 738638049, 60364222, 684575015, 663390138, 523216746, 309452144, 743733314, 473197445, 490602120, 408918601, 808415771, 48726753, 749598490, 885979654, 708396415, 142465436, 884259357, 656641905)
    _rate3 = (609921712, 148846078, 340825105, 900946124, 744953518, 924186215, 215110047, 60095084, 408810557, 231374160, 67362893, 392501530, 303773608, 132792073, 778489215, 380319182, 580714299, 225583196, 206941165, 782732230)
    _irate3 = (935180463, 5423202, 14590188, 378750245, 679444348, 188289840, 599270333, 870265156, 823177955, 259687475, 236958306, 923383338, 137065514, 198596970, 706954414, 626548632, 446570734, 367254959, 638104291, 119883888)


class ConvolutionLargeIntegers:
    """
    Convolution for large integers via multi-modulus CRT reconstruction.

    The method computes the convolution under several NTT-friendly moduli and
    reconstructs the exact integer result by the Chinese Remainder Theorem.

    Space Complexity:
        ``O(k * n)`` for the temporary transformed arrays.

    Examples:
        >>> ConvolutionLargeIntegers.convolution([1, 2], [3, 4])
        [3, 10, 8]
    """
    _mods = (998244353, 943718401, 918552577, 985661441, 935329793)
    _convolution_classes = (_ConvolutionMod0, _ConvolutionMod1, _ConvolutionMod2, _ConvolutionMod3, _ConvolutionMod4)

    @classmethod
    def middle_product(cls, left: list[int], right: list[int]) -> list[int]:
        """Return exact signed sliding dot products for m <= n.

        Use direct sums if the available CRT range or transform length is insufficient.

        Time Complexity:
            O(n log(n+1)) with NTT, O(n + m(n-m+1)) otherwise.

        Space Complexity:
            O(n + 1)

        Examples:
            >>> ConvolutionLargeIntegers.middle_product([-1, 2, 3], [4, -5])
            [-14, -7]
        """
        n, m = len(left), len(right)
        if m > n:
            raise ValueError('middle_product requires len(left) >= len(right)')
        if not m:
            return [0] * (n + 1)
        k = cls._determine_num_mods(left, right)
        transforms = cls._convolution_classes[:k]
        if not k or any(n + m - 1 > ((p-1) & -(p-1)) for p in cls._mods[:k]):
            return [sum(left[i+j] * x for j, x in enumerate(right)) for i in range(n-m+1)]
        result = [0] * (n - m + 1)
        modulus = 1
        for transform in transforms:
            p = transform.get_mod()
            residues = transform.middle_product([x % p for x in left], [y % p for y in right])
            if modulus == 1:
                result = residues
            else:
                inv = pow(modulus, -1, p)
                for i, r in enumerate(residues):
                    result[i] += modulus * ((r - result[i]) * inv % p)
            modulus *= p
        half = modulus // 2
        return [x if x <= half else x - modulus for x in result]

    @classmethod
    def _determine_num_mods(cls, a: list[int], b: list[int]) -> int:
        """Return the number of moduli for safe reconstruction, or 0 for fallback."""
        n, m = len(a), len(b)
        max_val_a = max(abs(x) for x in a) if a else 0
        max_val_b = max(abs(x) for x in b) if b else 0
        max_result = max_val_a * max_val_b * min(n, m)

        prod = 1
        for i in range(len(cls._mods)):
            prod *= cls._mods[i]
            if prod > 2 * max_result:
                return i + 1

        return 0

    @classmethod
    def convolution(cls, a: list[int], b: list[int], mod: int = 0) -> list[int]:
        """
        Return the exact or modular convolution of two integer arrays.

        Args:
            a: Left coefficient array.
            b: Right coefficient array.
            mod: Optional modulus for the final result. ``0`` means exact
                reconstruction.

        Returns:
            The convolution of ``a`` and ``b``, or [] if either input is empty.

        Raises:
            ValueError: If mod is negative, or the result exceeds the NTT
                capacity of a modulus needed for CRT reconstruction.

        Time Complexity:
            ``O(k * (n + m) log (n + m))`` where ``k`` is the number of
            moduli used for the reconstruction. If the coefficient bound
            exceeds the available CRT range, exact O(nm) multiplication is used.
        """
        if mod < 0:
            raise ValueError('mod must be nonnegative')
        n, m = len(a), len(b)
        if not n or not m:
            return []

        num_mods = cls._determine_num_mods(a, b)
        if num_mods == 0:
            # The available CRT moduli cannot uniquely recover these coefficients.
            result = [0] * (n + m - 1)
            for i, x in enumerate(a):
                for j, y in enumerate(b):
                    result[i + j] += x * y
            return [x % mod for x in result] if mod else result

        results: list[list[int]] = []
        for i in range(num_mods):
            conv_class = cls._convolution_classes[i]
            a_mod = [x % conv_class.get_mod() for x in a]
            b_mod = [x % conv_class.get_mod() for x in b]
            result = conv_class.convolution(a_mod, b_mod)
            results.append(result)

        final_result: list[int] = []
        for i in range(n + m - 1):
            remainders: list[int] = []
            moduli: list[int] = []
            for j in range(num_mods):
                remainders.append(results[j][i])
                moduli.append(cls._mods[j])

            value, modulus_product = chinese_remainder_theorem(remainders, moduli)
            if value > modulus_product // 2:
                value -= modulus_product
            if mod > 0:
                value %= mod
            final_result.append(value)

        return final_result

    @classmethod
    def autoconvolution(cls, a: list[int], mod: int = 0) -> list[int]:
        """
        Return the exact or modular self-convolution of ``a``.

        Args:
            a: Signed integer coefficients to convolve with themselves.
            mod: Positive output modulus, or 0 for exact integer coefficients.

        Returns:
            Coefficients of a * a, with length 2 * len(a) - 1, or [] for empty a.

        Raises:
            ValueError: If mod is negative, or the result exceeds the NTT
                capacity of a modulus needed for CRT reconstruction.

        Time Complexity:
            ``O(k * n log n)`` where ``k`` is the number of moduli used for
            the reconstruction. If the coefficient bound exceeds the available
            CRT range, exact O(n**2) multiplication is used.
        """
        if mod < 0:
            raise ValueError('mod must be nonnegative')
        n = len(a)
        if n == 0:
            return []

        num_mods = cls._determine_num_mods(a, a)
        if num_mods == 0:
            return cls.convolution(a, a, mod)

        results: list[list[int]] = []
        for i in range(num_mods):
            conv_class = cls._convolution_classes[i]
            a_mod = [x % conv_class.get_mod() for x in a]
            result = conv_class.autoconvolution(a_mod)
            results.append(result)

        final_result: list[int] = []
        for i in range(n + n - 1):
            remainders: list[int] = []
            moduli: list[int] = []
            for j in range(num_mods):
                remainders.append(results[j][i])
                moduli.append(cls._mods[j])

            value, modulus_product = chinese_remainder_theorem(remainders, moduli)
            if value > modulus_product // 2:
                value -= modulus_product
            if mod > 0:
                value %= mod
            final_result.append(value)

        return final_result


class Convolution64bit:
    """
    Convolution modulo ``2**64`` using Garner-style reconstruction.

    The class reuses the same NTT transforms as
    :class:`ConvolutionLargeIntegers` and reconstructs the answer with
    fixed-width arithmetic.

    Space Complexity:
        ``O(n)``.

    This is intended for exact 64-bit wraparound semantics rather than modular
    arithmetic over an arbitrary prime.

    Examples:
        >>> Convolution64bit.convolution([1, 2], [3, 4])
        [3, 10, 8]
    """
    _mods = (998244353, 943718401, 918552577, 985661441, 935329793)
    _convolution_classes = (_ConvolutionMod0, _ConvolutionMod1, _ConvolutionMod2, _ConvolutionMod3, _ConvolutionMod4)

    # At this length each coefficient sums at most 2**21 unsigned 64-bit products.
    # Their maximum sum is strictly below the product of the five moduli.
    _max_length = 1 << 22

    # Precomputed constants for CRT reconstruction mod 2^64
    # inv[i] = inverse of previous product mod mods[i+1]
    _invs = (145187429, 846035689, 564674830, 165213044)

    # Precomputed products for efficient reconstruction
    # _prod01 = _mods[0] * _mods[1]
    # _prod012 = _mods[0] * _mods[1] * _mods[2]
    # etc.
    _prod01 = 942061564620439553
    _prod012 = 865333077874756778280878081
    _prod0123 = 852925448482997983604847792063774721

    @classmethod
    def convolution(cls, a: list[int], b: list[int]) -> list[int]:
        """
        Return the convolution of ``a`` and ``b`` modulo ``2**64``.

        Args:
            a: Left integer coefficients; each is reduced modulo 2**64.
            b: Right integer coefficients; each is reduced modulo 2**64.

        Returns:
            The product coefficients in [0, 2**64), or [] if either input is
            empty. Neither input is modified.

        Raises:
            ValueError: If the nonempty result length exceeds 2**22, the
                capacity of the smallest transform used for reconstruction.

        Time Complexity:
            ``O((n + m) log (n + m))``
        """
        n, m = len(a), len(b)
        if not n or not m:
            return []

        if n + m - 1 > cls._max_length:
            raise ValueError('result length exceeds the transform capacity')
        mask = (1 << 64) - 1
        a = [x & mask for x in a]
        b = [x & mask for x in b]

        # Perform convolution with each modulus
        results: list[list[int]] = []
        for i in range(5):
            conv_class = cls._convolution_classes[i]
            a_mod = [x % conv_class.get_mod() for x in a]
            b_mod = [x % conv_class.get_mod() for x in b]
            result = conv_class.convolution(a_mod, b_mod)
            results.append(result)

        # Reconstruct using optimized CRT for mod 2^64
        final_result: list[int] = []
        for i in range(n + m - 1):
            # Garner's algorithm optimized for mod 2^64
            v0 = results[0][i]
            v1 = (results[1][i] - v0) * cls._invs[0] % cls._mods[1]
            v2 = ((results[2][i] - v0 - v1 * cls._mods[0]) % cls._mods[2]) * cls._invs[1] % cls._mods[2]
            v3 = ((results[3][i] - v0 - v1 * cls._mods[0] - v2 * cls._prod01) % cls._mods[3]) * cls._invs[2] % cls._mods[3]
            v4 = ((results[4][i] - v0 - v1 * cls._mods[0] - v2 * cls._prod01 - v3 * cls._prod012) % cls._mods[4]) * cls._invs[3] % cls._mods[4]

            # Reconstruct the value mod 2^64 using bit operations
            # Since we're working mod 2^64, all operations are automatically mod 2^64 in Python with & ((1<<64)-1)
            value = v0
            value += v1 * cls._mods[0]
            value += v2 * cls._prod01
            value += v3 * cls._prod012
            value += v4 * cls._prod0123

            # Ensure result is in [0, 2^64)
            value &= (1 << 64) - 1
            final_result.append(value)

        return final_result

    @classmethod
    def autoconvolution(cls, a: list[int]) -> list[int]:
        """
        Return the self-convolution of ``a`` modulo ``2**64``.

        Args:
            a: Integer coefficients, reduced modulo 2**64 before convolution.

        Returns:
            Coefficients of a * a, with length 2 * len(a) - 1, or [] for empty a.

        Raises:
            ValueError: If the nonempty result length exceeds 2**22.

        Time Complexity:
            ``O(n log n)``

        Space Complexity:
            ``O(n)``
        """
        n = len(a)
        if n == 0:
            return []

        if 2 * n - 1 > cls._max_length:
            raise ValueError('result length exceeds the transform capacity')
        a = [x & ((1 << 64) - 1) for x in a]

        # Perform auto-convolution with each modulus
        results: list[list[int]] = []
        for i in range(5):
            conv_class = cls._convolution_classes[i]
            a_mod = [x % conv_class.get_mod() for x in a]
            result = conv_class.autoconvolution(a_mod)
            results.append(result)

        # Reconstruct using optimized CRT for mod 2^64
        final_result: list[int] = []
        for i in range(n + n - 1):
            v0 = results[0][i]
            v1 = (results[1][i] - v0) * cls._invs[0] % cls._mods[1]
            v2 = ((results[2][i] - v0 - v1 * cls._mods[0]) % cls._mods[2]) * cls._invs[1] % cls._mods[2]
            v3 = ((results[3][i] - v0 - v1 * cls._mods[0] - v2 * cls._prod01) % cls._mods[3]) * cls._invs[2] % cls._mods[3]
            v4 = ((results[4][i] - v0 - v1 * cls._mods[0] - v2 * cls._prod01 - v3 * cls._prod012) % cls._mods[4]) * cls._invs[3] % cls._mods[4]

            # Reconstruct the value mod 2^64 using bit operations
            value = v0
            value += v1 * cls._mods[0]
            value += v2 * cls._prod01
            value += v3 * cls._prod012
            value += v4 * cls._prod0123

            # Ensure result is in [0, 2^64)
            value &= (1 << 64) - 1
            final_result.append(value)

        return final_result


class AdditiveFFT(BinaryField64Ops):
    """Reusable additive FFT for a power-of-two number of evaluation points.

    The size must be positive and at most the field size. The public API
    uses ordinary low-to-high coefficients. Use points for the exact order.
    BinaryField64 uses a Cantor basis. Other fields use polynomial basis bits.

    Space Complexity:
        O(n) field elements for n evaluation points.

    Examples:
        >>> from cplib.mathematics import BinaryField8
        >>> plan = AdditiveFFT(4, field=BinaryField8)
        >>> plan.forward([7, 11])
        [7, 12, 17, 26]
        >>> plan.inverse([7, 12, 17, 26])
        [7, 11, 0, 0]
    """

    def __init__(self, n: int, *, field: BinaryField = BinaryField64) -> None:
        n = index(n)
        if n < 1 or n & (n-1) or n > field.mask+1:
            raise ValueError('expected a power of two in [1, field size]')
        self.n = n
        self.field = field
        self._lg = n.bit_length()-1
        self._fast = field is BinaryField64 or isinstance(field, BinaryField64)
        self._steps: list[tuple[int, int]] = []
        self._weights: list[int] = []
        self._levels: list[tuple[list[tuple[int, int]], list[int], int, int]] = []
        if self._fast:
            self._prepare_products()
            self._steps = self._basis_steps(self._lg)
            self._weights = self._twiddles(n)
        else:
            self._prepare_levels()

    @property
    def points(self) -> list[int]:
        """Return the distinct evaluation points in transform order.

        Time Complexity:
            O(n)
        """
        if not self._fast or self.n == 1:
            return list(range(self.n))
        return [(self._weights[i >> 1] ^ (i & 1)) & self._mask for i in range(self.n)]

    def _prepare_levels(self) -> None:
        # S_i vanishes on the span of the first i bits. Store its
        # coefficients at degrees 1,2,4,... and its value on each basis bit.
        field = self.field
        mul = field.multiply
        poly = [1]
        images = [1 << i for i in range(self._lg)]
        for i in range(self._lg):
            c = images[i]
            terms = [((1 << i)-(1 << j), x) for j, x in enumerate(poly[:-1]) if x]
            weights = [0]
            for v in images[i+1:]:
                weights += [w ^ v for w in weights]
            self._levels.append((terms, weights, c, field.inv(c)))
            # S_{i+1} = S_i^2 + S_i(beta_i) S_i.
            images = [mul(x, x ^ c) for x in images]
            nxt = [0] + [field.square(x) for x in poly]
            for j, x in enumerate(poly):
                nxt[j] ^= mul(c, x)
            poly = nxt

    def _generic_transform(self, a: list[int], inverse: bool) -> None:
        mul = self.field.multiply
        for i in (range(self._lg) if inverse else range(self._lg-1, -1, -1)):
            terms, weights, c, reciprocal = self._levels[i]
            h = 1 << i
            for block, w in enumerate(weights):
                lo = block * (2*h)
                if inverse:
                    for j in range(lo, lo+h):
                        q = mul(a[j] ^ a[j+h], reciprocal)
                        a[j] ^= mul(w, q)
                        a[j+h] = q
                    for j in range(lo+h, lo+2*h):
                        for gap, coef in terms:
                            a[j-gap] ^= mul(coef, a[j])
                else:
                    # Split P=R+S_i Q by monic polynomial division, then
                    # evaluate on the two cosets where S_i equals w and w+c.
                    for j in range(lo+2*h-1, lo+h-1, -1):
                        for gap, coef in terms:
                            a[j-gap] ^= mul(coef, a[j])
                    for j in range(lo, lo+h):
                        a[j] ^= mul(w, a[j+h])
                        a[j+h] = a[j] ^ mul(c, a[j+h])

    @classmethod
    def _twiddles(cls, n: int) -> list[int]:
        # A Cantor basis satisfies beta[0] = 1, beta[j]^2 + beta[j] = beta[j-1].
        # For this modulus X^61 has trace one, so iterating z -> z^2 + z
        # 63 times gives 1. Build the chain backwards in signed form.
        cls._prepare_squares()
        beta = [0] * 64
        beta[63] = 1 << 61
        for j in range(63, 0, -1):
            beta[j-1] = cls._square(beta[j]) ^ beta[j]
        assert beta[0] == 1
        # At every level the same block number selects the same scalar:
        # t[b] is the XOR of beta[j+1] for all set bits j of b.
        t = [0] * (n // 2)
        width = 1
        while width < len(t):
            value = beta[width.bit_length()]
            for j in range(width):
                t[width+j] = value ^ t[j]
            width *= 2
        return t

    @staticmethod
    def _basis_steps(lg: int) -> list[tuple[int, int]]:
        # Let S_0(X)=X and S_{i+1}=S_i^2+S_i. Basis element j is the
        # product of S_i over the set bits i of j. For a power of two d,
        # S_d(X)=X^(2^d)+X and S_{d+i}(X)=S_i(S_d(X)).
        # Split the index bits at d, expand in powers of S_d by long
        # division, then convert the low and high index bits separately.
        steps: list[tuple[int, int]] = []

        def split(start: int, bits: int) -> None:
            if bits <= 1:
                return
            d = 1 << ((bits-1).bit_length()-1)
            for k in range(start+bits-1, start+d-1, -1):
                # The divisor has two terms, in positions 2^k and 2^(k-d).
                steps.append((1 << k, (1 << k) - (1 << (k-d))))
            split(start, d)
            split(start+d, bits-d)

        split(0, lg)
        return steps

    @staticmethod
    def _convert(a: list[int], steps: list[tuple[int, int]], inverse: bool) -> None:
        # Each XOR undoes itself. Reverse both loops for interpolation.
        for half, gap in (reversed(steps) if inverse else steps):
            for base in range(0, len(a), 2*half):
                lo, hi = base+half, base+2*half
                for p in (range(lo, hi) if inverse else range(hi-1, lo-1, -1)):
                    a[p-gap] ^= a[p]

    @classmethod
    def _transform(cls, a: list[int], t: list[int], lg: int, inverse: bool) -> None:
        # On the two halves of a block S_i takes the values w and w+1.
        # Thus (x, y) -> (x + w*y, x + w*y + y). Block zero has w = 0.
        mul = cls._mul
        for i in (range(lg) if inverse else range(lg-1, -1, -1)):
            half = 1 << i
            for j in range(half):
                a[j+half] ^= a[j]
            for base in range(2*half, len(a), 2*half):
                w = t[base >> (i+1)]
                if inverse:
                    for p in range(base, base+half):
                        y = a[p+half] ^ a[p]
                        a[p] ^= mul(w, y)
                        a[p+half] = y
                else:
                    for p in range(base, base+half):
                        x = a[p] ^ mul(w, a[p+half])
                        a[p+half] ^= x
                        a[p] = x

    def _forward(self, coefficients: Sequence[int]) -> list[int]:
        if len(coefficients) > self.n:
            raise ValueError('too many coefficients')
        if self._fast:
            a = [self._signed(x) for x in coefficients]
            a.extend([0] * (self.n-len(a)))
            self._convert(a, self._steps, False)
            self._transform(a, self._weights, self._lg, False)
        else:
            a = [x & self.field.mask for x in coefficients]
            a.extend([0] * (self.n-len(a)))
            self._generic_transform(a, False)
        return a

    def _inverse(self, a: list[int]) -> None:
        if self._fast:
            self._transform(a, self._weights, self._lg, True)
            self._convert(a, self._steps, True)
        else:
            self._generic_transform(a, True)

    def forward(self, coefficients: Sequence[int]) -> list[int]:
        """Evaluate up to n coefficients at all n points, padding with zeros.

        Time Complexity:
            O(n log n log log n) for BinaryField64, O(n log² n) otherwise.
        """
        return [x & self.field.mask for x in self._forward(coefficients)]

    def inverse(self, values: Sequence[int]) -> list[int]:
        """Interpolate exactly n values and return n coefficients.

        Time Complexity:
            Same as forward.
        """
        if len(values) != self.n:
            raise ValueError('expected one value per evaluation point')
        a = [self._signed(x) for x in values] if self._fast else [x & self.field.mask for x in values]
        self._inverse(a)
        return [x & self.field.mask for x in a]

    def convolution(self, a: Sequence[int], b: Sequence[int]) -> list[int]:
        """Multiply two coefficient sequences whose product fits in n slots.

        Time Complexity:
            Two forward transforms, n multiplications and one inverse transform.
        """
        if not a or not b:
            return []
        size = len(a)+len(b)-1
        if size > self.n:
            raise ValueError('product exceeds transform size')
        f, g = self._forward(a), self._forward(b)
        mul = self._mul if self._fast else self.field.multiply
        for i in range(self.n):
            f[i] = mul(f[i], g[i])
        self._inverse(f)
        return [f[i] & self.field.mask for i in range(size)]


class ConvolutionBinaryField64(BinaryField64Ops):
    """
    Convolution over ``F_2[x] / (x^64 + x^4 + x^3 + x + 1)``.

    Space Complexity:
        O(n + m) for convolution operands and transform buffers.

    Examples:
        >>> ConvolutionBinaryField64.convolution([1, 2], [3, 4])  # 4 XOR 6 = 2
        [3, 2, 8]
    """

    # Retain the original result length limit, independent of FFT padding.
    _max_length = 2 * 3**13

    @classmethod
    def convolution(cls, a: list[int], b: list[int]) -> list[int]:
        """
        Return the convolution of ``a`` and ``b`` over ``F_{2^64}``.

        Args:
            a: Left integer coefficients; only their low 64 bits are used.
            b: Right integer coefficients; only their low 64 bits are used.

        Returns:
            Product coefficients in [0, 2**64), or [] if either input is empty.
            Neither input is modified.

        Raises:
            ValueError: If the inputs differ and the result length exceeds 2 * 3**13.

        Time Complexity:
            O(n) for equal inputs, O(nm) for direct multiplication on small
            or very short inputs. Otherwise the additive FFT uses O(N log N)
            field multiplications and O(N log N log log N) XORs including
            basis conversion. N is the next power of two at least n+m-1.

        Space Complexity:
            O(len(a) + len(b)), in addition to the fixed field tables.
        """
        if not a or not b:
            return []
        if a is b or a == b:
            return cls.autoconvolution(a)
        size = len(a) + len(b) - 1
        if size > cls._max_length:
            raise ValueError('result length exceeds the transform capacity')
        if min(len(a), len(b)) > 8 and len(a) * len(b) > 1024:
            return AdditiveFFT(1 << (size-1).bit_length()).convolution(a, b)
        cls._prepare_products()
        f = [cls._signed(x) for x in a]
        g = [cls._signed(x) for x in b]
        mul = cls._mul
        if len(f) > len(g):
            f, g = g, f
        out = [0] * size
        for i, x in enumerate(f):
            if x:
                for j, y in enumerate(g):
                    out[i+j] ^= mul(x, y)
        return [x & cls._mask for x in out]

    @classmethod
    def autoconvolution(cls, a: list[int]) -> list[int]:
        """
        Return the self-convolution of ``a`` over ``F_{2^64}``.

        Args:
            a: Integer coefficients; only their low 64 bits are used.

        Returns:
            The product coefficients, or [] for empty a. Odd-indexed
            coefficients are zero in characteristic two.

        Time Complexity:
            O(len(a)) with eight square-table lookups per coefficient.

        Space Complexity:
            O(len(a)).
        """
        if not a:
            return []
        cls._prepare_squares()
        result = [0] * (2 * len(a) - 1)
        for i, value in enumerate(a):
            result[2 * i] = cls._square(value) & cls._mask
        return result


_X = TypeVar('_X')
_Y = TypeVar('_Y')


class CorrelationScores(list[int]):
    """Exact scores in alignment order, with the chosen method and product count.

    Space Complexity:
        O(n + 1)
    """

    status = 'PROVEN'

    def __init__(self, values: list[int], method: str, products: int = 0) -> None:
        super().__init__(values)
        self.method = method
        self.products = products

    def report(self) -> str:
        """Describe the plan for a deterministic integer score function."""
        cost = 'O(n + m(n-m+1))' if self.method == 'direct' else 'O(n + 1)'
        if self.products:
            cost = 'O(k n log(n+1)), direct fallback outside CRT limits'
        return f'{self.status} method={self.method} products={self.products} evaluation={cost}'


@overload
def cross_correlation(text: Sequence[int], pattern: Sequence[int], score: None = None) -> CorrelationScores:
    ...


@overload
def cross_correlation(text: Sequence[_X], pattern: Sequence[_Y],
                      score: Callable[[_X, _Y], int]) -> CorrelationScores:
    ...


def cross_correlation(text: Sequence[Any], pattern: Sequence[Any],
                      score: Callable[[Any, Any], int] | None = None) -> CorrelationScores:
    """Sum score(text[i+j], pattern[j]) at each full alignment of hashable symbols.

    Omit score for integer sliding dot products, even when all values differ.
    With a callback, build a table of the observed symbols when affordable.
    An empty pattern gives n+1 zeros. A longer pattern gives no scores.
    The score must be deterministic and defined on all observed symbol pairs.
    Row and column offsets need only sliding sums. Integer outer products
    of the remaining table use exact signed convolutions.

    Time Complexity:
        O((k+1)ab + n + k n log(n+1)) for alphabet sizes a,b and k products.
        Direct scoring takes O(n + m(n-m+1)), also the fallback cost per product outside CRT limits.

    Space Complexity:
        O(n + ab + 1)

    Examples:
        >>> cross_correlation([1, 2, 3], [2, 1])
        [4, 7]
        >>> cross_correlation('ababc', 'abc', lambda x, y: x != y)
        [1, 3, 0]
    """
    n, m = len(text), len(pattern)
    if m > n or not m:
        return CorrelationScores([0] * max(0, n-m+1), 'empty')

    if score is None:
        dots = ConvolutionLargeIntegers.middle_product(list(map(index, text)), list(map(index, pattern)))
        return CorrelationScores(dots, 'convolution', 1)

    def direct() -> CorrelationScores:
        return CorrelationScores([
            sum(index(score(text[i+j], y)) for j, y in enumerate(pattern))
            for i in range(n-m+1)
        ], 'direct')

    work = m * (n-m+1)
    if work <= 4 * n:
        return direct()
    xs = {x: i for i, x in enumerate(dict.fromkeys(text))}
    ys = {y: j for j, y in enumerate(dict.fromkeys(pattern))}
    cells = len(xs) * len(ys)
    if cells > min(work // 2, 1 << 18):
        return direct()
    table = [[index(score(x, y)) for y in ys] for x in xs]
    row = [r[0] for r in table]
    col = [v - row[0] for v in table[0]]
    for i, r in enumerate(table):
        table[i] = [v - row[i] - c for v, c in zip(r, col)]
    # matrix imports polynomial, which depends on this module.
    from cplib.mathematics.matrix import integer_outer_products

    factors: list[tuple[list[int], list[int]]] = []
    for factor in integer_outer_products(table):
        if (len(factors) + 1) * (cells + n * n.bit_length()) >= work:
            return direct()
        factors.append(factor)

    offsets = [row[xs[x]] for x in text]
    total = sum(offsets[:m]) + sum(col[ys[y]] for y in pattern)
    result = [total]
    for i in range(m, n):
        total += offsets[i] - offsets[i-m]
        result.append(total)
    for left, right in factors:
        dots = ConvolutionLargeIntegers.middle_product(
            [left[xs[x]] for x in text], [right[ys[y]] for y in pattern])
        for i, value in enumerate(dots):
            result[i] += value
    return CorrelationScores(result, 'convolution' if factors else 'sliding_sum', len(factors))

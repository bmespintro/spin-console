# Copyright (C) 2026 Bence Göblyös

"""
This module contains a class for interfacing with the gateware running on the Zynq FPGA.
"""

import ctypes
import os
from array import array
from collections.abc import Iterable
from enum import IntEnum, unique  # Note: IntFlag is available for bit-mapped codes
from importlib.util import find_spec
from mmap import mmap
from typing import Annotated

from pydantic import Field

from spin_console.inttypes import U32

# Find C function and set up arg and return types
spec = find_spec("spin_console._copy_words")
if spec is None:
    raise ImportError("compiled copy_words library not found")

lib = ctypes.CDLL(spec.origin)
lib.copy_words.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
lib.copy_words.restype = None


BASE = 0x4000_0000
SIZE = 0x0008_0000

type WordOffset = Annotated[int, Field(ge=0, lt=SIZE, multiple_of=4)]


@unique
class REG(IntEnum):
    """
    Byte offsets of the housekeeping registers in the stock v0.94 image.
    Will be replaced with the register map of the custom gateware once I get around to writing it.
    """

    ID = 0x000
    DNA_LO = 0x004  # device DNA, bits 31:0
    DNA_HI = 0x008  # device DNA, bits 56:32
    LED = 0x030


class FPGA:
    """Class representation of the FPGA gateware."""

    def __init__(self, path: str = "/dev/mem", debug: bool = False):
        """
        Parameters
        ----------
        path: str, default: "/dev/mem"
            Path to the memory interface. Allows for redirecting communications to a file for debugging.
            Don't override during normal operation, the FPGA is mapped to a region of /dev/mem.
        debug: bool, default: False
            Whether to enable debug mode. Causes some hardware-specific functions to return dummy values if
            the hardware is unavailable.
        """

        # Get a file descriptor for the memory map and wrap it for opening
        with os.fdopen(os.open(path, os.O_RDWR | os.O_SYNC), "r+b", buffering=0) as f:
            self._mem = mmap(f.fileno(), SIZE, offset=BASE)

        # Map _mem to uint32 words.
        self._regs = memoryview(self._mem).cast("I")

        # Save the debug state
        self._debug = debug

    def _check_addr(self, offset: int, n: int = 1) -> None:
        """
        Raise ValueError unless n words at this byte offset are aligned and mapped.

        Parameters
        ----------
        offset: int
            The offset to be checked.
        n: int, default: 1
            The number of words to check for.
        """
        if offset % 4 or offset < 0 or n < 1 or offset + 4 * n > SIZE:
            raise ValueError(
                f"no {n} aligned words at {offset:#x} in the mapped window"
            )

    def read(self, reg: WordOffset) -> U32:
        """
        Read a value from the register at the given byte offset.

        Parameters
        ----------
        reg: WordOffset
            Register address. Must be on a word boundary (divisible by 4).

        Returns
        -------
        value: U32
            Value read from the address.
        """
        self._check_addr(reg, 1)
        return self._regs[reg // 4]

    def write(self, reg: WordOffset, value: U32, readback: bool = False) -> U32:
        """
        Write a value to the register at the given byte offset.

        Parameters
        ----------
        reg: WordOffset
            Register address. Must be on a word boundary (divisible by 4).
        value: U32
            Value to write to the register.
        readback: bool, default: False
            Whether to check the write by reading back the value.

        Returns
        -------
        value: U32
            Readback value if enabled, an echo of the input if not.
        """
        self._check_addr(reg, 1)
        self._regs[reg // 4] = value
        # Return readback or input value
        return self.read(reg) if readback else value

    def read_arr(self, offset: WordOffset, n: int) -> array[U32]:
        """
        Read a number of words starting from the given offset.

        Parameters
        ----------
        offset: WordOffset
            Starting register offset in bytes.
        n: int
            Number of words to read. Must be at least 1.

        Returns
        -------
        words: array[U32]
            Results of the read, as an array of words.

        """
        self._check_addr(offset, n)
        fpga = (ctypes.c_uint32 * n).from_buffer(self._regs, offset)
        words = array("I", bytes(4 * n))
        lib.copy_words(words.buffer_info()[0], ctypes.addressof(fpga), n)
        return words

    def write_arr(
        self, offset: WordOffset, words: Iterable[U32], readback: bool = False
    ) -> array[U32]:
        """
        Write an array of words starting from the given offset.

        Parameters
        ----------
        offset: WordOffset
            Starting register offset in bytes.
        words: Iterable[U32]
            List of uint32 words to write.
            Should ideally be array[U32], but will convert any iterable.
        readback: bool, default: False
            Wheter to read back values after writing them.

        Returns
        -------
        words: array[U32]
            Results of the readback if enabled, an echo of `words` otherwise.
        """
        data = array("I", words)
        n = len(data)
        self._check_addr(offset, n)
        fpga = (ctypes.c_uint32 * n).from_buffer(self._regs, offset)
        lib.copy_words(ctypes.addressof(fpga), data.buffer_info()[0], n)
        # Return readback or input value
        return self.read_arr(offset, n) if readback else data

    def get_dna(self) -> int:
        """
        Returns
        -------
        dna: int
            Device DNA as an int.
        """

        lo = self.read(REG.DNA_LO)
        hi = self.read(REG.DNA_HI) & 0x1FFFFFF
        dna = (hi << 32) + lo
        return dna

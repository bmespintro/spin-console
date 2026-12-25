# Copyright (C) 2026 Bence Göblyös

"""
This module contains a class for interfacing with the gateware running on the Zynq FPGA.
"""

import os
import ctypes
from mmap import mmap
from array import array
from importlib.util import find_spec
from enum import IntEnum, IntFlag, unique

# Find C function and set up arg and return types
lib = ctypes.CDLL(find_spec("spin_console._copy_words").origin)
lib.copy_words.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
lib.copy_words.restype = None

BASE = 0x4000_0000
SIZE = 0x0008_0000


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
    """
    Class representation of the FPGA gateware. Handles all CPU-FPGA communications.
    """

    def __init__(self, path="/dev/mem"):
        """
        Parameters
        ----------
        path: str, default: "/dev/mem"
            Path to the memory interface. Allows for redirecting communications to a file for debugging.
            Don't override during normal operation, the FPGA is mapped to a region of /dev/mem.
        """

        # Get a file descriptor for the memory map and wrap it for opening
        with os.fdopen(os.open(path, os.O_RDWR | os.O_SYNC), "r+b", buffering=0) as f:
            self._mem = mmap(f.fileno(), SIZE, offset=BASE)

        # Map _mem to uint32 words.
        self._regs = memoryview(self._mem).cast("I")

    def _read(self, reg):
        """Read a value from the register at the given byte offset."""
        return self._regs[reg // 4]

    def _write(self, reg, value, readback=False):
        """Write a value to the register at the given byte offset."""
        self._regs[reg // 4] = value
        # Return readback or input value
        return self._read(reg) if readback else value

    def _read_arr(self, offset, n):
        """
        Read a number of words starting from the given offset.

        Parameters
        ----------
        offset: int
            Starting register offset in bytes.
        n: int
            Number of words to read

        Returns
        -------
        words: array[uint32]
            Results of the read, as an array of words.

        """

        fpga = (ctypes.c_uint32 * n).from_buffer(self._regs, offset)
        words = array("I", bytes(4 * n))
        lib.copy_words(words.buffer_info()[0], ctypes.addressof(fpga), n)
        return words

    def _write_arr(self, offset, words, readback=False):
        """
        Write an array of words starting from the given offset.

        Parameters
        ----------
        offset: int
            Starting register offset in bytes.
        words: array-like
            List of uint32 words to write. Should be array[uint32], but will convert lists too.
        readback: bool, default: False
            Wheter to read back values after writing them.

        Returns
        -------
        words: array[uint32]
            Results of the readback if enabled, an echo of `words` otherwise.
        """

        words = array("I", words)
        fpga = (ctypes.c_uint32 * len(words)).from_buffer(self._regs, offset)
        lib.copy_words(ctypes.addressof(fpga), words.buffer_info()[0], len(words))
        # Return readback or input value
        return self._read_arr(offset, len(words)) if readback else words

    def get_dna(self):
        """
        Returns
        -------
        dna: int
            Device DNA as an int.
        """

        lo = self._read(REG.DNA_LO)
        hi = self._read(REG.DNA_HI) & 0x1FFFFFF
        dna = (hi << 32) + lo
        return dna

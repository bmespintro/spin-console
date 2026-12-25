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
        return self._regs[reg // 4]

    def _write(self, reg, value):
        self._regs[reg // 4] = value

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

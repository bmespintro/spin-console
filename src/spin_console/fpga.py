# Copyright (C) 2026 Bence Göblyös

"""
This module contains a class for interfacing with the gateware running on the Zynq FPGA.
"""

import os
import ctypes
from mmap import mmap
from array import array
from importlib.util import find_spec

# Find C function and set up arg and return types
lib = ctypes.CDLL(find_spec("spin_console._copy_words").origin)
lib.copy_words.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
lib.copy_words.restype = None

BASE = 0x4000_0000
SIZE = 0x80000

REG_DNA_LO = 0x0004
REG_DNA_HI = 0x0008


class FPGA:
    """
    Class representation of the FPGA gateware. Handles all CPU-FPGA communications.
    """

    def __init__(self, path="/dev/mem"):
        """
        Parameters
        ----------
        path: int, default: "/dev/mem"
            Path to the memory interface. Allows for redirecting communications to a file for debugging.
            Don't override during normal operation, the FPGA is mapped to a region of /dev/mem.
        """

        # Get a file descriptor for the memory map and wrap it for opening
        with os.fdopen(os.open(path, os.O_RDWR | os.O_SYNC), "r+b", buffering=0) as f:
            self._mem = mmap(f.fileno(), SIZE, offset=BASE)

        print(f"Type of mem: {type(self._mem)}")

        # Map _mem to uint32 words.
        self._regs = memoryview(self._mem).cast("I")
        print(f"Type of regs: {type(self._regs)}")

    def get_dna(self):
        """
        Returns
        -------
        dna: int
            Device DNA as an int.
        """

        lo = self._regs[REG_DNA_LO // 4]
        hi = self._regs[REG_DNA_HI // 4] & 0x1FFFFFF
        dna = (hi << 32) + lo
        return dna

# Copyright (C) 2026 Bence Göblyös

"""Functions for interfacing with the SoC. Primarily used for preparing the FPGA."""

from pathlib import Path

# The EEPROM is exposed /sys. It contains the SoC name, among others.
EEPROM = Path("/sys/bus/i2c/devices/0-0050/eeprom")

# Bitstream directory, a placeholder for now
BITSTREAM_DIR = Path("/opt/spin-console/bitstreams")

# Bitstream for each supported board, by the model name in the board's EEPROM
BITSTREAMS = {
    # STEMlab 125-14
    "stem_125-14_v1.1": "z7010.bin",
    # STEMlab 125-14 PRO Z7020 Gen 2
    "stem_125-14_z7020_pro_v2.0": "z7020.bin",
}

# FPGA state readout
STATE = Path("/sys/class/fpga_manager/fpga0/state")


def read_board(path: Path = EEPROM) -> str:
    """
    Return the board's model name, in lower case.

    Parameters
    ----------
    path: Path, default: "/sys/bus/i2c/devices/0-0050/eeprom"
      Path at which the EEPROM is exposed.

    Returns
    -------
    model: str
      Model string for the board.
    """
    # The EEPROM holds NAME=value entries, separated by zero bytes, after a checksum
    with path.open("rb") as f:
        f.seek(0x1804)
        entries = f.read(0x400).split(b"\0")
    for entry in entries:
        name, _, value = entry.partition(b"=")
        if name == b"hw_rev":
            return value.decode().lower()
    raise RuntimeError(f"no board model in {path}")


def find_bitstream() -> str:
    """
    Return the path of the bitstream for the board we are running on.

    Returns
    -------
    fname: str
        Filename of the appropriate bistream.
    """
    board = read_board()
    if board not in BITSTREAMS:
        raise RuntimeError(f"no bitstream for this board: {board}")
    return BITSTREAMS[board]


def fpga_state(statefile: Path = STATE) -> str:
    """
    Read out the FPGA state.

    Parameters
    ----------
    statefile: Path, default: "/sys/class/fpga_manager/fpga0/state"
      Sys interface which exposes the FPGA state.

    Returns
    -------
    state: str
        The current state of the FPGA.
    """
    return statefile.read_text().strip()


def download_bitstreams(
    url: str,
    dir: Path = BITSTREAM_DIR,
    fname=None,
    update: bool = False,
    force: bool = False,
):
    # TODO: implement

    # Check if the bitstreams exist already (skip if force or update)
    # Idea: check all or just selected?

    # Check GitHub realeases
    # Check is an update is needed

    # Retrieve files (all if fname is None, only the selected one otherwise)
    # check hashes

    # Install files into BITSREAM_DIR

    return None


def prepare_bitsream(
    custom_path: (Path | None) = None,
    custom_dir: (Path | None) = None,
    dl_update=False,
    dl_force=False,
    dl_all=False,
):
    return 0

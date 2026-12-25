from typing import Annotated

from fastapi import APIRouter, Body, HTTPException, Query, Request, Path
from pydantic import BeforeValidator, Field


def parse_int(value):
    """Accept "0x1F", "0b101" and "31" as well as plain numbers."""
    return int(value, 0) if isinstance(value, str) else value


# The schema type tells /docs that text such as 0x1F is allowed too
HexInt = Annotated[int, BeforeValidator(parse_int, json_schema_input_type=int | str)]

# Check offsets for correcntess
Offset = Annotated[HexInt, Query(ge=0, multiple_of=4, description="In bytes")]
PathOffset = Annotated[HexInt, Path(ge=0, multiple_of=4, description="In bytes")]

# Enforce word data range
Word = Annotated[HexInt, Field(ge=0, lt=2**32)]
QueryWord = Annotated[HexInt, Query(ge=0, lt=2**32)]

# Alternative API router, added if the debug flag is set.
router = APIRouter(prefix="/debug", tags=["debug"])


@router.get("/registers")
def read_registers(
    request: Request,
    offset: Offset,
    count: Annotated[int, Query(ge=1)] = 1,
):
    """Read `count` 32-bit words, starting at a byte offset."""
    try:
        words = request.app.state.fpga._read_arr(offset, count)
    except ValueError as err:  # the block runs past the mapped window
        raise HTTPException(422, str(err)) from err
    return {"offset": f"{offset:#x}", "words": [f"{word:#010x}" for word in words]}


@router.put("/registers")
def write_memory(
    request: Request,
    offset: Offset,
    words: Annotated[list[Word], Body(embed=True, min_length=1)],
):
    """Write 32-bit words, starting at a byte offset."""
    try:
        request.app.state.fpga._write_arr(offset, words)
    except ValueError as err:
        raise HTTPException(422, str(err)) from err
    return {"offset": f"{offset:#x}", "count": len(words)}


@router.get("/mem/{offset}")
def read_word(request: Request, offset: PathOffset):
    """Read one 32-bit word at a byte offset."""
    try:
        word = request.app.state.fpga.download(offset, 1)[0]
    except ValueError as err:  # outside the mapped window
        raise HTTPException(422, str(err)) from err
    return {"offset": f"{offset:#x}", "value": f"{word:#010x}"}


@router.put("/mem/{offset}")
def write_word(
    request: Request,
    offset: PathOffset,
    value: QueryWord,
):
    """Write one 32-bit word at a byte offset."""
    try:
        request.app.state.fpga.upload(offset, [value])
    except ValueError as err:
        raise HTTPException(422, str(err)) from err
    return {"offset": f"{offset:#x}", "value": f"{value:#010x}"}

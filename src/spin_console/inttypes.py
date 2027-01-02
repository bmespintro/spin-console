# Copyright (C) 2027 Bence Göblyös

"""
This module contains common type definitions for integers of various sizes.
"""

from typing import Annotated

from pydantic import BeforeValidator, Field

#: Unsigned 16-bit integer
type U16 = Annotated[int, Field(ge=0, lt=(1 << 16))]
#: Signed 16-bit integer
type S16 = Annotated[int, Field(ge=-(1 << 15), lt=(1 << 15))]

#: Unsigned 32-bit integer representing a memory word
type U32 = Annotated[int, Field(ge=0, lt=(1 << 32))]

#: Unsigned 64-bit integer
type U64 = Annotated[int, Field(ge=0, lt=(1 << 64))]

#: Unsigned 128-bit integer
type U128 = Annotated[int, Field(ge=0, lt=(1 << 128))]


def parse_int(value):
    """Accept "0x1F", "0b101" and "31" as well as plain numbers."""
    return int(value, 0) if isinstance(value, str) else value


#: Generic parser for hex (0x) and binary (0b) numbers.
Hex = BeforeValidator(parse_int, json_schema_input_type=str | int)

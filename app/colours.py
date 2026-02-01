"""
Define colour parameters.

* If a number exceeds 8, their colour loops back, i.e. 9 -> COL_1
"""
from typing import *
from enum import Enum

NUM_COLOURS: Final[int] = 8


def hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    return int(hex_str[1:3], 16), int(hex_str[3:5], 16), int(hex_str[5:], 16)


class Colour(Enum):
    BACKGROUND = 0
    GRID_LINE = 1
    UNCOVERED = 2
    COVERED = 3
    COL_1 = 4
    COL_2 = 5
    COL_3 = 6
    COL_4 = 7
    COL_5 = 8
    COL_6 = 9
    COL_7 = 10
    COL_8 = 11
    FLAG_1 = 12
    FLAG_2 = 13
    FLAG_3 = 14
    FLAG_4 = 15
    FLAG_5 = 16
    FLAG_6 = 17
    FLAG_7 = 18
    FLAG_8 = 19


COLOURS: Final[Dict[Colour, Tuple[int, int, int]]] = {
    Colour.BACKGROUND: (255, 255, 255),
    Colour.GRID_LINE: hex_to_rgb("#523d37"),
    Colour.COVERED: hex_to_rgb("#ffe4dc"),
    Colour.UNCOVERED: hex_to_rgb("#e3c9c1"),
    Colour.COL_1: hex_to_rgb("#008bd2"),
    Colour.COL_2: hex_to_rgb("#6e8f00"),
    Colour.COL_3: hex_to_rgb("#dc5935"),
    Colour.COL_4: hex_to_rgb("#ad65d2"),
    Colour.COL_5: hex_to_rgb("#d85485"),
    Colour.COL_6: hex_to_rgb("#d85d13"),
    Colour.COL_7: hex_to_rgb("#523d37"),
    Colour.COL_8: hex_to_rgb("#614c45"),
    Colour.FLAG_1: hex_to_rgb("#523d37"),
    Colour.FLAG_2: hex_to_rgb("#523d37"),
    Colour.FLAG_3: hex_to_rgb("#523d37"),
    Colour.FLAG_4: hex_to_rgb("#523d37"),
    Colour.FLAG_5: hex_to_rgb("#523d37"),
    Colour.FLAG_6: hex_to_rgb("#523d37"),
    Colour.FLAG_7: hex_to_rgb("#523d37"),
    Colour.FLAG_8: hex_to_rgb("#523d37")
}

NUMBERED_COLOURS: Final[Tuple[Colour, ...]] = (
    Colour.COL_1,
    Colour.COL_2,
    Colour.COL_3,
    Colour.COL_4,
    Colour.COL_5,
    Colour.COL_6,
    Colour.COL_7,
    Colour.COL_8
)

FLAG_COLOURS: Final[Tuple[Colour, ...]] = (
    Colour.FLAG_1,
    Colour.FLAG_2,
    Colour.FLAG_3,
    Colour.FLAG_4,
    Colour.FLAG_5,
    Colour.FLAG_6,
    Colour.FLAG_7,
    Colour.FLAG_8
)

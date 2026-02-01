"""
An infinite minesweeper grid.

Potential optimisations:
- Redundancy in storing generated cells, as cells contained in other attributes
have obviously been generated.
- The string save/load format is very space inefficient.
"""
from __future__ import annotations
from typing import *

_T = TypeVar('_T')
type Vec2[_T] = Tuple[_T, _T]

DIRECTIONS: Final[List[Vec2]] = [
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1),
    (-1, -1),
    (1, -1),
    (-1, 1),
    (1, 1),
]


class Grid:
    """
    An infinite minesweeper grid.
    """

    def __init__(self) -> None:
        """
        Initialise the grid.
        """
        # Set of coordinates which have already been generated.
        self.generated: Set[Vec2[int]] = set()
        # A dictionary of cells containing one or more mines corresponding
        # to the number of mines at that coordinate.
        self.mines: Dict[Vec2[int], int] = {}
        # A dictionary of cells containing one or more life points corresponding
        # to the number of life points.
        self.life_points: Dict[Vec2[int], int] = {}
        # A set of cells which have already been uncovered.
        self.uncovered: Set[Vec2[int]] = set()

    def is_generated(
            self,
            coord: Vec2[int]
    ) -> bool:
        """
        Check whether a cell has been generated.

        :param coord: The coordinate of the cell.

        :return: Whether the cell has been generated.
        """
        return coord in self.generated

    def get_number(
            self,
            coord: Vec2[int]
    ) -> int:
        """
        Get the number of mines orthogonally and diagonally adjacent to the
        given coordinate.

        :param coord: The coordinate.

        :return: The number of adjacent mines.
        """
        count = 0
        for x_off, y_off in DIRECTIONS:
            new_coord = (
                coord[0] + x_off,
                coord[1] + y_off
            )
            assert self.is_generated(new_coord)
            if new_coord in self.mines:
                count += self.mines[new_coord]
        return count

    def is_uncovered(
            self,
            coord: Vec2[int]
    ) -> bool:
        """
        Check whether a coordinate has been uncovered.

        :param coord: The coordinate.

        :return: Whether the coordinate has been uncovered.
        """
        return coord in self.uncovered

    def mine_count(
            self,
            coord: Vec2[int]
    ) -> int:
        """
        Check how many mines there are at the given coordinate

        :param coord: The coordinate.

        :return: The number of mines.
        """
        if coord in self.mines:
            return self.mines[coord]
        else:
            return 0

    def life_point_count(
            self,
            coord: Vec2[int]
    ) -> int:
        """
        Check how many life points there are at the given coordinate.

        :param coord: The coordinate.

        :return: The number of life points.
        """
        assert coord in self.life_points
        return self.life_points[coord]

    def set_generated(
            self,
            coord: Vec2[int]
    ) -> None:
        """
        Set that a cell has been generated.

        :param coord: The coordinate.
        """
        self.generated.add(coord)

    def set_uncovered(
            self,
            coord: Vec2[int]
    ) -> None:
        """
        Uncover a coordinate.

        :param coord: The coordinate.
        """
        self.uncovered.add(coord)

    def set_mine(
            self,
            coord: Vec2[int],
            num_mines: int
    ) -> None:
        """
        Place a mine on a coordinate.

        :param coord: The coordinate.
        :param num_mines: The number of mines at that coordinate.
        """
        assert num_mines >= 0
        self.mines[coord] = num_mines
        if num_mines == 0 and coord in self.mines:
            del self.mines[coord]

    def set_life_point(
            self,
            coord: Vec2[int],
            num_points: int
    ) -> None:
        """
        Place a life point on a coordinate.

        :param coord: The coordinate.
        :param num_points: The number of life points at that coordinate.
        """
        assert num_points >= 0
        self.life_points[coord] = num_points
        if num_points == 0 and coord in self.life_points:
            del self.life_points[coord]

    def save(
            self
    ) -> str:
        """
        Save the grid to a `str` object.

        :return: A string representation of the grid.
        """
        res = []

        # Save generated cells.
        for coord in self.generated:
            res.append(f"GENERATED {coord[0]} {coord[1]}")
        # Save mine-containing cells.
        for coord, num in self.mines.items():
            res.append(f"MINE {coord[0]} {coord[1]} {num}")
        # Save uncovered cells.
        for coord in self.uncovered:
            res.append(f"UNCOVERED {coord[0]} {coord[1]}")
        # Save life point-containing cells.
        for coord, num in self.life_points.items():
            res.append(f"LIFE_POINT {coord[0]} {coord[1]} {num}")

        return "\n".join(res)

    @staticmethod
    def load(data: str) -> Grid:
        """
        Load and return a new Grid object.

        :param data: The data representing the grid.

        :return: A new Grid object.
        """
        grid = Grid()

        for line in data.split("\n"):
            data_type, *param = line.split()
            match data_type:
                case "GENERATED":
                    grid.set_generated(
                        (int(param[0]), int(param[1]))  # Coord.
                    )
                case "MINE":
                    grid.set_mine(
                        (int(param[0]), int(param[1])),  # Coord.
                        int(param[2])  # Num of mines.
                    )
                case "UNCOVERED":
                    grid.set_uncovered(
                        (int(param[0]), int(param[1]))  # Coord.
                    )
                case "LIFE_POINT":
                    grid.set_life_point(
                        (int(param[0]), int(param[1])),  # Coord.
                        int(param[2])  # Num of mines.
                    )
                case _:
                    raise ValueError(f"Failed to parse input:\n{line}")

        return grid

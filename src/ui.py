"""
A UI for minesweeper.
"""
from typing import *
from random import Random
from time import time
from itertools import product
from collections import deque

from src.minesweeper import Minesweeper
from src.grid import Vec2, DIRECTIONS


# Minesweeper parameters.
DEFAULT_MINE_DENSITY: Final[float] = 0.1
DEFAULT_MINE_SCALING_PERIOD: Final[int] = 100_000
DEFAULT_LIFE_POINT_DENSITY: Final[float] = 0.1
DEFAULT_LIFE_POINT_SCALING_PERIOD: Final[int] = 50_000
DEFAULT_INITIAL_LIVES: Final[int] = 3
# Viewport parameters.
DEFAULT_VP_WIDTH: Final[int] = 20
DEFAULT_VP_HEIGHT: Final[int] = 20
DEFAULT_VP_X: Final[int] = -10
DEFAULT_VP_Y: Final[int] = -10
# Gameplay parameters.
AUTO_UNCOVER_DEPTH: Final[int] = 10_000


class MinesweeperUI:
    """
    A test UI.
    """
    def __init__(
            self,
            mine_density: float = DEFAULT_MINE_DENSITY,
            mine_scaling_period: int = DEFAULT_MINE_SCALING_PERIOD,
            life_point_density: float = DEFAULT_LIFE_POINT_DENSITY,
            life_point_scaling_period: int = DEFAULT_LIFE_POINT_SCALING_PERIOD,
            initial_lives: int = DEFAULT_INITIAL_LIVES
    ) -> None:
        """
        Initialize the UI.

        :param mine_density: The probability of a cell containing a mine. Has to
            be between 0 and 1.
        :param mine_scaling_period: The number of cleared cells per increase in
            maximum mines per cell.
        :param life_point_density: The probability of a cell containing a mine.
            Has to be between 0 and 1.
        :param life_point_scaling_period: The number of cleared cells per
            increase maximum life points per cell.
        :param initial_lives: The number of lives at the beginning.
        """
        self.minesweeper = Minesweeper(
            Random(time()),
            mine_density,
            mine_scaling_period,
            life_point_density,
            life_point_scaling_period,
            initial_lives
        )

        self.flag: Dict[Vec2[int], int] = {}

        self.view_width, self.view_height = DEFAULT_VP_WIDTH, DEFAULT_VP_HEIGHT
        self.view_x, self.view_y = DEFAULT_VP_X, DEFAULT_VP_Y

    def set_view(
            self,
            view_x: int,
            view_y: int,
            view_width: int,
            view_height: int
    ) -> None:
        """
        Change the viewport.

        :param view_x: The x coordinate of the viewport.
        :param view_y: The y coordinate of the viewport.
        :param view_width: The width of the viewport.
        :param view_height: The height of the viewport.
        """
        self.view_x = view_x
        self.view_y = view_y
        self.view_width = view_width
        self.view_height = view_height

    def get_max_mines(self) -> int:
        """
        Get the maximum number of mines per cell.

        :return: The maximum number of mines per cell.
        """
        return self.minesweeper.get_max_mines()

    def get_view_parameters(self) -> Tuple[int, int, int, int]:
        """
        Get the view x-coordinate, y-coordinate, width, and height.

        :return: A tuple of 4 integers.
        """
        return self.view_x, self.view_y, self.view_width, self.view_height

    def get_view(self) -> Dict[Vec2[int], int | None]:
        """
        Get cells within the viewport.

        :return: A dictionary of coordinates corresponding to the number of
            mines or adjacent mines. Negative values indicate the number of
            mines and positive values indicate the number of adjacent mines.
            `None` indicates a covered cell.
        """
        res: Dict[Vec2[int], int | None] = {}

        for coord in product(
                range(self.view_width),
                range(self.view_height)
        ):
            actual_coord = (
                self.view_x + coord[0],
                self.view_y + coord[1]
            )
            # Covered cell with no information.
            if not self.minesweeper.is_uncovered(actual_coord):
                res[coord] = None
            # Mines are negative.
            elif self.minesweeper.get_mines(actual_coord):
                res[coord] = -self.minesweeper.get_mines(actual_coord)
            # Numbers are positive.
            else:
                res[coord] = self.minesweeper.get_number(actual_coord)

        return res

    def get_lives(self) -> int:
        """
        Get the number of life points remaining.

        :return: The number of life points remaining.
        """
        return self.minesweeper.get_lives()

    def get_flag(
            self,
            coord: Vec2[int]
    ) -> int:
        """
        Get the number of flags on a particular coordinate.

        :param coord: The coordinate.

        :return: The number of flags on the coordinate.
        """
        if coord not in self.flag:
            return 0
        return self.flag[coord]

    def set_flag(
            self,
            coord: Vec2[int],
            num: int
    ) -> None:
        """
        Set the number of flags on a particular coordinate.

        :param coord: The coordinate.
        :param num: The number of flags on that coordinate.
        """
        if num == 0 and coord in self.flag:
            del self.flag[coord]
        elif not self.minesweeper.is_uncovered(coord):
            self.flag[coord] = num

    def uncover(
            self,
            coord: Vec2[int],
            depth: int = AUTO_UNCOVER_DEPTH
    ) -> None:
        """
        Uncover a cell. If the cell has already been uncovered, or is not
        adjacent to any unflagged mines, recursive uncover adjacent cells.

        :param coord: The coordinate of the initial cell.
        :param depth: How deep to recurse uncovering.
        """
        searched = set(coord)
        queue = deque([coord])
        while queue and depth != 0:
            current_coord = queue.popleft()

            # Return if a mine is uncovered.
            if self.minesweeper.get_mines(current_coord):
                self.minesweeper.uncover(current_coord)
                return

            # Only uncover cells which are supposedly not mines.
            num = self.minesweeper.get_number(current_coord)
            # Empty cell.
            if num == 0:
                for x_offset, y_offset in DIRECTIONS:
                    new_coord = (
                        current_coord[0] + x_offset,
                        current_coord[1] + y_offset
                    )
                    if (not self.minesweeper.is_uncovered(new_coord)
                            and new_coord not in self.flag
                            and new_coord not in searched):
                        queue.append(new_coord)
                        searched.add(new_coord)
            # Numbered cell. Check that the number of adjacent flags is greater
            # than or equal to the number indicated on the cell.
            else:
                num_flags = 0
                candidate_cells = []
                for x_offset, y_offset in DIRECTIONS:
                    new_coord = (
                        current_coord[0] + x_offset,
                        current_coord[1] + y_offset
                    )
                    # Check number of flags
                    if new_coord in self.flag:
                        num_flags += self.flag[new_coord]
                    # Add a candidate cell.
                    if (not self.minesweeper.is_uncovered(new_coord)
                            and new_coord not in self.flag
                            and new_coord not in searched):
                        candidate_cells.append(new_coord)
                # All mines are accounted for so search the new cells.
                if num_flags >= num:
                    queue.extend(candidate_cells)
                    searched.union(candidate_cells)

            # Uncover the current cell.
            self.minesweeper.uncover(current_coord)
            # Decrement the depth.
            depth -= 1


if __name__ == "__main__":
    game = MinesweeperUI()

    COVERED = "█"
    MINE = "X"
    EMPTY = " "

    vx = -50
    vw = 100
    vy = -10
    vh = 20

    def draw_view(
            view_width: int,
            view_height: int,
            view: Dict[Vec2[int], int | None]
    ) -> None:
        """
        Render the viewport.

        :param view_width: The width of the viewport.
        :param view_height: The height of the viewport.
        :param view: The viewport.
        """
        for line_num in range(view_height):
            line = ""
            for col in range(view_width):
                match view[col, line_num]:
                    case None:
                        line += COVERED
                    case x if x < 0:
                        line += MINE
                    case x if x > 0:
                        line += str(x)
                    case 0:
                        line += EMPTY
            print(line)

    while True:
        game.set_view(vx, vy, vw, vh)
        draw_view(vw, vh, game.get_view())
        print(game.get_lives())

        cmd, *param = input("> ").split()

        match cmd.upper():
            case "UNCOVER" | "U":
                game.uncover((int(param[0]), int(param[1])))
            case "UP" | "N":
                vy -= 1
            case "DOWN" | "S":
                vy += 1
            case "LEFT" | "W":
                vx -= 1
            case "RIGHT" | "E":
                vx += 1

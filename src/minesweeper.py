"""
A game of Minesweeper with dynamic mine generation.
"""
from typing import *
from random import Random
from enum import Enum

from src.grid import Grid, Vec2, DIRECTIONS


class Minesweeper:
    """
    A game of Minesweeper.
    """

    def __init__(
            self,
            rng: Random,
            mine_density: float,
            mine_scaling_period: int,
            life_point_density: float,
            life_point_scaling_period: int,
            initial_lives: int
    ) -> None:
        """
        Initialise the game.

        :param rng: The random number generator.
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
        self.rng = rng

        self.mine_density = mine_density
        self.mine_scaling_period = mine_scaling_period
        self.life_point_density = life_point_density
        self.life_point_scaling_period = life_point_scaling_period

        self.grid = Grid()
        self.cleared_cells = 0

        self.lives = initial_lives

    def get_max_mines(self) -> int:
        """
        Get the maximum number of mines per cell.

        :return: The maximum number of mines per cell.
        """
        return 1 + self.cleared_cells // self.mine_scaling_period

    def get_number(
            self,
            coord: Vec2[int]
    ) -> int:
        """
        Get the number of orthogonally and diagonally adjacent mines.

        :param coord: The coordinate of the cell.

        :return: The number of mines.
        """
        # Generate surrounding cells.
        for x_offset, y_offset in DIRECTIONS + [(0, 0)]:
            self.generate_cell((
                coord[0] + x_offset,
                coord[1] + y_offset
            ))
        return self.grid.get_number(coord)

    def get_mines(
            self,
            coord: Vec2[int]
    ) -> int:
        """
        Get the number of mines on that cell.

        :param coord: The coordinate of the cell.

        :return: The number of mines.
        """
        self.generate_cell(coord)
        return self.grid.mine_count(coord)

    def is_uncovered(
            self,
            coord: Vec2[int]
    ) -> bool:
        """
        Check that a cell has been uncovered.

        :param coord: The coordinate of the cell.

        :return: Whether the cell is uncovered.
        """
        return self.grid.is_uncovered(coord)

    def get_lives(self) -> int:
        """
        Get the number of life points remaining.

        :return: The number of life points remaining.
        """
        return self.lives

    def uncover(
            self,
            coord: Vec2[int]
    ) -> None:
        """
        Uncover a cell and generate nearby cells as well.

        :param coord: The coordinate.
        """
        if self.grid.is_uncovered(coord):
            return

        # Generate a cell if it doesn't exist yet.
        if not self.grid.is_generated(coord):
            self.generate_cell(coord)

        # Clear the cell.
        self.lives -= self.grid.mine_count(coord)
        self.grid.set_mine(coord, 0)
        self.grid.set_uncovered(coord)
        self.cleared_cells += 1

    def clear_mine(
            self,
            coord: Vec2[int]
    ) -> None:
        """
        Clear mines from a cell.

        :param coord: The coordinate of the cell.
        """
        self.grid.set_mine(coord, 0)
        self.uncover(coord)

    def generate_cell(
            self,
            coord: Vec2[int]
    ) -> None:
        """
        Generate a cells around a given coordinate.

        :param coord: The given coordinate.
        """
        # TODO: Non-guessing mine generation.
        if self.grid.is_generated(coord):
            return
        self.grid.set_generated(coord)

        # Set mine.
        if self.rng.random() < self.mine_density:
            self.grid.set_mine(
                coord,
                1 + self.rng.randint(
                    0,
                    self.cleared_cells // self.mine_scaling_period
                )
            )
        # Set life point.
        if self.rng.random() < self.life_point_density:
            self.grid.set_life_point(
                coord,
                1 + self.rng.randint(
                    0,
                    self.cleared_cells // self.life_point_scaling_period
                )
            )

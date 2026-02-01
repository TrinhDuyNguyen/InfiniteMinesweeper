"""
A PySide6-based GUI.
"""
from tkinter.constants import SOLID
from typing import *
from math import floor, ceil, sqrt
from itertools import product
from time import time
from pickle import load, dump

from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtWidgets import QMainWindow

from src.grid import Vec2
from src.ui import MinesweeperUI
from app.colours import (
    Colour,
    COLOURS,
    NUMBERED_COLOURS,
    FLAG_COLOURS,
    NUM_COLOURS,
)


# Default viewport parameters.
DEFAULT_WIDTH: Final[int] = 600
DEFAULT_HEIGHT: Final[int] = 600
CELL_SIZES: Final[Tuple[float, ...]] = (
    16,
    24,
    32,
    48,
    64
)
DEFAULT_CELL_SIZE_INDEX: Final[int] = 2
MOVE_RATE: Final[float] = 256
MOVE_BORDER_WIDTH: Final[int] = 96
MOVE_POLLING_INTERVAL: Final[int] = 1000//60
ZOOM_FACTOR: Final[float] = 2
# Rendering parameters.
GRID_LINE_WIDTH: Final[int] = 1
CURSOR_WIDTH: Final[int] = 4
FONT_SIZE_RATIO: Final[float] = 0.75
TOOLBAR_SIZE: Final[int] = 24
LIVES_FONT_SIZE: Final[int] = 32
HUD_PADDING: Final[int] = 5


class GUI(QMainWindow):
    """
    A PySide6-based GUI.
    """
    def __init__(
            self,
            /, *,
            mine_density: float | None = None,
            mine_scaling_period: int | None = None,
            life_point_density: float | None = None,
            life_point_scaling_period: int | None = None,
            initial_lives: int | None = None,
    ) -> None:
        """
        Initialise the GUI.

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
        super().__init__()
        # Initialise the main window.
        self.setWindowTitle("Infinite Minesweeper")
        self.resize(DEFAULT_WIDTH, DEFAULT_HEIGHT)
        self.setWindowIcon(QtGui.QIcon(
            "assets/mine_logo.bmp"
        ))

        # Initialise the minesweeper game.
        if None in (mine_density, mine_scaling_period, life_point_density,
                    life_point_scaling_period, initial_lives):
            self.minesweeper = MinesweeperUI()
        else:
            self.minesweeper = MinesweeperUI(
                mine_density,
                mine_scaling_period,
                life_point_density,
                life_point_scaling_period,
                initial_lives
            )
        self.minesweeper_view_x: int | None = None
        self.minesweeper_view_y: int | None = None
        self.minesweeper_view_w: int | None = None
        self.minesweeper_view_h: int | None = None

        # Initialise the toolbar.
        toolbar = QtWidgets.QToolBar()
        toolbar.setFixedHeight(TOOLBAR_SIZE)
        self.addToolBar(toolbar)

        save_action = QtGui.QAction("Save", self)
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self.save)
        toolbar.addAction(save_action)

        load_action = QtGui.QAction("Load", self)
        load_action.setShortcut("Ctrl+O")
        load_action.triggered.connect(self.load)
        toolbar.addAction(load_action)

        zoom_out_action = QtGui.QAction("Zoom Out", self)
        zoom_out_action.triggered.connect(self.zoom_out)
        toolbar.addAction(zoom_out_action)

        zoom_in_action = QtGui.QAction("Zoom In", self)
        zoom_in_action.triggered.connect(self.zoom_in)
        toolbar.addAction(zoom_in_action)

        # Initialise the canvas label.
        self.canvas_label = QtWidgets.QLabel(self)
        self.canvas_label.resize(DEFAULT_WIDTH, DEFAULT_HEIGHT)
        self.setCentralWidget(self.canvas_label)

        # Mouse controls.
        self.mouse_x: int | None = None
        self.mouse_y: int | None = None
        self.setMouseTracking(True)
        self.canvas_label.setMouseTracking(True)

        # Viewport parameters.
        self.cell_size_index = DEFAULT_CELL_SIZE_INDEX
        self.cell_size = CELL_SIZES[self.cell_size_index]
        self.view_x: float = 0.0
        self.view_y: float = 0.0
        self.render_minesweeper()

        # Viewport moving delta.
        self.last_move_time: float | None = None

        self.previous_mouse_event: QtGui.QMouseEvent | None = None
        self.mouse_move_timer = QtCore.QTimer()
        self.mouse_move_timer.timeout.connect(
            lambda: (self.mouseMoveEvent(self.previous_mouse_event)
                if self.previous_mouse_event is not None else 1)
        )

    def mouseMoveEvent(self, event: QtGui.QMouseEvent) -> None:
        """
        Handle mouse movement.

        :param event: The mouse event.
        """
        vp_width = self.canvas_label.geometry().size().width()
        vp_height = self.canvas_label.geometry().size().height()

        vp_offset_x = int(self.view_x % self.cell_size)
        vp_offset_y = int(self.view_y % self.cell_size)

        mouse_x = floor((event.position().x() + vp_offset_x) / self.cell_size)
        mouse_y = floor(
            (event.position().y() + vp_offset_y - TOOLBAR_SIZE)
            / self.cell_size
        )

        if mouse_x != self.mouse_x or mouse_y != self.mouse_y:
            self.mouse_x = mouse_x
            self.mouse_y = mouse_y
            self.render_minesweeper()

        # Viewport moving.
        w_border = event.position().x() < MOVE_BORDER_WIDTH
        e_border = event.position().x() > vp_width - MOVE_BORDER_WIDTH
        n_border = event.position().y() < MOVE_BORDER_WIDTH
        s_border = event.position().y() > vp_height - MOVE_BORDER_WIDTH
        if n_border or e_border or s_border or w_border:
            match n_border, e_border, s_border, w_border:
                case 1, 0, 0, 0: self.move_viewport(0, -1)
                case 1, 1, 0, 0: self.move_viewport(1, -1)
                case 0, 1, 0, 0: self.move_viewport(1, 0)
                case 0, 1, 1, 0: self.move_viewport(1, 1)
                case 0, 0, 1, 0: self.move_viewport(0, 1)
                case 0, 0, 1, 1: self.move_viewport(-1, 1)
                case 0, 0, 0, 1: self.move_viewport(-1, 0)
                case 1, 0, 0, 1: self.move_viewport(-1, -1)
            self.mouse_move_timer.start(MOVE_POLLING_INTERVAL)
            self.previous_mouse_event = event.clone()   # Weird.
        else:
            self.last_move_time = None
            self.previous_mouse_event = None

    def leaveEvent(self, event: QtGui.QMouseEvent) -> None:
        """
        Handle mouse leave.

        :param event: The mouse event.
        """
        self.last_move_time = None
        self.previous_mouse_event = None
        self.mouse_move_timer.stop()

    def mousePressEvent(self, event: QtGui.QMouseEvent) -> None:
        """
        Handle mouse press.

        :param event: The mouse event.
        """
        loc = (
            self.mouse_x + self.minesweeper_view_x,
            self.mouse_y + self.minesweeper_view_y
        )
        if (event.button() == QtCore.Qt.MouseButton.LeftButton
                and not self.minesweeper.get_flag(loc)):
            self.minesweeper.uncover(loc)
            # Game over; reset.
            if self.minesweeper.get_lives() <= 0:
                self.minesweeper = MinesweeperUI()
        elif event.button() == QtCore.Qt.MouseButton.RightButton:
            self.minesweeper.set_flag(
                loc,
                (self.minesweeper.get_flag(loc) + 1)
                % (self.minesweeper.get_max_mines() + 1)
            )
        self.render_minesweeper()

    def move_viewport(
            self,
            x: int,
            y: int
    ) -> None:
        """
        Move the viewport.

        :param x: The x-direction to move in.
        :param y: The y-direction to move in.
        """
        assert x in (-1, 0, 1)
        assert y in (-1, 0, 1)

        if x and y:
            x /= sqrt(2)
            y /= sqrt(2)

        if self.last_move_time is not None:
            self.view_x += x * MOVE_RATE * (time() - self.last_move_time)
            self.view_y += y * MOVE_RATE * (time() - self.last_move_time)

        self.last_move_time = time()

        self.render_minesweeper()

    def render_minesweeper(self) -> None:
        """
        Render the GUI.
        """
        # Set up viewport.
        canvas = QtGui.QPixmap(self.canvas_label.geometry().size())
        painter = QtGui.QPainter(canvas)

        x_size = canvas.size().width() / self.cell_size + 1
        y_size = canvas.size().height() / self.cell_size + 1

        minesweeper_view_x = floor(self.view_x / self.cell_size)
        minesweeper_view_y = floor(self.view_y / self.cell_size)
        minesweeper_view_w = ceil(x_size)
        minesweeper_view_h = ceil(y_size)

        self.minesweeper_view_x = minesweeper_view_x
        self.minesweeper_view_y = minesweeper_view_y
        self.minesweeper_view_w = minesweeper_view_w
        self.minesweeper_view_h = minesweeper_view_h

        self.minesweeper.set_view(
            view_x=self.minesweeper_view_x,
            view_y=self.minesweeper_view_y,
            view_width=self.minesweeper_view_w,
            view_height=self.minesweeper_view_h,
        )
        grid = self.minesweeper.get_view()

        vp_offset_x = int(self.view_x % self.cell_size)
        vp_offset_y = int(self.view_y % self.cell_size)

        colour_brush = QtGui.QBrush()
        colour_brush.setStyle(QtCore.Qt.SolidPattern)
        for x, y in product(range(ceil(x_size)), range(ceil(y_size))):
            # Draw background colour.
            # Set brush colour.
            if grid[x, y] is None:
                col = COLOURS[Colour.COVERED]
            else:
                col = COLOURS[Colour.UNCOVERED]
            colour_brush.setColor(QtGui.QColor.fromRgb(*col))
            painter.setBrush(colour_brush)
            # Draw rectangle.
            painter.drawRect(QtCore.QRect(
                x * self.cell_size - vp_offset_x,
                y * self.cell_size - vp_offset_y,
                self.cell_size,
                self.cell_size
            ))

            text_pen = QtGui.QPen()
            font = QtGui.QFont()
            font.setPixelSize(floor(FONT_SIZE_RATIO * self.cell_size))
            font.setBold(True)
            painter.setFont(font)
            font_metric = QtGui.QFontMetrics(font)
            text_x = x * self.cell_size - vp_offset_x
            text_y = y * self.cell_size + font.pixelSize() - vp_offset_y
            flag = self.minesweeper.get_flag((
                x + self.minesweeper_view_x,
                y + self.minesweeper_view_y
            ))
            # Draw numbers.
            if grid[x, y] is not None and grid[x, y] > 0:
                text_pen.setColor(
                    QtGui.QColor.fromRgb(
                        *COLOURS[NUMBERED_COLOURS[grid[x, y]-1 % NUM_COLOURS]]
                    )
                )
                painter.setPen(text_pen)
                size = font_metric.size(0, str(grid[x, y])).width()
                painter.drawText(
                    text_x + (self.cell_size - size) // 2,
                    text_y,
                    str(grid[x, y])
                )
            # Draw mines.
            elif grid[x, y] is not None and grid[x, y] < 0:
                text_pen.setColor(
                    QtGui.QColor.fromRgb(
                        *COLOURS[FLAG_COLOURS[grid[x, y] % NUM_COLOURS]]
                    )
                )
                painter.setPen(text_pen)
                size = font_metric.size(0, str(grid[x, y])).width()
                painter.drawText(
                    text_x + (self.cell_size - size) // 2,
                    text_y,
                    str(grid[x, y])
                )
            # Draw flags.
            elif flag:
                text_pen.setColor(
                    QtGui.QColor.fromRgb(
                        *COLOURS[FLAG_COLOURS[flag % NUM_COLOURS]]
                    )
                )
                painter.setPen(text_pen)
                size = font_metric.size(
                    0,
                    str(flag)
                ).width()
                painter.drawText(
                    text_x + (self.cell_size - size) // 2,
                    text_y,
                    str(flag)
                )

        # Draw grid.
        painter.setBrush(QtGui.QBrush(QtGui.QColor.fromRgb(0, 0, 0, 0)))
        grid_pen = QtGui.QPen()
        grid_pen.setColor(QtGui.QColor.fromRgb(*COLOURS[Colour.GRID_LINE]))
        grid_pen.setWidth(GRID_LINE_WIDTH)
        painter.setPen(grid_pen)
        for x, y in product(range(ceil(x_size)), range(ceil(y_size))):
            painter.drawRect(QtCore.QRect(
                x * self.cell_size - vp_offset_x,
                y * self.cell_size - vp_offset_y,
                self.cell_size,
                self.cell_size
            ))

        # Draw cursor.
        if self.mouse_x is not None and self.mouse_y is not None:
            cursor_pen = QtGui.QPen()
            cursor_pen.setColor(
                QtGui.QColor.fromRgb(*COLOURS[Colour.GRID_LINE])
            )
            cursor_pen.setWidth(CURSOR_WIDTH)
            painter.setPen(cursor_pen)
            painter.drawRect(QtCore.QRect(
                self.mouse_x * self.cell_size - vp_offset_x,
                self.mouse_y * self.cell_size - vp_offset_y,
                self.cell_size,
                self.cell_size
            ))

        # Draw lives remaining.
        font = QtGui.QFont()
        font.setPixelSize(LIVES_FONT_SIZE)
        font.setBold(True)
        lives_left = str(self.minesweeper.get_lives())
        font_metric = QtGui.QFontMetrics(font)
        painter.setFont(font)
        painter.drawText(
            self.canvas_label.geometry().width()
            - font_metric.size(0, lives_left).width(),
            self.canvas_label.geometry().height() - HUD_PADDING,
            lives_left
        )
        # Draw maximum mines.
        max_mines = "MAX MINES: " + str(self.minesweeper.get_max_mines())
        painter.drawText(
            HUD_PADDING,
            self.canvas_label.geometry().height() - HUD_PADDING,
            max_mines
        )

        # Update the canvas label.
        self.canvas_label.setPixmap(canvas)

    def save(self) -> None:
        """
        Save the current game.
        """
        file_name = QtWidgets.QFileDialog().getSaveFileName(
            self,
            "Save to file",
            "save",
            ".pkl"
        )
        with open("".join(file_name), "wb") as f:
            dump(self.minesweeper, f)

    def load(self) -> None:
        """
        Load a new game from a file.
        """
        file_name = QtWidgets.QFileDialog().getOpenFileName(
            self,
            "Load from file"
        )
        with open(file_name[0], "rb") as f:
            self.minesweeper = load(f)

    def zoom_out(self) -> None:
        """
        Zoom out the viewport.
        """
        # TODO: Zoom out with centre fixed.
        self.cell_size_index = max(self.cell_size_index - 1, 0)
        self.cell_size = CELL_SIZES[self.cell_size_index]
        self.render_minesweeper()

    def zoom_in(self) -> None:
        """
        Zoom into the viewport.
        """
        self.cell_size_index = min(
            self.cell_size_index + 1,
            len(CELL_SIZES) - 1
        )
        # TODO: Zoom in with centre fixed.
        self.cell_size = CELL_SIZES[self.cell_size_index]
        self.render_minesweeper()


if __name__ == "__main__":
    app = QtWidgets.QApplication([])
    app.setOverrideCursor(QtCore.Qt.CursorShape.CrossCursor)

    gui = GUI()
    gui.show()

    app.exec()

# Infinite Minesweeper

Play variant Minesweeper on an infinite grid, with variable difficulty and no
guessing.

## Installation

...

## Guide

In traditional Minesweeper games, each cell is initially hidden and may contain
a single mine. If a cell does not contain a mine, it instead contains a number,
which represents the number of mines orthogonally and diagonally adjacent to
that cell.

In this variant, each cell may contain one or more mines. Additionally,
mine-containing cells closer to the origin are more likely to contain a fewer
number of mines, with the number of mines increasing with total mines cleared.

Due to the infinite nature of this game, misinputs or erroneous deductions are
inevitable and can be quite frustrating. As such, a life gauge system is used.
Each mistake will reduce the life gauge, and upon depletion, the game is
over. Each non-mine cell has a probability to contain a _life point_ which can
be used to partially replenish the life gauge.

### Controls

- To reveal a cell, left-click on that cell.
- To flag a cell, right-click on that cell to increment the flag value. Repeat
enough times and it will unflag itself.
- To move the screen, hover the cursor near the edge of the window.
- To zoom in, press the `Zoom In` button the toolbar.
- To zoom out, press the `Zoom Out` button on the toolbar.

## Development

This project is to help me get used to GUI programming with _Qt/QML_.

### Ideas

- TBA

### TODO

- Configuration menu before opening game.
- Properly implement save/load system and not just pickle.
- Zoom with centre fixed.
- Proper resizing.
- Make everything prettier.
- There should be no uncovered 0s adjacent to covered cells.

### In Progress

- No-guessing mine generation
- Automatic solving

## License

[MIT License](LICENSE.md)

## Attribution

Logo:
Modified image by Oxyman, licensed under CC-BY 2.5. Retrieved from
[Wikipedia](https://commons.wikimedia.org/wiki/File:British_Mk_14_Sea_Mine.jpg).

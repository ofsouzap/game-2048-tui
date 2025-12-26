from typing import List, Optional, Iterable, Callable, Union
from dataclasses import dataclass
from copy import deepcopy
import random


@dataclass(frozen=True)
class Vec2:
    row: int
    """Row, counting downwards down the screen"""

    col: int
    """Column, counting rightwards along the screen"""

    @staticmethod
    def up() -> "Vec2":
        return Vec2(-1, 0)

    @staticmethod
    def down() -> "Vec2":
        return Vec2(1, 0)

    @staticmethod
    def left() -> "Vec2":
        return Vec2(0, -1)

    @staticmethod
    def right() -> "Vec2":
        return Vec2(0, 1)

    def __add__(self, other: "Vec2") -> "Vec2":
        if isinstance(other, Vec2):
            return Vec2(self.row + other.row, self.col + other.col)
        else:
            raise ValueError("Other is not a `Vec2`")

    @property
    def manhattan_distance(self) -> int:
        return abs(self.row) + abs(self.col)

    def negate(self) -> "Vec2":
        return Vec2(-self.row, -self.col)

    @staticmethod
    def random(
        min_row, max_row, min_col, max_col, *, rand: Optional[random.Random] = None
    ) -> "Vec2":
        if rand is not None:

            def randint(a, b):
                return rand.randint(a, b)

        else:

            def randint(a, b):
                return random.randint(a, b)

        row = randint(min_row, max_row)
        col = randint(min_col, max_col)

        return Vec2(row, col)

    @staticmethod
    def range_row_then_col(rows: Iterable[int], cols: Iterable[int]):
        """Inclusive of start points, exclusive of end points"""

        for irow in rows:
            for icol in cols:
                yield Vec2(irow, icol)

    @staticmethod
    def range_col_then_row(cols: Iterable[int], rows: Iterable[int]):
        """Inclusive of start points, exclusive of end points"""

        for icol in cols:
            for irow in rows:
                yield Vec2(irow, icol)


class Game:
    def __init__(self, rand: random.Random, *, game_size: int = 4):
        self._rand = rand
        self._game_size = game_size
        self._grid: List[List[Optional[int]]] = [
            [None for _ in range(game_size)] for _ in range(game_size)
        ]
        """`None` means empty cell, an integer `n` means that exact value is there (could be neater by storing as the power of 2, but cba)"""

        self._place_initial_blocks()

    @property
    def game_size(self):
        return self._game_size

    def __getitem__(self, pos: Vec2) -> Optional[int]:
        if not self.pos_in_bounds(pos):
            raise ValueError("Position out of bounds")

        return self._grid[pos.row][pos.col]

    def __setitem__(self, pos: Vec2, val: Optional[int]) -> None:
        if not self.pos_in_bounds(pos):
            raise ValueError("Position out of bounds")

        self._grid[pos.row][pos.col] = val

    def pos_in_bounds(self, pos: Vec2) -> bool:
        return (0 <= pos.row < self.game_size) and (0 <= pos.col < self.game_size)

    def random_grid_pos(self) -> Vec2:
        return Vec2.random(
            0, self.game_size - 1, 0, self.game_size - 1, rand=self._rand
        )

    def random_empty_pos(self) -> Vec2:
        options: List[Vec2] = []
        for irow in range(self.game_size):
            for icol in range(self.game_size):
                pos = Vec2(irow, icol)
                if self[pos] is None:
                    options.append(pos)

        return self._rand.choice(options)

    def random_new_block_value(self) -> int:
        return 2 if self._rand.randint(0, 1) == 1 else 4

    def place_new_block(self, pos, val) -> None:
        if self[pos] is not None:
            raise ValueError("Place is already taken")
        else:
            self[pos] = val

    def place_random_new_block(self) -> None:
        pos = self.random_empty_pos()
        val = self.random_new_block_value()
        self.place_new_block(pos, val)

    def _place_initial_blocks(self) -> None:
        self.place_random_new_block()
        self.place_random_new_block()

    def __str__(self):
        return self.to_string()

    def to_string(
        self,
        *,
        set_color_by_value: Optional[Callable[[Union[int, None]], str]] = None,
    ) -> str:
        CELL_WIDTH = 6
        CELL_HEIGHT_PADDING = 1

        lines = []

        height_padding_line = (("|" + (" " * CELL_WIDTH)) * (self.game_size)) + "|"
        row_line = (("+" + ("-" * CELL_WIDTH)) * (self.game_size)) + "+"

        def val_cell(x: Optional[int]) -> str:
            if x is None:
                return " " * CELL_WIDTH
            else:
                x_str = str(x)
                x_str_len = len(x_str)
                if x_str_len > CELL_WIDTH:
                    raise ValueError(
                        f"Cannot render value {x} in cells of width {CELL_WIDTH}"
                    )
                else:
                    remaining_space = CELL_WIDTH - x_str_len
                    right_space = remaining_space // 2
                    left_space = remaining_space - right_space

                    result = ""
                    result = result + (" " * left_space)

                    if set_color_by_value is not None:
                        result = result + set_color_by_value(x)
                    result = result + x_str
                    if set_color_by_value is not None:
                        result = result + set_color_by_value(None)

                    result = result + (" " * right_space)
                    return result

        for irow in range(self.game_size):
            lines.append(row_line)

            for _ in range(CELL_HEIGHT_PADDING):
                lines.append(height_padding_line)

            line = ""
            for icol in range(self.game_size):
                line = line + "|"
                pos = Vec2(irow, icol)
                line = line + val_cell(self[pos])
            line = line + "|"
            lines.append(line)

            for _ in range(CELL_HEIGHT_PADDING):
                lines.append(height_padding_line)

        lines.append(row_line)

        return "\n".join(lines)

    def _move_in_direction(
        self, *, pos_iter: Iterable[Vec2], query_direction: Vec2
    ) -> bool:
        """Returns whether any blocks moved"""

        assert (
            query_direction.manhattan_distance == 1
        ), "Query direction must be unit cardinal"

        old_grid = deepcopy(self._grid)

        for curr_pos in pos_iter:
            val = self[curr_pos]

            if val is not None:
                query_pos = curr_pos + query_direction

                # Keep moving query up until hits block.
                #   There are two possible termination conditions:
                #     (1) the query pos being non-None, or,
                #     (2) the position being out of bounds

                while (self.pos_in_bounds(query_pos)) and (self[query_pos] is None):
                    query_pos = query_pos + query_direction

                before_query_pos = query_pos + query_direction.negate()

                if not self.pos_in_bounds(query_pos):
                    # This means to move the block to the edge
                    self[curr_pos] = None
                    self[before_query_pos] = val

                elif self[query_pos] is not None:
                    if self[query_pos] == val:
                        # Merge
                        self[curr_pos] = None
                        self[query_pos] = val * 2

                    else:
                        # Place before (note, must be done in this order, in case `curr_pos == before_query_pos`)
                        self[curr_pos] = None
                        self[before_query_pos] = val

                else:
                    assert False, "Oopsies"

        return self._grid != old_grid

    def move_up(self):
        return self._move_in_direction(
            pos_iter=Vec2.range_row_then_col(
                range(1, self.game_size),
                range(self.game_size),
            ),
            query_direction=Vec2.up(),
        )

    def move_down(self):
        return self._move_in_direction(
            pos_iter=Vec2.range_row_then_col(
                reversed(range(0, self.game_size - 1)),
                range(self.game_size),
            ),
            query_direction=Vec2.down(),
        )

    def move_left(self):
        return self._move_in_direction(
            pos_iter=Vec2.range_col_then_row(
                range(1, self.game_size),
                range(self.game_size),
            ),
            query_direction=Vec2.left(),
        )

    def move_right(self):
        return self._move_in_direction(
            pos_iter=Vec2.range_col_then_row(
                reversed(range(0, self.game_size - 1)),
                range(self.game_size),
            ),
            query_direction=Vec2.right(),
        )

"""
Snake & Ladder - Core Game Engine
Handles rules, grid coordinates, movement calculations, snakes, ladders, and win conditions.
"""

from dataclasses import dataclass, field
import random
from typing import Dict, List, Optional, Tuple


# Classic Snake & Ladder Board Mappings
DEFAULT_SNAKES: Dict[int, int] = {
    17: 7,
    54: 34,
    62: 19,
    64: 60,
    87: 24,
    93: 73,
    95: 75,
    99: 78,
}

DEFAULT_LADDERS: Dict[int, int] = {
    4: 14,
    9: 31,
    20: 38,
    28: 84,
    40: 59,
    51: 67,
    63: 81,
    71: 91,
}

PLAYER_COLORS = [
    ("Red", "#EF4444", "🔴"),
    ("Blue", "#3B82F6", "🔵"),
    ("Green", "#10B981", "🟢"),
    ("Yellow", "#F59E0B", "🟡"),
]


@dataclass
class Player:
    id: int
    name: str
    color_name: str
    color_hex: str
    symbol: str
    position: int = 0  # 0 indicates off the board, before first square (1)
    rolls_count: int = 0
    snakes_bitten: int = 0
    ladders_climbed: int = 0

    def reset(self):
        self.position = 0
        self.rolls_count = 0
        self.snakes_bitten = 0
        self.ladders_climbed = 0


@dataclass
class MoveResult:
    player: Player
    dice_roll: int
    start_pos: int
    intermediate_pos: int
    final_pos: int
    event: str  # "normal", "snake", "ladder", "overshoot", "win"
    message: str
    extra_turn: bool = False


def square_to_grid(square: int) -> Tuple[int, int]:
    """
    Maps 1-100 square number to (row, col) in a 10x10 matrix.
    Row 0 is the top (square 91-100), Row 9 is the bottom (square 1-10).
    Serpentine layout:
      Row 9: 1 -> 10 (left to right)
      Row 8: 20 <- 11 (right to left)
      ...
      Row 0: 100 <- 91 (right to left)
    Returns (row, col) where 0 <= row < 10 and 0 <= col < 10.
    """
    if square < 1 or square > 100:
        raise ValueError(f"Square must be between 1 and 100, got {square}")

    # Zero-indexed from bottom: 0 to 9
    bottom_row = (square - 1) // 10
    col_in_row = (square - 1) % 10

    # Serpentine direction
    if bottom_row % 2 == 1:
        # Odd row (11-20, 31-40, etc.): right to left
        col = 9 - col_in_row
    else:
        # Even row (1-10, 21-30, etc.): left to right
        col = col_in_row

    # Invert row so row 0 is top
    row = 9 - bottom_row
    return row, col


def grid_to_square(row: int, col: int) -> int:
    """
    Reverse mapping from (row, col) (row 0=top, col 0=left) to 1-100 square.
    """
    bottom_row = 9 - row
    if bottom_row % 2 == 1:
        col_in_row = 9 - col
    else:
        col_in_row = col
    return (bottom_row * 10) + col_in_row + 1

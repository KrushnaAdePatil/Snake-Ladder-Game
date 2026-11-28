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


class SnakeAndLadderGame:
    def __init__(
        self,
        player_names: Optional[List[str]] = None,
        snakes: Optional[Dict[int, int]] = None,
        ladders: Optional[Dict[int, int]] = None,
        exact_roll_to_win: bool = True,
        extra_turn_on_six: bool = True,
    ):
        self.snakes = snakes if snakes is not None else dict(DEFAULT_SNAKES)
        self.ladders = ladders if ladders is not None else dict(DEFAULT_LADDERS)
        self.exact_roll_to_win = exact_roll_to_win
        self.extra_turn_on_six = extra_turn_on_six

        if player_names is None:
            player_names = ["Player 1", "Player 2"]

        self.players: List[Player] = []
        for i, name in enumerate(player_names):
            color_name, color_hex, symbol = PLAYER_COLORS[i % len(PLAYER_COLORS)]
            self.players.append(
                Player(
                    id=i + 1,
                    name=name,
                    color_name=color_name,
                    color_hex=color_hex,
                    symbol=symbol,
                )
            )

        self.current_player_idx: int = 0
        self.winner: Optional[Player] = None
        self.history: List[MoveResult] = []
        self.turn_number: int = 1

    @property
    def current_player(self) -> Player:
        return self.players[self.current_player_idx]

    @property
    def is_game_over(self) -> bool:
        return self.winner is not None

    def reset(self):
        for player in self.players:
            player.reset()
        self.current_player_idx = 0
        self.winner = None
        self.history.clear()
        self.turn_number = 1

    def roll_dice(self) -> int:
        return random.randint(1, 6)

    def play_turn(self, forced_roll: Optional[int] = None) -> MoveResult:
        if self.is_game_over:
            raise ValueError(f"Game already finished! Winner: {self.winner.name}")

        player = self.current_player
        dice_roll = forced_roll if forced_roll is not None else self.roll_dice()
        if not (1 <= dice_roll <= 6):
            raise ValueError(f"Invalid dice roll: {dice_roll}")

        player.rolls_count += 1
        start_pos = player.position
        target_pos = start_pos + dice_roll

        intermediate_pos = target_pos
        final_pos = target_pos
        event = "normal"
        extra_turn = False
        message = ""

        # Check overshoot of 100
        if target_pos > 100:
            if self.exact_roll_to_win:
                final_pos = start_pos
                intermediate_pos = start_pos
                event = "overshoot"
                message = (
                    f"{player.name} rolled a {dice_roll}, but needs exact roll to reach 100! "
                    f"Stays at {start_pos}."
                )
            else:
                # Bounces back
                excess = target_pos - 100
                final_pos = 100 - excess
                intermediate_pos = final_pos
                event = "bounce"
                message = f"{player.name} bounced off 100 back to {final_pos}."
        elif target_pos == 100:
            final_pos = 100
            intermediate_pos = 100
            event = "win"
            player.position = 100
            self.winner = player
            message = f"🎉 {player.name} rolled a {dice_roll} and reached 100! WINNER! 🏆"
        else:
            # Check snakes & ladders
            if target_pos in self.snakes:
                final_pos = self.snakes[target_pos]
                player.snakes_bitten += 1
                event = "snake"
                message = (
                    f"🐍 Oh no! {player.name} rolled a {dice_roll}, stepped on snake head at {target_pos} "
                    f"and slid down to {final_pos}!"
                )
            elif target_pos in self.ladders:
                final_pos = self.ladders[target_pos]
                player.ladders_climbed += 1
                event = "ladder"
                message = (
                    f"🪜 Awesome! {player.name} rolled a {dice_roll}, found a ladder at {target_pos} "
                    f"and climbed up to {final_pos}!"
                )
            else:
                event = "normal"
                message = f"{player.name} rolled a {dice_roll} and moved from {start_pos} to {final_pos}."

        player.position = final_pos

        # Check winning after snake/ladder (none of the default snakes/ladders lead to 100, but just in case)
        if final_pos == 100 and self.winner is None:
            self.winner = player
            event = "win"
            message += f" 🎉 {player.name} has won the game! 🏆"

        # Check extra turn on rolling 6 (if not won yet)
        if self.extra_turn_on_six and dice_roll == 6 and not self.is_game_over:
            extra_turn = True
            message += f" 🎲 Rolled a 6! {player.name} gets an extra turn!"

        result = MoveResult(
            player=player,
            dice_roll=dice_roll,
            start_pos=start_pos,
            intermediate_pos=intermediate_pos,
            final_pos=final_pos,
            event=event,
            message=message,
            extra_turn=extra_turn,
        )
        self.history.append(result)

        # Advance turn if no extra turn
        if not extra_turn and not self.is_game_over:
            self.current_player_idx = (self.current_player_idx + 1) % len(self.players)
            self.turn_number += 1

        return result

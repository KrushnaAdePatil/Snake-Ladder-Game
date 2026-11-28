"""
Terminal Live Game Board for Snake & Ladder
Features live board updates, ANSI coloring, ASCII dice rendering, and board visualization.
"""

import os
import sys
from typing import Dict, List, Optional
from game_engine import SnakeAndLadderGame, MoveResult, Player, square_to_grid


# Enable ANSI Virtual Terminal processing on Windows
if os.name == "nt":
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    except Exception:
        pass

# Color codes
C_RESET = "\033[0m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_MAGENTA = "\033[95m"
C_CYAN = "\033[96m"
C_WHITE = "\033[97m"

PLAYER_TERMINAL_COLORS = [
    f"{C_BOLD}{C_RED}",
    f"{C_BOLD}{C_BLUE}",
    f"{C_BOLD}{C_GREEN}",
    f"{C_BOLD}{C_YELLOW}",
]

DICE_ART: Dict[int, List[str]] = {
    1: [
        "+-------+",
        "|       |",
        "|   *   |",
        "|       |",
        "+-------+",
    ],
    2: [
        "+-------+",
        "| *     |",
        "|       |",
        "|     * |",
        "+-------+",
    ],
    3: [
        "+-------+",
        "| *     |",
        "|   *   |",
        "|     * |",
        "+-------+",
    ],
    4: [
        "+-------+",
        "| *   * |",
        "|       |",
        "| *   * |",
        "+-------+",
    ],
    5: [
        "+-------+",
        "| *   * |",
        "|   *   |",
        "| *   * |",
        "+-------+",
    ],
    6: [
        "+-------+",
        "| *   * |",
        "| *   * |",
        "| *   * |",
        "+-------+",
    ],
}


def clear_screen():
    if os.name == "nt":
        os.system("cls")
    else:
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()


class TerminalRenderer:
    def __init__(self, game: SnakeAndLadderGame):
        self.game = game

    def render_board(self) -> str:
        """
        Builds the 10x10 ASCII grid with 100 tiles, snake warnings, ladder markers, and players.
        """
        players_at_square: Dict[int, List[Player]] = {}
        for p in self.game.players:
            if p.position > 0:
                players_at_square.setdefault(p.position, []).append(p)

        cell_w = 7
        horizontal_border = "+" + ("-" * cell_w + "+") * 10
        lines = []
        lines.append(f"{C_BOLD}{C_CYAN}{'='*81}{C_RESET}")
        lines.append(f"{C_BOLD}{C_YELLOW}           🐍  S N A K E   &   L A D D E R   B O A R D  🪜{C_RESET}")
        lines.append(f"{C_BOLD}{C_CYAN}{'='*81}{C_RESET}")
        lines.append(horizontal_border)

        for row in range(10):
            line1_parts = ["|"]
            line2_parts = ["|"]

            for col in range(10):
                bottom_row = 9 - row
                if bottom_row % 2 == 1:
                    col_in_row = 9 - col
                else:
                    col_in_row = col
                sq = (bottom_row * 10) + col_in_row + 1

                sq_str = f"{sq:3d}"
                tag = ""
                if sq in self.game.snakes:
                    target = self.game.snakes[sq]
                    tag = f"{C_BOLD}{C_RED}v{target:02d}{C_RESET}"
                    cell_top = f" {C_BOLD}{sq_str}{C_RESET}{tag}"
                elif sq in self.game.ladders:
                    target = self.game.ladders[sq]
                    tag = f"{C_BOLD}{C_GREEN}^{target:02d}{C_RESET}"
                    cell_top = f" {C_BOLD}{sq_str}{C_RESET}{tag}"
                elif sq == 100:
                    cell_top = f" {C_BOLD}{C_YELLOW}★100{C_RESET} "
                elif sq == 1:
                    cell_top = f" {C_BOLD}{C_CYAN}  1S{C_RESET}  "
                else:
                    cell_top = f" {C_DIM}{sq_str}{C_RESET}   "

                line1_parts.append(cell_top + "|")

                occupants = players_at_square.get(sq, [])
                if not occupants:
                    cell_bot = " " * cell_w
                else:
                    markers = []
                    for occ in occupants:
                        p_color = PLAYER_TERMINAL_COLORS[(occ.id - 1) % len(PLAYER_TERMINAL_COLORS)]
                        markers.append(f"{p_color}P{occ.id}{C_RESET}")
                    joined_markers = " ".join(markers)
                    raw_len = len(" ".join([f"P{occ.id}" for occ in occupants]))
                    pad_left = (cell_w - raw_len) // 2
                    pad_right = cell_w - raw_len - pad_left
                    cell_bot = (" " * max(0, pad_left)) + joined_markers + (" " * max(0, pad_right))

                line2_parts.append(cell_bot + "|")

            lines.append("".join(line1_parts))
            lines.append("".join(line2_parts))
            lines.append(horizontal_border)

        return "\n".join(lines)

    def render_legend(self) -> str:
        lines = []
        lines.append(f"{C_BOLD}LEGEND:{C_RESET}  {C_GREEN}^XX{C_RESET} = Ladder up to XX | {C_RED}vXX{C_RESET} = Snake down to XX | {C_YELLOW}★100{C_RESET} = Finish Goal")
        snakes_str = ", ".join([f"{k}->{v}" for k, v in sorted(self.game.snakes.items())])
        ladders_str = ", ".join([f"{k}->{v}" for k, v in sorted(self.game.ladders.items())])
        lines.append(f"{C_DIM}🪜 Ladders: {ladders_str}{C_RESET}")
        lines.append(f"{C_DIM}🐍 Snakes:  {snakes_str}{C_RESET}")
        return "\n".join(lines)

    def render_players_status(self) -> str:
        lines = [f"{C_BOLD}PLAYERS STATUS:{C_RESET}"]
        header = f"{'Player':<12} {'Token':<7} {'Pos':<6} {'Rolls':<7} {'🪜 Climbs':<11} {'🐍 Bitten':<10}"
        lines.append(f"{C_DIM}{header}{C_RESET}")
        lines.append(f"{C_DIM}{'-'*60}{C_RESET}")

        for i, p in enumerate(self.game.players):
            color = PLAYER_TERMINAL_COLORS[i % len(PLAYER_TERMINAL_COLORS)]
            pos_str = "Start (0)" if p.position == 0 else str(p.position)
            is_active = "◄ TURN" if (p == self.game.current_player and not self.game.is_game_over) else ""
            lines.append(
                f"{color}{p.name:<12}{C_RESET} {p.symbol:<7} {pos_str:<6} {p.rolls_count:<7} {p.ladders_climbed:<11} {p.snakes_bitten:<10} {C_YELLOW}{is_active}{C_RESET}"
            )
        return "\n".join(lines)

    def render_last_move(self, last_move: Optional[MoveResult]) -> str:
        if not last_move:
            return f"{C_CYAN}Game ready to start! Roll the dice!{C_RESET}"

        dice_lines = DICE_ART.get(last_move.dice_roll, [""] * 5)
        color = PLAYER_TERMINAL_COLORS[(last_move.player.id - 1) % len(PLAYER_TERMINAL_COLORS)]

        event_color = C_WHITE
        if last_move.event == "snake":
            event_color = C_RED
        elif last_move.event == "ladder":
            event_color = C_GREEN
        elif last_move.event == "win":
            event_color = f"{C_BOLD}{C_YELLOW}"

        out = []
        out.append(f"{C_BOLD}LAST MOVE:{C_RESET}")
        out.append(f"  {dice_lines[0]}   {color}{last_move.player.name}{C_RESET} rolled a {C_BOLD}{last_move.dice_roll}{C_RESET}!")
        out.append(f"  {dice_lines[1]}   {event_color}{last_move.message}{C_RESET}")
        out.append(f"  {dice_lines[2]}   Position: {last_move.start_pos} -> {last_move.final_pos}")
        out.append(f"  {dice_lines[3]}")
        out.append(f"  {dice_lines[4]}")
        return "\n".join(out)

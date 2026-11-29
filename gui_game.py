"""
Snake & Ladder - Tkinter Desktop GUI
Features:
- Board canvas layout with custom-drawn snakes, ladders, and numbered tiles.
- Serpentine 10x10 alternating grid.
- Side control panel and standings layout.
"""

import math
import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional, Tuple

from game_engine import (
    SnakeAndLadderGame,
    Player,
    square_to_grid,
    DEFAULT_SNAKES,
    DEFAULT_LADDERS,
)

TILE_SIZE = 64
BOARD_PIXELS = TILE_SIZE * 10

PASTEL_COLORS = [
    "#FDF8F0",  # Warm cream
    "#EBF4F6",  # Soft cyan/blue
    "#F0F4E8",  # Soft mint
    "#F8EFEF",  # Soft blush
]

PLAYER_PALETTES = [
    {"fill": "#EF4444", "border": "#991B1B", "text": "#FFFFFF", "name": "Red"},
    {"fill": "#3B82F6", "border": "#1E40AF", "text": "#FFFFFF", "name": "Blue"},
    {"fill": "#10B981", "border": "#065F46", "text": "#FFFFFF", "name": "Green"},
    {"fill": "#F59E0B", "border": "#92400E", "text": "#FFFFFF", "name": "Yellow"},
]


class SnakeAndLadderGUI:
    def __init__(self, root: tk.Tk, num_players: int = 2):
        self.root = root
        self.root.title("🐍 Snake & Ladder - Classic Board Game")
        self.root.resizable(False, False)

        self.num_players = num_players
        self.game = SnakeAndLadderGame(
            player_names=[f"Player {i+1}" for i in range(num_players)]
        )

        self._setup_ui()
        self.draw_board_background()
        self.draw_ladders()
        self.draw_snakes()

    def _setup_ui(self):
        # Main layout container
        self.main_container = ttk.Frame(self.root, padding=12)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # Left Side: Game Canvas
        board_frame = ttk.Frame(self.main_container, padding=2)
        board_frame.pack(side=tk.LEFT, fill=tk.BOTH)

        self.canvas = tk.Canvas(
            board_frame,
            width=BOARD_PIXELS,
            height=BOARD_PIXELS,
            bg="#FFFFFF",
            highlightthickness=2,
            highlightbackground="#475569",
        )
        self.canvas.pack()

        # Right Side: Control & Status Panel
        self.side_panel = ttk.Frame(self.main_container, padding=10, width=320)
        self.side_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.side_panel.pack_propagate(False)

        # Title
        title_label = tk.Label(
            self.side_panel,
            text="🎲 Snake & Ladder",
            font=("Segoe UI", 16, "bold"),
            fg="#1E293B",
        )
        title_label.pack(anchor="w", pady=(0, 5))

        subtitle_label = tk.Label(
            self.side_panel,
            text="Classic 100-Grid Race",
            font=("Segoe UI", 10, "italic"),
            fg="#64748B",
        )
        subtitle_label.pack(anchor="w", pady=(0, 15))

    def square_coords(self, sq: int) -> Tuple[float, float]:
        """Calculates pixel center of a square number (1-100)."""
        row, col = square_to_grid(sq)
        cx = col * TILE_SIZE + TILE_SIZE / 2
        cy = row * TILE_SIZE + TILE_SIZE / 2
        return cx, cy

    def draw_board_background(self):
        """Draws the 100 alternating colored tiles and numbers."""
        self.canvas.delete("board_tile")
        self.canvas.delete("tile_num")

        for sq in range(1, 101):
            row, col = square_to_grid(sq)
            x1 = col * TILE_SIZE
            y1 = row * TILE_SIZE
            x2 = x1 + TILE_SIZE
            y2 = y1 + TILE_SIZE

            color_idx = (row + col) % len(PASTEL_COLORS)
            fill_color = PASTEL_COLORS[color_idx]

            if sq == 100:
                fill_color = "#FEF08A"  # Gold
            elif sq == 1:
                fill_color = "#E0F2FE"  # Sky blue

            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=fill_color,
                outline="#CBD5E1",
                width=1,
                tags="board_tile",
            )

            if sq == 100:
                self.canvas.create_text(
                    x1 + 6, y1 + 6,
                    text="★ 100 WIN",
                    anchor="nw",
                    font=("Segoe UI", 9, "bold"),
                    fill="#854D0E",
                    tags="tile_num",
                )
            elif sq == 1:
                self.canvas.create_text(
                    x1 + 6, y1 + 6,
                    text="1 START",
                    anchor="nw",
                    font=("Segoe UI", 8, "bold"),
                    fill="#0369A1",
                    tags="tile_num",
                )
            else:
                self.canvas.create_text(
                    x1 + 6, y1 + 6,
                    text=str(sq),
                    anchor="nw",
                    font=("Segoe UI", 9, "bold"),
                    fill="#1E293B",
                    tags="tile_num",
                )

    def draw_ladders(self):
        """Draws classic wooden-style ladders with rails and rungs."""
        self.canvas.delete("ladder")

        for bottom_sq, top_sq in self.game.ladders.items():
            x1, y1 = self.square_coords(bottom_sq)
            x2, y2 = self.square_coords(top_sq)

            dx = x2 - x1
            dy = y2 - y1
            length = math.hypot(dx, dy)
            if length == 0:
                continue

            nx = -dy / length
            ny = dx / length
            ladder_half_width = 11

            rx1_a, ry1_a = x1 + nx * ladder_half_width, y1 + ny * ladder_half_width
            rx2_a, ry2_a = x2 + nx * ladder_half_width, y2 + ny * ladder_half_width

            rx1_b, ry1_b = x1 - nx * ladder_half_width, y1 - ny * ladder_half_width
            rx2_b, ry2_b = x2 - nx * ladder_half_width, y2 - ny * ladder_half_width

            self.canvas.create_line(
                rx1_a, ry1_a, rx2_a, ry2_a,
                fill="#B45309", width=4, capstyle=tk.ROUND, tags="ladder"
            )
            self.canvas.create_line(
                rx1_b, ry1_b, rx2_b, ry2_b,
                fill="#B45309", width=4, capstyle=tk.ROUND, tags="ladder"
            )

            num_rungs = max(3, int(length // 24))
            for i in range(1, num_rungs):
                t = i / num_rungs
                cx = x1 + dx * t
                cy = y1 + dy * t
                rung_x1, rung_y1 = cx + nx * ladder_half_width, cy + ny * ladder_half_width
                rung_x2, rung_y2 = cx - nx * ladder_half_width, cy - ny * ladder_half_width
                self.canvas.create_line(
                    rung_x1, rung_y1, rung_x2, rung_y2,
                    fill="#D97706", width=3, capstyle=tk.ROUND, tags="ladder"
                )

            self.canvas.create_text(
                x1, y1 + 14,
                text=f"🪜->{top_sq}",
                font=("Segoe UI", 8, "bold"),
                fill="#047857",
                tags="ladder",
            )

    def draw_snakes(self):
        """Draws serpentine snakes with curved bodies, head, and eyes."""
        self.canvas.delete("snake")

        for head_sq, tail_sq in self.game.snakes.items():
            hx, hy = self.square_coords(head_sq)
            tx, ty = self.square_coords(tail_sq)

            dx = tx - hx
            dy = ty - hy
            dist = math.hypot(dx, dy)
            if dist == 0:
                continue

            num_points = 24
            curve_pts = []
            nx = -dy / dist
            ny = dx / dist

            frequency = max(1.5, dist / 80)
            amplitude = min(22, dist * 0.18)

            for i in range(num_points + 1):
                t = i / num_points
                envelope = math.sin(t * math.pi)
                wave = math.sin(t * math.pi * frequency * 2) * amplitude * envelope
                px = hx + dx * t + nx * wave
                py = hy + dy * t + ny * wave
                curve_pts.extend([px, py])

            self.canvas.create_line(
                curve_pts,
                fill="#15803D",
                width=8,
                smooth=True,
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND,
                tags="snake",
            )
            self.canvas.create_line(
                curve_pts,
                fill="#4ADE80",
                width=3,
                smooth=True,
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND,
                tags="snake",
            )

            head_radius = 12
            self.canvas.create_oval(
                hx - head_radius, hy - head_radius,
                hx + head_radius, hy + head_radius,
                fill="#166534",
                outline="#14532D",
                width=2,
                tags="snake",
            )

            eye_angle = math.atan2(dy, dx) + math.pi / 2
            eye_dist = 5
            for side in (-1, 1):
                ex = hx + math.cos(eye_angle) * eye_dist * side
                ey = hy + math.sin(eye_angle) * eye_dist * side
                self.canvas.create_oval(
                    ex - 2, ey - 2, ex + 2, ey + 2,
                    fill="#FACC15", outline="#000000", width=1, tags="snake"
                )

            self.canvas.create_text(
                hx, hy - 14,
                text=f"🐍->{tail_sq}",
                font=("Segoe UI", 8, "bold"),
                fill="#DC2626",
                tags="snake",
            )

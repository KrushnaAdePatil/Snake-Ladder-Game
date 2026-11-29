"""
Snake & Ladder - Tkinter Desktop GUI
Features:
- Animated 10x10 board with custom-drawn snakes, ladders, and numbered tiles.
- Step-by-step pawn movement animations with smooth sliding along ladders and snakes.
- Interactive dice rolling & automatic simulation mode with adjustable speed.
- Live event logs and victory announcement dialog.
"""

import math
import random
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, List, Optional, Tuple

from game_engine import (
    SnakeAndLadderGame,
    Player,
    MoveResult,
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

        # Simulation states
        self.is_auto_running = False
        self.is_animating = False
        self.auto_speed_ms = 400

        # Offsets for multiple players on same tile
        self.offsets = {
            1: [(0, 0)],
            2: [(-12, 0), (12, 0)],
            3: [(-10, -10), (10, -10), (0, 12)],
            4: [(-12, -12), (12, -12), (-12, 12), (12, 12)],
        }

        self._setup_ui()
        self.draw_board_background()
        self.draw_ladders()
        self.draw_snakes()
        self.update_pawns()
        self.update_status_panel()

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
        side_panel = ttk.Frame(self.main_container, padding=10, width=320)
        side_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        side_panel.pack_propagate(False)

        # Title
        title_label = tk.Label(
            side_panel,
            text="🎲 Snake & Ladder",
            font=("Segoe UI", 16, "bold"),
            fg="#1E293B",
        )
        title_label.pack(anchor="w", pady=(0, 5))

        subtitle_label = tk.Label(
            side_panel,
            text="Classic 100-Grid Race",
            font=("Segoe UI", 10, "italic"),
            fg="#64748B",
        )
        subtitle_label.pack(anchor="w", pady=(0, 15))

        # Current Turn Info Box
        self.turn_card = tk.Frame(side_panel, bg="#F1F5F9", bd=1, relief=tk.SOLID, padx=10, pady=8)
        self.turn_card.pack(fill=tk.X, pady=(0, 10))

        self.turn_label = tk.Label(
            self.turn_card,
            text="Turn: Player 1",
            font=("Segoe UI", 12, "bold"),
            bg="#F1F5F9",
            fg="#0F172A",
        )
        self.turn_label.pack(anchor="w")

        # Dice Visual Canvas
        self.dice_canvas = tk.Canvas(
            self.turn_card, width=70, height=70, bg="#F1F5F9", highlightthickness=0
        )
        self.dice_canvas.pack(pady=5)
        self.draw_dice_face(1)

        self.dice_val_label = tk.Label(
            self.turn_card,
            text="Roll to begin!",
            font=("Segoe UI", 10, "bold"),
            bg="#F1F5F9",
            fg="#334155",
        )
        self.dice_val_label.pack()

        # Buttons Frame
        btn_frame = ttk.Frame(side_panel)
        btn_frame.pack(fill=tk.X, pady=5)

        self.btn_roll = tk.Button(
            btn_frame,
            text="🎲 Roll Dice",
            font=("Segoe UI", 11, "bold"),
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            cursor="hand2",
            padx=10,
            pady=6,
            command=self.on_roll_click,
        )
        self.btn_roll.pack(fill=tk.X, pady=2)

        self.btn_auto = tk.Button(
            btn_frame,
            text="▶ Auto Simulate",
            font=("Segoe UI", 10, "bold"),
            bg="#10B981",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            cursor="hand2",
            padx=10,
            pady=4,
            command=self.toggle_auto_simulation,
        )
        self.btn_auto.pack(fill=tk.X, pady=3)

        # Speed slider
        speed_frame = ttk.LabelFrame(side_panel, text="Simulation Speed", padding=6)
        speed_frame.pack(fill=tk.X, pady=5)

        self.speed_scale = ttk.Scale(
            speed_frame,
            from_=100,
            to=1000,
            value=400,
            orient=tk.HORIZONTAL,
            command=self.on_speed_change,
        )
        self.speed_scale.pack(fill=tk.X)

        speed_labels_frame = ttk.Frame(speed_frame)
        speed_labels_frame.pack(fill=tk.X)
        ttk.Label(speed_labels_frame, text="Fast (0.1s)", font=("Segoe UI", 8)).pack(side=tk.LEFT)
        ttk.Label(speed_labels_frame, text="Slow (1.0s)", font=("Segoe UI", 8)).pack(side=tk.RIGHT)

        # Player Standings Table
        players_group = ttk.LabelFrame(side_panel, text="Player Standings", padding=6)
        players_group.pack(fill=tk.X, pady=5)

        self.player_rows = []
        for i in range(4):
            row_frame = tk.Frame(players_group, pady=2)
            lbl_name = tk.Label(row_frame, text="", font=("Segoe UI", 9, "bold"), width=10, anchor="w")
            lbl_name.pack(side=tk.LEFT)
            lbl_pos = tk.Label(row_frame, text="", font=("Segoe UI", 9), width=8, anchor="e")
            lbl_pos.pack(side=tk.LEFT)
            lbl_stats = tk.Label(row_frame, text="", font=("Segoe UI", 8), fg="#64748B", anchor="e")
            lbl_stats.pack(side=tk.RIGHT)
            row_frame.pack(fill=tk.X)
            self.player_rows.append((row_frame, lbl_name, lbl_pos, lbl_stats))

        # Activity Log
        log_group = ttk.LabelFrame(side_panel, text="Game Activity", padding=4)
        log_group.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_text = tk.Text(
            log_group, height=6, font=("Segoe UI", 9), wrap=tk.WORD, bg="#F8FAFC", state=tk.DISABLED
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Reset & Player Count controls
        bottom_ctrls = ttk.Frame(side_panel)
        bottom_ctrls.pack(fill=tk.X, pady=(5, 0))

        ttk.Label(bottom_ctrls, text="Players:").pack(side=tk.LEFT)
        self.player_count_var = tk.IntVar(value=self.num_players)
        p_combo = ttk.Combobox(
            bottom_ctrls,
            textvariable=self.player_count_var,
            values=[2, 3, 4],
            width=3,
            state="readonly",
        )
        p_combo.pack(side=tk.LEFT, padx=5)
        p_combo.bind("<<ComboboxSelected>>", self.on_player_count_change)

        btn_reset = ttk.Button(bottom_ctrls, text="🔄 Reset Game", command=self.reset_game)
        btn_reset.pack(side=tk.RIGHT)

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

            # Alternating pastel theme
            color_idx = (row + col) % len(PASTEL_COLORS)
            fill_color = PASTEL_COLORS[color_idx]

            # Special highlight for Start (1) and Finish (100)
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

            # Square number badge
            num_color = "#1E293B"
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
                    fill=num_color,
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

            # Unit normal vector for ladder width
            nx = -dy / length
            ny = dx / length
            ladder_half_width = 11

            # Two rails
            rx1_a, ry1_a = x1 + nx * ladder_half_width, y1 + ny * ladder_half_width
            rx2_a, ry2_a = x2 + nx * ladder_half_width, y2 + ny * ladder_half_width

            rx1_b, ry1_b = x1 - nx * ladder_half_width, y1 - ny * ladder_half_width
            rx2_b, ry2_b = x2 - nx * ladder_half_width, y2 - ny * ladder_half_width

            # Draw rails (Golden/Amber)
            self.canvas.create_line(
                rx1_a, ry1_a, rx2_a, ry2_a,
                fill="#B45309", width=4, capstyle=tk.ROUND, tags="ladder"
            )
            self.canvas.create_line(
                rx1_b, ry1_b, rx2_b, ry2_b,
                fill="#B45309", width=4, capstyle=tk.ROUND, tags="ladder"
            )

            # Draw rungs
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

            # Badge indicator at base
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

            # Generate wavy curve points between head and tail
            num_points = 24
            curve_pts = []
            nx = -dy / dist
            ny = dx / dist

            frequency = max(1.5, dist / 80)
            amplitude = min(22, dist * 0.18)

            for i in range(num_points + 1):
                t = i / num_points
                # Attenuate amplitude near endpoints
                envelope = math.sin(t * math.pi)
                wave = math.sin(t * math.pi * frequency * 2) * amplitude * envelope
                px = hx + dx * t + nx * wave
                py = hy + dy * t + ny * wave
                curve_pts.extend([px, py])

            # Snake body (Emerald green outer with light inner stripe)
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

            # Snake Head
            head_radius = 12
            self.canvas.create_oval(
                hx - head_radius, hy - head_radius,
                hx + head_radius, hy + head_radius,
                fill="#166534",
                outline="#14532D",
                width=2,
                tags="snake",
            )

            # Eyes
            eye_angle = math.atan2(dy, dx) + math.pi / 2
            eye_dist = 5
            for side in (-1, 1):
                ex = hx + math.cos(eye_angle) * eye_dist * side
                ey = hy + math.sin(eye_angle) * eye_dist * side
                self.canvas.create_oval(
                    ex - 2, ey - 2, ex + 2, ey + 2,
                    fill="#FACC15", outline="#000000", width=1, tags="snake"
                )

            # Badge indicator at head
            self.canvas.create_text(
                hx, hy - 14,
                text=f"🐍->{tail_sq}",
                font=("Segoe UI", 8, "bold"),
                fill="#DC2626",
                tags="snake",
            )

    def draw_dice_face(self, val: int):
        """Draws a clean dice face with pips on the dice canvas."""
        self.dice_canvas.delete("all")
        # Dice background box with rounded corners
        w, h = 60, 60
        ox, oy = 5, 5
        self.dice_canvas.create_rectangle(
            ox, oy, ox + w, oy + h,
            fill="#FFFFFF",
            outline="#94A3B8",
            width=2,
        )

        # Pip positions
        pip_map = {
            1: [(30, 30)],
            2: [(18, 18), (42, 42)],
            3: [(18, 18), (30, 30), (42, 42)],
            4: [(18, 18), (42, 18), (18, 42), (42, 42)],
            5: [(18, 18), (42, 18), (30, 30), (18, 42), (42, 42)],
            6: [(18, 16), (42, 16), (18, 30), (42, 30), (18, 44), (42, 44)],
        }
        pips = pip_map.get(val, [])
        for px, py in pips:
            r = 4.5
            self.dice_canvas.create_oval(
                ox + px - r, oy + py - r,
                ox + px + r, oy + py + r,
                fill="#DC2626" if val == 1 else "#1E293B",
                outline="",
            )

    def update_pawns(self):
        """Draws all player pawns at their current positions."""
        self.canvas.delete("pawn")

        # Group players by position
        pos_groups: Dict[int, List[Player]] = {}
        for p in self.game.players:
            pos_groups.setdefault(p.position, []).append(p)

        for pos, players_here in pos_groups.items():
            count = len(players_here)
            offset_list = self.offsets.get(count, self.offsets[4])

            for idx, p in enumerate(players_here):
                palette = PLAYER_PALETTES[(p.id - 1) % len(PLAYER_PALETTES)]
                ox, oy = offset_list[idx % len(offset_list)]

                if pos == 0:
                    # Off-board waiting area (bottom-left area)
                    cx = 24 + (p.id - 1) * 22
                    cy = BOARD_PIXELS - 12
                else:
                    scx, scy = self.square_coords(pos)
                    cx = scx + ox
                    cy = scy + oy

                radius = 12
                # Pawn shadow
                self.canvas.create_oval(
                    cx - radius + 2, cy - radius + 3,
                    cx + radius + 2, cy + radius + 3,
                    fill="#94A3B8",
                    outline="",
                    tags="pawn",
                )
                # Pawn body
                self.canvas.create_oval(
                    cx - radius, cy - radius,
                    cx + radius, cy + radius,
                    fill=palette["fill"],
                    outline=palette["border"],
                    width=2,
                    tags="pawn",
                )
                # Pawn label
                self.canvas.create_text(
                    cx, cy,
                    text=f"P{p.id}",
                    font=("Segoe UI", 8, "bold"),
                    fill=palette["text"],
                    tags="pawn",
                )

    def log_message(self, msg: str):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def update_status_panel(self, last_move: Optional[MoveResult] = None):
        # Update current turn indicator
        curr_p = self.game.current_player
        palette = PLAYER_PALETTES[(curr_p.id - 1) % len(PLAYER_PALETTES)]

        if self.game.is_game_over:
            self.turn_label.config(
                text=f"🏆 {self.game.winner.name} Wins!", fg="#D97706"
            )
            self.turn_card.config(bg="#FEF3C7")
            self.btn_roll.config(state=tk.DISABLED)
            self.btn_auto.config(state=tk.DISABLED, text="▶ Auto Simulate")
            self.is_auto_running = False
        else:
            self.turn_label.config(
                text=f"Turn: {curr_p.name}", fg=palette["fill"]
            )
            self.turn_card.config(bg="#F1F5F9")
            self.btn_roll.config(state=tk.NORMAL if not self.is_animating else tk.DISABLED)

        # Update standings list
        for i, row_data in enumerate(self.player_rows):
            row_frame, lbl_name, lbl_pos, lbl_stats = row_data
            if i < len(self.game.players):
                p = self.game.players[i]
                p_pal = PLAYER_PALETTES[i]
                row_frame.pack(fill=tk.X)
                lbl_name.config(text=p.name, fg=p_pal["fill"])
                lbl_pos.config(text=f"Sq: {p.position}" if p.position > 0 else "Off-board")
                lbl_stats.config(text=f"🪜{p.ladders_climbed}  🐍{p.snakes_bitten}")
            else:
                row_frame.pack_forget()

    def on_roll_click(self):
        if self.is_animating or self.game.is_game_over:
            return
        self.execute_turn()

    def execute_turn(self):
        if self.game.is_game_over:
            return

        self.is_animating = True
        self.btn_roll.config(state=tk.DISABLED)

        # 1. Animate dice tumbling (3 rapid rolls)
        def roll_animation(step=0):
            if step < 4:
                temp_roll = random.randint(1, 6)
                self.draw_dice_face(temp_roll)
                self.root.after(50, lambda: roll_animation(step + 1))
            else:
                # Actual game move
                move = self.game.play_turn()
                self.draw_dice_face(move.dice_roll)
                self.dice_val_label.config(text=f"Rolled a {move.dice_roll}!")
                self.log_message(f"🎲 {move.message}")
                # Animate pawn moving
                self.animate_pawn_movement(move)

        roll_animation()

    def animate_pawn_movement(self, move: MoveResult):
        """Animates step-by-step movement then transitions for snakes/ladders."""
        start_sq = move.start_pos
        inter_sq = move.intermediate_pos
        final_sq = move.final_pos
        player = move.player

        # If overshoot, no move needed
        if move.event == "overshoot":
            self.finish_turn(move)
            return

        # Intermediate steps from start_sq to inter_sq
        steps = []
        if start_sq < inter_sq:
            for s in range(start_sq + 1, inter_sq + 1):
                steps.append(s)

        def step_animation(step_idx=0):
            if step_idx < len(steps):
                player.position = steps[step_idx]
                self.update_pawns()
                self.root.after(80, lambda: step_animation(step_idx + 1))
            else:
                # Reached intermediate square. Check snake or ladder glide
                if move.event in ("snake", "ladder"):
                    self.root.after(200, lambda: self.animate_glide(player, inter_sq, final_sq, move))
                else:
                    self.finish_turn(move)

        step_animation()

    def animate_glide(self, player: Player, from_sq: int, to_sq: int, move: MoveResult):
        """Smoothly glides pawn from snake head to tail, or ladder bottom to top."""
        glide_frames = 8

        def glide_step(frame=0):
            if frame <= glide_frames:
                # Interpolate positions
                t = frame / glide_frames
                x1, y1 = self.square_coords(from_sq)
                x2, y2 = self.square_coords(to_sq)
                cur_x = x1 + (x2 - x1) * t
                cur_y = y1 + (y2 - y1) * t

                self.canvas.delete("gliding_pawn")
                pal = PLAYER_PALETTES[(player.id - 1) % len(PLAYER_PALETTES)]
                self.canvas.create_oval(
                    cur_x - 12, cur_y - 12, cur_x + 12, cur_y + 12,
                    fill=pal["fill"], outline=pal["border"], width=2,
                    tags="gliding_pawn"
                )
                self.root.after(30, lambda: glide_step(frame + 1))
            else:
                self.canvas.delete("gliding_pawn")
                player.position = to_sq
                self.update_pawns()
                self.finish_turn(move)

        glide_step()

    def finish_turn(self, move: MoveResult):
        self.is_animating = False
        self.update_pawns()
        self.update_status_panel(move)

        if self.game.is_game_over:
            self.show_winner_popup()
            return

        # If auto simulation active, schedule next turn
        if self.is_auto_running:
            self.root.after(self.auto_speed_ms, self.execute_turn)

    def toggle_auto_simulation(self):
        if self.is_auto_running:
            self.is_auto_running = False
            self.btn_auto.config(text="▶ Auto Simulate", bg="#10B981")
        else:
            if self.game.is_game_over:
                self.reset_game()
            self.is_auto_running = True
            self.btn_auto.config(text="⏸ Pause", bg="#F59E0B")
            if not self.is_animating:
                self.execute_turn()

    def on_speed_change(self, val):
        # Scale runs from 100ms (fast) to 1000ms (slow)
        self.auto_speed_ms = int(float(val))

    def on_player_count_change(self, event=None):
        new_count = self.player_count_var.get()
        if new_count != self.num_players:
            self.num_players = new_count
            self.reset_game()

    def reset_game(self):
        self.is_auto_running = False
        self.is_animating = False
        self.btn_auto.config(text="▶ Auto Simulate", bg="#10B981")
        self.btn_roll.config(state=tk.NORMAL)
        self.game = SnakeAndLadderGame(
            player_names=[f"Player {i+1}" for i in range(self.num_players)]
        )
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.log_message("🔄 Game reset. Ready for a new match!")
        self.dice_val_label.config(text="Roll to begin!")
        self.draw_dice_face(1)
        self.update_pawns()
        self.update_status_panel()

    def show_winner_popup(self):
        winner = self.game.winner
        msg = (
            f"🎉 Congratulations {winner.name}!\n\n"
            f"You reached square 100 and won the game in {winner.rolls_count} rolls!\n"
            f"🪜 Ladders Climbed: {winner.ladders_climbed}\n"
            f"🐍 Snakes Bitten: {winner.snakes_bitten}\n\n"
            "Would you like to play another match?"
        )
        if messagebox.askyesno("🏆 We Have a Winner!", msg):
            self.reset_game()


def run_gui():
    root = tk.Tk()
    app = SnakeAndLadderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    run_gui()

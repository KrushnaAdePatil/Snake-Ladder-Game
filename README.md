# 🐍 Snake & Ladder Game 🪜

A complete, digital implementation of the classic **Snake & Ladder** board game featuring:
1. **Terminal Live Board (CLI)** with ANSI colors, live ASCII grid updates, ASCII dice faces, and step-by-step or automated simulation.
2. **Desktop Graphical Interface (Tkinter GUI)** with custom-drawn canvas, animated sliding pawns along ladders and snakes, 3D dice, and control options.
3. **Modern Interactive Web GUI (`index.html`)** with HTML5 Canvas, synthesized Web Audio sound effects, smooth 60fps pawn animations, and victory celebration modals.

---

## 🎯 Features

- **Standard 1-100 Serpentine Grid**: Proper 10x10 alternating rows layout (1 at bottom-left to 100 at top-left).
- **Classic Ladders & Snakes**:
  - **Ladders**: `4 -> 14`, `9 -> 31`, `20 -> 38`, `28 -> 84`, `40 -> 59`, `51 -> 67`, `63 -> 81`, `71 -> 91`
  - **Snakes**: `17 -> 7`, `54 -> 34`, `62 -> 19`, `64 -> 60`, `87 -> 24`, `93 -> 73`, `95 -> 75`, `99 -> 78`
- **Authentic Rules**:
  - Exact roll to win: Players on square 98 who roll 4 stay at 98.
  - Bonus turn on rolling a 6.
- **Multiple Players**: Supports 2 to 4 players with distinctive colored tokens and multi-pawn stacking offsets.
- **Automated Simulation**: Watch AI players roll and race automatically with configurable turn delays.
- **Winner Announcement & Statistics**: Displays total turns, rolls, ladders climbed, and snakes encountered.

---

## 🚀 Quick Start

### 1. Terminal Mode (Interactive & Auto Simulation)

Run an interactive turn-by-turn game in your console:
```bash
python main.py
```
*(Press `Enter` to roll the dice on each player's turn).*

Run an **automatic simulation** with live board animations:
```bash
python main.py --auto
```

Customize simulation delay and player count:
```bash
python main.py --auto --delay 0.3 --players 4
```

---

### 2. Desktop GUI (Tkinter)

Launch the full desktop graphical interface:
```bash
python main.py --gui
```
Or directly:
```bash
python gui_game.py
```

**GUI Features:**
- Custom canvas board with illustrated wooden ladders and serpentine snakes.
- Smooth step-by-step pawn hops and ladder/snake glide transitions.
- Interactive "Roll Dice" button with 3D dice tumbling animation.
- "Auto Simulate" toggle with speed control slider.
- Live standings table and game activity feed.

---

### 3. Interactive Web GUI (Browser)

Open the browser version instantly:
```bash
python main.py --web
```
Or double-click `index.html` directly in any browser.

**Web Features:**
- Standalone zero-dependency HTML5 Canvas.
- Built-in sound effects (dice rattling, step ticks, ladder climb arpeggios, snake hiss, victory fanfare) via Web Audio API.
- Fully responsive on mobile and desktop.
- Keyboard support: Press `Spacebar` to roll dice.

---

## 🧪 Running Unit Tests

Run the built-in test suite:
```bash
python -m unittest test_game.py -v
```

---

## 📁 Project Structure

```
Snake & Ladder/
│
├── game_engine.py      # Core rules, player tracking, and coordinate mapping
├── terminal_game.py    # Terminal live board renderer and CLI runner
├── gui_game.py         # Tkinter desktop graphical interface
├── index.html          # Web-based interactive GUI with sounds and animations
├── main.py             # Unified command-line launcher
├── test_game.py        # Unit test suite verifying game logic and edge cases
└── README.md           # Documentation and user guide
```

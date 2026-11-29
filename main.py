"""
Snake & Ladder Game - Main Launcher
Provides unified access to:
  1. Terminal Live Board Mode (CLI)
  2. Desktop Tkinter GUI Mode (--gui)
  3. Interactive Web GUI Mode (--web)
"""

import argparse
import sys
import webbrowser
import os
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Classic Snake & Ladder Game - Digital Simulation & Interactive Play",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                     # Start interactive Terminal game
  python main.py --auto              # Run automatic simulation in Terminal
  python main.py --auto --delay 0.3  # Automatic simulation with custom delay
  python main.py --gui               # Launch the Desktop Tkinter GUI
  python main.py --web               # Launch the modern interactive Web GUI in browser
  python main.py --players 4         # Play with 4 players
        """,
    )

    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--gui",
        action="store_true",
        help="Launch desktop graphical interface (Tkinter)",
    )
    mode_group.add_argument(
        "--web",
        action="store_true",
        help="Open modern interactive web version in default browser",
    )

    parser.add_argument(
        "--auto",
        action="store_true",
        help="Auto-simulate game turns (Terminal mode)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="Delay in seconds between turns in auto mode (default: 0.5s)",
    )
    parser.add_argument(
        "--players",
        type=int,
        default=2,
        choices=[2, 3, 4],
        help="Number of players (2 to 4, default: 2)",
    )

    args = parser.parse_args()

    # Route based on selected mode
    if args.gui:
        try:
            from gui_game import run_gui
            print("Launching Snake & Ladder Desktop GUI...")
            run_gui()
        except ImportError as e:
            print(f"Error launching GUI: {e}")
            sys.exit(1)

    elif args.web:
        web_file = Path(__file__).parent / "index.html"
        if web_file.exists():
            print(f"Opening interactive Web GUI: {web_file.resolve()}")
            webbrowser.open(web_file.resolve().as_uri())
        else:
            print("Error: index.html not found.")
            sys.exit(1)

    else:
        # Default: Terminal Live Game
        from terminal_game import run_terminal_game
        run_terminal_game(
            num_players=args.players,
            auto_mode=args.auto,
            delay_sec=args.delay,
        )


if __name__ == "__main__":
    main()

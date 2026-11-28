"""
Comprehensive unit tests for Snake & Ladder game engine.
"""

import unittest
from game_engine import (
    SnakeAndLadderGame,
    square_to_grid,
    grid_to_square,
    DEFAULT_SNAKES,
    DEFAULT_LADDERS,
)


class TestSnakeAndLadderEngine(unittest.TestCase):
    def test_coordinate_mapping(self):
        # Square 1: bottom-left -> row 9, col 0
        self.assertEqual(square_to_grid(1), (9, 0))
        self.assertEqual(grid_to_square(9, 0), 1)

        # Square 10: bottom-right -> row 9, col 9
        self.assertEqual(square_to_grid(10), (9, 9))
        self.assertEqual(grid_to_square(9, 9), 10)

        # Square 11: row above 10 -> row 8, col 9 (reverses direction)
        self.assertEqual(square_to_grid(11), (8, 9))
        self.assertEqual(grid_to_square(8, 9), 11)

        # Square 20: row 8, col 0
        self.assertEqual(square_to_grid(20), (8, 0))
        self.assertEqual(grid_to_square(8, 0), 20)

        # Square 21: row 7, col 0
        self.assertEqual(square_to_grid(21), (7, 0))
        self.assertEqual(grid_to_square(7, 0), 21)

        # Square 100: top-left -> row 0, col 0
        self.assertEqual(square_to_grid(91), (0, 9))
        self.assertEqual(square_to_grid(100), (0, 0))
        self.assertEqual(grid_to_square(0, 0), 100)

        # Full round-trip for all 100 squares
        for sq in range(1, 101):
            r, c = square_to_grid(sq)
            self.assertEqual(grid_to_square(r, c), sq)

    def test_invalid_coordinates(self):
        with self.assertRaises(ValueError):
            square_to_grid(0)
        with self.assertRaises(ValueError):
            square_to_grid(101)

    def test_initial_state(self):
        game = SnakeAndLadderGame(player_names=["Alice", "Bob"])
        self.assertEqual(len(game.players), 2)
        self.assertEqual(game.players[0].position, 0)
        self.assertEqual(game.players[1].position, 0)
        self.assertFalse(game.is_game_over)
        self.assertIsNone(game.winner)
        self.assertEqual(game.current_player.name, "Alice")

    def test_normal_movement(self):
        game = SnakeAndLadderGame(player_names=["Alice", "Bob"], extra_turn_on_six=False)
        res = game.play_turn(forced_roll=3)
        self.assertEqual(res.player.name, "Alice")
        self.assertEqual(res.dice_roll, 3)
        self.assertEqual(res.final_pos, 3)
        self.assertEqual(game.players[0].position, 3)
        self.assertEqual(game.current_player.name, "Bob")

    def test_ladder_climb(self):
        # 4 -> 14
        game = SnakeAndLadderGame(player_names=["Alice", "Bob"], extra_turn_on_six=False)
        res = game.play_turn(forced_roll=4)
        self.assertEqual(res.event, "ladder")
        self.assertEqual(res.intermediate_pos, 4)
        self.assertEqual(res.final_pos, 14)
        self.assertEqual(game.players[0].position, 14)
        self.assertEqual(game.players[0].ladders_climbed, 1)

    def test_snake_bite(self):
        # 17 -> 7
        game = SnakeAndLadderGame(player_names=["Alice", "Bob"], extra_turn_on_six=False)
        game.players[0].position = 14
        res = game.play_turn(forced_roll=3)
        self.assertEqual(res.event, "snake")
        self.assertEqual(res.start_pos, 14)
        self.assertEqual(res.intermediate_pos, 17)
        self.assertEqual(res.final_pos, 7)
        self.assertEqual(game.players[0].position, 7)
        self.assertEqual(game.players[0].snakes_bitten, 1)

    def test_exact_roll_to_win(self):
        game = SnakeAndLadderGame(player_names=["Alice"], exact_roll_to_win=True)
        game.players[0].position = 98

        # Roll 3 -> 98 + 3 = 101 > 100 -> stays at 98
        res = game.play_turn(forced_roll=3)
        self.assertEqual(res.event, "overshoot")
        self.assertEqual(game.players[0].position, 98)
        self.assertFalse(game.is_game_over)

        # Roll 2 -> 98 + 2 = 100 -> Wins!
        res2 = game.play_turn(forced_roll=2)
        self.assertEqual(res2.event, "win")
        self.assertEqual(game.players[0].position, 100)
        self.assertTrue(game.is_game_over)
        self.assertEqual(game.winner.name, "Alice")

    def test_winning_on_six_does_not_grant_extra_turn(self):
        # Player at 94 rolls 6 -> 100 win. Game ends immediately.
        game = SnakeAndLadderGame(player_names=["Alice", "Bob"], extra_turn_on_six=True)
        game.players[0].position = 94
        res = game.play_turn(forced_roll=6)
        self.assertEqual(res.event, "win")
        self.assertTrue(game.is_game_over)
        self.assertEqual(game.winner.name, "Alice")
        self.assertFalse(res.extra_turn)

        # Subsequent play_turn should raise ValueError
        with self.assertRaises(ValueError):
            game.play_turn()

    def test_extra_turn_on_six(self):
        game = SnakeAndLadderGame(player_names=["Alice", "Bob"], extra_turn_on_six=True)
        res = game.play_turn(forced_roll=6)
        self.assertTrue(res.extra_turn)
        self.assertEqual(game.current_player.name, "Alice")  # Still Alice's turn!

        # Next roll is a 2
        res2 = game.play_turn(forced_roll=2)
        self.assertFalse(res2.extra_turn)
        self.assertEqual(game.current_player.name, "Bob")  # Now Bob's turn!

    def test_four_players_rotation(self):
        game = SnakeAndLadderGame(player_names=["P1", "P2", "P3", "P4"], extra_turn_on_six=False)
        self.assertEqual(game.current_player.name, "P1")
        game.play_turn(forced_roll=1)
        self.assertEqual(game.current_player.name, "P2")
        game.play_turn(forced_roll=1)
        self.assertEqual(game.current_player.name, "P3")
        game.play_turn(forced_roll=1)
        self.assertEqual(game.current_player.name, "P4")
        game.play_turn(forced_roll=1)
        self.assertEqual(game.current_player.name, "P1")

    def test_game_reset(self):
        game = SnakeAndLadderGame(player_names=["Alice", "Bob"], extra_turn_on_six=False)
        game.play_turn(forced_roll=5)
        game.play_turn(forced_roll=2)
        self.assertGreater(game.players[0].position, 0)
        self.assertGreater(game.players[1].position, 0)

        game.reset()
        self.assertEqual(game.players[0].position, 0)
        self.assertEqual(game.players[1].position, 0)
        self.assertEqual(game.current_player_idx, 0)
        self.assertEqual(len(game.history), 0)
        self.assertIsNone(game.winner)
        self.assertFalse(game.is_game_over)


if __name__ == "__main__":
    unittest.main()

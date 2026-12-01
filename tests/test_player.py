import unittest
from lasertag.game.player import Player


class PlayerRulesTests(unittest.TestCase):
    def test_hit_reduces_one_health_and_grants_three_seconds(self):
        player = Player("p", "Player", 0, 50, 50)
        self.assertTrue(player.apply_hit(10, 1, 3))
        self.assertEqual(player.health, 49)
        self.assertTrue(player.is_protected(12.9))
        self.assertFalse(player.can_shoot(12.9))
        self.assertFalse(player.apply_hit(12.9))
        self.assertEqual(player.health, 49)
        self.assertTrue(player.can_shoot(13.0))

    def test_movement_is_not_gated_by_protection(self):
        player = Player("p", "Player", 0)
        player.apply_hit(10)
        self.assertFalse(player.can_shoot(11))
        self.assertTrue(player.is_protected(11))
        # Movement is deliberately controlled by the app, not can_shoot().

    def test_zero_health_eliminates_player_permanently(self):
        player = Player("p", "Player", 0, 1, 1)
        self.assertTrue(player.apply_hit(0))
        self.assertTrue(player.eliminated)
        self.assertFalse(player.can_shoot(10))
        self.assertFalse(player.apply_hit(10))

    def test_can_move_during_protection(self):
        player = Player("p", "Player", 0)
        player.apply_hit(10)
        self.assertTrue(player.is_protected(11))
        self.assertTrue(player.can_move())
        self.assertFalse(player.can_shoot(11))
        self.assertFalse(player.can_move() is False)

    def test_invalid_damage_rejected(self):
        player = Player("p", "Player", 0)
        with self.assertRaises(ValueError):
            player.apply_hit(1, 0)


if __name__ == "__main__":
    unittest.main()

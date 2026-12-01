import unittest
from lasertag.game.mvp import calculate_mvp_score


class MvpTests(unittest.TestCase):
    def test_score_rewards_hits_assists_and_rescues(self):
        self.assertEqual(
            calculate_mvp_score(shots_hit=5, shots_fired=8, deaths=1, assists=2, rescues=1),
            59.0,
        )

    def test_invalid_stats_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_mvp_score(shots_hit=3, shots_fired=2, deaths=0)


if __name__ == "__main__":
    unittest.main()

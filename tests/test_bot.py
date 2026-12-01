import unittest
from lasertag.ai.bot import BotBrain


class BotBrainTests(unittest.TestCase):
    def test_movement_vector_is_normalized(self):
        brain = BotBrain("medium")
        x, y = brain.movement_vector(3, 4, 0.7)
        self.assertAlmostEqual((x * x + y * y) ** 0.5, 1.0)

    def test_bot_difficulty_changes_accuracy_tuning(self):
        easy = BotBrain("easy")
        hard = BotBrain("hard")
        self.assertLess(easy.tuning["accuracy"], hard.tuning["accuracy"])
        self.assertLess(easy.tuning["speed"], hard.tuning["speed"])


if __name__ == "__main__":
    unittest.main()

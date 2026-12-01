"""Difficulty-aware offline bot decision and movement helpers."""
import math
import random

from lasertag.ai.difficulty import get_difficulty


class BotBrain:
    def __init__(self, difficulty="medium"):
        self.tuning = get_difficulty(difficulty)
        self.cooldown = random.uniform(0.2, 1.0)

    def should_fire(self, dt: float, visible_enemy: bool) -> bool:
        if not visible_enemy:
            return False
        self.cooldown -= max(0.0, dt)
        if self.cooldown > 0:
            return False
        self.cooldown = self.tuning["reaction"]
        return random.random() < self.tuning["accuracy"]

    def movement_vector(self, dx: float, dy: float, phase: float = 0.0) -> tuple[float, float]:
        """Move toward a target while strafing to avoid standing still."""
        distance = math.hypot(dx, dy)
        if distance < 1e-6:
            return (0.0, 0.0)
        forward_x, forward_y = dx / distance, dy / distance
        strafe = math.sin(phase) * 0.45
        x = forward_x - forward_y * strafe
        y = forward_y + forward_x * strafe
        length = math.hypot(x, y)
        return (x / length, y / length)

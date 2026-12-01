"""Player state and combat statistics independent of the renderer."""
from dataclasses import dataclass, field


@dataclass
class Player:
    player_id: str
    name: str
    team_id: int
    health: int = 50
    max_health: int = 50
    eliminated: bool = False
    protected_until: float = 0.0
    shots_hit: int = 0
    shots_missed: int = 0
    shots_fired: int = 0
    deaths: int = 0
    kills: int = 0
    score: int = 0
    metadata: dict = field(default_factory=dict)

    def is_protected(self, now: float) -> bool:
        return now < self.protected_until

    def apply_hit(self, now: float, damage: int = 1, protection_seconds: float = 3.0) -> bool:
        """Apply one valid hit; returns False while eliminated or protected."""
        if self.eliminated or self.is_protected(now):
            return False
        if damage < 1:
            raise ValueError("damage must be at least 1")
        if protection_seconds < 0:
            raise ValueError("protection_seconds cannot be negative")
        self.health = max(0, self.health - damage)
        self.protected_until = now + protection_seconds
        if self.health == 0:
            self.eliminated = True
            self.deaths += 1
        return True

    def can_move(self) -> bool:
        """Protection blocks shooting and incoming hits, never movement."""
        return not self.eliminated

    def can_shoot(self, now: float) -> bool:
        return not self.eliminated and not self.is_protected(now)

    @property
    def accuracy(self) -> float:
        """Enemy-hit accuracy as a percentage; zero before the first shot."""
        return 100.0 * self.shots_hit / self.shots_fired if self.shots_fired else 0.0

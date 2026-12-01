"""Player state independent of the renderer."""
from dataclasses import dataclass, field

@dataclass
class Player:
 player_id: str
 name: str
 team_id: int
 health: int=50
 max_health: int=50
 eliminated: bool=False
 protected_until: float=0.0
 shots_hit: int=0
 shots_missed: int=0
 deaths: int=0
 metadata: dict=field(default_factory=dict)

 def is_protected(self, now: float) -> bool:
  return now < self.protected_until

 def apply_hit(self, now: float, damage: int=1, protection_seconds: float=3.0) -> bool:
  if self.eliminated or self.is_protected(now): return False
  self.health=max(0,self.health-damage)
  self.protected_until=now+protection_seconds
  if self.health==0:
   self.eliminated=True
   self.deaths+=1
  return True

 def can_shoot(self, now: float) -> bool:
  return not self.eliminated and not self.is_protected(now)

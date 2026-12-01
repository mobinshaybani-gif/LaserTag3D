"""Small deterministic interface for offline bot behavior."""
import random
from lasertag.ai.difficulty import get_difficulty

class BotBrain:
 def __init__(self,difficulty="medium"):
  self.tuning=get_difficulty(difficulty)
  self.cooldown=random.uniform(0.2,1.0)
 def should_fire(self,dt: float,visible_enemy: bool) -> bool:
  if not visible_enemy: return False
  self.cooldown-=dt
  if self.cooldown>0: return False
  self.cooldown=self.tuning["reaction"]
  return random.random()<self.tuning["accuracy"]

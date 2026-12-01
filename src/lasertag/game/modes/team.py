"""Team score mode."""
from lasertag.game.modes.base import GameMode
class TeamMode(GameMode):
 name="team"
 def on_match_start(self,match): return None
 def on_tick(self,match,dt): match.update(dt)

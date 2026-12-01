"""Bomb mode placeholder pending confirmation of the defuse outcome."""
from lasertag.game.modes.team import TeamMode
class BombMode(TeamMode):
 name="bomb"
 def on_match_start(self,match):
  raise NotImplementedError("Bomb win conditions need confirmation; see docs/DECISIONS.md")

"""Capture-the-flag placeholder pending objective rule decisions."""
from lasertag.game.modes.team import TeamMode
class CaptureFlagMode(TeamMode):
 name="capture_flag"
 def on_match_start(self,match):
  raise NotImplementedError("Flag count and capture win condition are not finalized; see docs/DECISIONS.md")

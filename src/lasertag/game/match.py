"""Match timer and winner selection."""
from dataclasses import dataclass,field
from lasertag.game.player import Player
from lasertag.game.team import Team

@dataclass
class Match:
 duration_seconds: int
 teams: dict[int,Team]=field(default_factory=dict)
 players: dict[str,Player]=field(default_factory=dict)
 elapsed_seconds: float=0.0
 finished: bool=False

 def add_player(self,player: Player) -> None:
  if player.player_id in self.players: raise ValueError(f"duplicate player id: {player.player_id}")
  self.players[player.player_id]=player

 def update(self,dt: float) -> None:
  if self.finished: return
  self.elapsed_seconds+=max(0.0,dt)
  if self.duration_seconds>0 and self.elapsed_seconds>=self.duration_seconds: self.finished=True

 def winner(self) -> Team | None:
  if not self.teams: return None
  high=max(team.score for team in self.teams.values())
  winners=[team for team in self.teams.values() if team.score==high]
  return winners[0] if len(winners)==1 else None

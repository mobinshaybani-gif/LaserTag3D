"""Team scoring rules."""
from lasertag.game.player import Player
from lasertag.game.team import Team

def award_hit(shooter: Player,target: Player,teams: dict[int,Team],
              enemy_points: int=25,friendly_penalty: int=-15) -> int:
 delta=enemy_points if shooter.team_id != target.team_id else friendly_penalty
 teams[shooter.team_id].add_score(delta)
 if shooter.team_id != target.team_id: shooter.shots_hit+=1
 return delta

"""Team scoring rules."""
from lasertag.game.player import Player
from lasertag.game.team import Team


def award_hit(
    shooter: Player,
    target: Player,
    teams: dict[int, Team],
    enemy_points: int = 10,
    friendly_penalty: int = -6,
) -> int:
    """Award points for a valid hit and update the shooter's combat stats."""
    if shooter.player_id == target.player_id:
        raise ValueError("a player cannot hit themselves")
    if shooter.team_id not in teams:
        raise KeyError(f"unknown shooter team: {shooter.team_id}")
    if target.team_id not in teams:
        raise KeyError(f"unknown target team: {target.team_id}")
    if shooter.team_id != target.team_id:
        delta = enemy_points
        shooter.shots_hit += 1
    else:
        delta = friendly_penalty
        shooter.shots_missed += 1
    shooter.score += delta
    teams[shooter.team_id].add_score(delta)
    return delta

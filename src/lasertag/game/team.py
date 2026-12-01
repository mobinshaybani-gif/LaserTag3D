"""Team score container."""
from dataclasses import dataclass

@dataclass
class Team:
 team_id: int
 name: str
 score: int=0

 def add_score(self, points: int) -> None:
  self.score+=points

"""Room capacity model; socket transport is not implemented yet."""
from dataclasses import dataclass,field
@dataclass
class Room:
 code: str
 host_id: str
 capacity: int
 players: list[str]=field(default_factory=list)
 started: bool=False
 def join(self,player_id: str):
  if self.started: raise ValueError("match already started")
  if player_id in self.players: return
  if len(self.players)>=self.capacity: raise ValueError("room is full")
  self.players.append(player_id)
 def can_start(self) -> bool:
  return len(self.players)==self.capacity

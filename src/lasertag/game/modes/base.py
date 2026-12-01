"""Abstract mode contract."""
from abc import ABC,abstractmethod
class GameMode(ABC):
 name="base"
 @abstractmethod
 def on_match_start(self,match): ...
 @abstractmethod
 def on_tick(self,match,dt: float): ...

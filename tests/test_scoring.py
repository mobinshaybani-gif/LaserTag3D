import unittest
from lasertag.game.player import Player
from lasertag.game.scoring import award_hit
from lasertag.game.team import Team
class ScoringTests(unittest.TestCase):
 def setUp(self):
  self.teams={0:Team(0,"BLUE"),1:Team(1,"RED")}
  self.blue=Player("b","Blue",0); self.red=Player("r","Red",1)
 def test_enemy_hit_awards_25(self):
  self.assertEqual(award_hit(self.blue,self.red,self.teams),25)
  self.assertEqual(self.teams[0].score,25)
 def test_friendly_fire_penalty_is_minus_15(self):
  mate=Player("b2","Blue 2",0)
  self.assertEqual(award_hit(self.blue,mate,self.teams),-15)
  self.assertEqual(self.teams[0].score,-15)
if __name__=="__main__": unittest.main()

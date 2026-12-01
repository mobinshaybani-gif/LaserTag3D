import unittest
from lasertag.game.player import Player
class PlayerRulesTests(unittest.TestCase):
 def test_hit_reduces_one_health_and_grants_three_seconds(self):
  p=Player("p","Player",0,50,50)
  self.assertTrue(p.apply_hit(10,1,3)); self.assertEqual(p.health,49)
  self.assertTrue(p.is_protected(12.9)); self.assertFalse(p.apply_hit(12.9))
  self.assertEqual(p.health,49)
 def test_zero_health_eliminates_player_permanently(self):
  p=Player("p","Player",0,1,1)
  self.assertTrue(p.apply_hit(0)); self.assertTrue(p.eliminated)
  self.assertFalse(p.can_shoot(10)); self.assertFalse(p.apply_hit(10))
if __name__=="__main__": unittest.main()

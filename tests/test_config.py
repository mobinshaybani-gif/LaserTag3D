import copy
import unittest
from lasertag.core.config import DEFAULTS,validate_settings
class ConfigTests(unittest.TestCase):
 def test_default_settings_are_valid(self):
  self.assertEqual(validate_settings(copy.deepcopy(DEFAULTS))["game"]["health"],50)
 def test_more_than_twenty_players_is_rejected(self):
  config=copy.deepcopy(DEFAULTS); config["game"]["max_players"]=21
  with self.assertRaises(ValueError): validate_settings(config)
if __name__=="__main__": unittest.main()

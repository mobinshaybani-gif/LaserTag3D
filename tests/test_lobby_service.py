import unittest
from lasertag.online.server import LobbyService


class LobbyServiceTests(unittest.TestCase):
    def test_create_join_and_host_start(self):
        service = LobbyService()
        created = service.handle({"type": "room_create", "player_id": "host", "capacity": 2})
        code = created["room"]["code"]
        self.assertEqual(created["room"]["player_count"], 1)
        joined = service.handle({"type": "room_join", "code": code, "player_id": "guest"})
        self.assertTrue(joined["room"]["can_start"])
        started = service.handle({"type": "match_start", "code": code, "player_id": "host"})
        self.assertTrue(started["room"]["started"])

    def test_unknown_room_returns_error_at_protocol_boundary(self):
        service = LobbyService()
        with self.assertRaises(ValueError):
            service.handle({"type": "room_state", "code": "MISSING"})


if __name__ == "__main__":
    unittest.main()

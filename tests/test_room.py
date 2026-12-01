import unittest
from lasertag.online.room import Room, generate_room_code


class RoomTests(unittest.TestCase):
    def test_host_is_added_and_room_starts_only_when_full(self):
        room = Room("abc123", "host", 2)
        self.assertEqual(room.players, ["host"])
        self.assertFalse(room.can_start())
        room.join("guest")
        self.assertTrue(room.can_start())
        room.start("host")
        self.assertTrue(room.started)

    def test_non_host_cannot_start(self):
        room = Room("abc123", "host", 2)
        room.join("guest")
        with self.assertRaises(PermissionError):
            room.start("guest")

    def test_capacity_is_limited_to_twenty(self):
        with self.assertRaises(ValueError):
            Room("abc123", "host", 21)

    def test_room_code_generation(self):
        code = generate_room_code()
        self.assertEqual(len(code), 6)
        self.assertTrue(code.isalnum())


if __name__ == "__main__":
    unittest.main()

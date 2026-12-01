"""Small TCP lobby prototype for LAN testing.

Run with: python -m lasertag.online.server
Messages are one JSON object per line. This is a lobby prototype, not yet
an authoritative gameplay server; movement and hit validation remain local.
"""
from __future__ import annotations

import json
import socketserver
import threading
from typing import Any

from lasertag.online.room import Room, generate_room_code


class LobbyService:
    def __init__(self) -> None:
        self.rooms: dict[str, Room] = {}
        self.lock = threading.RLock()

    def handle(self, message: dict[str, Any]) -> dict[str, Any]:
        action = message.get("type")
        with self.lock:
            if action == "room_create":
                host_id = str(message.get("player_id", "")).strip()
                capacity = int(message.get("capacity", 2))
                if not host_id:
                    raise ValueError("player_id is required")
                if not 2 <= capacity <= 20:
                    raise ValueError("capacity must be between 2 and 20")
                code = generate_room_code()
                while code in self.rooms:
                    code = generate_room_code()
                room = Room(code, host_id, capacity)
                self.rooms[code] = room
                return {"ok": True, "room": room.public_state()}

            if action in {"room_join", "room_state", "match_start"}:
                code = str(message.get("code", "")).strip().upper()
                room = self.rooms.get(code)
                if room is None:
                    raise ValueError("room not found")
                if action == "room_join":
                    room.join(str(message.get("player_id", "")))
                elif action == "match_start":
                    room.start(str(message.get("player_id", "")))
                return {"ok": True, "room": room.public_state()}

            raise ValueError("unknown message type")


class _ClientHandler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        service: LobbyService = self.server.service  # type: ignore[attr-defined]
        for raw in self.rfile:
            try:
                message = json.loads(raw.decode("utf-8"))
                if not isinstance(message, dict):
                    raise ValueError("message must be a JSON object")
                response = service.handle(message)
            except (ValueError, TypeError, json.JSONDecodeError) as exc:
                response = {"ok": False, "error": str(exc)}
            except PermissionError as exc:
                response = {"ok": False, "error": str(exc)}
            self.wfile.write((json.dumps(response) + "\n").encode("utf-8"))
            self.wfile.flush()


class LobbyTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address: tuple[str, int], service: LobbyService):
        self.service = service
        super().__init__(address, _ClientHandler)


def main() -> None:
    import os

    host = os.environ.get("LASERTAG_HOST", "127.0.0.1")
    port = int(os.environ.get("LASERTAG_PORT", "8765"))
    service = LobbyService()
    with LobbyTCPServer((host, port), service) as server:
        print(f"LaserTag3D lobby listening on {host}:{port}")
        print("This prototype handles room create/join/state/start only.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nLobby server stopped.")


if __name__ == "__main__":
    main()

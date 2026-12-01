"""Validated lobby room model used by the future authoritative server."""
from dataclasses import dataclass, field
import secrets
import string

_MIN_CAPACITY = 2
_MAX_CAPACITY = 20
_CODE_ALPHABET = string.ascii_uppercase + string.digits


def generate_room_code(length: int = 6) -> str:
    if not 4 <= length <= 10:
        raise ValueError("room code length must be between 4 and 10")
    return "".join(secrets.choice(_CODE_ALPHABET) for _ in range(length))


@dataclass
class Room:
    code: str
    host_id: str
    capacity: int
    players: list[str] = field(default_factory=list)
    started: bool = False

    def __post_init__(self) -> None:
        self.code = self.code.strip().upper()
        if not self.code or not self.host_id:
            raise ValueError("room code and host id are required")
        if not _MIN_CAPACITY <= self.capacity <= _MAX_CAPACITY:
            raise ValueError("room capacity must be between 2 and 20")
        if not self.players:
            self.players.append(self.host_id)
        elif self.host_id not in self.players:
            self.players.insert(0, self.host_id)
        if len(self.players) > self.capacity:
            raise ValueError("initial players exceed room capacity")

    def join(self, player_id: str) -> None:
        if not player_id or not player_id.strip():
            raise ValueError("player id is required")
        if self.started:
            raise ValueError("match already started")
        if player_id in self.players:
            return
        if len(self.players) >= self.capacity:
            raise ValueError("room is full")
        self.players.append(player_id)

    def leave(self, player_id: str) -> None:
        if self.started:
            raise ValueError("cannot leave after match start")
        if player_id == self.host_id:
            raise ValueError("host leaving requires room shutdown or host transfer")
        if player_id in self.players:
            self.players.remove(player_id)

    def can_start(self) -> bool:
        return not self.started and len(self.players) == self.capacity

    def start(self, requester_id: str) -> None:
        if requester_id != self.host_id:
            raise PermissionError("only the host can start the match")
        if not self.can_start():
            raise ValueError("room can start only when it is full")
        self.started = True

    def public_state(self) -> dict:
        return {
            "code": self.code,
            "host_id": self.host_id,
            "capacity": self.capacity,
            "players": list(self.players),
            "player_count": len(self.players),
            "started": self.started,
            "can_start": self.can_start(),
        }

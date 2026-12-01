# LaserTag3D

A Python + Panda3D first-person laser tag prototype.

## Requirements

- Python 3.10+
- Panda3D 1.10.15

## Install and run on Windows

```bat
py -m venv .venv
.venv\Scripts\activate
python -m pip install -e .
python -m lasertag
```

## Controls

- W / A / S / D: move
- Shift: sprint
- Mouse: look
- Left mouse button: fire
- Esc: release / capture mouse
- P: pause / resume
- Q: quit

## Run the prototype LAN lobby server

In a second terminal, from the project directory with the virtual environment active:

```bat
python -m lasertag.online.server
```

The prototype listens on 127.0.0.1:8765 by default. Set `LASERTAG_HOST` and
`LASERTAG_PORT` to override the bind address and port. The lobby currently
supports JSON-lines messages for `room_create`, `room_join`, `room_state`,
and `match_start`. It is an early lobby prototype only: it does not yet
replicate gameplay, authenticate accounts, or provide internet matchmaking.
Do not expose it directly to the public internet.

## Tests

```bat
python -m unittest discover -s tests -v
```

## Current scope

The repository contains a playable offline prototype with a blockout arena,
bots, hitscan combat, health/protection, team scoring, and a preliminary room
lobby. Production art, full menus, complete objective modes, authoritative
online gameplay, and release packaging remain in development. See
[docs/ROADMAP.md](docs/ROADMAP.md) and [docs/DECISIONS.md](docs/DECISIONS.md).

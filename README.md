# LaserTag3D

A Python-first-person 3D laser tag prototype built with Panda3D.

## Current milestone
Playable offline prototype: first-person movement, a blockout arena, AI opponents, laser hitscan, team scoring, health, elimination, and the 3-second post-hit protection rule. Online rooms and objective modes are extension points, not yet complete.

## Requirements
- Python 3.10+
- Panda3D 1.10.15

## Windows Command Prompt
```bat
py -3.10 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
python -m lasertag
```
If `py -3.10` is unavailable, install Python 3.10+ and use `python`.

## Controls
W/A/S/D move · Mouse look · Left mouse fire · Escape release/capture mouse · Q quit

## Tests
```bat
python -m unittest discover -s tests -v
```

Edit `config/default_settings.json` to change match and player settings. See `docs/` for design, decisions, and roadmap.

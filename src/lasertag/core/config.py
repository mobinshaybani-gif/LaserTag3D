"""Configuration loading and validation."""
import json
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
 "game":{"mode":"team","max_players":20,"match_duration_seconds":1200,"health":50,
 "protection_seconds":3.0,"enemy_hit_points":25,"friendly_fire_penalty":-15,
 "friendly_fire_enabled":True,"bots":7,"bot_difficulty":"medium"},
 "player":{"move_speed":12.0,"mouse_sensitivity":0.14,"fire_cooldown_seconds":0.25,"laser_range":100.0},
 "arena":{"size":60,"wall_height":6},"display":{"show_scoreboard":True,"show_fps":True}
}

def _merge(base: dict, override: dict) -> dict:
 result=dict(base)
 for key,value in override.items():
  result[key]=_merge(result[key],value) if isinstance(value,dict) and isinstance(result.get(key),dict) else value
 return result

def validate_settings(settings: dict) -> dict:
 game=settings["game"]
 if not 1 <= int(game["max_players"]) <= 20: raise ValueError("max_players must be between 1 and 20")
 if int(game["health"]) < 1: raise ValueError("health must be at least 1")
 if float(game["protection_seconds"]) < 0: raise ValueError("protection_seconds cannot be negative")
 if int(game["match_duration_seconds"]) < 0: raise ValueError("match duration cannot be negative")
 if game["bot_difficulty"] not in {"easy","medium","hard"}: raise ValueError("invalid bot difficulty")
 if not 0 <= int(game["bots"]) <= int(game["max_players"])-1: raise ValueError("bots exceed available player slots")
 return settings

def load_settings(path: str | Path | None=None) -> dict:
 settings=DEFAULTS
 if path is not None and Path(path).exists():
  with Path(path).open(encoding="utf-8") as handle: settings=_merge(DEFAULTS,json.load(handle))
 return validate_settings(settings)

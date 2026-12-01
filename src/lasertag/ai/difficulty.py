"""Bot tuning presets."""
DIFFICULTY={
 "easy":{"reaction":1.8,"accuracy":0.25,"speed":0.65},
 "medium":{"reaction":1.0,"accuracy":0.50,"speed":0.85},
 "hard":{"reaction":0.45,"accuracy":0.75,"speed":1.0}
}
def get_difficulty(name: str) -> dict[str,float]:
 try: return dict(DIFFICULTY[name.lower()])
 except KeyError as exc: raise ValueError(f"Unknown bot difficulty: {name}") from exc

from pathlib import Path
from lasertag.app import LaserTagApp
from lasertag.core.config import load_settings

def main() -> None:
    root = Path(__file__).resolve().parents[2]
    app = LaserTagApp(load_settings(root / "config" / "default_settings.json"))
    app.run()

if __name__ == "__main__":
    main()

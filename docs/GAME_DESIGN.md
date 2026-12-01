# Game design

## Vision
A fully 3D first-person laser tag game written in Python, with matches supporting up to 20 players.

## Planned modes
- Team
- Capture the Flag
- Bomb
- Sniper

Free-for-all and a separate one-on-one mode are not planned.

## Confirmed core rules
- Default health is 50; each valid hit removes exactly 1 health.
- A hit grants 3 seconds of protection. Protected players cannot shoot or be hit.
- At zero health, a player is eliminated and waits until the match ends.
- Enemy hit: +25 points for the shooter's team.
- Friendly-fire hit: -15 points for the shooter's team.
- The match timer determines the end; the team with the highest score wins.
- Offline AI difficulty: easy, medium, hard.
- Online rooms are planned around host-created room codes and host-selected capacity; start when full.

## Prototype scope
The current milestone is an offline blockout arena with first-person controls, AI targets, hitscan, health, protection, elimination, and team score. It is not a complete commercial-ready game.

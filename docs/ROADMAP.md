# Roadmap

## Milestone 1 — playable 3D foundation
- [x] Panda3D application and first-person controls
- [x] Blockout arena and cover
- [x] Offline bots with difficulty presets
- [x] Hitscan, health, protection, elimination, team scoring
- [x] Movement remains available during hit protection
- [x] Basic obstacle blocking for the player
- [x] Pause/resume and combat-stat HUD
- [x] Unit tests for core rules

## Milestone 2 — 3D production
- [x] Basic colored point lights in the arena
- [ ] Replace blockout geometry with authored arena assets
- [ ] Player models, animations, weapon model, laser beam/effects
- [ ] Full main menu, lobby, settings UI, polished HUD and audio
- [ ] Robust collision, cover, and spawn handling

## Milestone 3 — modes and match presentation
- [x] Provisional MVP score calculation helper
- [ ] End-of-match MVP/results screen and configurable MVP weights
- [ ] Capture the Flag after objective decisions
- [ ] Bomb after win-condition decisions
- [ ] Sniper weapon tuning and gameplay
- [ ] Full accuracy, assists, rescue, and death statistics

## Milestone 4 — online foundation
- [x] Room model with capacity validation (2–20)
- [x] Host-only start after room reaches capacity
- [x] TCP JSON-lines lobby prototype (create/join/state/start)
- [ ] Client UI for room creation and joining by code
- [ ] Server-authoritative movement, hits, scoring, and match lifecycle
- [ ] Authentication, reconnect handling, abuse prevention, and internet deployment

## Milestone 5 — quality and release
- [ ] Expanded bot navigation, cover use, and line-of-sight
- [ ] Complete settings UI and key rebinding
- [ ] Audio and accessibility pass
- [ ] Automated test run on supported Python/Windows versions
- [ ] Performance profiling and bug fixing
- [ ] Windows executable packaging and release testing

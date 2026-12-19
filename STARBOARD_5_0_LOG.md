# Starboard checks for Star Citizen 5.0

Alpha 5.0 went LIVE on Dec 18, 2026 (5.0.0-LIVE.13459838, client 5.0.205.33738). Daily checks run until Jan 2, 2027, or until two runs in a row find nothing to change.

## 2026-12-19

Checked:
- 5.0 patch notes (news summaries; the Spectrum page could not be read directly).
- Game.log from a 5.0 session (Dec 19, Area18, about 24 minutes): every line type Starboard reads still parses. No trades, contracts, ship spawns or vendor buys in that session, so those are still unchecked. No false vendor buys from the new inventory lines.
- Star Citizen Wiki API: still on 4.10.3 (no 5.0 data, none of the new ships). Mining (ores.json, signatures.json) and cargo grids stay on 4.10 until it updates.
- UEX: game version set to 5.0.0, but no Nyx I terminals and no Pelican yet. M60 is listed (no cargo).
- StarMap: has 5.0 Nyx I mapped (1,617 entries) and Nyx I's rotation (2.48, correction 27.379).

Changed:
- data_update.py: Nyx planet locations taken from the bulk StarMap download (falls back to per-planet requests); empty territory and campsites skipped; generic names ("Cave", "Survey Site") named after the nearest named place within 150 km.
- combat.py: "Outlaw Supply Cache" counts as an outlaw hideout.
- gamelog.py: Pyro and Nyx surface location codes (Pyro1..Pyro6, Pyro5a..f, Nyx1..3) map to their planet or moon. The Nyx and Pyro code format is a guess until a log from there is seen.

Still open:
- Mining data, signatures and cargo grids for 5.0 (waiting on the Wiki API).
- Nyx I terminals and prices, Pelican cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts (Career Contract Boards, Personal Contracts), ships and Nyx I locations: needs a session that does those.
- Bundled data/locations.csv and bodies.csv still have no Nyx I surface locations; DATA UPDATE in the app fills them in on Brandon's PC.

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

## 2026-12-20 (run for Dec 19, US time)

Checked:
- RSI patch notes: no 5.0 hotfix yet. The 5.0 LIVE notes list Nyx I, Starchitect points of interest, Career Boards and Personal Contracts, Starmap contract tracking, 5 new ships and vehicles, backpack and inventory size changes, and "Freight Elevator Quality of Life & Reliability Updates" (the full text of that section could not be read from the page).
- Star Citizen Wiki API: still on 4.10.3. No change to ores.json, signatures.json or cargo_grids.json.
- UEX: still no Nyx I terminals and no Pelican, Raptor or MFC. Nyx terminals (103) are the same stations and Levski as before. New 5.0 vehicles in UEX: RSI Skylark, Drake Marauder, Gatac Hyūn (32 SCU, boxes 1 to 8), Origin M60 (no cargo). Anvil Auxilia is listed with 0 SCU. No new terminal fields or types.
- StarMap: no change since yesterday (1,617 Nyx I entries, Nyx I rotation unchanged, nothing submitted since Dec 19).
- Game.log: the newest Game.log is the same Dec 19 Area18 session checked yesterday; no 5.0 logbackups yet. Its header says build 13468618 (the launcher said 13459838); same client 5.0.205.33738. Nothing in Starboard depends on the build number.

Changed:
- boxplan.py, hauling.py, tradelog.py, terminal_scan.py: name matching drops accents first, so UEX's "Gatac Hyūn" matches the "Hyun" cargo grid (before, the "ū" was thrown away and the ship was not found).

Still open:
- Mining data, signatures and cargo grids for 5.0 (waiting on the Wiki API).
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts, ships and Nyx I locations: needs a session that does those.
- Freight elevator changes in 5.0: check boxplan.py elevator sizes once details are known.
- Bundled data/locations.csv and bodies.csv still have no Nyx I surface locations; DATA UPDATE fills them in on Brandon's PC.
- PC copy: the four .py files and RELEASE_NOTES.md matched the repo before the copy, but the PC went offline during the copy, so it is not confirmed they were written. Next run: check the PC copy and copy them again if needed.

## 2026-12-21

Checked:
- RSI: no client hotfix yet (LIVE client still 13468618). The new "5.0 LIVE - Hotfix Central" Spectrum thread says server-side hotfixes are due later today, with client hotfixes possible later this week.
- Full 5.0 patch notes (read on the Star Citizen Wiki update page, up to the bug fix list, which is cut off): the freight elevator part is about error messages, progress display, a loose item limit, a transfer item limit (no number given) and bug fixes. No elevator size changes, so boxplan.py stays as it is. MISC Pelican carries 2 SCU on a size 3 rear module. Ship mode keys now act on key release; Starboard's hotkeys already hold back both press and release.
- Star Citizen Wiki API: still on 4.10.3, no 5.0 version listed.
- UEX: 5 Nyx I outposts are listed (Shubin Complex FOE-759, Nam's Hub, Dohm's Complex, Burchard's Main Site, Covalex Complex U3QN17), all marked as having no trade terminal. No Nyx I terminals. 826 terminals, none added or changed since Dec 18. Still no Pelican, Raptor or MFC. No new terminal fields or types.
- StarMap: Nyx I entries were sent again on Dec 21 (still 1,617, now with cluster, sector and tier fields). Same field names Starboard reads, rotation unchanged.
- Game.log: no new session since Dec 19, so nothing new to compare.

Changed:
- data/locations.csv, bodies.csv, orbital_markers.json: Nyx I is now bundled (691 places, rotation 2.48 with correction 27.379, orbital marker radius 1439.593 km), built with data_update.py from today's StarMap data. DATA UPDATE is no longer needed to get them.
- sc_locator.py: comm arrays and wrecks from StarMap's 5.0 names ("Comm Array", "Wreck") are left out of HAUL's contract stops, like the older "CommArray" and "Shipwreck".
- PC copy: the Dec 20 copy had not gone through. boxplan.py, hauling.py, tradelog.py, terminal_scan.py and RELEASE_NOTES.md are now written.

Still open:
- Mining data, signatures and cargo grids for 5.0 (waiting on the Wiki API).
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts, ships and Nyx I locations: needs a session that does those.
- UEX's Nam's Hub isn't in StarMap by that name, and "Shubin Complex FOE-759" is "Shubin Settlement FOE-759" there. Check again once Nyx I terminals show up, since terminals are matched to places by name.
- COMBAT lists every Nyx I security outpost as Security ("safe to land"), including 5.0's "Liberated Fort" and "Liberated Stronghold" sites. Check in game who holds those.

## 2026-12-23 (run for Dec 22)

Checked:
- RSI Hotfix Central (updated Dec 22): server hotfix 13478997 on Dec 21 (hangar queue, Starchitect turrets, Red Wind Linehaul cargo missing, freight elevators turning down contracted cargo when two contracts share a destination). Client 13486822 is on the HOTFIX channel only (a cargo box crash, Genesis performance, Nyx and Orison fixes). LIVE client is still 13468618. Nothing in these changes what Starboard reads. If Brandon renames LIVE to HOTFIX to try it, Starboard falls back to finding HOTFIX\Game.log on its own.
- Star Citizen Wiki API: still on 4.10.3, no 5.0 version.
- UEX: still 826 terminals (none changed since Dec 17), no Nyx I terminals, no Pelican, Raptor or MFC. 4 new commodities (Re-Authorizer, Walesko, Funt and Icepick Cryptokey (Recalled), added Dec 19). Commodities come live from UEX, so nothing to change.
- StarMap: no change (1,617 Nyx I entries, newest submission Dec 21). Nyx I rotation 2.48, adjustment 117.379 (27.379 after the -90 shift), matches the bundled bodies.csv.
- Game.log: no session since Dec 19, no new logbackups, no new game build installed.
- PC copy: sc_locator.py, locations.csv, bodies.csv, orbital_markers.json and RELEASE_NOTES.md match the repo, so the Dec 21 copy went through.

Changed:
- Nothing. First run with nothing to change.

Still open:
- Mining data, signatures and cargo grids for 5.0 (waiting on the Wiki API).
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts, ships and Nyx I locations: needs a session that does those.
- UEX vs StarMap names for Nyx I outposts (Nam's Hub, Shubin Complex/Settlement FOE-759).
- Who holds Nyx I "Liberated Fort" and "Liberated Stronghold" sites (COMBAT shows them as Security).

## 2026-12-24 (run for Dec 23)

Checked:
- RSI Hotfix Central (updated Dec 23): client 13486822 is now on LIVE (cargo box crash fix, Genesis performance, Luminalia loadout fix). Server fixes on select shards: DGS crashes, Levski social AI, nested undocking, Orison exit speed, Blinding Hope data drive, Adagio salvage contract location. Nothing in these changes what Starboard reads.
- Star Citizen Wiki API: still on 4.10.3, no 5.0 version.
- UEX: still 826 terminals (newest change Dec 17), no Nyx I terminals, no Pelican, Raptor or MFC. Auxilia, M60 and Starlite still 0 SCU. No new commodities since Dec 19. No new terminal fields (56).
- StarMap: still 1,617 Nyx I entries. One entry sent again on Dec 24 (Liberated Stomper's Fiona, Outlaw Supply Cache), same coordinates as the bundled locations.csv. Nyx I rotation 2.48, adjustment 117.379, unchanged.
- Game.log: no session since Dec 19, no new logbackups. The game on the PC has not been updated to client 13486822 yet (build_manifest from Dec 19).

Changed:
- Nothing. Second run in a row with nothing to change, so the old stop rule was met and the task was turned off.
- Later on Dec 24 Brandon asked for the checks to keep running daily for two more weeks, through 2027-01-07. The task is back on, and quiet days no longer end it. After Jan 7 it keeps running until the Wiki API (5.0 default, mining and cargo grids rebuilt), UEX (Nyx I terminals, Pelican/Raptor/MFC cargo) and StarMap all have 5.0 data.

Still open:
- Mining data, signatures and cargo grids for 5.0 (waiting on the Wiki API).
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts, ships and Nyx I locations: needs a session that does those.
- UEX vs StarMap names for Nyx I outposts (Nam's Hub, Shubin Complex/Settlement FOE-759).
- Who holds Nyx I "Liberated Fort" and "Liberated Stronghold" sites (COMBAT shows them as Security).

## 2026-12-28 (run for Dec 27)

No runs went through on Dec 25 and 26.

Checked:
- RSI Hotfix Central: still "Updated 12.23.2026", so nothing new since client 13486822.
- Star Citizen Wiki API: 5.0.0-LIVE.13486822 is now the default game version (released Dec 23, data processed Dec 27). Location pages and vehicles are on 5.0, with all the new ships (MISC Pelican, MISC Raptor, Greycat MFC, HM6 Auxilia, M60, the Wikelo variants). But the Nyx I page has no mining resources yet, only salvage; its description lists what can be found there (14 ship ores, Feynmaline and Glacosite, 5 hand gems including Sadaryx, 7 harvestables).
- UEX: no change. 826 terminals (newest change Dec 17), no Nyx I terminals, no Pelican, Raptor or MFC, Auxilia and M60 still 0 SCU, no new commodities since Dec 19.
- StarMap: 1,615 of the 1,617 Nyx I entries were sent again on Dec 28 (03:27 UTC). Rebuilt with the data_update.py cleanup, they give exactly the bundled 691 Nyx I places (same names, coordinates and QT markers). Nyx I rotation 2.48, adjustment 117.379, unchanged. Nothing new for Stanton or Pyro.
- Game.log: a new session from Dec 24 (19:51 to 20:48 UTC, client 5.0.205.51942 / build 13486822, Area18). Ship spawns of the HM6 Auxilia, Greycat MFC, Ironclad, the Ironclad's Command Module and the Salvation all read right. No trades, vendor buys, contracts, deaths or location lines in it, so those are still unchecked. 49 AttachmentReceived lines were all login gear (persistent), no false vendor buys.

Changed:
- data/ores.json: rebuilt from the Wiki API 5.0 location pages. Biggest changes: Yela (now 10 ship ores), Terminus, Vatra (full ship list), Clio and Euterpe; Euterpe has no Feynmaline. Nyx I added with the Wiki's list and no shares (shown as "present"), marked partial. Clio, Vatra and Keeger Belt no longer partial. Harvestable names kept in Starboard's form (Revenant Pod, Degnous Root and so on).
- data/signatures.json: checked against 5.0. Signature values unchanged; Beryl is Uncommon; Legendary cluster 2, Epic 2 to 3.
- data/cargo_grids.json: rebuilt from the Wiki API 5.0 vehicle cargo grids (m / 1.25). New: MISC Pelican and MISC Raptor (1x2x1, 2 SCU), MFC (2 SCU), HM6 Auxilia (2 SCU), and Wikelo Tiburon, Ironclad, Ironclad Assault, M80, Polaris, Zeus CL. Changed in 5.0: Galaxy 720 to 792 SCU (UEX still says 468), MPUV Cargo 2 to 4 SCU, Liberator size 6 to 5. Reclaimer BIS, MPUV Tractor and 600i 2951 BIS aren't in the 5.0 vehicle list, so their 4.10 grids are kept.
- signatures.py: for Nyx I's list-only entries the identifier says "spawns here (no share data yet)" instead of a made-up 1%.
- boxplan.py: if a ship name doesn't match, it tries again without the maker, so UEX "Anvil Auxilia" finds "HM6 Auxilia".
- RELEASE_NOTES.md (12.8.2, "Ready for Star Citizen 5.0"): mining data, Nyx I mining, signatures and cargo grids.
- PC copy: boxplan.py, signatures.py, RELEASE_NOTES.md, data/ores.json, data/signatures.json and data/cargo_grids.json matched the repo's previous versions and are now written.
- Tests: py_compile all; ORES tab for Nyx I, Yela, Keeger Belt, Euterpe and QV Breaker Stations under Xvfb; app start with no Tracebacks; signature identify on Nyx I; box planning for Pelican, Raptor, MFC and Auxilia names.

Still open:
- Nyx I ore shares (waiting on the Wiki API; it lists Nyx I resources only in the description).
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts and Nyx I locations: needs a session that does those.
- UEX vs StarMap names for Nyx I outposts (Nam's Hub, Shubin Complex/Settlement FOE-759).
- Who holds Nyx I "Liberated Fort" and "Liberated Stronghold" sites (COMBAT shows them as Security).
- The Ironclad's Command Module shows up as its own ship in GAME LOG when flown; check in game whether that should change HAUL's ship.

Outside sources still missing 5.0 data: Star Citizen Wiki API (Nyx I mining shares) and UEX (Nyx I terminals, Pelican/Raptor/MFC cargo). StarMap is up to date.

## 2026-12-29 (run for Dec 28)

Checked:
- RSI patch notes (Spectrum): Hotfix Central still "Updated 12.23.2026", no new 5.0.x notes. Knowledge base: nothing updated since Dec 21. Wiki comm-links: no new hotfix posts.
- Star Citizen Wiki API: 5.0.0-LIVE.13486822 still the default. Nyx I page unchanged since Dec 27 (has_resources false, no mining shares).
- UEX: 828 terminals (was 826). The two new ones are food stalls in Area 18 (Torpedo Burrito 2, Burrito Bar), type "item", nothing Starboard's hauling or FINDER code needs to handle. Still no Nyx I terminals (Nyx terminals are only Levski, the gateways and the People's Service Stations), no Pelican, Raptor or MFC, Auxilia, M60 and Starlite still 0 SCU, Galaxy still 468. 209 commodities, none new since Dec 19. Terminal fields unchanged (56).
- StarMap: 3,731 POIs, 1,617 on Nyx I. Newest submissions are still the Dec 28 03:27 UTC batch already checked last run. Nyx I rotation 2.48, adjustment 117.379, unchanged.
- Game.log: no session since Dec 24 (Game.log last written Dec 24 20:48 UTC), no new logbackups.

Changed:
- Nothing. No new 5.0 data from any source today.

Still open:
- Nyx I ore shares (waiting on the Wiki API; it lists Nyx I resources only in the description).
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts and Nyx I locations: needs a session that does those.
- UEX vs StarMap names for Nyx I outposts (Nam's Hub, Shubin Complex/Settlement FOE-759).
- Who holds Nyx I "Liberated Fort" and "Liberated Stronghold" sites (COMBAT shows them as Security).
- The Ironclad's Command Module shows up as its own ship in GAME LOG when flown; check in game whether that should change HAUL's ship.

Outside sources still missing 5.0 data: Star Citizen Wiki API (Nyx I mining shares) and UEX (Nyx I terminals, Pelican/Raptor/MFC cargo). StarMap is up to date.

## 2026-12-30 (run for Dec 29)

Checked:
- RSI patch notes (Spectrum): newest thread is still "Alpha 5.0 LIVE - Hotfix Central (Updated 12.23.2026)". No new 5.0.x notes.
- Star Citizen Wiki API: the API is partly down today. Every uncached request (location pages, page 2 and up, filters by type) answers "404 page not found", and Cloudflare is caching those 404s. Only cached pages load. The cached game-versions list (about 22 hours old) still has 5.0.0-LIVE.13486822 as the default. Could not re-check the Nyx I page for mining shares; try again next run.
- UEX: no change. 828 terminals, terminal fields unchanged (56), no Nyx I terminals (Nyx is still only Levski, the gateways and the People's Service Stations), no Pelican, Raptor or MFC, Auxilia, M60 and Starlite still 0 SCU, Galaxy still 468. 209 commodities, none new since Dec 19.
- StarMap: 3,731 POIs, 1,617 on Nyx I. Newest submissions are still the Dec 28 03:27 UTC batch. Nyx I rotation 2.48, adjustment 117.379, unchanged.
- Game.log: no session since Dec 24 (Game.log last written Dec 24 20:48 UTC). Data.p4k also unchanged since Dec 24, so no new patch downloaded.

Changed:
- Nothing. No new 5.0 data from any source today.

Still open:
- Nyx I ore shares (waiting on the Wiki API; it lists Nyx I resources only in the description). Wiki API also needs to be back up.
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts and Nyx I locations: needs a session that does those.
- UEX vs StarMap names for Nyx I outposts (Nam's Hub, Shubin Complex/Settlement FOE-759).
- Who holds Nyx I "Liberated Fort" and "Liberated Stronghold" sites (COMBAT shows them as Security).
- The Ironclad's Command Module shows up as its own ship in GAME LOG when flown; check in game whether that should change HAUL's ship.

Outside sources still missing 5.0 data: Star Citizen Wiki API (Nyx I mining shares; API partly down today) and UEX (Nyx I terminals, Pelican/Raptor/MFC cargo). StarMap is up to date.

## 2026-12-31 (run for Dec 30)

Checked:
- RSI patch notes (Spectrum): newest thread is still "Alpha 5.0 LIVE - Hotfix Central (Updated 12.23.2026)". No new 5.0.x notes.
- Star Citizen Wiki API: back up (uncached requests answer again). 5.0.0-LIVE.13486822 still the default. Nyx I page unchanged since Dec 27 (has_resources false, no mining shares).
- UEX: no change. Live version 5.0.0, 828 terminals, terminal fields unchanged (56), no Nyx I terminals (Nyx is still only Levski, the gateways and the People's Service Stations), no Pelican, Raptor or MFC, Auxilia, M60 and Starlite still 0 SCU, Galaxy still 468. 209 commodities, none new.
- StarMap: 3,731 POIs, 1,617 on Nyx I. Newest submissions are still the Dec 28 03:27 UTC batch. Nyx I rotation 2.48, adjustment 117.379, unchanged.
- Game.log: no session since Dec 24 (Game.log last written Dec 24 20:48 UTC). Data.p4k unchanged since Dec 24, so no new patch downloaded.

Changed:
- Nothing. No new 5.0 data from any source today.

Still open:
- Nyx I ore shares (waiting on the Wiki API; it lists Nyx I resources only in the description).
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts and Nyx I locations: needs a session that does those.
- UEX vs StarMap names for Nyx I outposts (Nam's Hub, Shubin Complex/Settlement FOE-759).
- Who holds Nyx I "Liberated Fort" and "Liberated Stronghold" sites (COMBAT shows them as Security).
- The Ironclad's Command Module shows up as its own ship in GAME LOG when flown; check in game whether that should change HAUL's ship.

Outside sources still missing 5.0 data: Star Citizen Wiki API (Nyx I mining shares) and UEX (Nyx I terminals, Pelican/Raptor/MFC cargo). StarMap is up to date.

## 2027-01-01 (run for Dec 31)

Checked:
- RSI patch notes (Spectrum): newest thread is still "Alpha 5.0 LIVE - Hotfix Central (Updated 12.23.2026)". No new 5.0.x notes.
- Star Citizen Wiki API: 5.0.0-LIVE.13486822 still the default. Nyx I page unchanged since Dec 27 (has_resources false, no mining shares).
- UEX: no change. Live version 5.0.0, 828 terminals, terminal fields unchanged (56). Only edit since the last run is the Torpedo Burrito food stall in Area 18 (type "item"). No Nyx I terminals (Nyx is still only Levski, the gateways and the People's Service Stations), no Pelican, Raptor or MFC, Auxilia, M60 and Starlite still 0 SCU, Galaxy still 468. 209 commodities, none new since Dec 19.
- StarMap: 3,731 POIs, 1,617 on Nyx I. Newest submissions are still the Dec 28 03:27 UTC batch. Nyx I rotation 2.48, adjustment 117.379, unchanged.
- Game.log: no session since Dec 24 (Game.log last written Dec 24 20:48 UTC). Data.p4k unchanged since Dec 24, so no new patch downloaded.

Changed:
- Nothing. No new 5.0 data from any source today.

Still open:
- Nyx I ore shares (waiting on the Wiki API; it lists Nyx I resources only in the description).
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts and Nyx I locations: needs a session that does those.
- UEX vs StarMap names for Nyx I outposts (Nam's Hub, Shubin Complex/Settlement FOE-759).
- Who holds Nyx I "Liberated Fort" and "Liberated Stronghold" sites (COMBAT shows them as Security).
- The Ironclad's Command Module shows up as its own ship in GAME LOG when flown; check in game whether that should change HAUL's ship.

Outside sources still missing 5.0 data: Star Citizen Wiki API (Nyx I mining shares) and UEX (Nyx I terminals, Pelican/Raptor/MFC cargo). StarMap is up to date.

## 2027-01-02 (run for Jan 1)

Checked:
- RSI patch notes (Spectrum): newest thread is still "Alpha 5.0 LIVE - Hotfix Central (Updated 12.23.2026)". No new 5.0.x notes.
- Star Citizen Wiki API: 5.0.0-LIVE.13486822 still the default. Nyx I page unchanged since Dec 27 (has_resources false, no mining shares).
- UEX: no change. Live version 5.0.0, 828 terminals, terminal fields unchanged (56). Newest terminal edit is still the Dec 30 Torpedo Burrito stall. No Nyx I terminals (Nyx is still only Levski, the gateways and the People's Service Stations), no Pelican, Raptor or MFC, Auxilia, M60 and Starlite still 0 SCU, Galaxy still 468. 209 commodities, none new.
- StarMap: 3,731 POIs, 1,617 on Nyx I. Newest submissions are still the Dec 28 03:27 UTC batch. Nyx I rotation 2.48, adjustment 117.379, unchanged.
- Game.log: no session since Dec 24 (Game.log last written Dec 24 20:48 UTC). Data.p4k unchanged since Dec 24, so no new patch downloaded.

Changed:
- Nothing. No new 5.0 data from any source today.

Still open:
- Nyx I ore shares (waiting on the Wiki API; it lists Nyx I resources only in the description).
- Nyx I terminals and prices, Pelican/Raptor/MFC cargo (waiting on UEX).
- Game.log in 5.0 for trades, autoload, failed trades, contracts and Nyx I locations: needs a session that does those.
- UEX vs StarMap names for Nyx I outposts (Nam's Hub, Shubin Complex/Settlement FOE-759).
- Who holds Nyx I "Liberated Fort" and "Liberated Stronghold" sites (COMBAT shows them as Security).
- The Ironclad's Command Module shows up as its own ship in GAME LOG when flown; check in game whether that should change HAUL's ship.

Outside sources still missing 5.0 data: Star Citizen Wiki API (Nyx I mining shares) and UEX (Nyx I terminals, Pelican/Raptor/MFC cargo). StarMap is up to date.

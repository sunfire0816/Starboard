# Starboard 12.8.2

## New: trade route FINDER

A new **FINDER** tab under HAUL plans a whole trade route with several stops, so you never fly empty. You buy at the first stop, sell at the next and buy the next load there, and so on.

- **Pick your systems:** trade in Stanton only, or tick Stanton and Pyro (and Nyx) to let legs cross jump points.
- **Supply and demand:** each load is limited by what the terminal has in stock and what the next one will take.
- **Mixed loads:** when one good can't fill your hold, the leg adds the next best goods until it's full or your budget runs out.
- **Start where you are,** anywhere, or at a terminal you pick, and choose 1 to 6 legs.
- **Most profit or most per hour,** and an option to only show loops that end where you started.
- **START RUN** turns a route into a run with every stop and what to sell and buy there.

## New: live trade log

Starboard now reads every commodity buy and sell from Game.log as it happens.

- **Exact prices:** the price per SCU you paid or got is saved for that terminal and replaces the UEX price when it's newer, so FINDER and ROUTES plan with what you actually saw. Your prices are kept for 30 days.
- **RUN tracking:** on a trade run, each buy and sell at the current stop is checked against the plan. You get a tick when it's all done, or a warning like "did 60 of 96 SCU, 36 short" when you couldn't buy everything (buying in several goes is fine; they add up). Sells further along the route show how much you really have, and the RUN header shows your real profit so far and anything you're short on. Starboard also tells you if the price was better or worse than planned.
- **Your own trade data:** every buy and sell is kept in your trade history along with what UEX said at the time, and the GAME LOG shows how far off UEX was. Prices you saw and stock you scanned are used wherever they're newer than UEX, and FINDER tells you how many it's using.
- **FILL HOLD:** couldn't buy everything planned at a stop? If you don't buy more of it within 90 seconds, Starboard fills the hold by itself (or press FILL HOLD on the RUN tab, or **Ctrl+Shift+F** in game). It picks the best other good at that terminal that a later stop on your run buys for more, adds it to the run, and treats the good you couldn't get as sold out there for a few hours.
- **Overlay:** the run shows one line per thing to buy or sell at the stop, with how much is done. Long lines wrap instead of running off the edge.
- **Turned-down trades:** when the game refuses a buy or sell (for example automatic unloading that can't move the boxes), Starboard takes it back out of the ledger, the RUN and your cargo, and doesn't ask for a fee.
- **Runs finish by themselves** when everything at the last stop is done. Selling everything you actually had counts as done, even when you bought less than planned.
- Trades still go in the ledger with the exact amounts, as before.

## New: loading fees and vendor buys

- **Automatic loading fees:** when you buy or sell with automatic loading, Starboard asks what it cost (Game.log doesn't record the fee) and adds it to the ledger under Cargo loading. FINDER then takes your typical fee per SCU off the profit at terminals that load for you.
- **Vendor buys:** food and drinks bought from a vendor (Game.log only shows them landing in your hand) go in the ledger at the UEX price, marked as an estimate. Pulling your own food out of your backpack isn't counted.

## New: balance checks

The game never writes your aUEC balance to Game.log, so Starboard checks it two ways and adds a Balance check entry for any difference:

- **Terminal scans** also read CURRENT BALANCE in the terminal's corner. When the reading is clean and close to the ledger, Starboard trues up by itself; when it's unsure, it asks.
- **When you close the game**, a small window asks what your balance was (turn off with BALANCE AT LOGOUT in GAME LOG).

## New: choose where you trade

FINDER has a new **WHERE** setting: **Anywhere**, **Armistice zones only** (stations and cities) or **Outside armistice only** (outposts). Routes outside armistice are marked [no armistice]. Starboard starts from the terminal type and learns each terminal from Game.log's armistice notices when you trade or scan there.

## New: terminal scan (stock and demand)

Open a commodity terminal and press **Ctrl+Shift+T** (or SCAN TERMINAL under HAUL > FINDER). Starboard reads the screen with Windows' built-in text recognition:

- **BUY tab:** how much of each good the terminal has. FINDER won't plan buying more than that, and skips goods that are out of stock.
- **LOCAL MARKET VALUE tab:** how full the terminal is. FINDER skips selling to a terminal that's at Max Inventory for that good.
- Prices are not read from the screen yet (the price font doesn't read reliably). They still come from UEX and your own trades.
- **FROM SCREENSHOT** reads a saved screenshot instead of the screen.
- Each scan's picture is kept in your Starboard data folder (terminal_scans) to help improve screen reading later.

## New: cargo box planning

Pick your ship in HAUL and FINDER plans the cargo boxes too.

- **Fits your ship:** each load is split into box sizes that fit your ship's cargo grids (from the Star Citizen Wiki). A Hull B gets 16 × 32 SCU when the terminals allow it.
- **Fits the terminals:** only box sizes the terminal sells for that good, up to its largest box, and that the selling terminal takes too. If smaller boxes can't fill the grid, FINDER buys less and fills the gap with other goods.
- **Fits the elevator:** your ship's size sets its hangar (small, medium, large or extra large) and its freight elevators. Where cargo goes through your hangar elevator, boxes are kept to what it takes (no 32 SCU boxes in a small one), and the RUN tab says how many elevator loads it takes. Terminals that load your ship for you, and outpost elevators, are shown too.
- RUN stops now say which boxes to buy, for example "BUY 96 SCU Quartz in 3x32 boxes".

## Ready for Star Citizen 5.0

- **Nyx I locations:** 5.0 opens Nyx I, and its places now come with Starboard (DATA UPDATE keeps them current): outposts, security outposts, mining bases, outlaw supply caches, drug labs, survey sites, comm arrays, caves and wrecks, 691 in all, from StarMap, with the planet's real rotation so surface locations line up. Places StarMap gives the same name to (dozens of "Cave" and "Survey Site") are named after the closest named place, like "Cave near Kilian's Mill". Empty territory markers, campsites, probes and meteorites are left out.
- **COMBAT:** Nyx I's outlaw supply caches count as outlaw hideouts.
- **GAME LOG:** places on Pyro and Nyx planets and moons now show which planet or moon they're on.
- **Ship names with accents:** UEX now spells the 5.0 Gatac ship "Hyūn". HAUL's cargo box planning and the trade log now match names like that to the right ship, so its cargo grids and box sizes show up.
- **Mining data for 5.0:** ore shares for every planet, moon and Nyx belt are now from the Star Citizen Wiki's 5.0 data. Yela, Terminus, Vatra, Clio and Euterpe changed the most (Yela now has Copper, Iron, Ice, Titanium and Ouratite; Vatra has its full ship-mining list). Clio, Vatra and the Keeger Belt are no longer marked as partial.
- **Nyx I mining:** ORES and FINDER now list what can be mined and harvested on Nyx I (14 ship ores, Feynmaline and Glacosite for ROC, 5 hand-mining gems, 7 harvestables). The Wiki doesn't give shares for Nyx I yet, so they show as "present", and the rock identifier says "spawns here (no share data yet)" there.
- **Rock signatures:** checked against 5.0. Signature values didn't change. Beryl is now Uncommon, and Legendary and Epic rocks spawn in groups of 2 (Legendary) or 2 to 3 (Epic).
- **Cargo grids for 5.0 ships:** HAUL's box planning knows the cargo grids of the MISC Pelican and Raptor (2 SCU), Greycat MFC (2 SCU), Anvil HM6 Auxilia (2 SCU) and the new Wikelo ships (Tiburon, Ironclad, Ironclad Assault, M80, Polaris, Zeus CL). The Galaxy (now 792 SCU in the game files), MPUV Cargo and Liberator are updated too. UEX's "Anvil Auxilia" now matches the Wiki's "HM6 Auxilia".
- Checked against 5.0 Game.logs: logging in, joining a server, locations, notices and quitting read the same as before, and ship spawns of the new Auxilia and MFC show up right.

## Fixed

- **Pyro rest stops in the right place:** Gaslight, Rat's Nest, Rod's Fuel 'N Supplies, Endgame, Dudley & Daughters, Megumi Refueling, Starlight Service Station and Patch City were far from where they are in game, so F9 didn't place you there and FINDER's "Where I am" started from the wrong terminals. Positions now come from StarMap, and Game.log's location names Pyro's rest stops too.
- **Terminal scan:** fixed two bugs that stopped scans from being read and saved.
- **Hotkeys with Ctrl, Shift or Alt** no longer reach the game too, so Ctrl+Shift+T doesn't also switch your helmet light. Plain F-keys still reach the game as before.
- **RUN follows you:** the run now moves to the next stop when Game.log says you've arrived there or you trade there, and when F9 shows you've left for another system. Before, a jump between systems left it stuck on the first stop.

- **Stanton and Nyx jump point:** Starboard's map still had it as the old Magnus jump point, so routes between Stanton and Nyx went the long way through Pyro. The jump point between Stanton and Nyx is now on the map, along with the gateway stations at each end of every jump point, so you can target them and trade routes measure the real distance. DATA UPDATE keeps it that way.
- **Nyx stations on the map:** Levski, the four People's Service Stations, the 20 QV Logistics Stations, the Moraine bases and the Glaciem transit points now have real positions (from StarMap). You can target them, and trade routes in Nyx show real distances and times instead of "?". Nyx I also has its correct size and position, and DATA UPDATE now pulls these stations and Nyx I's outposts without the filler entries.

## Install or update

1. Download **StarboardSetup-12.8.2.exe** below and run it. It updates your current Starboard in place, and your ships, ledger, plans and settings stay as they are.
2. If Windows says "Windows protected your PC", click **More info**, then **Run anyway**. Starboard is not code-signed, so Windows warns until enough people have run it.

Prices, stock and demand come from UEX. Starboard is a free fan project and is not affiliated with Roberts Space Industries or Cloud Imperium Games.

"""
Multi-leg trade route finder for Starboard.

Plans a chain of trades: buy at stop 1, sell at stop 2 and buy the next load there,
and so on, so the hold is never flown empty. Each leg can carry several commodities
at once, limited by the terminal's stock, how much the next terminal will take
(demand), your budget and your hold. Legs can cross jump points between the systems
you allow.

Prices, stock and demand come from UEX (the prices Starboard already keeps on disk).
"""

import re
import time
from collections import deque

import core
import hauling
import tradelog
import boxplan

STOP_MIN = 8.0          # docking, buying or selling, and leaving: minutes per stop
QT_KM_S = 150_000.0     # rough quantum speed including spool and slowdown, km per second
JUMP_MIN = 12.0         # flying to, through and out of a jump point
UNKNOWN_LEG_MIN = 15.0  # when a terminal's position is unknown

# jump points the map may not have yet: (in system, leads to) -> position (km)
JP_EXTRA = {("Pyro", "Nyx"): (-35275861.983, -36052313.853, 0.0)}
# older maps still name these by where they used to lead (Alpha 4.9 linked Stanton and Nyx)
JP_ALIAS = {("Stanton", "Magnus"): ("Stanton", "Nyx"), ("Nyx", "Castra"): ("Nyx", "Stanton")}


# ---------------------------------------------------------------- jump points
def jump_points(world):
    """{(system it is in, system it leads to): global position km}"""
    out = {}
    for b in world.bodies.values():
        if b.type != "Jump Point":
            continue
        name = b.name.replace(" JP", "").replace(" Jump Point", "")
        parts = [p.strip() for p in name.split("-")]
        if len(parts) == 2 and parts[0] == b.star:
            key = (parts[0], parts[1])
            out[JP_ALIAS.get(key, key)] = b.pos
    for k, v in JP_EXTRA.items():
        out.setdefault(k, v)
    return out


def system_path(jps, a, b):
    """Systems to pass through from a to b (both included), or None if there is no way."""
    if a == b:
        return [a]
    nxt = {}
    for (s, t) in jps:
        if (t, s) in jps:  # only links with a jump point on both sides
            nxt.setdefault(s, set()).add(t)
    prev, q = {a: None}, deque([a])
    while q:
        s = q.popleft()
        for t in sorted(nxt.get(s, ())):
            if t not in prev:
                prev[t] = s
                q.append(t)
    if b not in prev:
        return None
    path = [b]
    while prev[path[-1]] is not None:
        path.append(prev[path[-1]])
    return path[::-1]


# ---------------------------------------------------------------- the market
class Market:
    """Buy and sell offers per terminal, for the systems allowed."""

    def __init__(self, td, systems, when=None, zone="any", ship=None):
        """ship: a boxplan.ShipCargo, so loads use box sizes that fit it (None to skip that)."""
        self.td = td
        self.ship = ship
        self.rows = {}  # (terminal id, commodity) -> UEX price row (box sizes)
        self.when = when or core.utcnow()
        self.systems = set(systems)
        self.zone = zone or "any"
        seen = getattr(td, "seen", None)
        self.fee_rate = seen.fee_rate() if seen is not None else None  # automatic loading, per SCU
        self.jps = jump_points(td.world)
        self.buy, self.sell = {}, {}      # terminal id -> {commodity: (price, scu, age days)}
        self.sellers = {}                 # commodity -> [terminal ids that buy it from you]
        now = time.time()
        for p in td.prices:
            t = td.terminals.get(p.get("id_terminal"))
            if not t or not t.available or t.system not in self.systems or not self.zone_ok(t):
                continue
            name = p.get("commodity_name")
            if not hauling.is_cargo(name):
                continue
            self.rows[(t.id, name)] = p
            age = (now - hauling._num(p.get("date_modified"), now)) / 86400 if p.get("date_modified") else None
            pb, ps = hauling._num(p.get("price_buy")), hauling._num(p.get("price_sell"))
            sb, ss = p.get("_stock_buy"), p.get("_stock_sell")  # what the terminal screen showed
            if sb and (sb.get("level") == 1 or sb.get("scu") == 0):
                pb = 0  # out of stock
            if ss and ss.get("level") == 7:
                ps = 0  # the terminal is full and buys no more
            if pb > 0:
                ab = max(0.0, now - p["_seen_buy"]) / 86400 if p.get("_seen_buy") else age
                stock = sb["scu"] if sb and sb.get("scu") else hauling._num(p.get("scu_buy"))
                self.buy.setdefault(t.id, {})[name] = (pb, stock, ab)
            if ps > 0:
                demand = hauling._num(p.get("scu_sell")) or hauling._num(p.get("scu_sell_stock"))
                as_ = max(0.0, now - p["_seen_sell"]) / 86400 if p.get("_seen_sell") else age
                self.sell.setdefault(t.id, {})[name] = (ps, demand, as_)
                self.sellers.setdefault(name, []).append(t.id)
        self._pos, self._travel = {}, {}

    def zone_ok(self, t):
        """zone: "any", "armistice" (only armistice zones) or "outside" (only outside them)."""
        if self.zone == "any":
            return True
        arm = tradelog.in_armistice(t, getattr(self.td, "seen", None))
        return arm is True if self.zone == "armistice" else arm is False

    def term(self, tid):
        return self.td.terminals[tid]

    def pos(self, tid):
        if tid not in self._pos:
            t = self.term(tid)
            p = self.td.position(t, self.when)
            if p is None:  # gateway stations sit at their jump point ("Pyro Gateway" in Stanton)
                m = re.search(r"(\w+) Gateway", f"{t.station} {t.name}")
                if m:
                    p = self.jps.get((t.system, m.group(1)))
            self._pos[tid] = p
        return self._pos[tid]

    def travel(self, a, b):
        """(km, jumps) from terminal a to terminal b, km None when a position is unknown."""
        key = (a, b)
        if key in self._travel:
            return self._travel[key]
        ta, tb = self.term(a), self.term(b)
        pa, pb = self.pos(a), self.pos(b)
        res = (None, 0)
        if ta.system == tb.system:
            if pa is not None and pb is not None:
                res = (core.vlen(core.vsub(pa, pb)), 0)
        else:
            path = system_path(self.jps, ta.system, tb.system)
            if path and pa is not None and pb is not None:
                km, cur = 0.0, pa
                for s, t in zip(path, path[1:]):
                    km += core.vlen(core.vsub(cur, self.jps[(s, t)]))
                    cur = self.jps[(t, s)]
                km += core.vlen(core.vsub(cur, pb))
                res = (km, len(path) - 1)
            elif path:
                res = (None, len(path) - 1)
            else:
                res = (None, -1)  # no way there
        self._travel[key] = res
        return res

    @staticmethod
    def minutes(km, jumps):
        if km is None:
            return STOP_MIN + UNKNOWN_LEG_MIN + max(0, jumps) * JUMP_MIN
        return STOP_MIN + km / QT_KM_S / 60 + jumps * JUMP_MIN

    def fill(self, a, b, scu, budget=None):
        """The best mixed load to buy at a and sell at b.
        Returns (items, profit, cost); items = [dict], most profit per SCU first."""
        offers = []
        sells = self.sell.get(b, {})
        for name, (pb, stock, age_a) in self.buy.get(a, {}).items():
            s = sells.get(name)
            if not s or s[0] <= pb:
                continue
            offers.append((s[0] - pb, name, pb, stock, s[0], s[1], age_a, s[2]))
        offers.sort(reverse=True)
        left, money, items, profit, cost = float(scu), budget, [], 0.0, 0.0
        ship = self.ship
        space = ship.space() if ship is not None and ship.known else None
        via = None
        if ship is not None:
            ta, tb = self.term(a), self.term(b)
            if any(boxplan.loads_through(t, ship)[0] == "hangar" for t in (ta, tb)):
                via = ship.hangar
        for margin, name, pb, stock, ps, demand, age_a, age_b in offers:
            if left < 1:
                break
            q, why = left, []
            if stock > 0 and stock < q:
                q, why = stock, why + ["stock"]
            if demand > 0 and demand < q:
                q, why = demand, why + ["demand"]
            if money is not None and pb * q > money:
                q, why = money // pb, why + ["budget"]
            q = int(q)
            if q <= 0:
                continue
            boxes = None
            if ship is not None:
                sizes = boxplan.terminal_sizes(ship, self.term(a), self.rows.get((a, name)), self.term(b),
                                               self.rows.get((b, name)), via)
                if not sizes:
                    continue  # no box size works for this good on this leg
                if space is not None:
                    trial = space.copy()
                    boxes, placed = boxplan.split_load(trial, q, sizes)
                    if placed < q:
                        q, why = placed, why + ["boxes"]
                    if q <= 0:
                        continue
                    space = trial
                else:
                    boxes, _ = boxplan.split_load(boxplan.Space([(99, 99, 99)]), q, sizes)
            ages = [x for x in (age_a, age_b) if x is not None]
            fees = 0.0
            if self.fee_rate:
                ends = sum(1 for t in (self.term(a), self.term(b)) if t is not None and t.auto_load)
                fees = q * self.fee_rate * ends
            items.append({"commodity": name, "qty": q, "price_buy": pb, "price_sell": ps, "margin": margin,
                          "profit": q * margin - fees, "cost": q * pb, "limits": why, "fees": fees,
                          "age_days": max(ages) if ages else None, "boxes": boxes})
            left -= q
            profit += q * margin - fees
            cost += q * pb
            if money is not None:
                money -= q * pb
        return items, profit, cost


# ---------------------------------------------------------------- planning
def _score(state, rank):
    if rank == "hour":
        return state["profit"] / max(state["minutes"], 1) * 60
    return state["profit"]


def plan(td, systems, scu, legs=3, budget=None, start=None, rank="profit", loop=False, keep=5,
         beam=60, when=None, zone="any", ship=None):
    """Best chained trade routes.

    systems: systems you are willing to trade in (legs may cross jump points between them).
    start:   terminal ids to start from (None for anywhere).
    rank:    "profit" for the most aUEC, "hour" for the most aUEC per hour.
    loop:    the last leg must end where the route started.
    Returns up to `keep` routes: {"legs": [...], "profit", "minutes", "km", "jumps", "per_hour"}.
    """
    m = Market(td, systems, when, zone, ship)
    if not m.buy:
        return []
    starts = [t for t in (start or m.buy.keys()) if t in m.buy]
    states = [{"at": t, "start": t, "legs": [], "profit": 0.0, "minutes": 0.0, "km": 0.0, "jumps": 0,
               "money": budget} for t in starts]
    done = []
    for step in range(max(1, legs)):
        last = step == legs - 1
        grown = []
        for st in states:
            a = st["at"]
            cands = set()
            for name in m.buy.get(a, {}):
                cands.update(m.sellers.get(name, ()))
            cands.discard(a)
            if loop and last:
                cands &= {st["start"]}
            visited = {lg["to"] for lg in st["legs"]}
            for b in cands:
                if b in visited and not (loop and last and b == st["start"]):
                    continue  # don't bounce back and forth between the same stops
                km, jumps = m.travel(a, b)
                if jumps < 0:
                    continue
                items, profit, cost = m.fill(a, b, scu, st["money"])
                if profit <= 0:
                    continue
                leg = {"from": a, "to": b, "items": items, "profit": profit, "cost": cost, "km": km,
                       "jumps": jumps, "minutes": m.minutes(km, jumps)}
                grown.append({"at": b, "start": st["start"], "legs": st["legs"] + [leg],
                              "profit": st["profit"] + profit, "minutes": st["minutes"] + leg["minutes"],
                              "km": st["km"] + (km or 0), "jumps": st["jumps"] + jumps,
                              "money": None if st["money"] is None else st["money"] + profit})
        if not grown:
            break
        grown.sort(key=lambda s: -_score(s, rank))
        # keep the beam varied: a few states per current stop
        per, kept = {}, []
        for s in grown:
            k = s["at"]
            per[k] = per.get(k, 0) + 1
            if per[k] <= 3:
                kept.append(s)
            if len(kept) >= beam:
                break
        states = kept
        if not loop or last:
            done.extend(states)
    if loop:
        done = [s for s in done if s["legs"] and s["at"] == s["start"]]
    # prefer full-length routes, then the best score; one route per first leg
    out, firsts = [], set()
    for s in sorted(done, key=lambda s: (len(s["legs"]) < legs, -_score(s, rank))):
        k = (s["legs"][0]["from"], s["legs"][0]["to"])
        if k in firsts:
            continue
        firsts.add(k)
        s["per_hour"] = s["profit"] / max(s["minutes"], 1) * 60
        out.append(s)
        if len(out) >= keep:
            break
    return out


def start_terminals(td, here, systems, within_km=None):
    """Terminals to start from: the ones you are at, else the closest few in your system."""
    if not here:
        return None
    at = [t.id for t in td.terminals_here(here) if t.system in systems]
    if at:
        return at
    near = []
    for t in td.terminals.values():
        if not t.available or t.system not in systems:
            continue
        d = td.distance_from(here, t)
        if d is not None and (within_km is None or d <= within_km):
            near.append((d, t.id))
    near.sort()
    return [tid for _d, tid in near[:6]] or None

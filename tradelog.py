"""
Live trade log for Starboard: prices you paid and got in game, read from Game.log.

Star Citizen writes a line to Game.log for every commodity buy and sell, with the
total aUEC and the SCU. That gives the exact price per SCU at that terminal, at that
moment. Starboard keeps these in user/seen_prices.json and lays them over the UEX
prices whenever they are newer, so FINDER, ROUTES and the rest use what you saw.
"""

import json
import os
import re
import unicodedata
import threading
import time

KEEP_DAYS = 30
HISTORY_MAX = 5000
STOCK_HOURS = 12        # a stock reading from the terminal screen counts this long
GUESS_HOURS = 6         # "it ran out" from a short buy counts this long


def _norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()
    s = s.lower().replace("'", "")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def unit_price(ev):
    """aUEC per SCU of a Game.log trade event, or None."""
    scu = float(ev.get("scu") or 0)
    amt = float(ev.get("amount") or 0)
    return amt / scu if scu > 0 and amt > 0 else None


def shop_words(shop):
    """'TDD_SCShop-001' -> {'tdd'}; 'SCShop_ht_delta_rayari_m_store' -> {'delta', 'rayari'}."""
    words = set(_norm(re.sub(r"([a-z])([A-Z])", r"\1 \2", shop or "")).split())
    return {w for w in words if len(w) >= 3 and not w.isdigit() and w not in ("scshop", "store", "shop")}


def same_commodity(a, b):
    na, nb = _norm(a), _norm(b)
    if not na or not nb:
        return False
    return na == nb or na.replace(" ", "") == nb.replace(" ", "") or \
        (len(na) >= 5 and len(nb) >= 5 and (na in nb or nb in na))


def terminals_at(td, place):
    """[(terminal, score)] for the terminals at a place name from Game.log."""
    if td is None or not place:
        return []
    np_ = _norm(place).replace(" ", "")
    cands = []
    for t in td.terminals.values():
        keys = [_norm(k).replace(" ", "") for k in (t.station, t.city, t.outpost, t.name, t.full) if k]
        if any(k == np_ for k in keys):
            cands.append((t, 2))
        elif any(len(np_) >= 5 and len(k) >= 5 and (np_ in k or k in np_) for k in keys):
            cands.append((t, 1))
    return cands


def match_scan(td, cands, goods, side):
    """The terminal (of cands) whose UEX goods best fit a screen scan, or None."""
    if not cands:
        return None
    field = "price_buy" if side == "buy" else "price_sell"
    ids = {t.id for t in cands}
    lists = {}
    for p in td.prices:
        if p.get("id_terminal") in ids and float(p.get(field) or 0) > 0:
            lists.setdefault(p["id_terminal"], []).append(p.get("commodity_name"))
    best, best_score = None, 0.0
    for t in cands:
        have = lists.get(t.id, [])
        hits = sum(1 for g in goods if any(same_commodity(g["commodity"], h) for h in have))
        score = hits + (0.1 if t.available else 0)
        if hits and score > best_score:
            best, best_score = t, score
    return best


def match_terminal(td, place, shop, commodity, side):
    """The UEX terminal id where a Game.log trade happened, or None.
    place is the location name Game.log gave (Area18, a station, an outpost)."""
    cands = terminals_at(td, place)
    if not cands:
        return None
    field = "price_buy" if side == "buy" else "price_sell"
    lists = {}
    for p in td.prices:
        if p.get("id_terminal") in {t.id for t, _ in cands} and same_commodity(p.get("commodity_name"), commodity):
            lists.setdefault(p["id_terminal"], set()).add("right" if float(p.get(field) or 0) > 0 else "any")
    words = shop_words(shop)
    best, best_score = None, -1.0
    for t, s in cands:
        score = s
        got = lists.get(t.id, set())
        score += 3 if "right" in got else 1.5 if got else 0
        score += 0.5 * len(words & set(_norm(f"{t.name} {t.full}").split()))
        score += 0.2 if t.available else 0
        if score > best_score:
            best, best_score = t, score
    return best.id if best is not None else None


def armistice_default(t):
    """Is a terminal in an armistice zone? Stations and cities are; outposts are not.
    None when Starboard can't tell. Game.log can correct this (SeenPrices.armistice)."""
    if t.station or t.city:
        return True
    if t.outpost:
        return False
    return None


def in_armistice(t, seen=None):
    learned = seen.armistice(t.id) if seen is not None else None
    return learned if learned is not None else armistice_default(t)


class SeenPrices:
    """Prices from your own trades: (terminal id, commodity, side) -> {price, scu, ts, shop}."""

    def __init__(self, user_dir):
        self.path = os.path.join(user_dir, "seen_prices.json")
        self.hist_path = os.path.join(user_dir, "trade_history.json")
        self._lock = threading.Lock()
        try:
            with open(self.path, encoding="utf-8") as f:
                self.data = json.load(f)
        except Exception:
            self.data = {}
        if not isinstance(self.data, dict):
            self.data = {}

    @staticmethod
    def key(tid, commodity, side):
        return f"{tid}|{commodity}|{side}"

    def record(self, tid, commodity, side, price, scu, ts, shop=""):
        """Keep the newest price for this terminal, good and side. True when it changed something."""
        k = self.key(tid, commodity, side)
        old = self.data.get(k)
        if old and old.get("ts", 0) >= ts:
            return False
        self.data[k] = {"price": round(price, 4), "scu": scu, "ts": ts, "shop": shop}
        self.prune()
        self.save()
        return True

    def record_stock(self, tid, commodity, side, scu, level, ts, hours=STOCK_HOURS, source="scan"):
        """What a terminal screen showed (or a short buy told): SCU and stock level
        (1 out of stock ... 7 max). It counts for `hours`, as stock changes when people trade."""
        self.data[f"stock|{tid}|{commodity}|{side}"] = {"scu": scu, "level": level, "ts": ts,
                                                        "until": ts + hours * 3600, "source": source}

    def record_fee(self, tid, side, amount, scu, ts):
        """What automatic loading (buy) or unloading (sell) cost you; Game.log doesn't record it."""
        self.data[f"fee|{ts:.3f}"] = {"tid": tid, "side": side, "amount": amount, "scu": scu, "ts": ts}

    def fee_rate(self):
        """Typical automatic loading fee in aUEC per SCU from the ones you entered (None if none)."""
        rates = sorted(v["amount"] / v["scu"] for k, v in self.data.items()
                       if k.startswith("fee|") and v.get("scu"))
        return rates[len(rates) // 2] if rates else None

    def record_armistice(self, tid, inside, ts):
        """Game.log said you were (or were not) in an armistice zone while trading at this terminal."""
        self.data[f"arm|{tid}"] = {"armistice": bool(inside), "ts": ts}

    def armistice(self, tid):
        v = self.data.get(f"arm|{tid}")
        return None if v is None else v["armistice"]

    def log_trade(self, entry):
        """Every buy and sell you make, with what UEX said at the time, for your own history."""
        try:
            with open(self.hist_path, encoding="utf-8") as f:
                hist = json.load(f)
        except Exception:
            hist = []
        if not isinstance(hist, list):
            hist = []
        if any(h.get("ts") == entry.get("ts") and h.get("amount") == entry.get("amount") for h in hist[-50:]):
            return
        hist.append(entry)
        del hist[:-HISTORY_MAX]
        try:
            tmp = self.hist_path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(hist, f)
            os.replace(tmp, self.hist_path)
        except OSError:
            pass

    def counts(self):
        """(prices, stock readings) of your own that are in use now."""
        now = time.time()
        prices = sum(1 for k in self.data if not k.startswith(("stock|", "arm|", "fee|")))
        stock = sum(1 for k, v in self.data.items() if k.startswith("stock|") and v.get("until", 0) > now)
        return prices, stock

    def prune(self):
        now = time.time()
        cut = now - KEEP_DAYS * 86400
        for k in [k for k, v in self.data.items() if v.get("ts", 0) < cut or
                  (k.startswith("stock|") and v.get("until", now + 1) < now)]:
            del self.data[k]

    def save(self):
        with self._lock:
            try:
                tmp = self.path + ".tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(self.data, f)
                os.replace(tmp, self.path)
            except OSError:
                pass

    def items(self):
        for k, v in self.data.items():
            if k.startswith(("stock|", "arm|", "fee|")):
                continue
            tid, commodity, side = k.split("|", 2)
            try:
                tid = int(tid)
            except ValueError:
                pass
            yield tid, commodity, side, v

    def apply(self, prices):
        """Lay your own prices over the UEX price rows (in place) when they are newer.
        Rows changed this way get '_seen_buy' or '_seen_sell': the time you saw the price. Returns how many."""
        index = {}
        for p in prices:
            index.setdefault(p.get("id_terminal"), []).append(p)
        n = 0
        for tid, commodity, side, v in self.items():
            row = next((p for p in index.get(tid, []) if same_commodity(p.get("commodity_name"), commodity)), None)
            if row is None:
                continue
            field = "price_buy" if side == "buy" else "price_sell"
            if v["ts"] <= float(row.get("date_modified") or 0) or v["ts"] <= float(row.get("_seen_" + side) or 0):
                continue
            row.setdefault("_uex_" + field, row.get(field))
            row[field] = v["price"]
            row["_seen_" + side] = v["ts"]
            n += 1
        for k, v in self.data.items():
            if not k.startswith("stock|"):
                continue
            _, tid, commodity, side = k.split("|", 3)
            try:
                tid = int(tid)
            except ValueError:
                pass
            row = next((p for p in index.get(tid, []) if same_commodity(p.get("commodity_name"), commodity)), None)
            if row is None:
                continue
            if v["ts"] <= float(row.get("date_modified") or 0) or v.get("until", float("inf")) < time.time():
                row.pop("_stock_" + side, None)
                continue
            row["_stock_" + side] = v  # read by tradeplan.Market
            n += 1
        return n

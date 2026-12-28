"""
Cargo box planning for Starboard: which box sizes to buy so a load fits your ship's
cargo grids, the terminal, and the freight elevator you load it through.

Sizes are in SCU units (1 unit = 1.25 m). Boxes stand upright and may turn on the spot
(width and length swap). Ship grids come from the Star Citizen Wiki API (data/cargo_grids.json):
the Hull B has 16 grids of 2x8x2, each exactly one 32 SCU box.

Ship size sets the hangar: sizes 1-2 a small hangar (one small freight elevator), 3-4 a
medium hangar (two medium elevators), 5 large, 6 extra large. A 32 SCU box is 8 long, so it
fits a medium elevator (8x7x4) but not a small one (6x5x4).
"""

import json
import os
import re
import unicodedata

SIZES = (32, 24, 16, 8, 4, 2, 1)
BOX = {1: (1, 1, 1), 2: (1, 2, 1), 4: (2, 2, 1), 8: (2, 2, 2), 16: (2, 4, 2), 24: (2, 6, 2), 32: (2, 8, 2)}
ELEVATOR = {"S": (6, 5, 4), "M": (8, 7, 4), "L": (16, 14, 4), "XL": (20, 14, 4)}
HANGAR = {1: ("S", 1), 2: ("S", 1), 3: ("M", 2), 4: ("M", 2), 5: ("L", 2), 6: ("XL", 2)}
PAD_HANGAR = {"XS": "S", "S": "S", "M": "M", "L": "L", "XL": "XL"}
HANGAR_NAME = {"S": "small", "M": "medium", "L": "large", "XL": "extra large"}

_DATA = None


def data(here=None):
    global _DATA
    if _DATA is None:
        if here is None:
            try:
                import core
                here = core.DATA_DIR  # next to the program, also in the built .exe
            except Exception:
                here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        path = os.path.join(here, "cargo_grids.json")
        try:
            with open(path, encoding="utf-8") as f:
                _DATA = json.load(f)
        except Exception:
            _DATA = {"ships": {}}
    return _DATA


def _norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()  # Hyūn -> Hyun
    return re.sub(r"[^a-z0-9]", "", s.lower())


def fits_in(box, space):
    """Does a box (w, l, h) fit a space (w, l, h), turning it if needed?"""
    bw, bl, bh = box
    sw, sl, sh = space
    return bh <= sh and ((bw <= sw and bl <= sl) or (bl <= sw and bw <= sl))


def max_box_for(space):
    """Largest box size that fits a space (an elevator, say)."""
    for s in SIZES:
        if fits_in(BOX[s], space):
            return s
    return 0


class Space:
    """Free room in a set of cargo grids (guillotine packing: each box splits its free block
    into three smaller blocks)."""

    def __init__(self, grids):
        self.free = []
        for g in grids:
            w, l, h = g[:3]
            for _ in range(g[3] if len(g) > 3 else 1):
                self.free.append((w, l, h))
        self.volume = sum(w * l * h for w, l, h in self.free)

    def copy(self):
        s = Space([])
        s.free, s.volume = list(self.free), self.volume
        return s

    def place(self, size):
        """Put one box of `size` SCU in; False when it doesn't fit anywhere."""
        bw, bl, bh = BOX[size]
        best = None
        for i, (w, l, h) in enumerate(self.free):
            for ow, ol in ((bw, bl), (bl, bw)):
                if ow <= w and ol <= l and bh <= h:
                    waste = w * l * h - size
                    if best is None or waste < best[0]:
                        best = (waste, i, ow, ol)
        if best is None:
            return False
        _, i, ow, ol = best
        w, l, h = self.free.pop(i)
        # two ways to cut what's left; keep the one with the biggest single block
        a = [(w - ow, l, h), (ow, l - ol, h), (ow, ol, h - bh)]
        b = [(w, l - ol, h), (w - ow, ol, h), (ow, ol, h - bh)]
        big = lambda ps: max((x * y * z for x, y, z in ps if min(x, y, z) > 0), default=0)
        for piece in (a if big(a) >= big(b) else b):
            if min(piece) > 0:
                self.free.append(piece)
        self.volume -= size
        return True


def split_load(space, qty, sizes):
    """Boxes for `qty` SCU of one good, biggest first, that fit the room left in `space`
    (placed as they are chosen). Returns ({size: count}, SCU placed)."""
    sizes = sorted((s for s in sizes if s in BOX), reverse=True)
    left, boxes, placed = int(qty), {}, 0
    while left > 0:
        for s in sizes:
            if s <= left and space.place(s):
                boxes[s] = boxes.get(s, 0) + 1
                left -= s
                placed += s
                break
        else:
            break
    return boxes, placed


def _rects(W, D, a, b, memo=None):
    """Most a x b rectangles (turning allowed) in a W x D floor, with guillotine cuts."""
    memo = {} if memo is None else memo
    key = (W, D)
    if key in memo:
        return memo[key]
    best = 0
    for x, y in ((a, b), (b, a)):
        if x <= W and y <= D:
            best = max(best, (W // x) * (D // y))
    for c in range(1, W // 2 + 1):
        best = max(best, _rects(c, D, a, b, memo) + _rects(W - c, D, a, b, memo))
    for c in range(1, D // 2 + 1):
        best = max(best, _rects(W, c, a, b, memo) + _rects(W, D - c, a, b, memo))
    memo[key] = best
    return best


def per_load(size, room):
    """How many boxes of one size a freight elevator (or any room) holds at once."""
    bw, bl, bh = BOX[size]
    W, D, H = room
    if bh > H:
        return 0
    return _rects(W, D, bw, bl) * (H // bh)


def elevator_loads(boxes, kind):
    """About how many times a freight elevator of `kind` must go up or down to move these boxes,
    or None when a box is too big for it."""
    if kind not in ELEVATOR:
        return None
    room = ELEVATOR[kind]
    need = 0.0
    for size, n in boxes.items():
        if not n:
            continue
        cap = per_load(size, room)
        if cap <= 0:
            return None
        need += n / cap
    return max(1, -(-int(need * 1000) // 1000)) if need else 0


def text(boxes):
    """{32: 3, 8: 1} -> '3x32 + 1x8'."""
    return " + ".join(f"{n}x{s}" for s, n in sorted(boxes.items(), reverse=True) if n)


def sizes_of(text_or_list):
    if isinstance(text_or_list, (list, tuple, set)):
        return {int(x) for x in text_or_list if str(x).strip().isdigit()}
    return {int(x) for x in re.findall(r"\d+", str(text_or_list or ""))}


class ShipCargo:
    """A ship's cargo grids, the boxes it takes, and the hangar it gets."""

    def __init__(self, name, vehicle=None, scu=None):
        """name: the ship as Starboard shows it; vehicle: its UEX vehicle row (container sizes, pad);
        scu: the hold you set in HAUL."""
        self.name = name
        ships = data().get("ships", {})
        hit = ships.get(name)
        words = str(name or "").split()
        # second try without the maker: UEX "Anvil Auxilia" is "HM6 Auxilia" in the Wiki grids
        for key in [_norm(name)] + ([_norm(" ".join(words[1:]))] if len(words) > 1 else []):
            if hit is not None:
                break
            for n, v in ships.items():
                nn = _norm(n)
                if nn == key or (len(key) >= 4 and (nn.endswith(key) or key.endswith(nn))):
                    hit = v
                    break
        self.grids = [list(g) for g in hit["grids"]] if hit else None
        self.size = hit.get("size") if hit else None
        if self.grids and scu:  # grids for another setup (cargo modules fitted or not): don't trust them
            vol = sum(g[0] * g[1] * g[2] * (g[3] if len(g) > 3 else 1) for g in self.grids)
            if abs(vol - scu) > 1:
                self.grids = None
        self.sizes = set(SIZES)
        if vehicle and vehicle.get("container_sizes"):
            self.sizes = sizes_of(vehicle.get("container_sizes")) & set(SIZES) or set(SIZES)
        if self.grids:  # a box bigger than every grid can't go in
            self.sizes = {s for s in self.sizes if any(fits_in(BOX[s], g[:3]) for g in self.grids)}
        pad = (vehicle or {}).get("pad_type")
        if self.size in HANGAR:
            self.hangar, self.elevators = HANGAR[self.size]
        elif pad in PAD_HANGAR:
            self.hangar = PAD_HANGAR[pad]
            self.elevators = 1 if self.hangar == "S" else 2
        else:
            self.hangar, self.elevators = None, 0

    @property
    def known(self):
        return bool(self.grids)

    def space(self):
        return Space(self.grids) if self.grids else None

    def hangar_text(self):
        if not self.hangar:
            return ""
        n = self.elevators
        return f"{HANGAR_NAME[self.hangar]} hangar, {n} {HANGAR_NAME[self.hangar]} elevator{'s' if n != 1 else ''}"


def terminal_sizes(ship, buy_terminal, buy_row=None, sell_terminal=None, sell_row=None, via_hangar=None):
    """Box sizes you can use for one good: what the ship takes, what the terminal sells (and the
    next one buys), and what fits the freight elevator you load it through."""
    sizes = set(ship.sizes) if ship else set(SIZES)
    for row in (buy_row, sell_row):
        if row and row.get("container_sizes"):
            got = sizes_of(row["container_sizes"])
            if got:
                sizes &= got
    for t in (buy_terminal, sell_terminal):
        mb = getattr(t, "max_box", 0) if t is not None else 0
        if mb and mb > 0:
            sizes = {s for s in sizes if s <= mb}
    if via_hangar in ELEVATOR:
        top = max_box_for(ELEVATOR[via_hangar])
        sizes = {s for s in sizes if s <= top}
    return sizes


def loads_through(terminal, ship):
    """How cargo bought at a terminal gets to the ship: ('auto', None) when the terminal loads
    it for you, ('hangar', kind) at a station or city (your hangar's elevator), ('elevator', None)
    at an outpost (its own elevator; UEX's largest box covers its size)."""
    if terminal is None:
        return None, None
    if getattr(terminal, "auto_load", False):
        return "auto", None
    if terminal.station or terminal.city:
        return "hangar", ship.hangar if ship else None
    return "elevator", None

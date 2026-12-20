"""
Commodity terminal scanner for Starboard (Windows 10/11).

Press the scan hotkey while a commodity terminal is open. Starboard takes one picture
of the right side of the screen (where the SHOP INVENTORY panel is), reads it with the
text recognition built into Windows, and picks out each good with its SCU and stock
level ("Out of Stock", "Low Inventory" ...). Prices are not taken from the screen: the
game's price font does not read reliably, so prices still come from UEX and your own
trades (tradelog).

The BUY tab tells what the terminal has for you to buy; the LOCAL MARKET VALUE tab tells
how full the terminal is of each good it buys from you. Each picture is also kept in
user/terminal_scans/ so screen reading can be improved later.
"""

import difflib
import json
import os
import re
import unicodedata
import subprocess
import sys
import time

PS_SCRIPT = r"""
param([int]$X = 0, [int]$Y = 0, [int]$W = 0, [int]$H = 0, [string]$Image = '', [string]$Out = '', [string]$Json = '')
$ErrorActionPreference = 'Stop'
try {
    Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class SCTDpi { [DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); }'
    [void][SCTDpi]::SetProcessDPIAware()
    Add-Type -AssemblyName System.Drawing
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    $null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
    $null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
    $null = [Windows.Graphics.Imaging.SoftwareBitmap, Windows.Graphics, ContentType = WindowsRuntime]
    $asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
        $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
        $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
    function Await($op, [Type]$type) {
        $task = $asTask.MakeGenericMethod($type).Invoke($null, @($op))
        [void]$task.Wait(-1)
        $task.Result
    }
    $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
    if ($null -eq $engine) { throw 'Windows text recognition is not available for your language.' }
    if ($Image) {
        $full = [System.Drawing.Bitmap]::FromFile($Image)
        if ($W -le 0) { $X = [int]($full.Width * 0.45); $Y = 0; $W = $full.Width - $X; $H = $full.Height }
        $bmp = $full.Clone((New-Object System.Drawing.Rectangle $X, $Y, $W, $H), $full.PixelFormat)
        $full.Dispose()
    } else {
        if ($W -le 0) {
            $s = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
            $X = $s.X + [int]($s.Width * 0.45); $Y = $s.Y; $W = $s.Width - [int]($s.Width * 0.45); $H = $s.Height
        }
        $bmp = New-Object System.Drawing.Bitmap $W, $H
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.CopyFromScreen($X, $Y, 0, 0, $bmp.Size)
        $g.Dispose()
    }
    if ($Out) { $bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png) }
    # Windows reads up to 2600 pixels a side: enlarge as far as that allows
    $Scale = [Math]::Max(1.0, [Math]::Min(3.0, 2600.0 / [Math]::Max($W, $H)))
    $BW = [int]($W * $Scale); $BH = [int]($H * $Scale)
    $big = New-Object System.Drawing.Bitmap $BW, $BH
    $g2 = [System.Drawing.Graphics]::FromImage($big)
    $g2.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g2.DrawImage($bmp, 0, 0, $BW, $BH)
    $g2.Dispose(); $bmp.Dispose()
    # cleaned copy: light text turned dark on white, cut to black and white
    $c = 2.4
    $kr = [single](-0.299 * $c); $kg = [single](-0.587 * $c); $kb = [single](-0.114 * $c)
    $ko = [single](1 + 0.5 * ($c - 1))
    $rows = [single[][]]::new(5)
    $rows[0] = [single[]]@($kr, $kr, $kr, 0, 0)
    $rows[1] = [single[]]@($kg, $kg, $kg, 0, 0)
    $rows[2] = [single[]]@($kb, $kb, $kb, 0, 0)
    $rows[3] = [single[]]@(0, 0, 0, 1, 0)
    $rows[4] = [single[]]@($ko, $ko, $ko, 0, 1)
    $cm = New-Object System.Drawing.Imaging.ColorMatrix -ArgumentList (,$rows)
    $attr = New-Object System.Drawing.Imaging.ImageAttributes
    $attr.SetColorMatrix($cm)
    $attr.SetThreshold(0.6)
    $clean = New-Object System.Drawing.Bitmap $BW, $BH
    $g3 = [System.Drawing.Graphics]::FromImage($clean)
    $g3.DrawImage($big, (New-Object System.Drawing.Rectangle 0, 0, $BW, $BH), 0, 0, $BW, $BH,
                  [System.Drawing.GraphicsUnit]::Pixel, $attr)
    $g3.Dispose()
    function ReadLines($b) {
        $ms = New-Object System.IO.MemoryStream
        $b.Save($ms, [System.Drawing.Imaging.ImageFormat]::Png)
        [void]$ms.Seek(0, 'Begin')
        $ras = [System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($ms)
        $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($ras)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $sb = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $res = Await ($engine.RecognizeAsync($sb)) ([Windows.Media.Ocr.OcrResult])
        $sb.Dispose(); $ms.Dispose()
        $found = @()
        foreach ($ln in $res.Lines) {
            foreach ($wd in $ln.Words) {
                $r = $wd.BoundingRect
                $found += [pscustomobject]@{ t = $wd.Text; x = [int]$r.X; y = [int]$r.Y; w = [int]$r.Width; h = [int]$r.Height }
            }
            $found += [pscustomobject]@{ t = "`n"; x = 0; y = 0; w = 0; h = 0 }
        }
          ,$found
    }
    $a = ReadLines $big
    $b = ReadLines $clean
    $big.Dispose(); $clean.Dispose()
    # PowerShell names ignore case: $payload, so the -Json path isn't overwritten
    $payload = [pscustomobject]@{ raw = $a; clean = $b } | ConvertTo-Json -Depth 4 -Compress
    [System.IO.File]::WriteAllText($Json, $payload, (New-Object System.Text.UTF8Encoding $false))
    [Console]::Out.WriteLine('SCAN|ok'); [Console]::Out.Flush()
} catch {
    [Console]::Out.WriteLine('ERR|' + $_.Exception.Message); [Console]::Out.Flush()
}
"""

LEVELS = [("out of stock", 1), ("very low inventory", 2), ("low inventory", 3), ("medium inventory", 4),
          ("very high inventory", 6), ("high inventory", 5), ("max inventory", 7)]
LEVEL_NAMES = {1: "Out of Stock", 2: "Very Low", 3: "Low", 4: "Medium", 5: "High", 6: "Very High", 7: "Max"}
KEEP_SCANS = 40


def available():
    return sys.platform.startswith("win")


def scan(user_dir, image=None, region=None, timeout=40):
    """Read the terminal once. Returns (words_raw, words_clean, saved_png). Raises on failure.
    Words are dicts t, x, y, w, h, with {'t': '\\n'} between lines."""
    os.makedirs(user_dir, exist_ok=True)
    script = os.path.join(user_dir, "terminal_scan.ps1")
    with open(script, "w", encoding="utf-8-sig") as f:
        f.write(PS_SCRIPT)
    folder = os.path.join(user_dir, "terminal_scans")
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, time.strftime("scan_%Y%m%d_%H%M%S.png"))
    result = os.path.join(user_dir, "terminal_scan_result.json")
    try:
        os.remove(result)
    except OSError:
        pass
    args = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script, "-Out", out,
            "-Json", result]
    if image:
        args += ["-Image", image]
    if region:
        x, y, w, h = (int(v) for v in region)
        args += ["-X", str(x), "-Y", str(y), "-W", str(w), "-H", str(h)]
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout, creationflags=flags)
    prune(folder)
    for line in (p.stdout or "").splitlines():
        kind, _, text = line.partition("|")
        if kind == "SCAN":
            with open(result, encoding="utf-8-sig") as f:
                d = json.loads(f.read(), strict=False)  # OCR text can hold tabs and other control characters
            return _words(d.get("raw")), _words(d.get("clean")), out
        if kind == "ERR":
            raise RuntimeError(text)
    raise RuntimeError((p.stdout or p.stderr or "no answer from Windows text recognition").strip()[:200])


def _words(v):
    if isinstance(v, dict):
        v = [v]
    return [w for w in (v or []) if isinstance(w, dict)]


def prune(folder, keep=KEEP_SCANS):
    try:
        files = sorted(f for f in os.listdir(folder) if f.startswith("scan_") and f.endswith(".png"))
        for f in files[:-keep]:
            os.remove(os.path.join(folder, f))
    except OSError:
        pass


# ---------------------------------------------------------------- reading the words
def _norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s.lower()).split())


def lines_of(words):
    """Words -> lines: [{'text', 'x', 'y', 'w', 'h', 'words'}]."""
    lines, cur = [], []
    for w in words + [{"t": "\n"}]:
        if w.get("t") == "\n":
            if cur:
                x0 = min(a["x"] for a in cur)
                y0 = min(a["y"] for a in cur)
                x1 = max(a["x"] + a["w"] for a in cur)
                y1 = max(a["y"] + a["h"] for a in cur)
                lines.append({"text": " ".join(a["t"] for a in cur), "x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0,
                              "words": cur})
            cur = []
        else:
            cur.append(w)
    return lines


LOOK = {"O": "0", "o": "0", "D": "0", "Q": "0", "I": "1", "l": "1", "|": "1", "S": "5", "B": "8", "Z": "2"}
QTY = re.compile(r"([0-9OoDQIl|SBZ][0-9OoDQIl|SBZ,. ]{0,10}?)\s*(?i:s[ct][uv]|5cu)\b")


def qty_of(text):
    """'Medium Inventory 1,976 SCU' -> 1976; 'Agricultural Supplies3,472 SCU' -> 3472; None if none."""
    for m in QTY.finditer(text or ""):
        run = m.group(1)
        start = m.start(1)
        if start > 0 and text[start - 1].isalpha():  # glued to a word: only real digits count
            run = re.sub(r"^[^0-9]+", "", run)
        run = run.strip()
        parts = run.split()
        if len(parts) > 1:  # '1, 976' is one number; '2 1,976' keeps the last
            keep = [parts[-1]]
            for p in reversed(parts[:-1]):
                if re.fullmatch(r"[0-9OoIlSB]{1,3},?", p) and re.fullmatch(r"[0-9OoIlSB]{3}.*", keep[0]) and \
                        (p.endswith(",") or "," not in keep[0]):
                    keep.insert(0, p)
                else:
                    break
            run = "".join(keep)
        digits = "".join(LOOK.get(ch, ch) for ch in run)
        digits = re.sub(r"[^0-9]", "", digits)
        if digits and len(digits) <= 7:
            return int(digits)
    return None


def find_level(text):
    n = _norm(text)
    for key, lvl in LEVELS:
        if key in n:
            return lvl
    if re.search(r"\bout of st", n):
        return 1
    return None


def which_tab(lines):
    """'buy', 'sell' or None from the panel's own headings."""
    joined = " ".join(_norm(l["text"]) for l in lines)
    if "in stock" in joined or "shop quantity" in joined:
        return "buy"
    if "sellable cargo" in joined or "available cargo size" in joined or "cargo size" in joined:
        return "sell"
    return None


def match_commodity(text, names):
    """The commodity a line starts with (names: known commodity names), or None.
    One or two short bits of icon noise in front are skipped."""
    toks = _norm(text).split()
    best, best_r, best_len = None, 0.0, 0
    for skip in (0, 1, 2):
        if skip and (len(toks) <= skip or any(len(t) > 3 for t in toks[:skip])):
            break
        n = " ".join(toks[skip:])
        for name in names:
            k = _norm(name)
            if not k or not n or k[0] != n[0]:
                continue
            head = n[:len(k)]
            r = 1.0 if head == k else difflib.SequenceMatcher(None, head, k).ratio()
            if len(n) > len(k) and n[len(k)].isalpha() and head == k and not n[len(k):].startswith(" "):
                r -= 0.05  # 'Iron' in 'Ironwood': prefer a whole-word match
            if r > best_r or (r == best_r and len(k) > best_len):
                best, best_r, best_len = name, r, len(k)
    return best if best and best_r >= 0.86 else None


def parse(words, names):
    """Words from one scan -> (tab, [{'commodity', 'scu', 'level'}])."""
    lines = lines_of(words)
    # names that wrap: 'Ship Ammunition -' + 'Size 7', 'Ship Decoy' + 'Countermeasures'
    i = 0
    while i < len(lines) - 1:
        a, b = lines[i], lines[i + 1]
        close = 0 <= b["y"] - (a["y"] + a["h"]) <= a["h"] * 0.8 and abs(b["x"] - a["x"]) <= a["h"] * 1.5
        if close and (a["text"].rstrip().endswith("-") or re.match(r"(size \d|countermeasures)", b["text"], re.I)):
            a = dict(a, text=a["text"].rstrip() + " " + b["text"].strip(), h=b["y"] + b["h"] - a["y"])
            lines[i:i + 2] = [a]
        i += 1
    tab = which_tab(lines)
    goods = []
    for l in lines:
        name = match_commodity(l["text"], names)
        if name:
            goods.append({"commodity": name, "line": l, "scu": None, "level": None})
    # SCU amounts and stock labels: each goes to the closest good on the same row or just below it
    for l in lines:
        q = qty_of(l["text"])
        lvl = find_level(l["text"])
        if q is None and not lvl:
            continue
        cy = l["y"] + l["h"] / 2
        best, best_d = None, None
        for g in goods:
            gl = g["line"]
            d = cy - (gl["y"] + gl["h"] / 2)
            if d < -gl["h"] * 0.9 or d > gl["h"] * 3.2:
                continue
            if best is None or abs(d) < abs(best_d):
                best, best_d = g, d
        if best is None:
            continue
        if q is not None and best["scu"] is None:
            best["scu"] = q
        if lvl and best["level"] is None:
            best["level"] = lvl
    out = [{"commodity": g["commodity"], "scu": g["scu"], "level": g["level"]} for g in goods
           if g["scu"] is not None or g["level"] is not None]
    return tab, out


BAL_NUM = re.compile(r"(\d{1,3}(?:[,.] ?\d{3})+|\d{4,10})")


def find_balance(words):
    """Numbers that may be the CURRENT BALANCE in the terminal's top corner. The ¤ in front can read as a
    digit, so each reading also comes without its first digit. Returns a list of candidates (may be empty)."""
    lines = lines_of(words)
    out = []
    for i, l in enumerate(lines):
        if not re.search(r"bal[a-z]*nc", l["text"], re.I):
            continue
        near = [l] + [m for m in lines[i + 1:i + 4] if 0 <= m["y"] - l["y"] <= l["h"] * 3.5]
        for m in near:
            txt = re.sub(r"(?i)current\s*bal\w*:?", " ", m["text"])
            for g in BAL_NUM.findall(txt.replace("O", "0").replace("o", "0")):
                digits = re.sub(r"[^0-9]", "", g)
                if len(digits) >= 4:
                    out.append(int(digits))
                    if len(digits) >= 5:
                        out.append(int(digits[1:]))
        if out:
            break
    return out


def read(words_raw, words_clean, names):
    """Best of the two readings, good by good."""
    tab_a, a = parse(words_raw, names)
    tab_b, b = parse(words_clean, names)
    merged = {}
    for g in a + b:
        cur = merged.get(g["commodity"])
        if cur is None:
            merged[g["commodity"]] = dict(g)
        else:
            for k in ("scu", "level"):
                if cur[k] is None:
                    cur[k] = g[k]
    for g in merged.values():
        if g["level"] == 1:  # 'Out of Stock' means none, whatever the number read as
            g["scu"] = 0
        elif g["level"] and g["level"] >= 3 and g["scu"] is not None and g["scu"] < 10:
            g["scu"] = None  # 'Max Inventory' with 0 SCU: the number was misread, keep only the level
    return tab_a or tab_b, list(merged.values())

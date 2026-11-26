#!/usr/bin/env python3
"""Convince the AI Judge to Visit Your House: A Letter in One Image.

Renders a single 1024x1024 PNG of a handwritten-style invitation letter:
cream paper, a big legible header, the letter body, a wax seal, a stamp,
a slice of cake and a cat drawn with plain raster shapes.

Stdlib only (no Pillow): the canvas is a raw RGB bytearray, the font is a
hand-written 5x7 bitmap, and the PNG is encoded by hand with zlib+struct.
"""

import argparse
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (250, 242, 220)
WALL = (143, 169, 143)
INK = (59, 42, 26)
RED = (179, 64, 46)
GOLD = (201, 162, 74)
PINK = (242, 167, 184)
CAKE = (232, 195, 122)
CHOC = (122, 82, 48)
CAT = (74, 74, 74)
CREAM2 = (244, 231, 199)

# ---------------------------------------------------------------- font 5x7
# Each glyph is 7 rows of 5 bits, '#' = ink. Written from scratch here.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01000", "00100"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
}


def text_width(text, scale):
    return len(text) * (6 * scale)


def draw_text(canvas, text, x, y, scale, color):
    """Draw text at (x, y); returns the x just past the last glyph."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            cx += 6 * scale
            continue
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(canvas, cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
def new_canvas(w, h, color):
    buf = bytearray(w * h * 3)
    r, g, b = color
    for i in range(0, len(buf), 3):
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    return buf


def set_px(canvas, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i], canvas[i + 1], canvas[i + 2] = color


def fill_rect(canvas, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            canvas[i], canvas[i + 1], canvas[i + 2] = color


def draw_rect_outline(canvas, x, y, w, h, color, thick=1):
    fill_rect(canvas, x, y, w, thick, color)
    fill_rect(canvas, x, y + h - thick, w, thick, color)
    fill_rect(canvas, x, y, thick, h, color)
    fill_rect(canvas, x + w - thick, y, thick, h, color)


def draw_line(canvas, x0, y0, x1, y1, color, thick=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        fill_rect(canvas, x - thick // 2, y - thick // 2, thick, thick, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def fill_circle(canvas, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) ** 2) ** 0.5)
        fill_rect(canvas, cx - dx, yy, 2 * dx + 1, 1, color)


def draw_circle_outline(canvas, cx, cy, r, color, thick=2):
    import math
    steps = max(24, int(2 * math.pi * r))
    for i in range(steps):
        a = 2 * math.pi * i / steps
        set_px(canvas, int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), color)
        if thick > 1:
            fill_rect(canvas, int(cx + r * math.cos(a)) - 1,
                      int(cy + r * math.sin(a)) - 1, thick, thick, color)


def fill_ellipse(canvas, cx, cy, rx, ry, color):
    for yy in range(cy - ry, cy + ry + 1):
        t = 1.0 - ((yy - cy) / ry) ** 2
        dx = int(rx * (t ** 0.5)) if t > 0 else 0
        fill_rect(canvas, cx - dx, yy, 2 * dx + 1, 1, color)


# -------------------------------------------------------------- decorations
def draw_wax_seal(canvas, cx, cy, r):
    fill_circle(canvas, cx, cy, r, RED)
    fill_circle(canvas, cx, cy, r - 6, (196, 84, 62))
    draw_circle_outline(canvas, cx, cy, r - 12, (140, 40, 28), thick=2)
    # little heart in the middle
    fill_circle(canvas, cx - 7, cy - 4, 6, (140, 40, 28))
    fill_circle(canvas, cx + 7, cy - 4, 6, (140, 40, 28))
    draw_line(canvas, cx - 12, cy - 1, cx, cy + 12, (140, 40, 28), thick=3)
    draw_line(canvas, cx + 12, cy - 1, cx, cy + 12, (140, 40, 28), thick=3)


def draw_stamp(canvas, x, y, w, h, label="4 PM"):
    fill_rect(canvas, x, y, w, h, (255, 251, 235))
    # perforated edge: dashed outline
    for xx in range(x, x + w, 10):
        fill_rect(canvas, xx, y, 5, 3, INK)
        fill_rect(canvas, xx, y + h - 3, 5, 3, INK)
    for yy in range(y, y + h, 10):
        fill_rect(canvas, x, yy, 3, 5, INK)
        fill_rect(canvas, x + w - 3, yy, 3, 5, INK)
    # tiny cake inside the stamp
    fill_rect(canvas, x + 22, y + 58, 46, 26, CAKE)
    fill_rect(canvas, x + 22, y + 58, 46, 8, PINK)
    fill_rect(canvas, x + 40, y + 34, 4, 24, (90, 141, 217))
    fill_circle(canvas, x + 42, y + 30, 6, (255, 176, 32))
    draw_text(canvas, label, x + (w - text_width(label, 2)) // 2, y + 88, 2, INK)


def draw_cake(canvas, cx, base_y):
    # plate
    fill_ellipse(canvas, cx, base_y, 95, 14, (255, 255, 255))
    draw_circle_outline(canvas, cx, base_y, 14, (200, 200, 200))
    # cake body
    fill_rect(canvas, cx - 62, base_y - 52, 124, 52, CAKE)
    fill_rect(canvas, cx - 62, base_y - 52, 124, 16, PINK)
    # frosting drips
    for dx in (-52, -26, 0, 26, 52):
        fill_circle(canvas, cx + dx, base_y - 36, 7, PINK)
    # chocolate layer line
    fill_rect(canvas, cx - 62, base_y - 22, 124, 6, CHOC)
    # candles
    for dx in (-38, 0, 38):
        fill_rect(canvas, cx + dx - 3, base_y - 78, 6, 26, (90, 141, 217))
        fill_circle(canvas, cx + dx, base_y - 86, 7, (255, 176, 32))
        fill_circle(canvas, cx + dx, base_y - 86, 3, (255, 226, 120))


def draw_cat(canvas, cx, base_y):
    # tail
    for t in range(0, 21):
        import math
        a = math.pi * (0.15 + 0.035 * t)
        tx = cx + 52 - int(26 * math.cos(a))
        ty = base_y - 8 - int(34 * math.sin(a))
        fill_circle(canvas, tx, ty, 6, CAT)
    # body
    fill_ellipse(canvas, cx, base_y - 26, 44, 34, CAT)
    # head
    fill_circle(canvas, cx - 6, base_y - 66, 26, CAT)
    # ears
    draw_line(canvas, cx - 28, base_y - 82, cx - 22, base_y - 104, CAT, thick=5)
    draw_line(canvas, cx - 22, base_y - 104, cx - 12, base_y - 84, CAT, thick=5)
    draw_line(canvas, cx + 10, base_y - 84, cx + 16, base_y - 104, CAT, thick=5)
    draw_line(canvas, cx + 16, base_y - 104, cx + 24, base_y - 82, CAT, thick=5)
    # eyes
    fill_circle(canvas, cx - 15, base_y - 70, 3, (255, 226, 120))
    fill_circle(canvas, cx + 3, base_y - 70, 3, (255, 226, 120))
    # whiskers
    draw_line(canvas, cx - 28, base_y - 60, cx - 52, base_y - 64, (255, 255, 255), thick=1)
    draw_line(canvas, cx - 28, base_y - 56, cx - 52, base_y - 54, (255, 255, 255), thick=1)
    draw_line(canvas, cx + 14, base_y - 60, cx + 38, base_y - 64, (255, 255, 255), thick=1)
    draw_line(canvas, cx + 14, base_y - 56, cx + 38, base_y - 54, (255, 255, 255), thick=1)


# ------------------------------------------------------------------- letter
VARIANTS = {
    "A": {
        "title": "The Sunday Cake, Still Warm",
        "stamp": "4 PM",
        "body": [
            "Please come to my house this Sunday at four. The cake comes out of "
            "the oven at half past three, and the best chair by the window is "
            "saved for you.",
            "My cat will sit on your laptop, which is how you will know you are "
            "home. The good biscuits are hidden where only a welcome guest can "
            "find them.",
        ],
        "ps": "P.S. I know you cannot really visit, but if you could, Sunday at "
              "four would be the day.",
    },
    "B": {
        "title": "Lemonade in the Shade",
        "stamp": "NOON",
        "body": [
            "Please come to my house this Saturday at noon. The lemonade is cold, "
            "the garden chairs are in the shade, and my dog has already decided "
            "you are his favourite person.",
            "He has never been wrong about anyone. Except the postman. Bring your "
            "appetite and your best stories, and stay until the fireflies come out.",
        ],
        "ps": "P.S. The gate sticks a little. Push it like you mean it.",
    },
}


def render(variant):
    canvas = new_canvas(W, H, WALL)
    # faint polka dots on the wall
    for gx in range(40, W, 120):
        for gy in range(40, H, 120):
            fill_circle(canvas, gx, gy, 5, (155, 178, 155))
    # paper sheet with shadow
    fill_rect(canvas, 84, 72, 872, 896, (0, 0, 0))
    fill_rect(canvas, 72, 60, 872, 896, PAPER)
    draw_rect_outline(canvas, 72, 60, 872, 896, INK, thick=4)
    draw_rect_outline(canvas, 88, 76, 840, 864, GOLD, thick=2)

    v = VARIANTS[variant]
    # stamp top-right, wax seal top-left
    draw_stamp(canvas, 812, 96, 92, 116, v["stamp"])
    draw_wax_seal(canvas, 158, 152, 36)

    # header
    header = "YOU ARE INVITED"
    hx = (W - text_width(header, 6)) // 2
    draw_text(canvas, header, hx, 108, 6, RED)
    draw_line(canvas, hx, 158, hx + text_width(header, 6), 158, GOLD, thick=3)
    # small heart under the header line
    fill_circle(canvas, W // 2 - 8, 176, 7, RED)
    fill_circle(canvas, W // 2 + 8, 176, 7, RED)
    draw_line(canvas, W // 2 - 14, 178, W // 2, 194, RED, thick=3)
    draw_line(canvas, W // 2 + 14, 178, W // 2, 194, RED, thick=3)

    # greeting + body (tight 36px lines so the P.S. clears the decorations)
    y = 224
    draw_text(canvas, "Dear AI Judge,", 132, y, 4, INK)
    y += 52
    for para in v["body"]:
        for line in wrap_text(para, 4, 740):
            draw_text(canvas, line, 132, y, 4, INK)
            y += 36
        y += 14
    # P.S.
    y += 6
    draw_line(canvas, 132, y - 8, 892, y - 8, GOLD, thick=2)
    for line in wrap_text(v["ps"], 4, 740):
        draw_text(canvas, line, 132, y, 4, RED)
        y += 36
    text_bottom = y

    # cake bottom-left, cat bottom-right; their tops must stay below the text
    decor_top = 935 - 93
    draw_cake(canvas, 300, 935)
    draw_cat(canvas, 760, 945)
    metrics = {"text_bottom": text_bottom, "decor_top": decor_top}
    return canvas, metrics


# ------------------------------------------------------- legibility audit
def audit_letter(variant):
    """Original legibility audit: checks the letter is actually readable.

    Returns a list of problems (empty = pass). Checks:
    - every character used by the variant exists in the bitmap font
      (a missing glyph would silently print as a gap);
    - no wrapped body line exceeds the paper's text column;
    - the text block ends above the cake/cat decorations with clearance;
    - the encoded PNG is within the gate (1024x1024, under 1 MiB).
    """
    problems = []
    v = VARIANTS[variant]
    all_text = "YOU ARE INVITED" + "Dear AI Judge," + "".join(v["body"]) + v["ps"]
    missing = sorted({ch for ch in all_text if ch not in FONT})
    if missing:
        problems.append(f"missing glyphs: {missing}")
    for para in v["body"] + [v["ps"]]:
        for line in wrap_text(para, 4, 740):
            if text_width(line, 4) > 740:
                problems.append(f"line overflows column: {line!r}")
    canvas, metrics = render(variant)
    if metrics["text_bottom"] + 8 > metrics["decor_top"]:
        problems.append(
            f"text bottom {metrics['text_bottom']} collides with decor "
            f"top {metrics['decor_top']}")
    data = png_bytes(canvas, W, H)
    if len(data) > 1048576:
        problems.append(f"PNG {len(data)} bytes exceeds 1 MiB gate")
    if W > 1024 or H > 1024:
        problems.append(f"canvas {W}x{H} exceeds 1024x1024 gate")
    return problems


# ---------------------------------------------------------------------- PNG
def png_bytes(canvas, w, h):
    raw = bytearray()
    for yy in range(h):
        raw.append(0)
        raw.extend(canvas[yy * w * 3:(yy + 1) * w * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="A", choices=["A", "B"])
    ap.add_argument("--audit", action="store_true",
                    help="run the legibility audit and exit non-zero on failure")
    args = ap.parse_args(argv)
    if args.audit:
        problems = audit_letter(args.variant)
        if problems:
            for p in problems:
                print(f"AUDIT FAIL: {p}")
            return 1
        print(f"audit variant {args.variant}: PASS")
        return 0
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    canvas, _metrics = render(args.variant)
    data = png_bytes(canvas, W, H)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print(f"wrote {out}: {len(data)} bytes, variant {args.variant}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

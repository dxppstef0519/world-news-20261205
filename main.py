"""make.fun entry: sum up 5 December 2026 world news in one image.

Pure standard-library program. It draws a newspaper front page with a
small bitmap font and writes it as a PNG to /output/entry.png.
No network, no randomness, no clock: two runs write identical bytes.
"""

import struct
import zlib

W = 1024
H = 1024
PAPER = (247, 243, 234)
INK = (20, 16, 12)
RED = (179, 35, 42)
GREY = (96, 90, 80)

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#####", "...#.", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "·": (".....", ".....", ".....", ".##..", ".##..", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#..##", "#..##"),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
}


def new_canvas():
    return bytearray(bytes(PAPER) * (W * H))


def rect(px, x, y, w, h, color):
    r, g, b = color
    for yy in range(y, y + h):
        if yy < 0 or yy >= H:
            continue
        base = yy * W * 3
        for xx in range(x, x + w):
            if xx < 0 or xx >= W:
                continue
            i = base + xx * 3
            px[i] = r
            px[i + 1] = g
            px[i + 2] = b


def rectc(px, x, y, w, h, color, clip):
    x0, y0, x1, y1 = clip
    r, g, b = color
    for yy in range(max(y, y0), min(y + h, y1)):
        if yy < 0 or yy >= H:
            continue
        base = yy * W * 3
        for xx in range(max(x, x0), min(x + w, x1)):
            if xx < 0 or xx >= W:
                continue
            i = base + xx * 3
            px[i] = r
            px[i + 1] = g
            px[i + 2] = b


def circle(px, cx, cy, r, color, clip=None):
    x0, y0, x1, y1 = clip if clip else (0, 0, W, H)
    r0, g0, b0 = color
    for yy in range(cy - r, cy + r + 1):
        if yy < y0 or yy >= y1 or yy < 0 or yy >= H:
            continue
        dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
        base = yy * W * 3
        for xx in range(cx - dx, cx + dx + 1):
            if xx < x0 or xx >= x1 or xx < 0 or xx >= W:
                continue
            i = base + xx * 3
            px[i] = r0
            px[i + 1] = g0
            px[i + 2] = b0


def flame(px, cx, base, h, clip):
    steps = 14
    for i in range(steps):
        t = i / steps
        cy = int(base - t * h)
        r = int((1 - t) * h * 0.32) + 2
        circle(px, cx + ((i * 37) % 11) - 5, cy, r, (214, 69, 32), clip)
    for i in range(steps):
        t = i / steps
        cy = int(base - t * h * 0.72)
        r = int((1 - t) * h * 0.20) + 2
        circle(px, cx + ((i * 53) % 9) - 4, cy, r, (242, 140, 40), clip)
    for i in range(steps // 2):
        t = i / (steps // 2)
        cy = int(base - t * h * 0.42)
        r = int((1 - t) * h * 0.11) + 1
        circle(px, cx, cy, r, (250, 205, 80), clip)


def text_width(text, scale):
    if not text:
        return 0
    return (len(text) * 6 - 1) * scale


def draw_text(px, x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            line = glyph[row]
            for col in range(5):
                if line[col] == "#":
                    rect(px, cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x


def draw_centered(px, y, text, scale, color):
    return draw_text(px, (W - text_width(text, scale)) // 2, y, text, scale, color)


def wrap_text(text, scale, max_width):
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def save_png(px, path):
    raw = bytearray()
    row_bytes = W * 3
    for yy in range(H):
        raw.append(0)
        raw += px[yy * row_bytes:(yy + 1) * row_bytes]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


MARGIN = 52
CW = W - 2 * MARGIN  # content width


def rule(px, y, h=3):
    rect(px, MARGIN, y, CW, h, INK)


def para(px, x, y, text, scale, color, width, leading):
    lines = wrap_text(text, scale, width)
    for line in lines:
        draw_text(px, x, y, line, scale, color)
        y += 7 * scale + leading
    return y


def draw_tunnel_scene(px, x, y, w, h):
    clip = (x, y, x + w, y + h)
    night = (26, 28, 40)
    base = y + h
    rectc(px, x, y, w, h, night, clip)
    # Moon, partly covered so it reads as a crescent
    circle(px, x + w - 90, y + 36, 17, (232, 228, 205), clip)
    circle(px, x + w - 98, y + 30, 14, night, clip)
    # Tunnel mouth: pale arch ring, black opening
    cx = x + 250
    circle(px, cx, base, 128, (88, 86, 92), clip)
    circle(px, cx, base, 100, (10, 10, 12), clip)
    # Road strip with dashes
    rectc(px, x, base - 24, w, 24, (52, 52, 60), clip)
    for dx in range(0, w, 90):
        rectc(px, x + dx + 20, base - 14, 44, 5, (226, 190, 92), clip)
    # Bus silhouette right of the tunnel mouth
    bx, by, bw, bh = x + 470, base - 88, 330, 64
    rectc(px, bx, by, bw, bh, (148, 156, 168), clip)
    for i in range(6):
        rectc(px, bx + 16 + i * 52, by + 10, 38, 22, (40, 46, 58), clip)
    rectc(px, bx, by + bh - 10, bw, 10, (96, 102, 112), clip)
    circle(px, bx + 52, base - 13, 12, (16, 16, 18), clip)
    circle(px, bx + bw - 52, base - 13, 12, (16, 16, 18), clip)
    # Flames at the tunnel mouth and the bus front, smoke above
    flame(px, x + 415, base - 16, 105, clip)
    flame(px, x + 505, base - 14, 80, clip)
    flame(px, bx + 26, base - 24, 68, clip)
    for sx, sy, sr in ((x + 430, y + 40, 24), (x + 482, y + 28, 30),
                       (x + 548, y + 38, 22), (x + 612, y + 26, 27)):
        circle(px, sx, sy, sr, (105, 105, 112), clip)
    # Frame
    rect(px, x, y, w, 4, INK)
    rect(px, x, y + h - 4, w, 4, INK)
    rect(px, x, y, 4, h, INK)
    rect(px, x + w - 4, y, 4, h, INK)


def build_poster():
    px = new_canvas()

    # Masthead
    y = 30
    draw_centered(px, y, "THE WORLD IN ONE DAY", 6, INK)
    y += 48
    rule(px, y, 5)
    y += 10
    draw_centered(px, y, "SATURDAY · 5 DECEMBER 2026", 3, INK)
    y += 30
    rule(px, y, 2)
    y += 14

    # Lead story: Fujian tunnel fire, with a drawn scene panel
    draw_text(px, MARGIN, y, "CHINA · FUJIAN", 4, RED)
    y += 36
    draw_tunnel_scene(px, MARGIN, y, CW, 150)
    y += 166
    top = y
    draw_text(px, MARGIN, top, "26", 20, RED)
    hx = MARGIN + text_width("26", 20) + 36
    hy = top + 2
    for line in ("DEAD IN", "TUNNEL FIRE"):
        draw_text(px, hx, hy, line, 9, INK)
        hy += 72
    y = top + 142
    rect(px, MARGIN, y, CW, 3, RED)
    y += 14
    y = para(px, MARGIN, y,
             "A TRUCK LOAD OF PLASTIC GOODS CAUGHT FIRE IN A HIGHWAY TUNNEL "
             "IN FUJIAN. MOST OF THE DEAD WERE BUS PASSENGERS TRAPPED IN "
             "THE SMOKE.",
             3, INK, CW, 7)
    y += 6
    rule(px, y, 2)
    y += 14

    # Second story: Reko Diq mine attack
    draw_text(px, MARGIN, y, "PAKISTAN · REKO DIQ", 4, RED)
    y += 36
    for line in ("MINE ATTACK: 8 DEAD,", "950 RESCUED"):
        draw_text(px, MARGIN, y, line, 6, INK)
        y += 52
    y = para(px, MARGIN, y,
             "GUNMEN STORMED THE MINE, TOOK SOME 30 HOSTAGES. TROOPS FREED "
             "950 PEOPLE. THE MINE SHUT DOWN.",
             3, INK, CW, 6)
    y += 6
    rule(px, y, 2)
    y += 14

    # Briefs, two columns
    col_w = (CW - 28) // 2
    briefs = [
        ("FORT HOOD · U.S.",
         "FIRST U.S. MILITARY EXECUTION IN 65 YEARS."),
        ("STRAIT OF HORMUZ",
         "DOWNED U.S. F-16: PROBE TURNS TO FRIENDLY FIRE."),
        ("PAPUA · INDONESIA",
         "11 SUSPECTS NAMED AFTER RIOTS THAT KILLED 64."),
        ("GAMBIA",
         "PRESIDENTIAL VOTE; BARROW SEEKS THIRD TERM."),
    ]
    row_y = y
    for row in range(2):
        bottoms = []
        for col in range(2):
            kicker, text = briefs[row * 2 + col]
            bx = MARGIN + col * (col_w + 28)
            draw_text(px, bx, row_y, kicker, 3, RED)
            bottoms.append(para(px, bx, row_y + 26, text, 3, INK, col_w, 5))
        row_y = max(bottoms) + 10

    # Footer
    draw_centered(px, H - 20, "SOURCES: XINHUA · REUTERS · AP · BBC", 2, GREY)
    return px


def main():
    px = build_poster()
    try:
        size = save_png(px, "/output/entry.png")
    except OSError:
        size = save_png(px, "entry.png")
    print("wrote entry.png", size, "bytes")


if __name__ == "__main__":
    main()

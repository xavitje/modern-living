"""Block textures for Modern Living: clean, modern, 16x16 (screens animate). Run via tools/generate.py."""
import random
from PIL import Image

S = 16


def clamp(v):
    return max(0, min(255, int(v)))


def shade(c, f):
    return tuple(clamp(x * f) for x in c[:3]) + ((c[3],) if len(c) > 3 else (255,))


def mix(a, b, t):
    return tuple(clamp(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def flat(c, noise=4, seed=0):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            n = rnd.uniform(-noise, noise)
            im.putpixel((x, y), tuple(clamp(v + n) for v in c[:3]) + (255,))
    return im


def fabric(c, seed=1):
    """Soft woven upholstery: a faint cross weave."""
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            f = 1.0 + (0.035 if (x + y) % 2 == 0 else -0.035) + rnd.uniform(-0.025, 0.025)
            if y % 4 == 0:
                f -= 0.03
            im.putpixel((x, y), shade(c, f))
    return im


def wood(c, seed=2, plank=True):
    """Pale modern wood: long smooth grain, a seam every 8 pixels."""
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S))
    lines = [rnd.uniform(-0.06, 0.06) for _ in range(S)]
    for y in range(S):
        for x in range(S):
            f = 1.0 + lines[y] + rnd.uniform(-0.02, 0.02)
            if rnd.random() < 0.04:
                f -= 0.08
            if plank and y % 8 == 7:
                f -= 0.12
            im.putpixel((x, y), shade(c, f))
    return im


def marble(seed=3):
    rnd = random.Random(seed)
    im = flat((236, 236, 234), 3, seed)
    for _ in range(3):  # grey veins
        x, y = rnd.randrange(S), 0
        while y < S:
            im.putpixel((x % S, y), (196, 198, 202, 255))
            x += rnd.choice((-1, 0, 1, 1))
            y += 1
    return im


def brushed(c, seed=4):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S))
    row = [rnd.uniform(-0.05, 0.05) for _ in range(S)]
    for y in range(S):
        for x in range(S):
            im.putpixel((x, y), shade(c, 1 + row[y] + rnd.uniform(-0.01, 0.01)))
    return im


def tiles(c, grout, seed=5):
    im = flat(c, 2, seed)
    for i in range(S):
        for j in range(S):
            if i % 8 == 0 or j % 8 == 0:
                im.putpixel((i, j), grout + (255,))
    return im


def glass():
    im = flat((190, 220, 232), 2, 6)
    for i in range(S):  # a light streak
        for k in (0, 1):
            x = i + k - 3
            if 0 <= x < S:
                im.putpixel((x, S - 1 - i), (232, 246, 250, 255))
    return im


def leaves(seed=7):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            g = rnd.choice([(58, 128, 64), (72, 148, 72), (46, 108, 54), (88, 164, 84)])
            im.putpixel((x, y), g + (255,))
    return im


def rug(c, seed=8):
    """A low-pile rug with a border."""
    im = fabric(c, seed)
    for i in range(S):
        for j in (0, 1, S - 2, S - 1):
            im.putpixel((i, j), shade(c, 0.82))
            im.putpixel((j, i), shade(c, 0.82))
    return im


def ribbed(c):
    """Garage door panel: horizontal ribs."""
    im = flat(c, 2, 9)
    for y in range(S):
        if y % 4 == 3:
            for x in range(S):
                im.putpixel((x, y), shade(c, 0.8))
        elif y % 4 == 0:
            for x in range(S):
                im.putpixel((x, y), shade(c, 1.06))
    return im


def front_drawers(body, handle, rows=2):
    """Cabinet front: doors/drawers with a thin gap and a bar handle."""
    im = flat(body, 2, 10)
    h = S // rows
    for r in range(rows):
        y0 = r * h
        for x in range(S):
            im.putpixel((x, y0), shade(body, 0.78))
        for x in range(5, 11):
            im.putpixel((x, y0 + 2), handle + (255,))
    for y in range(S):
        im.putpixel((0, y), shade(body, 0.85))
        im.putpixel((S - 1, y), shade(body, 0.85))
    return im


def front_doors(body, handle):
    """Two doors with vertical handles in the middle (cabinets, wardrobe)."""
    im = flat(body, 2, 11)
    for y in range(S):
        im.putpixel((7, y), shade(body, 0.75))
        im.putpixel((0, y), shade(body, 0.85))
        im.putpixel((S - 1, y), shade(body, 0.85))
    for y in range(5, 11):
        im.putpixel((5, y), handle + (255,))
        im.putpixel((9, y), handle + (255,))
    return im


def fridge_front():
    body = (238, 240, 242)
    im = brushed(body, 12)
    for x in range(S):
        im.putpixel((x, 0), shade(body, 0.8))
    for y in range(3, 13):
        im.putpixel((13, y), (150, 154, 160, 255))
    return im


def stove_top(lit):
    im = flat((34, 34, 38), 2, 13)
    ring = (230, 70, 40) if lit else (70, 70, 76)
    for cx, cy in ((4, 4), (11, 4), (4, 11), (11, 11)):
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if 3 <= dx * dx + dy * dy <= 5:
                    im.putpixel((cx + dx, cy + dy), ring + (255,))
    return im


def oven_front(lit):
    im = brushed((60, 62, 68), 14)
    win = (255, 150, 60) if lit else (24, 24, 28)
    for y in range(5, 13):
        for x in range(2, 14):
            im.putpixel((x, y), win + (255,) if lit and (x + y) % 3 else shade(win, 1.0 if lit else 1.2))
    for x in range(3, 13):
        im.putpixel((x, 3), (200, 200, 205, 255))
    for x in (3, 6, 9, 12):
        im.putpixel((x, 1), (160, 160, 165, 255))
    return im


def microwave_front(lit):
    im = flat((232, 232, 234), 2, 15)
    win = (255, 190, 110) if lit else (26, 26, 30)
    for y in range(3, 13):
        for x in range(1, 11):
            im.putpixel((x, y), win + (255,))
    for y in range(3, 13):
        for x in range(12, 15):
            im.putpixel((x, y), (40, 40, 44, 255))
    im.putpixel((13, 4), (80, 220, 120, 255) if lit else (60, 60, 64, 255))
    for y in (7, 9, 11):
        im.putpixel((13, y), (150, 150, 155, 255))
    return im


def screen_off():
    im = flat((16, 16, 20), 1, 16)
    for i in range(6):
        im.putpixel((2 + i, 2), (40, 40, 48, 255))
    return im


def frames(draw, n):
    """An animated texture: n frames of 16x16 stacked vertically."""
    im = Image.new("RGBA", (S, S * n))
    for f in range(n):
        im.paste(draw(f), (0, f * S))
    return im


def channel_nature(f):
    im = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            if y < 9:
                c = mix((110, 170, 235), (180, 215, 245), y / 9)
            else:
                c = (80, 160, 70) if (x + f + y) % 7 else (70, 140, 60)
            im.putpixel((x, y), c + (255,) if len(c) == 3 else c)
    sx = (f * 2) % 20 - 2  # a cloud drifting by
    for dx in range(4):
        for dy in range(2):
            if 0 <= sx + dx < S:
                im.putpixel((sx + dx, 3 + dy), (245, 248, 250, 255))
    im.putpixel((12, 2), (255, 230, 120, 255))
    return im


def channel_news(f):
    im = Image.new("RGBA", (S, S), (30, 50, 110, 255))
    for y in range(3, 11):  # presenter
        for x in range(6, 10):
            im.putpixel((x, y), (230, 190, 160, 255) if y < 6 else (60, 60, 70, 255))
    for x in range(S):  # ticker
        for y in (12, 13, 14):
            im.putpixel((x, y), (200, 30, 40, 255))
        if (x + f) % 3 == 0:
            im.putpixel((x, 13), (250, 250, 250, 255))
    for x in range(1, 5):
        im.putpixel((x, 1), (250, 250, 250, 255))
    return im


def channel_sports(f):
    im = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            im.putpixel((x, y), (60, 150, 70, 255) if (x // 2) % 2 else (70, 165, 80, 255))
    for y in range(S):
        im.putpixel((8, y), (235, 235, 235, 255))
    bx, by = (3 + f) % 14 + 1, 6 + (f % 4 if f % 8 < 4 else 3 - f % 4)
    im.putpixel((bx, by), (255, 255, 255, 255))
    for i, (px, py) in enumerate(((4, 10), (11, 5), (12, 11))):
        im.putpixel((px + (f // 2 + i) % 2, py), (220, 40, 40, 255) if i else (40, 80, 220, 255))
    return im


def desktop(f=0):
    im = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            im.putpixel((x, y), mix((60, 110, 200), (150, 90, 210), (x + y) / 30))
    for y in range(3, 10):  # a window
        for x in range(3, 12):
            im.putpixel((x, y), (245, 245, 248, 255) if y > 3 else (220, 220, 226, 255))
    for x in range(4, 10):
        if (x + f) % 4:
            im.putpixel((x, 5), (80, 80, 90, 255))
    for x in range(S):
        im.putpixel((x, S - 1), (30, 30, 36, 255))
    return im


def mirror():
    im = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            im.putpixel((x, y), mix((170, 190, 205), (230, 238, 244), ((x + y) % 16) / 16))
    return im


def keyboard():
    im = flat((40, 40, 44), 1, 17)
    for y in range(2, 14, 3):
        for x in range(1, 15, 2):
            im.putpixel((x, y), (90, 90, 96, 255))
    return im


def books(seed=18):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    base = wood((214, 186, 150), 19, plank=False)
    im.paste(base)
    for shelf in (0, 8):
        x = 1
        while x < 15:
            w = rnd.choice((1, 2))
            c = rnd.choice([(170, 50, 50), (50, 90, 160), (230, 220, 200), (60, 130, 90), (40, 40, 44), (210, 160, 60)])
            h = rnd.randint(4, 6)
            for xx in range(x, min(15, x + w)):
                for y in range(shelf + 7 - h, shelf + 7):
                    im.putpixel((xx, y), shade(c, 1.0 if xx == x else 0.9))
            x += w + (1 if rnd.random() < 0.3 else 0)
    return im


def pillow():
    im = fabric((246, 246, 244), 20)
    for x in range(S):
        im.putpixel((x, 0), (225, 225, 222, 255))
    return im


def lamp(on):
    return flat((255, 244, 214) if on else (226, 222, 210), 2, 21)


def button(lit):
    im = flat((40, 40, 44), 1, 22)
    for y in range(5, 11):
        for x in range(5, 11):
            if (x - 7.5) ** 2 + (y - 7.5) ** 2 < 9:
                im.putpixel((x, y), (120, 200, 255, 255) if lit else (200, 200, 205, 255))
    return im


def soil():
    return flat((76, 56, 40), 6, 23)


def water():
    rnd = random.Random(21)
    im = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            n = rnd.uniform(-8, 8) + (10 if (x + y * 3) % 7 == 0 else 0)
            im.putpixel((x, y), (clamp(84 + n), clamp(160 + n), clamp(226 + n), 200))
    return im


def washer_front(f=None):
    """f = None: off; otherwise frame f of the turning drum."""
    im = flat((240, 240, 238), 2, 22)
    for x in range(S):
        im.putpixel((x, 3), (200, 202, 206, 255))
    im.putpixel((2, 1), (80, 220, 120, 255) if f is not None else (120, 122, 126, 255))
    for x in (10, 12, 14):
        im.putpixel((x, 1), (150, 152, 158, 255))
    for y in range(5, 15):
        for x in range(3, 13):
            d = (x - 7.5) ** 2 + (y - 9.5) ** 2
            if d <= 25:
                c = (150, 154, 160) if d > 14 else (30, 32, 38) if f is None else (70, 130, 200)
                im.putpixel((x, y), c + (255,))
    if f is not None:  # laundry going round
        for dx, dy in [((1, -2), (2, 1), (-1, 2), (-2, -1))[(f + k) % 4] for k in (0, 2)]:
            im.putpixel((7 + dx, 9 + dy), (236, 240, 248, 255))
    return im


def grill(lit):
    im = flat((30, 30, 34), 2, 23)
    rnd = random.Random(24)
    for y in range(1, 15):
        for x in range(1, 15):
            if y % 2:  # the grate
                im.putpixel((x, y), (120, 122, 128, 255))
            elif lit:  # glowing coals between the bars
                im.putpixel((x, y), (clamp(rnd.uniform(190, 255)), clamp(rnd.uniform(60, 130)), 30, 255))
    return im

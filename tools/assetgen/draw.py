"""Tiny pixel-art drawing surface and helpers (stdlib only)."""

import random
import zlib

from palette import CLEAR
from pngio import write_png


def seeded(name):
    """Deterministic RNG per logical image name (process-independent)."""
    return random.Random(zlib.crc32(name.encode("utf-8")))


class Img:
    def __init__(self, w, h, fill=CLEAR):
        self.w = w
        self.h = h
        self.px = [[fill for _ in range(w)] for _ in range(h)]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, c)

    def hline(self, x0, x1, y, c):
        for x in range(x0, x1 + 1):
            self.put(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(y0, y1 + 1):
            self.put(x, y, c)

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                    self.put(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx = (x - cx) / max(rx, 0.0001)
                dy = (y - cy) / max(ry, 0.0001)
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, c)

    def blit(self, src, dx, dy):
        """Copy src over self; skips fully transparent source pixels."""
        for y in range(src.h):
            for x in range(src.w):
                c = src.px[y][x]
                if c[3] > 0:
                    self.put(dx + x, dy + y, c)

    def hflip(self):
        out = Img(self.w, self.h)
        for y in range(self.h):
            for x in range(self.w):
                out.px[y][self.w - 1 - x] = self.px[y][x]
        return out

    def anchor_bottom(self):
        """Shift content down so the lowest opaque pixel sits on the bottom
        row. Bottom-anchored sprites (manifest origin 16,32) draw entirely
        above their y-sort foot line, so raised walls never clip them."""
        lowest = -1
        for y in range(self.h):
            if any(c[3] > 0 for c in self.px[y]):
                lowest = y
        if lowest < 0 or lowest == self.h - 1:
            return self
        out = Img(self.w, self.h)
        out.blit(self, 0, self.h - 1 - lowest)
        return out

    def outline(self, color):
        """1px outline around every opaque region (drawn into transparent px)."""
        edges = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x][3] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px[ny][nx][3] > 0:
                            edges.append((x, y))
                            break
        for x, y in edges:
            self.px[y][x] = color

    def save(self, path):
        write_png(path, self.w, self.h, self.px)


def hstrip(cells):
    """Compose equal-size cells into one horizontal strip."""
    w = cells[0].w
    h = cells[0].h
    out = Img(w * len(cells), h)
    for i, cell in enumerate(cells):
        for y in range(h):
            for x in range(w):
                out.px[y][i * w + x] = cell.px[y][x]
    return out


def speckle(img, rng, colors, count, x0=0, y0=0, x1=None, y1=None):
    """Scatter single-pixel speckles inside a region."""
    x1 = img.w - 1 if x1 is None else x1
    y1 = img.h - 1 if y1 is None else y1
    for _ in range(count):
        x = rng.randint(x0, x1)
        y = rng.randint(y0, y1)
        img.put(x, y, rng.choice(colors))

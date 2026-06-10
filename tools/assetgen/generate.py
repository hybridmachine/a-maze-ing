#!/usr/bin/env python3
"""Deterministic pixel-art generator for a-maze-ing (stdlib only).

Writes every generated PNG into the repo's assets/ directory. Re-running
always produces byte-identical files.

Usage:
    python3 tools/assetgen/generate.py [--out DIR] [--preview FILE]
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import character_gen
import entities_gen
import tiles_gen
import walls_gen
from draw import Img


def build_images():
    """Return {relative asset path: Img}."""
    images = {
        "themes/nature/hedge_top.png": walls_gen.hedge_top(),
        "themes/nature/hedge_face.png": walls_gen.hedge_face(),
        "themes/nature/floor_dirt.png": tiles_gen.floor_dirt(),
        "themes/nature/floor_mud.png": tiles_gen.floor_mud(),
        "themes/nature/water_anim.png": tiles_gen.water_anim(),
        "themes/nature/grass.png": tiles_gen.grass_single(),
        "themes/nature/dirt.png": tiles_gen.dirt_single(),
        "themes/nature/mud.png": tiles_gen.mud_single(),
        "themes/nature/water.png": tiles_gen.water_single(),
        "themes/nature/tree_oak.png": entities_gen.tree_oak(),
        "themes/nature/npc_gardener.png": entities_gen.npc_gardener(),
        "themes/nature/locked_gate.png": entities_gen.locked_gate(),
        "themes/nature/sign.png": entities_gen.sign(),
        "themes/nature/sundial.png": entities_gen.sundial(),
        "themes/nature/flower.png": entities_gen.flower(),
        "themes/nature/withered_plant.png": entities_gen.withered_plant(),
        "themes/nature/seed_pickup.png": entities_gen.seed_pickup(),
        "themes/nature/rain_boots_pickup.png": entities_gen.rain_boots_pickup(),
        "character/faces/neutral.png": character_gen.face_neutral(),
        "character/faces/happy.png": character_gen.face_happy(),
        "character/faces/surprised.png": character_gen.face_surprised(),
        "character/faces/thinking.png": character_gen.face_thinking(),
    }
    for outfit in ("default", "rain_boots"):
        images[f"character/outfits/{outfit}.png"] = character_gen.outfit_idle(outfit)
        for direction in ("up", "down", "left", "right"):
            images[f"character/outfits/{outfit}_{direction}.png"] = character_gen.outfit_strip(
                outfit, direction
            )
    return images


def write_preview(images, path, scale=4):
    """Nearest-neighbor upscale montage of everything, for eyeballing."""
    pad = 4
    items = sorted(images.items())
    row_w = sum(img.w * scale + pad for _, img in items) // 2 + pad
    out = Img(row_w, 1, (40, 40, 48, 255))
    # naive shelf layout
    x, y, shelf_h = pad, pad, 0
    placements = []
    for name, img in items:
        w, h = img.w * scale, img.h * scale
        if x + w + pad > row_w:
            x = pad
            y += shelf_h + pad
            shelf_h = 0
        placements.append((name, img, x, y))
        x += w + pad
        shelf_h = max(shelf_h, h)
    total_h = y + shelf_h + pad
    out = Img(row_w, total_h, (40, 40, 48, 255))
    for _, img, px, py in placements:
        for yy in range(img.h * scale):
            for xx in range(img.w * scale):
                c = img.px[yy // scale][xx // scale]
                if c[3] > 0:
                    out.put(px + xx, py + yy, c)
    out.save(path)
    print(f"preview: {path}")


def main():
    repo_assets = os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")
    )
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=repo_assets, help="assets output dir")
    ap.add_argument("--preview", help="also write an upscaled montage PNG here")
    args = ap.parse_args()

    images = build_images()
    for rel, img in sorted(images.items()):
        path = os.path.join(args.out, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img.save(path)
        print(f"wrote {path} ({img.w}x{img.h})")
    if args.preview:
        write_preview(images, args.preview)


if __name__ == "__main__":
    main()

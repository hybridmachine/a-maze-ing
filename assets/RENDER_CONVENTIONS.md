# Render Conventions

## Grid and projection

- Top-down orthographic grid, 32x32 px per tile (`TILE_W`/`TILE_H`).
- World render target is 480x270, integer-upscaled with point filtering.
- A tile's visual center sits at `(tile_x * 32, tile_y * 32)`; sprites sort
  by their foot line (`pos.y + pos.x * 0.001`).
- Standing objects (items, NPCs, trees, gates) are bottom-anchored: art is
  flush with the canvas bottom (`Img.anchor_bottom()` in the generator) and
  the manifest origin is `16, H` (bottom-center). A sprite must not extend
  below its foot line — a raised wall one row south sorts after it and would
  paint over anything hanging below. Only flat ground decals (grass, dirt,
  water, mud) are center-anchored (`origin: 16, 16`).

## Tile strips (tiles.txt)

Tile lines are `{char} {walkable} key:value ...`:

- `sprite:NAME` — flat tile texture, or a horizontal strip when combined
  with `variants:`/`anim:`.
- `variants:N` — strip of N 32x32 cells; the cell is picked per position by
  a deterministic hash (`tile_variant_index`), so layouts are stable.
- `anim:N,FPS` — strip of N frames played at FPS (render-side clock).
- `wall:H top:SHEET face:SHEET` — raised 2.5D wall (see below). The wall
  flag is always explicit; non-walkable tiles such as water stay flat.

## Raised walls

- `top:` is a 16-cell autotile sheet (512x32). Cell index is the NESW
  neighbor mask: bit0=N, bit1=E, bit2=S, bit3=W; a set bit means the wall
  continues on that side. Out-of-bounds counts as wall.
- `face:` is a 4-cell sheet (128x16). Cell index is `(W<<1)|E` for end
  shading; the face is only drawn when the south side is exposed.
- The top is drawn raised by `wall:H` pixels (16 for hedges); the face
  fills the lower half of the cell. The wall's visual base is the cell
  bottom, so y-sorting against the player's foot line yields Zelda-style
  occlusion (lower body hidden when standing one row north of a wall).

## Shadows

- Pass order per frame: floors -> shadows -> y-sorted walls/entities/player.
- Sun direction comes from `sun_at(minute)`: noon is straight down (short
  shadows, alpha max); dawn points east (long shadows, lower alpha); at
  night the sun vector is zero and only soft contact blobs are drawn.
- Walls cast sheared parallelograms from their south base edge; entities
  with `shadow_h > 0` and the player get contact blob ellipses.

## Characters

- Outfit walk strips are 128x32: 4 frames (contact, pass, contact, pass)
  of 32x32, named `{outfit}_{up|down|left|right}.png`.
- The head stays at a fixed position across frames so the 32x32 face
  overlay (`character/faces/*.png`) always aligns; face overlays are
  front-facing expressions and render only while facing down.

## Asset pipeline

- All sprites are generated deterministically by `tools/assetgen/`
  (`python3 tools/assetgen/generate.py`); edit the generator, re-run, and
  commit the PNGs. `tools/gen_placeholders.sh` is superseded for these
  sprites.

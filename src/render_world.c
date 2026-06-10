#include "render.h"

#include "asset.h"
#include "autotile.h"
#include "game.h"
#include "shadow.h"
#include "sprite_manifest.h"
#include "time_of_day.h"

#include <math.h>
#include <raylib.h>
#include <stdio.h>
#include <stdlib.h>

static void iso_world_to_screen(float tx, float ty, float *sx, float *sy) {
    *sx = tx * TILE_W;
    *sy = ty * TILE_H;
}

static Color color_for_tile(char c) {
    switch (c) {
    case 'g':
    case 'G':
        return (Color){114, 154, 83, 255};
    case 'm':
        return (Color){116, 88, 58, 255};
    case 'w':
    case 'W':
        return (Color){72, 137, 170, 255};
    default:
        return (Color){152, 127, 83, 255};
    }
}

static void theme_asset_key(const Game *g, const char *sprite, char *out, size_t out_size) {
    snprintf(out, out_size, "themes/%s/%s", g->world.theme, sprite);
}

static void draw_iso_tile(float tx, float ty, Color c) {
    float sx, sy;
    iso_world_to_screen(tx, ty, &sx, &sy);
    sx += WORLD_RT_W * 0.5f;
    sy += WORLD_RT_H * 0.5f;
    DrawRectangle((int)(sx - TILE_W * 0.5f), (int)(sy - TILE_H * 0.5f), TILE_W, TILE_H, c);
    DrawRectangleLines((int)(sx - TILE_W * 0.5f), (int)(sy - TILE_H * 0.5f), TILE_W, TILE_H, Fade(BLACK, 0.15f));
}

/* Strip cell for a tile position: animation frame wins over random variant. */
static int tile_strip_cell(const TileVisual *tv, int x, int y) {
    if (!tv) {
        return 0;
    }
    if (tv->anim_frames > 1 && tv->anim_fps > 0.0f) {
        return (int)(GetTime() * (double)tv->anim_fps) % tv->anim_frames;
    }
    if (tv->variants > 1) {
        return (int)tile_variant_index(x, y, tv->variants);
    }
    return 0;
}

static void draw_tile(Game *g, int x, int y, char c) {
    float sx, sy;
    iso_world_to_screen((float)x - g->camera.pos.x, (float)y - g->camera.pos.y, &sx, &sy);
    sx += WORLD_RT_W * 0.5f;
    sy += WORLD_RT_H * 0.5f;

    const char *sprite = world_tile_sprite(&g->world, c);
    if (sprite) {
        char key[160];
        theme_asset_key(g, sprite, key, sizeof key);
        Texture2D *tex = asset_acquire_texture(key);
        if (tex && tex->id) {
            int max_cells = tex->width / TILE_W;
            if (max_cells >= 1 && tex->height >= TILE_H) {
                int cell = tile_strip_cell(world_tile_visual(&g->world, c), x, y);
                if (cell >= max_cells) {
                    cell = 0; /* texture is not a strip (or too short): use cell 0 */
                }
                Rectangle src = {cell * (float)TILE_W, 0.0f, (float)TILE_W, (float)TILE_H};
                DrawTextureRec(*tex, src,
                               (Vector2){(float)(int)(sx - TILE_W * 0.5f),
                                         (float)(int)(sy - TILE_H * 0.5f)},
                               WHITE);
            } else {
                /* Undersized texture: draw at native size as before. */
                DrawTexture(*tex, (int)(sx - TILE_W * 0.5f), (int)(sy - TILE_H * 0.5f),
                            WHITE);
            }
            asset_release(key);
            return;
        }
        asset_release(key);
    }

    draw_iso_tile((float)x - g->camera.pos.x, (float)y - g->camera.pos.y, color_for_tile(c));
}

/* Visible tile range, padded one tile (wall tops extend a tile upward). */
static void visible_tile_bounds(const Game *g, int *x0, int *y0, int *x1, int *y1) {
    float half_w = (WORLD_RT_W * 0.5f) / (float)TILE_W + 0.5f;
    float half_h = (WORLD_RT_H * 0.5f) / (float)TILE_H + 0.5f;
    *x0 = (int)floorf(g->camera.pos.x - half_w) - 1;
    *y0 = (int)floorf(g->camera.pos.y - half_h) - 1;
    *x1 = (int)ceilf(g->camera.pos.x + half_w) + 1;
    *y1 = (int)ceilf(g->camera.pos.y + half_h) + 1;
    if (*x0 < 0) *x0 = 0;
    if (*y0 < 0) *y0 = 0;
    if (*x1 > g->world.maze.width - 1) *x1 = g->world.maze.width - 1;
    if (*y1 > g->world.maze.height - 1) *y1 = g->world.maze.height - 1;
}

typedef enum {
    DRAW_WALL = 0,
    DRAW_ENTITY = 1,
    DRAW_PLAYER = 2,
} DrawItemType;

typedef struct {
    DrawItemType type;
    Entity *entity; /* DRAW_ENTITY */
    int tx, ty;     /* DRAW_WALL */
    float sort_key;
} WorldDrawItem;

/* Enough for all entities, the player, and every wall tile in the padded
 * viewport (~19x13 tiles). */
#define WORLD_DRAW_ITEM_MAX (WORLD_MAX_ENTITIES + 1 + 256)

static int compare_draw_item(const void *a, const void *b) {
    const WorldDrawItem *ia = a;
    const WorldDrawItem *ib = b;
    if (ia->sort_key < ib->sort_key) {
        return -1;
    }
    if (ia->sort_key > ib->sort_key) {
        return 1;
    }
    /* qsort is unstable: break ties deterministically so sprites don't
     * flicker frame to frame. */
    if (ia->type != ib->type) {
        return (int)ia->type - (int)ib->type;
    }
    if (ia->type == DRAW_WALL) {
        return ia->tx - ib->tx;
    }
    return 0;
}

/* True when the tile's raised-wall top sheet is loadable; otherwise the
 * tile falls back to the flat draw path. */
static bool wall_sheets_ready(Game *g, const TileVisual *tv) {
    if (!tv->top_sprite[0]) {
        return false;
    }
    char key[160];
    theme_asset_key(g, tv->top_sprite, key, sizeof key);
    Texture2D *tex = asset_acquire_texture(key);
    bool ok = tex && tex->id;
    asset_release(key);
    return ok;
}

/* Raised wall: autotiled top surface lifted by wall_h_px, plus a vertical
 * front face on south-exposed runs. The wall's visual base is the cell
 * bottom, matching the player's foot line for y-sort occlusion. */
static void draw_wall_tile(Game *g, int tx, int ty) {
    char c = g->world.maze.tiles[ty * g->world.maze.width + tx];
    const TileVisual *tv = world_tile_visual(&g->world, c);
    if (!tv) {
        return;
    }
    float sx, sy;
    iso_world_to_screen((float)tx - g->camera.pos.x, (float)ty - g->camera.pos.y, &sx, &sy);
    sx += WORLD_RT_W * 0.5f;
    sy += WORLD_RT_H * 0.5f;
    int ix = (int)(sx - TILE_W * 0.5f);
    int iy = (int)(sy - TILE_H * 0.5f);
    int raise = (int)tv->wall_h_px;

    unsigned mask = world_wall_mask(&g->world, tx, ty);

    if (!(mask & 4) && tv->face_sprite[0]) { /* south side exposed: draw face */
        char fkey[160];
        theme_asset_key(g, tv->face_sprite, fkey, sizeof fkey);
        Texture2D *face = asset_acquire_texture(fkey);
        if (face && face->id) {
            unsigned fidx = (((mask >> 3) & 1u) << 1) | ((mask >> 1) & 1u);
            Rectangle fsrc = {(float)(fidx * TILE_W), 0.0f, (float)TILE_W,
                              (float)face->height};
            DrawTextureRec(*face, fsrc,
                           (Vector2){(float)ix, (float)(iy + TILE_H - raise)}, WHITE);
        }
        asset_release(fkey);
    }

    char key[160];
    theme_asset_key(g, tv->top_sprite, key, sizeof key);
    Texture2D *top = asset_acquire_texture(key);
    if (top && top->id) {
        Rectangle tsrc = {(float)(mask * TILE_W), 0.0f, (float)TILE_W, (float)TILE_H};
        DrawTextureRec(*top, tsrc, (Vector2){(float)ix, (float)(iy - raise)}, WHITE);
    }
    asset_release(key);
}

static void draw_theme_sprite(Game *g, const SpriteDef *sd, Vec2 pos) {
    float sx, sy;
    iso_world_to_screen(pos.x - g->camera.pos.x, pos.y - g->camera.pos.y, &sx, &sy);
    sx += WORLD_RT_W * 0.5f;
    sy += WORLD_RT_H * 0.5f;

    char key[160];
    theme_asset_key(g, sd->name, key, sizeof key);
    Texture2D *tex = asset_acquire_texture(key);
    if (tex && tex->id) {
        DrawTexture(*tex, (int)(sx - sd->origin_x), (int)(sy - sd->origin_y), WHITE);
        asset_release(key);
        return;
    }
    asset_release(key);
    DrawCircle((int)sx, (int)sy, 6, SKYBLUE);
}

/* Shear quad cast from a wall's base edge onto the floor below it.
 * Triangle winding: raylib renders 2D triangles given in on-screen
 * counter-clockwise order (y-down). */
static void draw_wall_sun_shadow(float bx0, float bx1, float by, float offx, float offy,
                                 Color c) {
    Vector2 a = {bx0, by};
    Vector2 b = {bx1, by};
    Vector2 a2 = {bx0 + offx, by + offy};
    Vector2 b2 = {bx1 + offx, by + offy};
    DrawTriangle(a, a2, b2, c);
    DrawTriangle(a, b2, b, c);
}

/* Soft contact blob under a sprite; nudged along the sun direction by day. */
static void draw_blob_shadow(float cx, float cy, float h, SunVector sun) {
    float offx = 0.0f;
    float offy = 0.0f;
    float alpha = 0.25f;
    if (sun.elevation > 0.0f) {
        ShadowOpts so = shadow_for(sun, h);
        offx = so.offx * 8.0f;
        offy = so.offy * 4.0f;
        alpha = 0.22f + 0.12f * so.alpha;
    }
    int rx = (int)(6.0f + 3.0f * h);
    if (rx > 12) {
        rx = 12;
    }
    DrawEllipse((int)(cx + offx), (int)(cy + offy), (float)rx, (float)(rx / 2 + 1),
                Fade(BLACK, alpha));
}

/* Shadow pass: drawn after floors but before the y-sorted walls/entities,
 * so raised walls naturally clip shadows that would fall onto them. */
static void draw_shadow_pass(Game *g, int vx0, int vy0, int vx1, int vy1) {
    SunVector sun = sun_at(g->clock.minute);

    if (sun.elevation > 0.0f) {
        for (int y = vy0; y <= vy1; y++) {
            for (int x = vx0; x <= vx1; x++) {
                char c = g->world.maze.tiles[y * g->world.maze.width + x];
                const TileVisual *tv = world_tile_visual(&g->world, c);
                if (!(tv && tv->is_wall && wall_sheets_ready(g, tv))) {
                    continue;
                }
                if (world_tile_is_wall(&g->world, x, y + 1)) {
                    continue; /* shadow would land on the next wall, not floor */
                }
                ShadowOpts so = shadow_for(sun, tv->wall_h_px / (float)TILE_H);
                float sx, sy;
                iso_world_to_screen((float)x - g->camera.pos.x, (float)y - g->camera.pos.y,
                                    &sx, &sy);
                sx += WORLD_RT_W * 0.5f;
                sy += WORLD_RT_H * 0.5f;
                float bx0 = (float)(int)(sx - TILE_W * 0.5f);
                float by = (float)(int)(sy + TILE_H * 0.5f);
                Color sc = Fade(BLACK, 0.15f + 0.15f * so.alpha);
                draw_wall_sun_shadow(bx0, bx0 + TILE_W, by, so.offx * TILE_W * 2.0f,
                                     so.offy * TILE_H * 2.0f * so.scale_y, sc);
            }
        }
    }

    for (int i = 0; i < g->world.entity_count; i++) {
        Entity *e = &g->world.entities[i];
        if (!e->alive) {
            continue;
        }
        /* Cull off-screen entities before any sprite/texture work (padded
         * two tiles: blobs sit near the sprite base, sprites span <=2 tiles). */
        if (e->pos.x < (float)(vx0 - 2) || e->pos.x > (float)(vx1 + 2) ||
            e->pos.y < (float)(vy0 - 2) || e->pos.y > (float)(vy1 + 2)) {
            continue;
        }
        const SpriteDef *sd = sprites_at(e->sprite_id);
        if (!sd || sd->shadow_h <= 0.0f) {
            continue;
        }
        float sx, sy;
        iso_world_to_screen(e->pos.x - g->camera.pos.x, e->pos.y - g->camera.pos.y, &sx, &sy);
        sx += WORLD_RT_W * 0.5f;
        sy += WORLD_RT_H * 0.5f;
        /* Ground contact = sprite bottom in screen space. */
        float contact_y = sy - sd->origin_y;
        char key[160];
        theme_asset_key(g, sd->name, key, sizeof key);
        Texture2D *tex = asset_acquire_texture(key);
        if (tex && tex->id) {
            contact_y += (float)tex->height;
        } else {
            contact_y += (float)TILE_H;
        }
        asset_release(key);
        draw_blob_shadow(sx, contact_y - 2.0f, sd->shadow_h, sun);
    }

    float px, py;
    iso_world_to_screen(g->player.pos.x - g->camera.pos.x, g->player.pos.y - g->camera.pos.y,
                        &px, &py);
    px += WORLD_RT_W * 0.5f;
    py += WORLD_RT_H * 0.5f;
    DrawEllipse((int)px, (int)(py + 14.0f), 9.0f, 4.0f, Fade(BLACK, 0.3f));
}

static const char *facing_to_suffix(int facing) {
    switch (facing) {
    case 0:
        return "up";
    case 2:
        return "right";
    case 4:
        return "down";
    case 6:
        return "left";
    default:
        return "down";
    }
}

static void draw_player_sprite(Game *g) {
    float sx, sy;
    iso_world_to_screen(g->player.pos.x - g->camera.pos.x, g->player.pos.y - g->camera.pos.y,
                        &sx, &sy);
    sx += WORLD_RT_W * 0.5f;
    sy += WORLD_RT_H * 0.5f;

    char outfit_key[160];

    /* Try the direction-specific sprite sheet first. */
    snprintf(outfit_key, sizeof outfit_key, "character/outfits/%s_%s.png",
             g->player.outfit, facing_to_suffix(g->player.facing));
    Texture2D *sheet = asset_acquire_texture(outfit_key);
    if (sheet && sheet->id) {
        Rectangle src = {
            g->player.anim_frame * (float)TILE_W,
            0.0f,
            (float)TILE_W,
            (float)TILE_H,
        };
        DrawTextureRec(*sheet, src,
                       (Vector2){sx - TILE_W * 0.5f, sy - TILE_H * 0.5f}, WHITE);
        asset_release(outfit_key);
    } else {
        asset_release(outfit_key);

        /* Fall back to the original single-frame outfit texture. */
        snprintf(outfit_key, sizeof outfit_key, "character/outfits/%s.png", g->player.outfit);
        Texture2D *outfit = asset_acquire_texture(outfit_key);
        if (outfit && outfit->id) {
            DrawTexture(*outfit, (int)(sx - TILE_W * 0.5f), (int)(sy - TILE_H * 0.5f), WHITE);
            asset_release(outfit_key);
        } else {
            asset_release(outfit_key);
            DrawCircle((int)sx, (int)sy, 7, RAYWHITE);
            return;
        }
    }

    /* Face overlay: expressions are front-facing, so only draw them when
     * the character faces the camera. */
    if (g->player.facing == 4) {
        char face_key[160];
        snprintf(face_key, sizeof face_key, "character/faces/%s.png", g->player.face);
        Texture2D *face = asset_acquire_texture(face_key);
        if (face && face->id) {
            DrawTexture(*face, (int)(sx - TILE_W * 0.5f), (int)(sy - TILE_H * 0.5f), WHITE);
        }
        asset_release(face_key);
    }
}

void render_world(Game *g, float alpha) {
    (void)alpha;
    if (!g->world.maze.tiles) {
        DrawText("A Maze Ing", 24, 24, 22, RAYWHITE);
        DrawText("Press Start to reach profile flow", 24, 54, 10, LIGHTGRAY);
        return;
    }
    int vx0, vy0, vx1, vy1;
    visible_tile_bounds(g, &vx0, &vy0, &vx1, &vy1);

    /* Floor pass: raised walls are skipped here and drawn y-sorted below. */
    for (int y = vy0; y <= vy1; y++) {
        for (int x = vx0; x <= vx1; x++) {
            char c = g->world.maze.tiles[y * g->world.maze.width + x];
            const TileVisual *tv = world_tile_visual(&g->world, c);
            if (tv && tv->is_wall && wall_sheets_ready(g, tv)) {
                continue;
            }
            draw_tile(g, x, y, c);
        }
    }

    draw_shadow_pass(g, vx0, vy0, vx1, vy1);

    /* Y-sorted pass: walls, entities, and the player ordered by foot line. */
    static WorldDrawItem items[WORLD_DRAW_ITEM_MAX]; /* ~30 KB: keep off the stack */
    int item_count = 0;
    for (int y = vy0; y <= vy1 && item_count < WORLD_DRAW_ITEM_MAX; y++) {
        for (int x = vx0; x <= vx1 && item_count < WORLD_DRAW_ITEM_MAX; x++) {
            char c = g->world.maze.tiles[y * g->world.maze.width + x];
            const TileVisual *tv = world_tile_visual(&g->world, c);
            if (tv && tv->is_wall && wall_sheets_ready(g, tv)) {
                items[item_count++] = (WorldDrawItem){.type = DRAW_WALL, .tx = x, .ty = y,
                                                      .sort_key = (float)y + (float)x * 0.001f};
            }
        }
    }
    for (int i = 0; i < g->world.entity_count && item_count < WORLD_DRAW_ITEM_MAX; i++) {
        Entity *e = &g->world.entities[i];
        if (!e->alive) {
            continue;
        }
        items[item_count++] = (WorldDrawItem){.type = DRAW_ENTITY, .entity = e,
                                              .sort_key = e->pos.y + e->pos.x * 0.001f};
    }
    if (item_count < WORLD_DRAW_ITEM_MAX) {
        items[item_count++] =
            (WorldDrawItem){.type = DRAW_PLAYER,
                            .sort_key = g->player.pos.y + g->player.pos.x * 0.001f};
    }
    qsort(items, (size_t)item_count, sizeof items[0], compare_draw_item);

    for (int i = 0; i < item_count; i++) {
        switch (items[i].type) {
        case DRAW_WALL:
            draw_wall_tile(g, items[i].tx, items[i].ty);
            break;
        case DRAW_PLAYER:
            draw_player_sprite(g);
            break;
        case DRAW_ENTITY: {
            Entity *e = items[i].entity;
            const SpriteDef *sd = sprites_at(e->sprite_id);
            if (sd) {
                draw_theme_sprite(g, sd, e->pos);
            } else {
                float sx, sy;
                iso_world_to_screen(e->pos.x - g->camera.pos.x, e->pos.y - g->camera.pos.y,
                                    &sx, &sy);
                DrawCircle((int)(sx + WORLD_RT_W * 0.5f), (int)(sy + WORLD_RT_H * 0.5f), 6,
                           e->kind == ENT_NPC ? GOLD : SKYBLUE);
            }
            break;
        }
        }
    }
}

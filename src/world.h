#pragma once

#include "entity.h"
#include "maze_data.h"

#include <stdbool.h>
#include <stdint.h>

#define WORLD_MAX_ENTITIES 1024

/* Per-tile-character rendering metadata parsed from tiles.txt (visual only;
 * gameplay reads walkable[]). */
typedef struct TileVisual {
    bool is_wall;          /* raised 2.5D wall; explicit wall: key, never inferred */
    float wall_h_px;       /* raise height in asset pixels */
    char top_sprite[96];   /* 16-cell autotile sheet, index = NESW mask */
    char face_sprite[96];  /* 4-cell face sheet, index = (W<<1)|E */
    uint8_t variants;      /* horizontal strip cells; 0/1 = single */
    uint8_t anim_frames;   /* horizontal strip frames; 0/1 = static */
    float anim_fps;
} TileVisual;

typedef struct World {
    MazeFile maze;
    char theme[32];
    bool walkable[128];
    char tile_sprite[128][96];
    TileVisual tile_visual[128];
    Entity entities[WORLD_MAX_ENTITIES];
    int entity_count;
} World;

bool world_load_maze(World *w, const char *maze_path, const char *theme_dir);
void world_unload(World *w);
bool world_tile_walkable(const World *w, int tx, int ty);
const char *world_tile_sprite(const World *w, char tile);
const TileVisual *world_tile_visual(const World *w, char tile);
/* True when the tile at (tx,ty) is a raised wall; out-of-bounds counts as
 * wall so border walls render closed. */
bool world_tile_is_wall(const World *w, int tx, int ty);
/* NESW neighbor-wall mask for autotile sheet lookup (see autotile_mask). */
unsigned world_wall_mask(const World *w, int tx, int ty);

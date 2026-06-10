#include "test_harness.h"
#include "world.h"

static World g_w;

static bool load_fixture_world(void) {
    world_unload(&g_w);
    return world_load_maze(&g_w, "tests/fixtures/mini.maze", "tests/fixtures/themes/test");
}

void test_tiles_wall_keys_parsed(void) {
    ASSERT(load_fixture_world());
    const TileVisual *tv = world_tile_visual(&g_w, 'G');
    ASSERT(tv != NULL);
    ASSERT(tv->is_wall);
    ASSERT_NEAR(tv->wall_h_px, 16.0f, 0.001f);
    ASSERT(strcmp(tv->top_sprite, "hedge_top.png") == 0);
    ASSERT(strcmp(tv->face_sprite, "hedge_face.png") == 0);
    /* sprite: still parsed as the flat fallback */
    ASSERT(strcmp(world_tile_sprite(&g_w, 'G'), "grass.png") == 0);
    ASSERT(!g_w.walkable['G']);
    world_unload(&g_w);
}

void test_tiles_water_is_not_wall(void) {
    ASSERT(load_fixture_world());
    /* Non-walkable does NOT imply wall: water stays flat. */
    const TileVisual *tv = world_tile_visual(&g_w, 'W');
    ASSERT(tv != NULL);
    ASSERT(!g_w.walkable['W']);
    ASSERT(!tv->is_wall);
    world_unload(&g_w);
}

void test_tiles_anim_parsed(void) {
    ASSERT(load_fixture_world());
    const TileVisual *tv = world_tile_visual(&g_w, 'W');
    ASSERT(tv != NULL);
    ASSERT_EQ_INT(tv->anim_frames, 4);
    ASSERT_NEAR(tv->anim_fps, 6.0f, 0.001f);
    world_unload(&g_w);
}

void test_tiles_variants_parsed(void) {
    ASSERT(load_fixture_world());
    const TileVisual *tv = world_tile_visual(&g_w, '.');
    ASSERT(tv != NULL);
    ASSERT_EQ_INT(tv->variants, 4);
    ASSERT(g_w.walkable['.']);
    ASSERT(strcmp(world_tile_sprite(&g_w, '.'), "dirt.png") == 0);
    world_unload(&g_w);
}

void test_tiles_legacy_line_unchanged(void) {
    ASSERT(load_fixture_world());
    const TileVisual *tv = world_tile_visual(&g_w, 'T');
    ASSERT(tv != NULL);
    ASSERT(!tv->is_wall);
    ASSERT(tv->variants <= 1);
    ASSERT(tv->anim_frames <= 1);
    ASSERT(!g_w.walkable['T']);
    ASSERT(strcmp(world_tile_sprite(&g_w, 'T'), "tree_oak.png") == 0);
    world_unload(&g_w);
}

void test_world_tile_is_wall_grid_and_oob(void) {
    ASSERT(load_fixture_world());
    /* mini.maze rows: "........", ".GGGGGG.", ".G....G.", "........" */
    ASSERT(world_tile_is_wall(&g_w, 1, 1));
    ASSERT(!world_tile_is_wall(&g_w, 0, 0));
    ASSERT(!world_tile_is_wall(&g_w, 2, 2));
    /* out-of-bounds counts as wall so border walls render closed */
    ASSERT(world_tile_is_wall(&g_w, -1, 0));
    ASSERT(world_tile_is_wall(&g_w, 0, -1));
    ASSERT(world_tile_is_wall(&g_w, 8, 0));
    ASSERT(world_tile_is_wall(&g_w, 0, 4));
    world_unload(&g_w);
}

void test_world_wall_mask_neighbors(void) {
    ASSERT(load_fixture_world());
    /* (2,1): W and E neighbors are walls -> 8|2 */
    ASSERT_EQ_INT(world_wall_mask(&g_w, 2, 1), 10);
    /* (1,1): E and S neighbors are walls -> 2|4 */
    ASSERT_EQ_INT(world_wall_mask(&g_w, 1, 1), 6);
    /* (0,0): N and W are out of bounds -> 1|8 */
    ASSERT_EQ_INT(world_wall_mask(&g_w, 0, 0), 9);
    world_unload(&g_w);
}

void register_tiles_txt_tests(void) {
    RUN_TEST(test_tiles_wall_keys_parsed);
    RUN_TEST(test_tiles_water_is_not_wall);
    RUN_TEST(test_tiles_anim_parsed);
    RUN_TEST(test_tiles_variants_parsed);
    RUN_TEST(test_tiles_legacy_line_unchanged);
    RUN_TEST(test_world_tile_is_wall_grid_and_oob);
    RUN_TEST(test_world_wall_mask_neighbors);
}

#include "test_harness.h"
#include "autotile.h"

void test_autotile_mask_bit_order(void) {
    ASSERT_EQ_INT(autotile_mask(false, false, false, false), 0);
    ASSERT_EQ_INT(autotile_mask(true, false, false, false), 1);
    ASSERT_EQ_INT(autotile_mask(false, true, false, false), 2);
    ASSERT_EQ_INT(autotile_mask(false, false, true, false), 4);
    ASSERT_EQ_INT(autotile_mask(false, false, false, true), 8);
    ASSERT_EQ_INT(autotile_mask(true, true, true, true), 15);
    ASSERT_EQ_INT(autotile_mask(true, false, true, false), 5);
    ASSERT_EQ_INT(autotile_mask(false, true, false, true), 10);
}

void test_variant_index_in_range(void) {
    for (int y = 0; y < 16; y++) {
        for (int x = 0; x < 16; x++) {
            ASSERT(tile_variant_index(x, y, 4) < 4);
            ASSERT(tile_variant_index(x, y, 3) < 3);
        }
    }
}

void test_variant_index_degenerate_counts(void) {
    ASSERT_EQ_INT(tile_variant_index(5, 7, 0), 0);
    ASSERT_EQ_INT(tile_variant_index(5, 7, 1), 0);
}

void test_variant_index_deterministic(void) {
    ASSERT_EQ_INT(tile_variant_index(3, 9, 4), tile_variant_index(3, 9, 4));
    ASSERT_EQ_INT(tile_variant_index(0, 0, 7), tile_variant_index(0, 0, 7));
}

void test_variant_index_varies_across_positions(void) {
    unsigned first = tile_variant_index(0, 0, 4);
    bool saw_other = false;
    for (int y = 0; y < 4 && !saw_other; y++) {
        for (int x = 0; x < 4; x++) {
            if (tile_variant_index(x, y, 4) != first) {
                saw_other = true;
                break;
            }
        }
    }
    ASSERT(saw_other);
}

void register_autotile_tests(void) {
    RUN_TEST(test_autotile_mask_bit_order);
    RUN_TEST(test_variant_index_in_range);
    RUN_TEST(test_variant_index_degenerate_counts);
    RUN_TEST(test_variant_index_deterministic);
    RUN_TEST(test_variant_index_varies_across_positions);
}

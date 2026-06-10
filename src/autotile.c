#include "autotile.h"

unsigned autotile_mask(bool n, bool e, bool s, bool w) {
    return (n ? 1u : 0u) | (e ? 2u : 0u) | (s ? 4u : 0u) | (w ? 8u : 0u);
}

unsigned tile_variant_index(int x, int y, unsigned count) {
    if (count <= 1) {
        return 0;
    }
    unsigned h = (unsigned)x * 0x9E3779B1u ^ (unsigned)y * 0x85EBCA77u;
    h ^= h >> 16;
    h *= 0x7FEB352Du;
    h ^= h >> 15;
    return h % count;
}

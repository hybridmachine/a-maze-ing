#pragma once

#include <stdbool.h>

/* Neighbor mask for 16-cell autotile sheets: bit0=N, bit1=E, bit2=S, bit3=W. */
unsigned autotile_mask(bool n, bool e, bool s, bool w);

/* Deterministic per-position variant pick in [0, count); 0 when count <= 1. */
unsigned tile_variant_index(int x, int y, unsigned count);

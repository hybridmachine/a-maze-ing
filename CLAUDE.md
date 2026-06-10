# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build & Test

```sh
# Configure and build
cmake -S . -B build
cmake --build build -j

# Run the app
./build/amazeing

# Run all tests
ctest --test-dir build --output-on-failure

# Run a single test (each test file registers into test_runner)
./build/test_runner

# Run the maze validator
./build/validate --strict data/mazes/nature.maze

# If raylib not found in ../raylib:
AMAZEING_RAYLIB_LOCAL=/path/to/raylib-5.0 cmake -S . -B build
```

Tests live in `tests/`. Each file registers test functions via `register_*_tests()` called from `tests/test_main.c`. The test harness (`third_party/test_harness/`) provides `ASSERT`, `ASSERT_EQ_INT`, `ASSERT_NEAR`, and `RUN_TEST` macros.

## Architecture

### Layer split

- **Core** (`src/` files listed in `AMAZEING_CORE_SOURCES` in CMakeLists.txt): Pure game logic with zero raylib dependencies. These files are compiled into all targets (app, test_runner, validate, smoke_test).
- **App** (`src/` files listed in `AMAZEING_APP_SOURCES`): raylib-dependent rendering, UI screens, audio, and asset loading. Only linked into the main `amazeing` executable.

### Conditional compilation

- `AMAZEING_HEADLESS` — defined for test_runner, validate, and smoke_test. Strips all raylib calls and rendering. Tools link `tools/headless_ui_stubs.c` to satisfy UI symbol references.
- `AMAZEING_TESTS` — defined only for test_runner. Exposes test-only API surfaces (e.g., `input_load_corrupt_for_tests()`).

### Game loop (`src/main.c`)

Fixed-timestep at 60Hz with `MAX_CATCHUP_TICKS = 5`. Each iteration: `input_sample()`, `input_consume()` → `game_tick()` → `ui_tick()`, with `alpha` passed to `game_render()` for interpolation. The render target is 480×270 upscaled to 1280×720.

### Game state machine (`src/game.c`)

`GameState` enum: `GS_TITLE` → `GS_PROFILE` → `GS_MAZE_SELECT` → `GS_IN_MAZE` (with sub-states `GS_PAUSE`, `GS_INVENTORY`, `GS_DIALOG`). `game_tick()` is the main dispatcher — input edges trigger state transitions and interaction checks.

### Entity system (`src/entity.h`, `src/world.c`)

Entities are created from maze file lines. Each has:
- **kind**: `ENT_ITEM`, `ENT_HAZARD`, `ENT_INTERACT`, `ENT_NPC`, `ENT_DECOR`
- **behavior**: a string key mapped to an `EntityCallbacks` struct via the registry (`entity_registry_init()` → `entity_*_register()`)
- **callbacks**: `on_loaded`, `on_player_enter`, `on_player_exit`, `on_interact`, `on_step`, `on_time_changed`
- Collision/proximity shapes in world-space (asset pixels converted by dividing by 32)

World loads maze → loads tile table and sprite manifest from theme dir → attaches entities.

### Save system (`src/save.c`)

SQLite-based, per-profile. Checkpoints write position, inventory deltas, entity overrides, profile items, and outfit. Uses dirty-tracking via `game_dirty_*()` functions; `game_request_checkpoint()` flushes accumulated dirties. Corruption creates a backup and triggers recovery UI.

### Data files

- **`.maze`** (text): `name:`, `theme:`, `size:`, `start:`, `time_start:`, `ambient:`, `tiles:` (character grid), `entities:` (behavior#stable_id x y args), `audio_zones:`
- **`tiles.txt`** (per theme): `{char} {walkable} key:value ...` with optional `sprite:`, `variants:N` (random strip cell per position), `anim:N,FPS` (animated strip), and `wall:H top:SHEET face:SHEET` for raised 2.5D walls (see `assets/RENDER_CONVENTIONS.md`). Wall flag is explicit — never inferred from walkability.
- **`items.txt`**: Item definitions with scope (`maze`/`profile`), kind (`outfit`/`tool`/`consumable`/`access`), icon, and `use_tag` for interaction matching
- **`dialogs/*.txt`**: Dialog tree definitions
- **`strings/*.lang`**: Key-value localization files (`t("key")` for lookup)
- **Theme manifests** (`assets/themes/*/manifest.txt`): Sprite metadata with collision/proximity shapes
- **Sprites**: generated deterministically by `python3 tools/assetgen/generate.py` (stdlib only); edit the generator and re-run rather than editing PNGs

### Input (`src/input.c`)

8 actions (`ACT_MOVE_UP/DOWN/LEFT/RIGHT`, `ACT_INTERACT`, `ACT_INVENTORY`, `ACT_PAUSE`, `ACT_CONFIRM`, `ACT_CANCEL`) mapped to raylib keys per profile. `InputFrame` provides `held[]` and `edge_count[]` (press/release edges). Bindings are persisted to the save DB.

### Time of day (`src/time_of_day.c`)

Clock ticks in in-game minutes. Hour changes trigger `on_time_changed` on all entities. Entities can have gate hours (`gate_hour_a`/`_b`) restricting visibility to time windows. Sun vector is computed for shadow casting.

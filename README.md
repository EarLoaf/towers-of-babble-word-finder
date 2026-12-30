# Towers of Babble Word & Ability Finder

A lightweight Python CLI tool for **Towers of Babble** that takes a rack of letters (including `?` wildcards), finds every playable unit word from `units.json`, and prints each unit's stats, modifiers, and special abilities.

## Repository Contents

- `finder.py` (or your script filename) — Loads unit data, matches spellable words with wildcard support, and formats unit stats.
- `TowersOfBabble.zip` — Archive containing `units.json` (extract this before running the script).

## Requirements

- **Python 3.10+** (uses built-in `collections.Counter`, `json`, `pathlib`, and `dict[str, dict]` type hints; no external dependencies required).

## Quick Start

1. Extract `units.json` from `TowersOfBabble.zip` into the same directory as the script:

   ```bash
   unzip TowersOfBabble.zip units.json
   ```

2. Run the script:

   ```bash
   python finder.py
   ```

3. Enter your rack and optional unit filter at the prompts:

   ```text
   Enter your letters (use '?' for wildcards, 'q' to quit): atower?
   Filter kind [all/tower/harvester/mod]: tower

   Found 12 unit words. Top 25 longest:
    5 | TOWER            | TOWER            | pts:  8 | bud:  120 | DMG 25 (12.5 DPS), Range 4, CD 2.0s, HP 100, Armor 5
   ```

## Features

- **Wildcard matching (`?`)**: Counts missing letters against your available `?` wildcards while enforcing a maximum word length equal to your input length.
- **Unit type filtering**: Filter results by `all`, `tower`, `harvester`, or `mod` (matches both `MODIFIER_QUALITY` and `MODIFIER_ACTION` when `mod` is selected).
- **Calculated DPS**: For `TOWER` units with numeric `damage` and positive `attackInterval`, computes and displays `damage / attackInterval`.
- **Stat & special formatting**: Summarizes `HARVESTER` output/resources, `MODIFIER_*` `add`/`mult` deltas, and `specials` entries.
- **Ranked output**: Sorts matches by **word length (descending)**, **Scrabble score (descending)**, and **alphabetical order**, displaying the top 25 results.

## Expected `units.json` Schema

The loader expects a JSON object with a top-level `"units"` array. Fields read by the script include:

| Field | Used By | Notes |
| :--- | :--- | :--- |
| `word` | Loader, matching, output | Normalized with `.strip().lower()`; non-alpha words are skipped during matching |
| `kind` | Filtering, formatting | e.g. `TOWER`, `HARVESTER`, `MODIFIER_QUALITY`, `MODIFIER_ACTION` |
| `scrabble` | Sorting, output | Defaults to `0` for sorting if missing |
| `budget` | Output | Optional budget value |
| `damage`, `attackInterval`, `range`, `health`, `armor` | `TOWER` summary | Used to format stats and DPS |
| `harvestAmount`, `harvestInterval`, `harvestRange`, `harvestResources` | `HARVESTER` summary | `harvestResources` is joined as a list |
| `deltas` | `MODIFIER_*` summary | List of objects with `stat`, `op` (`add`, `mult`, or other), and `value` |
| `specials` | All units | List of objects with `name` and `value` |

## Notes & Caveats

- **Path assumption**: `units_file = "units.json"` is currently hardcoded in `__main__`, so `units.json` must be in your working directory (or updated in code).
- **`kind_map` quirk**: Calling `find_matching_units(..., kind_filter=...)` directly with `kind_input == "mod"` wouldn't match both modifier kinds, though the interactive loop works around this by filtering `kind.startswith("MODIFIER")` after matching.
- **Missing `word` key**: Output lines read `u["word"]` directly, so every entry in `units.json` should include a `word` field.

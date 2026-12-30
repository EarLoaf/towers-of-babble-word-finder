from collections import Counter
import json
from pathlib import Path


def load_units(units_path: str) -> dict[str, dict]:
    data = json.loads(Path(units_path).read_text(encoding="utf-8"))
    units_by_word: dict[str, dict] = {}
    for unit in data.get("units", []):
        word = str(unit.get("word", "")).strip().lower()
        if word:
            units_by_word[word] = unit
    return units_by_word


def can_spell_word(word: str, rack_counts: Counter, wildcards: int, max_len: int) -> bool:
    if len(word) > max_len:
        return False

    missing_letters = 0
    for char, needed in Counter(word).items():
        available = rack_counts.get(char, 0)
        if needed > available:
            missing_letters += needed - available
            if missing_letters > wildcards:
                return False
    return True


def format_specials(unit: dict) -> list[str]:
    specials = unit.get("specials") or []
    return [f"{s.get('name')}: {s.get('value')}" for s in specials]


def describe_unit(unit: dict) -> str:
    kind = unit.get("kind", "UNKNOWN")
    parts: list[str] = []

    if kind == "TOWER":
        dmg = unit.get("damage")
        interval = unit.get("attackInterval")
        rng = unit.get("range")
        hp = unit.get("health")
        armor = unit.get("armor")
        dps_str = ""
        if isinstance(dmg, (int, float)) and isinstance(interval, (int, float)) and interval > 0:
            dps_str = f" ({dmg / interval:.1f} DPS)"
        parts.append(f"DMG {dmg}{dps_str}, Range {rng}, CD {interval}s, HP {hp}, Armor {armor}")

    elif kind == "HARVESTER":
        amt = unit.get("harvestAmount")
        interval = unit.get("harvestInterval")
        rng = unit.get("harvestRange")
        resources = ", ".join(unit.get("harvestResources") or [])
        parts.append(f"Harvests {amt}/{interval}s [{resources}], Range {rng}")

    elif kind.startswith("MODIFIER"):
        deltas = unit.get("deltas") or []
        delta_strs = []
        for d in deltas:
            stat = d.get("stat")
            op = d.get("op")
            val = d.get("value")
            if op == "add":
                delta_strs.append(f"+{val} {stat}")
            elif op == "mult":
                delta_strs.append(f"x{val} {stat}")
            else:
                delta_strs.append(f"{op} {stat} ({val})")
        if delta_strs:
            parts.append(", ".join(delta_strs))

    specials = format_specials(unit)
    if specials:
        parts.append("Specials: " + ", ".join(specials))

    return " | ".join(parts) if parts else "No effect data"


def find_matching_units(
    letters: str,
    units_by_word: dict[str, dict],
    kind_filter: str | None = None,
) -> list[dict]:
    clean_input = "".join(c.lower() for c in letters if c.isalpha() or c == "?")
    wildcards = clean_input.count("?")
    rack_counts = Counter(c for c in clean_input if c != "?")
    max_len = len(clean_input)

    matches: list[dict] = []
    for word, unit in units_by_word.items():
        if not word.isalpha():
            continue
        if kind_filter and unit.get("kind") != kind_filter:
            continue
        if can_spell_word(word, rack_counts, wildcards, max_len):
            matches.append(unit)

    # Longest first, then highest Scrabble score, then alphabetical
    matches.sort(
        key=lambda u: (
            -len(u["word"]),
            -(u.get("scrabble") or 0),
            u["word"],
        )
    )
    return matches


if __name__ == "__main__":
    units_file = "units.json"
    units_by_word = load_units(units_file)

    while True:
        my_letters = input("\nEnter your letters (use '?' for wildcards, 'q' to quit): ").strip()
        if my_letters.lower() == "q":
            break

        kind_input = input("Filter kind [all/tower/harvester/mod]: ").strip().lower()
        kind_map = {
            "tower": "TOWER",
            "harvester": "HARVESTER",
            "mod": "MODIFIER_QUALITY",  # change or expand if you want both modifier kinds
        }
        kind_filter = kind_map.get(kind_input)
        if kind_input == "mod":
            # Match both MODIFIER_QUALITY and MODIFIER_ACTION
            raw_matches = [
                u for u in find_matching_units(my_letters, units_by_word)
                if str(u.get("kind", "")).startswith("MODIFIER")
            ]
        else:
            raw_matches = find_matching_units(my_letters, units_by_word, kind_filter=kind_filter)

        print(f"\nFound {len(raw_matches)} unit words. Top 25 longest:")
        for u in raw_matches[:25]:
            word = u["word"]
            kind = u.get("kind", "?")
            scrabble = u.get("scrabble", "?")
            budget = u.get("budget", "?")
            desc = describe_unit(u)
            print(f"{len(word):2d} | {word.upper():<16} | {kind:<16} | pts:{str(scrabble):>3} | bud:{str(budget):>5} | {desc}")

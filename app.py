from flask import Flask, render_template, jsonify, request
import random
import json
import os
import sys
import data as D


def _base_dir():
    # When packaged with PyInstaller, files are extracted to sys._MEIPASS
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


_BD = _base_dir()

app = Flask(__name__,
            template_folder=os.path.join(_BD, 'templates'),
            static_folder=os.path.join(_BD, 'static'))

# ── Pokémon cache ──────────────────────────────────────────────────────────────
_CACHE_FILE = os.path.join(_BD, "pokemon_cache.json")
POKEMON_CACHE = []

if os.path.exists(_CACHE_FILE):
    with open(_CACHE_FILE, encoding="utf-8") as _f:
        POKEMON_CACHE = json.load(_f)

RARITY_TAG = {
    "Legendary":       "legendary",
    "Mythical":        "mythical",
    "Box Legend":      "box-legend",
    "Mega Evolution":  "mega",
    "Gigantamax":      "gigantamax",
    "Paradox":         "paradox",
    "Ultra Beast":     "ultra-beast",
    "Regional Form":   "regional-form",
    "Pseudo-Legendary":"pseudo-legendary",
    "Starter":         "starter",
    "Fossil":          "fossil",
    "Baby Pokémon":    "baby",
    "NFE Only":        "nfe",
    # Shiny / Z-Move / Signature Move — no specific tag, all Pokémon qualify
}

RARITIES = [
    {"name":"Legendary",      "icon":"★",  "description":"One slot must use a Legendary Pokémon",                "tier":"gold"},
    {"name":"Mythical",       "icon":"✦",  "description":"One slot must use a Mythical Pokémon",                 "tier":"gold"},
    {"name":"Box Legend",     "icon":"◈",  "description":"One slot must be a cover/box Legendary",              "tier":"gold"},
    {"name":"Shiny",          "icon":"✸",  "description":"One slot must be a Shiny Pokémon",                     "tier":"gold"},
    {"name":"Mega Evolution", "icon":"M",  "description":"One slot must have a Mega Evolution",                  "tier":"purple"},
    {"name":"Gigantamax",     "icon":"G",  "description":"One slot must be capable of Gigantamaxing",            "tier":"purple"},
    {"name":"Paradox",        "icon":"∞",  "description":"One slot must be a Paradox Pokémon (Gen 9 only)",      "tier":"purple"},
    {"name":"Ultra Beast",    "icon":"UB", "description":"One slot must be an Ultra Beast (Gen 7 only)",         "tier":"purple"},
    {"name":"Z-Move",         "icon":"Z",  "description":"One slot must be able to use an exclusive Z-Move",     "tier":"blue"},
    {"name":"Regional Form",  "icon":"R",  "description":"One slot must be a Regional Form",                     "tier":"blue"},
    {"name":"Pseudo-Legendary","icon":"PL","description":"One slot must be a Pseudo-Legendary (600 BST line)",   "tier":"blue"},
    {"name":"Signature Move", "icon":"!",  "description":"One slot must know its species' Signature Move",       "tier":"blue"},
    {"name":"Fossil",         "icon":"F",  "description":"One slot must be a Fossil Pokémon",                    "tier":"green"},
    {"name":"Starter",        "icon":"S",  "description":"One slot must be a Starter Pokémon",                   "tier":"green"},
    {"name":"Baby Pokémon",   "icon":"♡",  "description":"One slot must be a Baby Pokémon",                      "tier":"green"},
    {"name":"NFE Only",       "icon":"~",  "description":"One slot must be Not Fully Evolved",                   "tier":"green"},
]


@app.route("/")
def index():
    return render_template("index.html", all_rarities=json.dumps(RARITIES))


@app.route("/generate")
def generate():
    # Filter rarities by what the user has enabled
    raw_disabled = request.args.get("disabled", "")
    disabled = set(raw_disabled.split(",")) if raw_disabled else set()
    active_rarities = [r for r in RARITIES if r["name"] not in disabled]

    # Build 6 valid slots — no duplicate types across the party
    slots = []
    used_types = set()
    attempts = 0
    while len(slots) < 6:
        attempts += 1
        if attempts > 200:
            slots, used_types, attempts = [], set(), 0
        gen = random.randint(1, 9)
        available = [t for t in D.available_types(gen) if t not in used_types]
        if not available:
            continue
        slot_type = random.choice(available)
        used_types.add(slot_type)
        slots.append({"id": len(slots) + 1, "type": slot_type, "generation": gen})

    # Only draw rarities that at least one slot can fulfill
    pool = active_rarities if active_rarities else RARITIES
    valid_pool = [r for r in pool if D.rarity_has_valid_slot(r["name"], slots)]
    draw_pool = valid_pool if len(valid_pool) >= 3 else pool
    count = min(3, len(draw_pool))
    drawn = random.sample(draw_pool, count)

    # Compatibility matrix so the frontend knows which slots can take which rarity
    compat = D.build_compat(drawn, slots)

    return jsonify({"slots": slots, "rarities": drawn, "compat": compat})


# Tags that mark a Pokémon as "exclusively" that category — disabling the
# rarity removes those Pokémon entirely from the slot browser.
EXCLUSIVE_TAG = {
    "Legendary":   lambda p: p.get("is_legendary"),
    "Mythical":    lambda p: p.get("is_mythical"),
    "Baby Pokémon":lambda p: p.get("is_baby"),
    "Paradox":     lambda p: "paradox"     in p.get("tags", []),
    "Ultra Beast": lambda p: "ultra-beast" in p.get("tags", []),
    "Box Legend":  lambda p: "box-legend"  in p.get("tags", []),
}


@app.route("/api/pokemon-for-slot")
def pokemon_for_slot():
    slot_type = request.args.get("type", "")
    try:
        slot_gen = int(request.args.get("gen", 0))
    except ValueError:
        return jsonify({"error": "bad gen"}), 400
    rarity     = request.args.get("rarity", "")
    raw_disabled = request.args.get("disabled", "")
    disabled   = set(raw_disabled.split(",")) if raw_disabled else set()

    if not POKEMON_CACHE:
        return jsonify({"cache_missing": True, "all": [], "rarity_filtered": []})

    matching = [
        p for p in POKEMON_CACHE
        if slot_type in p["types"] and p["gen"] == slot_gen
    ]

    # Remove Pokémon that belong exclusively to a disabled category
    for rarity_name, check in EXCLUSIVE_TAG.items():
        if rarity_name in disabled:
            matching = [p for p in matching if not check(p)]

    rarity_filtered = []
    if rarity:
        tag = RARITY_TAG.get(rarity)
        if tag:
            rarity_filtered = [p for p in matching if tag in p["tags"]]
        else:
            rarity_filtered = matching[:]

    return jsonify({"all": matching, "rarity_filtered": rarity_filtered})


_smogon_cache = {}   # gen_str → full gen JSON
_moves_cache  = None # flat sorted list of move names

_MOVES_DETAIL_FILE = os.path.join(_BD, "moves_detail_cache.json")
_MOVES_FILE        = os.path.join(_BD, "moves_cache.json")


@app.route("/api/moves")
def get_moves():
    global _moves_cache
    if _moves_cache is not None:
        return jsonify(_moves_cache)

    # Prefer detailed cache (has type/power/pp)
    for path in (_MOVES_DETAIL_FILE, _MOVES_FILE):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as _f:
                _moves_cache = json.load(_f)
            return jsonify(_moves_cache)

    return jsonify({})

@app.route("/api/smogon-sets")
def smogon_sets():
    import urllib.request
    pokemon = request.args.get("pokemon", "").strip()  # display name e.g. "Garchomp"
    gen     = request.args.get("gen", "9")

    if gen not in _smogon_cache:
        try:
            url = f"https://pkmn.github.io/smogon/data/sets/gen{gen}.json"
            with urllib.request.urlopen(url, timeout=10) as resp:
                _smogon_cache[gen] = json.loads(resp.read())
        except Exception:
            _smogon_cache[gen] = {}

    sets = _smogon_cache.get(gen, {}).get(pokemon, {})
    return jsonify({"sets": sets, "gen": gen})


if __name__ == "__main__":
    app.run(debug=True)

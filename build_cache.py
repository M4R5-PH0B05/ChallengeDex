"""
Build pokemon_cache.json from PokéAPI.
Run once: python build_cache.py
Takes ~60-120 seconds depending on connection.
"""

import requests
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

import data as D

BASE = "https://pokeapi.co/api/v2"

GEN_MAP = {
    "generation-i":1,"generation-ii":2,"generation-iii":3,
    "generation-iv":4,"generation-v":5,"generation-vi":6,
    "generation-vii":7,"generation-viii":8,"generation-ix":9,
}

TYPE_MAP = {t.lower():t for t in D.ALL_TYPES}

# Regional forms need gen overrides — PokéAPI gives the BASE species gen,
# but these forms were introduced in a later gen.
REGIONAL_GEN = {"-alola":7, "-galar":8, "-hisui":8, "-paldea":9}

# Forms to exclude (battle/cosmetic, not separate catchable Pokémon)
EXCLUDE = (
    "-mega","-gmax","-primal","-totem","-eternamax",
    "-low-key-gmax","-amped-gmax","-single-strike-gmax","-rapid-strike-gmax",
)

# Regional suffixes to include as separate entries
REGIONAL_SUFFIXES = ("-alola","-galar","-hisui","-paldea")


def should_include(name):
    for ex in EXCLUDE:
        if ex in name:
            return False
    return True


def format_display_name(name):
    for suffix, label in [
        ("-alola","Alolan"),("-galar","Galarian"),
        ("-hisui","Hisuian"),("-paldea","Paldean"),
    ]:
        if name.endswith(suffix):
            base = name[:-len(suffix)].replace("-"," ").title()
            return f"{base} ({label})"
    return name.replace("-"," ").title()


def fetch(url, session):
    r = session.get(url, timeout=15)
    r.raise_for_status()
    return r.json()


def process_pokemon(name, session):
    try:
        poke = fetch(f"{BASE}/pokemon/{name}", session)

        # Skip non-default forms that aren't regional
        is_regional = any(name.endswith(s) for s in REGIONAL_SUFFIXES)
        if not poke["is_default"] and not is_regional:
            return None

        species = fetch(poke["species"]["url"], session)

        gen = GEN_MAP.get(species["generation"]["name"], 0)
        # Override gen for regional forms
        for suffix, g in REGIONAL_GEN.items():
            if name.endswith(suffix):
                gen = g
                break

        if gen == 0:
            return None

        types = [TYPE_MAP[t["type"]["name"]] for t in poke["types"]
                 if t["type"]["name"] in TYPE_MAP]
        if not types:
            return None

        evolves_from = (species["evolves_from_species"] or {}).get("name")

        abilities = [
            a["ability"]["name"].replace("-", " ").title()
            for a in sorted(poke["abilities"], key=lambda x: x["slot"])
        ]

        return {
            "id": poke["id"],
            "name": name,
            "display_name": format_display_name(name),
            "types": types,
            "gen": gen,
            "sprite": poke["sprites"]["front_default"],
            "sprite_shiny": poke["sprites"]["front_shiny"],
            "is_legendary": species["is_legendary"],
            "is_mythical": species["is_mythical"],
            "is_baby": species["is_baby"],
            "evolves_from": evolves_from,
            "abilities": abilities,
            "tags": [],
        }
    except Exception as e:
        print(f"  ✗ {name}: {e}", file=sys.stderr)
        return None


def build():
    print("Fetching Pokémon list from PokéAPI...")
    with requests.Session() as session:
        data = fetch(f"{BASE}/pokemon?limit=2000", session)
        names = [p["name"] for p in data["results"] if should_include(p["name"])]

    print(f"Processing {len(names)} Pokémon with 20 threads...")

    results = []
    with requests.Session() as session:
        with ThreadPoolExecutor(max_workers=20) as pool:
            futures = {pool.submit(process_pokemon, n, session): n for n in names}
            done = 0
            for future in as_completed(futures):
                done += 1
                r = future.result()
                if r:
                    results.append(r)
                if done % 100 == 0 or done == len(names):
                    print(f"  {done}/{len(names)} — {len(results)} kept")

    results.sort(key=lambda x: x["id"])

    # NFE detection: a Pokémon is NFE if its name appears as someone else's evolves_from
    parents = {p["evolves_from"] for p in results if p["evolves_from"]}
    for p in results:
        p["is_nfe"] = p["name"] in parents
        del p["evolves_from"]

    # Tag each Pokémon using individual name sets
    for p in results:
        n = p["name"]
        tags = []

        # Flags from PokéAPI species data
        if p["is_legendary"]:           tags.append("legendary")
        if p["is_mythical"]:            tags.append("mythical")
        if p["is_baby"]:                tags.append("baby")
        if p["is_nfe"]:                 tags.append("nfe")

        # Individual sets from data.py
        if n in D.BOX_LEGEND_POKEMON:   tags.append("box-legend")
        if n in D.MEGA_POKEMON:         tags.append("mega")
        if n in D.GMAX_POKEMON:         tags.append("gigantamax")
        if n in D.PSEUDO_LEG_POKEMON:   tags.append("pseudo-legendary")
        if n in D.STARTER_POKEMON:      tags.append("starter")
        if n in D.FOSSIL_POKEMON:       tags.append("fossil")
        if n in D.PARADOX_POKEMON:      tags.append("paradox")
        if n in D.ULTRA_BEAST_POKEMON:  tags.append("ultra-beast")

        # Regional forms are already filtered to only those introduced in the right gen
        if any(n.endswith(s) for s in REGIONAL_SUFFIXES):
            tags.append("regional-form")

        p["tags"] = tags

    out = "pokemon_cache.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False)
    print(f"\nDone — {len(results)} Pokémon written to {out}")

    # Also build moves list
    print("Fetching moves list…")
    try:
        moves_data = fetch(f"{BASE}/move?limit=2000", requests.Session())
        moves = sorted(m["name"].replace("-", " ").title() for m in moves_data["results"])
        with open("moves_cache.json", "w", encoding="utf-8") as f:
            json.dump(moves, f, ensure_ascii=False)
        print(f"Done — {len(moves)} moves written to moves_cache.json")
    except Exception as e:
        print(f"Moves fetch failed: {e}")


if __name__ == "__main__":
    build()

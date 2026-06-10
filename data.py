ALL_TYPES = [
    "Normal","Fire","Water","Electric","Grass","Ice",
    "Fighting","Poison","Ground","Flying","Psychic","Bug",
    "Rock","Ghost","Dragon","Dark","Steel","Fairy"
]

# Minimum gen for a type to exist
TYPE_MIN_GEN = {"Dark": 2, "Steel": 2, "Fairy": 6}

def available_types(gen):
    return [t for t in ALL_TYPES if TYPE_MIN_GEN.get(t, 1) <= gen]

# ── Pseudo-Legendaries (600 BST 3-stage lines) ────────────────────────────────
# (gen_introduced, type) — one entry per type of each pseudo-leg
PSEUDO_LEG = {
    (1,"Dragon"),(1,"Flying"),           # Dragonite (Dragon/Flying)
    (2,"Rock"),(2,"Dark"),               # Tyranitar (Rock/Dark)
    (3,"Dragon"),(3,"Flying"),           # Salamence (Dragon/Flying)
    (3,"Steel"),(3,"Psychic"),           # Metagross (Steel/Psychic)
    (4,"Dragon"),(4,"Ground"),           # Garchomp (Dragon/Ground)
    (5,"Dark"),(5,"Dragon"),             # Hydreigon (Dark/Dragon)
    (6,"Dragon"),                        # Goodra (Dragon)
    (7,"Dragon"),(7,"Fighting"),         # Kommo-o (Dragon/Fighting)
    (8,"Dragon"),(8,"Ghost"),            # Dragapult (Dragon/Ghost)
    (9,"Dragon"),(9,"Ice"),              # Baxcalibur (Dragon/Ice)
}

# ── Mega Evolutions ───────────────────────────────────────────────────────────
MEGA = {
    # Gen 1
    (1,"Normal"),(1,"Flying"),(1,"Fire"),(1,"Dragon"),(1,"Water"),
    (1,"Bug"),(1,"Psychic"),(1,"Ghost"),(1,"Dark"),(1,"Rock"),
    (1,"Fighting"),(1,"Poison"),
    # Gen 2
    (2,"Steel"),(2,"Ground"),(2,"Bug"),(2,"Fighting"),
    (2,"Dark"),(2,"Fire"),(2,"Rock"),
    # Gen 3
    (3,"Fire"),(3,"Fighting"),(3,"Water"),(3,"Ground"),
    (3,"Psychic"),(3,"Fairy"),(3,"Steel"),(3,"Electric"),
    (3,"Dark"),(3,"Ghost"),(3,"Ice"),(3,"Dragon"),
    (3,"Flying"),(3,"Grass"),(3,"Rock"),
    # Gen 4
    (4,"Fighting"),(4,"Steel"),(4,"Normal"),(4,"Dragon"),(4,"Ground"),
    # Gen 5
    (5,"Normal"),(5,"Fairy"),            # Audino
    # Gen 6
    (6,"Rock"),(6,"Fairy"),              # Diancie
}

# ── Gigantamax ────────────────────────────────────────────────────────────────
GMAX = {
    # Gen 1 Pokémon with Gmax forms
    (1,"Grass"),(1,"Poison"),            # Venusaur
    (1,"Fire"),(1,"Flying"),             # Charizard
    (1,"Water"),                         # Blastoise
    (1,"Electric"),                      # Pikachu
    (1,"Normal"),                        # Meowth, Eevee, Snorlax
    (1,"Fighting"),                      # Machamp
    (1,"Ghost"),                         # Gengar
    (1,"Bug"),                           # Butterfree
    (1,"Ice"),                           # Lapras
    # Gen 5
    (5,"Poison"),                        # Garbodor
    # Gen 7
    (7,"Steel"),                         # Melmetal
    # Gen 8
    (8,"Grass"),(8,"Dragon"),            # Rillaboom, Flapple/Appletun
    (8,"Fire"),(8,"Bug"),                # Cinderace, Centiskorch
    (8,"Water"),(8,"Rock"),              # Inteleon, Drednaw, Coalossal
    (8,"Electric"),(8,"Poison"),         # Toxtricity
    (8,"Flying"),(8,"Steel"),            # Corviknight
    (8,"Psychic"),                       # Orbeetle, Hatterene
    (8,"Ground"),                        # Sandaconda
    (8,"Dark"),(8,"Fairy"),              # Grimmsnarl, Hatterene, Alcremie
    (8,"Fighting"),                      # Urshifu
}

# ── Ultra Beasts (all Gen 7) ──────────────────────────────────────────────────
ULTRA_BEAST_TYPES = {
    "Rock","Poison","Bug","Fighting","Electric",
    "Steel","Flying","Grass","Dark","Dragon","Ghost","Fire"
}

# ── Regional Forms ────────────────────────────────────────────────────────────
# Key: (gen_the_regional_form_was_INTRODUCED, type_of_the_regional_form)
# A "Gen X Type" slot can use a Regional Form rarity only if a regional form
# of that type was introduced IN Gen X — not just the base Pokémon's gen.
REGIONAL = {
    # ── Gen 7: Alolan forms ───────────────────────────────────────────────────
    (7,"Electric"),(7,"Psychic"),        # Raichu-A: Electric/Psychic
    (7,"Ice"),(7,"Steel"),               # Sandshrew-A / Sandslash-A: Ice/Steel
    (7,"Ice"),(7,"Fairy"),               # Vulpix-A (Ice), Ninetales-A (Ice/Fairy)
    (7,"Ground"),(7,"Steel"),            # Diglett-A / Dugtrio-A: Ground/Steel
    (7,"Dark"),                          # Meowth-A / Persian-A: Dark
    (7,"Rock"),(7,"Electric"),           # Geodude-A line: Rock/Electric
    (7,"Poison"),(7,"Dark"),             # Grimer-A / Muk-A: Poison/Dark
    (7,"Grass"),(7,"Dragon"),            # Exeggutor-A: Grass/Dragon
    (7,"Fire"),(7,"Ghost"),              # Marowak-A: Fire/Ghost
    (7,"Normal"),                        # Rattata-A / Raticate-A: Normal/Dark (still Normal)

    # ── Gen 8: Galarian forms ─────────────────────────────────────────────────
    (8,"Normal"),                        # Meowth-G: Normal, Zigzagoon-G/Linoone-G: Dark/Normal
    (8,"Steel"),                         # Perrserker (Galarian Meowth evo): Steel
    (8,"Dark"),                          # Zigzagoon-G line: Dark/Normal, Obstagoon: Dark/Normal
    (8,"Poison"),(8,"Fairy"),            # Weezing-G: Poison/Fairy
    (8,"Ice"),(8,"Psychic"),             # Ponyta-G (Psychic), Rapidash-G (Psychic/Fairy), Mr. Mime-G / Mr. Rime: Ice/Psychic
    (8,"Psychic"),(8,"Fairy"),           # Rapidash-G: Psychic/Fairy
    (8,"Fighting"),                      # Farfetch'd-G / Sirfetch'd: Fighting
    (8,"Ghost"),                         # Corsola-G / Cursola: Ghost
    (8,"Ice"),                           # Darumaka-G / Darmanitan-G: Ice
    (8,"Ground"),(8,"Steel"),            # Stunfisk-G: Ground/Steel
    (8,"Ground"),(8,"Ghost"),            # Yamask-G / Runerigus: Ground/Ghost
    (8,"Psychic"),(8,"Poison"),          # Slowbro-G / Slowking-G: Poison/Psychic

    # ── Gen 8: Hisuian forms (Legends: Arceus) ────────────────────────────────
    (8,"Grass"),(8,"Electric"),          # Voltorb-H / Electrode-H: Electric/Grass
    (8,"Poison"),(8,"Fighting"),         # Sneasler: Poison/Fighting
    (8,"Normal"),(8,"Psychic"),          # Wyrdeer: Normal/Psychic
    (8,"Water"),(8,"Ghost"),             # Basculegion: Water/Ghost
    (8,"Bug"),(8,"Rock"),                # Kleavor: Bug/Rock
    (8,"Fire"),(8,"Ghost"),              # Typhlosion-H: Fire/Ghost
    (8,"Water"),(8,"Dark"),              # Samurott-H: Water/Dark
    (8,"Grass"),(8,"Fighting"),          # Decidueye-H: Grass/Fighting
    (8,"Dragon"),(8,"Steel"),            # Goodra-H: Dragon/Steel
    (8,"Ice"),(8,"Rock"),                # Avalugg-H: Ice/Rock
    (8,"Normal"),(8,"Ghost"),            # Zorua-H / Zoroark-H: Normal/Ghost
    (8,"Psychic"),(8,"Flying"),          # Braviary-H: Psychic/Flying
    (8,"Ground"),                        # Ursaluna: Ground/Normal
    (8,"Dark"),(8,"Poison"),             # Qwilfish-H / Overqwil: Dark/Poison

    # ── Gen 9: Paldean forms ──────────────────────────────────────────────────
    (9,"Fighting"),(9,"Fire"),           # Tauros-P Blaze: Fighting/Fire
    (9,"Fighting"),(9,"Water"),          # Tauros-P Aqua: Fighting/Water
    (9,"Poison"),(9,"Ground"),           # Wooper-P / Clodsire: Poison/Ground
}

# ── Fossil Pokémon ────────────────────────────────────────────────────────────
FOSSIL = {
    (1,"Rock"),(1,"Water"),(1,"Flying"),              # Omanyte, Kabuto, Aerodactyl
    (3,"Rock"),(3,"Grass"),(3,"Bug"),                 # Lileep, Anorith
    (4,"Rock"),(4,"Steel"),                           # Cranidos, Shieldon
    (5,"Rock"),(5,"Water"),(5,"Flying"),              # Tirtouga, Archen
    (6,"Rock"),(6,"Dragon"),(6,"Ice"),                # Tyrunt, Amaura
    (8,"Electric"),(8,"Dragon"),(8,"Ice"),(8,"Water"),# Fossil Armor mons
}

# ── Baby Pokémon ──────────────────────────────────────────────────────────────
BABY = {
    (1,"Electric"),                      # Pichu: Electric
    (1,"Normal"),(1,"Fairy"),            # Cleffa: Normal/Fairy, Igglybuff: Normal/Fairy
    (1,"Psychic"),                       # Mime Jr. (from Mr. Mime Gen 1)
    (1,"Normal"),                        # Happiny (from Chansey Gen 1)
    (2,"Fairy"),                         # Togepi: Fairy (Gen 2)
    (2,"Ice"),(2,"Psychic"),             # Smoochum: Ice/Psychic
    (2,"Fighting"),                      # Tyrogue: Fighting
    (2,"Electric"),                      # Elekid: Electric
    (2,"Fire"),                          # Magby: Fire
    (2,"Water"),(2,"Fairy"),             # Azurill: Normal/Fairy (from Marill Gen 2)
    (2,"Water"),(2,"Flying"),            # Mantyke (from Mantine Gen 2)
    (2,"Rock"),                          # Bonsly (from Sudowoodo Gen 2)
    (3,"Grass"),(3,"Poison"),            # Budew: Grass/Poison (from Roselia Gen 3)
    (3,"Psychic"),                       # Chingling: Psychic (from Chimecho Gen 3)
    (4,"Psychic"),                       # Mime Jr. (Gen 4 dex entry)
    (4,"Water"),(4,"Flying"),            # Mantyke
}

# ── Starters ──────────────────────────────────────────────────────────────────
STARTER = set()
for _g in range(1, 10):
    STARTER.update({(_g,"Grass"), (_g,"Fire"), (_g,"Water")})
# Secondary types on final evolutions
_STARTER_EXTRAS = {
    1: ["Poison"],                        # Venusaur: Grass/Poison
    6: ["Fighting","Psychic","Dark"],     # Chesnaught, Delphox, Greninja
    7: ["Ghost","Dark","Fairy"],          # Decidueye, Incineroar, Primarina
    9: ["Dark","Ghost","Fighting"],       # Meowscarada, Skeledirge, Quaquaval
}
for _g, _types in _STARTER_EXTRAS.items():
    for _t in _types:
        STARTER.add((_g, _t))

# ── Legendary Pokémon (non-mythical) by (gen_introduced, type) ────────────────
# One entry per type for each Legendary Pokémon
LEGENDARY = {
    # Gen 1
    (1,"Ice"),(1,"Flying"),             # Articuno
    (1,"Electric"),                     # Zapdos
    (1,"Fire"),                         # Moltres
    (1,"Psychic"),                      # Mewtwo
    # Gen 2
    (2,"Electric"),                     # Raikou
    (2,"Fire"),                         # Entei
    (2,"Water"),                        # Suicune
    (2,"Psychic"),(2,"Flying"),         # Lugia
    (2,"Fire"),(2,"Flying"),            # Ho-Oh
    # Gen 3
    (3,"Rock"),                         # Regirock
    (3,"Ice"),                          # Regice
    (3,"Steel"),                        # Registeel
    (3,"Dragon"),(3,"Psychic"),         # Latias & Latios
    (3,"Water"),                        # Kyogre
    (3,"Ground"),                       # Groudon
    (3,"Dragon"),(3,"Flying"),          # Rayquaza
    # Gen 4
    (4,"Psychic"),                      # Uxie, Mesprit, Azelf, Cresselia, Arceus
    (4,"Steel"),(4,"Dragon"),           # Dialga
    (4,"Water"),                        # Palkia (Water/Dragon)
    (4,"Fire"),                         # Heatran (Fire/Steel)
    (4,"Normal"),                       # Regigigas, Arceus
    (4,"Ghost"),                        # Giratina
    # Gen 5
    (5,"Steel"),(5,"Fighting"),         # Cobalion
    (5,"Rock"),                         # Terrakion (Rock/Fighting)
    (5,"Grass"),                        # Virizion (Grass/Fighting)
    (5,"Flying"),(5,"Normal"),          # Tornadus
    (5,"Electric"),                     # Thundurus
    (5,"Dragon"),(5,"Fire"),            # Reshiram
    (5,"Dragon"),(5,"Electric"),        # Zekrom
    (5,"Ground"),                       # Landorus
    (5,"Dragon"),(5,"Ice"),             # Kyurem
    # Gen 6
    (6,"Fairy"),                        # Xerneas
    (6,"Dark"),(6,"Flying"),            # Yveltal
    (6,"Dragon"),(6,"Ground"),          # Zygarde
    # Gen 7
    (7,"Normal"),                       # Type: Null, Silvally
    (7,"Electric"),(7,"Fairy"),         # Tapu Koko
    (7,"Psychic"),(7,"Fairy"),          # Tapu Lele
    (7,"Grass"),(7,"Fairy"),            # Tapu Bulu
    (7,"Water"),(7,"Fairy"),            # Tapu Fini
    (7,"Psychic"),                      # Cosmog, Cosmoem, Necrozma
    (7,"Steel"),                        # Solgaleo
    (7,"Ghost"),                        # Lunala
    # Gen 8
    (8,"Fairy"),(8,"Steel"),            # Zacian
    (8,"Fighting"),                     # Zamazenta, Kubfu, Urshifu
    (8,"Dark"),                         # Urshifu-Single Strike
    (8,"Water"),                        # Urshifu-Rapid Strike
    (8,"Poison"),(8,"Dragon"),          # Eternatus
    (8,"Electric"),                     # Regieleki
    (8,"Dragon"),                       # Regidrago
    (8,"Ice"),                          # Glastrier
    (8,"Ghost"),                        # Spectrier
    (8,"Psychic"),(8,"Grass"),          # Calyrex
    (8,"Flying"),                       # Enamorus (Fairy/Flying)
    # Gen 9
    (9,"Fighting"),(9,"Dragon"),        # Koraidon
    (9,"Electric"),                     # Miraidon
    (9,"Dark"),(9,"Grass"),             # Wo-Chien
    (9,"Dark"),(9,"Ice"),               # Chien-Pao
    (9,"Dark"),(9,"Ground"),            # Ting-Lu
    (9,"Dark"),(9,"Fire"),              # Chi-Yu
    (9,"Grass"),                        # Ogerpon
    (9,"Normal"),                       # Terapagos
    (9,"Water"),                        # Walking Wake (Water/Dragon)
    (9,"Psychic"),                      # Iron Leaves, Iron Boulder, Iron Crown, Pecharunt
    (9,"Rock"),                         # Iron Boulder
    (9,"Steel"),                        # Iron Crown
}
# Note: NO Bug-type non-mythical Legendary has ever existed.

# ── Mythical Pokémon by (gen_introduced, type) ────────────────────────────────
MYTHICAL = {
    (1,"Psychic"),                      # Mew
    (2,"Psychic"),(2,"Grass"),          # Celebi
    (3,"Steel"),(3,"Psychic"),          # Jirachi
    (3,"Psychic"),                      # Deoxys
    (4,"Grass"),                        # Shaymin
    (4,"Water"),                        # Manaphy, Phione
    (4,"Dark"),                         # Darkrai
    (4,"Normal"),                       # Arceus (often classified mythical in distribution)
    (5,"Psychic"),(5,"Fire"),           # Victini
    (5,"Water"),(5,"Fighting"),         # Keldeo
    (5,"Normal"),(5,"Psychic"),         # Meloetta
    (5,"Normal"),(5,"Fighting"),        # Meloetta (Pirouette form)
    (5,"Bug"),(5,"Steel"),              # Genesect ← only Bug-type Mythical
    (6,"Rock"),(6,"Fairy"),             # Diancie
    (6,"Psychic"),(6,"Ghost"),          # Hoopa
    (6,"Fire"),(6,"Water"),             # Volcanion
    (7,"Steel"),(7,"Fairy"),            # Magearna
    (7,"Fighting"),(7,"Ghost"),         # Marshadow
    (7,"Electric"),                     # Zeraora
    (7,"Steel"),                        # Meltan, Melmetal
    (8,"Dark"),(8,"Grass"),             # Zarude
    (9,"Poison"),                       # Pecharunt (Poison/Ghost)
    (9,"Ghost"),                        # Pecharunt
}

# ── Box / Cover Legendaries by (gen_introduced, type) ────────────────────────
# Strict: only Pokémon actually on main-series game box art.
BOX_LEGEND = {
    # Gen 1 — Mewtwo (Yellow, some regional covers)
    (1,"Psychic"),
    # Gen 2 — Lugia (Silver), Ho-Oh (Gold)
    (2,"Psychic"),(2,"Flying"),         # Lugia: Psychic/Flying
    (2,"Fire"),(2,"Flying"),            # Ho-Oh: Fire/Flying
    # Gen 3 — Kyogre (Sapphire), Groudon (Ruby), Rayquaza (Emerald)
    (3,"Water"),                        # Kyogre
    (3,"Ground"),                       # Groudon
    (3,"Dragon"),(3,"Flying"),          # Rayquaza
    # Gen 4 — Dialga (Diamond), Palkia (Pearl), Giratina (Platinum)
    (4,"Steel"),(4,"Dragon"),           # Dialga: Steel/Dragon
    (4,"Water"),                        # Palkia: Water/Dragon
    (4,"Ghost"),                        # Giratina: Ghost/Dragon
    # Gen 5 — Reshiram (White), Zekrom (Black), Kyurem (B2W2)
    (5,"Dragon"),(5,"Fire"),            # Reshiram
    (5,"Dragon"),(5,"Electric"),        # Zekrom
    (5,"Dragon"),(5,"Ice"),             # Kyurem
    # Gen 6 — Xerneas (X), Yveltal (Y)
    (6,"Fairy"),                        # Xerneas
    (6,"Dark"),(6,"Flying"),            # Yveltal
    # Gen 7 — Solgaleo (Sun), Lunala (Moon), Necrozma (USUM)
    (7,"Psychic"),(7,"Steel"),          # Solgaleo
    (7,"Psychic"),(7,"Ghost"),          # Lunala
    (7,"Psychic"),                      # Necrozma (USUM)
    # Gen 8 — Zacian (Sword), Zamazenta (Shield)
    (8,"Fairy"),(8,"Steel"),            # Zacian
    (8,"Fighting"),(8,"Steel"),         # Zamazenta
    # Gen 9 — Koraidon (Scarlet), Miraidon (Violet)
    (9,"Fighting"),(9,"Dragon"),        # Koraidon
    (9,"Electric"),(9,"Dragon"),        # Miraidon
}
# Notes: Eternatus/Calyrex are story legendaries, not box mascots.
# No Bug, Poison, Ice, or Normal box legendary has ever existed.

# ── Core validation ───────────────────────────────────────────────────────────

def is_valid(rarity_name, slot_type, slot_gen):
    """Returns (valid: bool, reason: str)."""
    t, g = slot_type, slot_gen

    if rarity_name == "Pseudo-Legendary":
        ok = (g, t) in PSEUDO_LEG
        return ok, ("" if ok else f"No Gen {g} {t}-type Pseudo-Legendary exists")

    if rarity_name == "Mega Evolution":
        ok = (g, t) in MEGA
        return ok, ("" if ok else f"No {t}-type Pokémon introduced in Gen {g} has a Mega Evolution")

    if rarity_name == "Gigantamax":
        ok = (g, t) in GMAX
        return ok, ("" if ok else f"No {t}-type Pokémon introduced in Gen {g} can Gigantamax")

    if rarity_name == "Paradox":
        ok = (g == 9)
        return ok, ("" if ok else f"Paradox Pokémon are Gen 9 only (this slot is Gen {g})")

    if rarity_name == "Ultra Beast":
        ok = (g == 7 and t in ULTRA_BEAST_TYPES)
        return ok, ("" if ok else
                    f"Ultra Beasts are Gen 7 only (this slot is Gen {g})" if g != 7
                    else f"No {t}-type Ultra Beast exists")

    if rarity_name == "Regional Form":
        ok = (g, t) in REGIONAL
        return ok, ("" if ok else
                    f"No {t}-type Regional Form was introduced in Gen {g} "
                    f"(Alolan=Gen 7, Galarian/Hisuian=Gen 8, Paldean=Gen 9)")

    if rarity_name == "Fossil":
        ok = (g, t) in FOSSIL
        return ok, ("" if ok else f"No Gen {g} {t}-type Fossil Pokémon exists")

    if rarity_name == "Baby Pokémon":
        ok = (g, t) in BABY
        return ok, ("" if ok else f"No Gen {g} {t}-type Baby Pokémon exists")

    if rarity_name == "Starter":
        ok = (g, t) in STARTER
        return ok, ("" if ok else f"No {t}-type Starter from Gen {g}")

    if rarity_name == "Legendary":
        ok = (g, t) in LEGENDARY
        return ok, ("" if ok else f"No {t}-type Legendary Pokémon exists in Gen {g}")

    if rarity_name == "Mythical":
        ok = (g, t) in MYTHICAL
        return ok, ("" if ok else f"No {t}-type Mythical Pokémon exists in Gen {g}")

    if rarity_name == "Box Legend":
        ok = (g, t) in BOX_LEGEND
        return ok, ("" if ok else f"No {t}-type box/cover Legendary from Gen {g}")

    # Shiny, NFE Only, Signature Move, Z-Move — always valid
    return True, ""


# ── Individual Pokémon name sets (PokéAPI lowercase names) ───────────────────
# Used by the cache builder to tag specific Pokémon, avoiding false positives
# that arise from the (gen, type) slot-level sets above.

MEGA_POKEMON = frozenset({
    "venusaur","charizard","blastoise","beedrill","pidgeot","alakazam",
    "slowbro","gengar","kangaskhan","pinsir","gyarados","aerodactyl","mewtwo",
    "ampharos","steelix","scizor","heracross","houndoom","tyranitar",
    "blaziken","gardevoir","mawile","aggron","medicham","manectric",
    "sharpedo","camerupt","altaria","banette","absol","glalie",
    "salamence","metagross","latias","latios","rayquaza","groudon","kyogre",
    "lopunny","lucario","garchomp","abomasnow","gallade",
    "audino","diancie","sceptile","swampert","sableye",
})

GMAX_POKEMON = frozenset({
    "venusaur","charizard","blastoise","butterfree","pikachu","meowth",
    "machamp","gengar","kingler","lapras","eevee","snorlax",
    "garbodor","melmetal",
    "rillaboom","cinderace","inteleon","corviknight","orbeetle",
    "drednaw","coalossal","flapple","appletun","sandaconda",
    "centiskorch","hatterene","grimmsnarl","alcremie","copperajah",
    "duraludon","urshifu","toxtricity","eternatus",
})

PSEUDO_LEG_POKEMON = frozenset({
    "dragonite","tyranitar","salamence","metagross","garchomp",
    "hydreigon","goodra","goodra-hisui","kommo-o","dragapult","baxcalibur",
})

STARTER_POKEMON = frozenset({
    "bulbasaur","ivysaur","venusaur",
    "charmander","charmeleon","charizard",
    "squirtle","wartortle","blastoise",
    "chikorita","bayleef","meganium",
    "cyndaquil","quilava","typhlosion",
    "totodile","croconaw","feraligatr",
    "treecko","grovyle","sceptile",
    "torchic","combusken","blaziken",
    "mudkip","marshtomp","swampert",
    "turtwig","grotle","torterra",
    "chimchar","monferno","infernape",
    "piplup","prinplup","empoleon",
    "snivy","servine","serperior",
    "tepig","pignite","emboar",
    "oshawott","dewott","samurott",
    "chespin","quilladin","chesnaught",
    "fennekin","braixen","delphox",
    "froakie","frogadier","greninja",
    "rowlet","dartrix","decidueye",
    "litten","torracat","incineroar",
    "popplio","brionne","primarina",
    "grookey","thwackey","rillaboom",
    "scorbunny","raboot","cinderace",
    "sobble","drizzile","inteleon",
    "sprigatito","floragato","meowscarada",
    "fuecoco","crocalor","skeledirge",
    "quaxly","quaxwell","quaquaval",
})

FOSSIL_POKEMON = frozenset({
    "omanyte","omastar","kabuto","kabutops","aerodactyl",
    "lileep","cradily","anorith","armaldo",
    "cranidos","rampardos","shieldon","bastiodon",
    "tirtouga","carracosta","archen","archeops",
    "tyrunt","tyrantrum","amaura","aurorus",
    "dracozolt","arctozolt","dracovish","arctovish",
})

BOX_LEGEND_POKEMON = frozenset({
    "mewtwo",
    "lugia","ho-oh",
    "kyogre","groudon","rayquaza",
    "dialga","palkia","giratina",
    "reshiram","zekrom","kyurem",
    "xerneas","yveltal",
    "solgaleo","lunala","necrozma",
    "zacian","zamazenta",
    "koraidon","miraidon",
})

PARADOX_POKEMON = frozenset({
    "great-tusk","scream-tail","brute-bonnet","flutter-mane",
    "slither-wing","sandy-shocks","roaring-moon","gouging-fire","raging-bolt",
    "iron-treads","iron-bundle","iron-hands","iron-jugulis",
    "iron-moth","iron-thorns","iron-valiant","iron-leaves","iron-boulder","iron-crown",
    "walking-wake",
})

ULTRA_BEAST_POKEMON = frozenset({
    "nihilego","buzzwole","pheromosa","xurkitree",
    "celesteela","kartana","guzzlord",
    "poipole","naganadel","stakataka","blacephalon",
})


def rarity_has_valid_slot(rarity_name, slots):
    return any(is_valid(rarity_name, s["type"], s["generation"])[0] for s in slots)


def build_compat(rarities, slots):
    """Returns {str(slot_id): {rarity_name: {valid, reason}}}."""
    result = {}
    for slot in slots:
        sid = str(slot["id"])
        result[sid] = {}
        for r in rarities:
            valid, reason = is_valid(r["name"], slot["type"], slot["generation"])
            result[sid][r["name"]] = {"valid": valid, "reason": reason}
    return result

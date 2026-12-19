"""Modern Living generator: every piece of furniture lives here once.

For each piece it writes the block model(s), blockstate, item definition, loot table, recipe (+ recipe advancement),
the translations, the textures, and common/src/main/java/nl/modernliving/registry/Catalog.java (shapes and behaviour).

Coordinates are pixels; every model is drawn facing NORTH (its front is at z = 0). Run: python3 tools/generate.py
"""
import json
import os
import shutil
import textures as T

ROOT = os.path.join(os.path.dirname(__file__), "..", "common", "src", "main")
RES = os.path.join(ROOT, "resources")
A = os.path.join(RES, "assets", "modernliving")
D = os.path.join(RES, "data", "modernliving")
NS = "modernliving"

# ------------------------------------------------------------------ textures

TEX = {}


def tex(name, image, mcmeta=None):
    TEX[name] = (image, mcmeta)
    return name


COLORS = {  # id: (English, Dutch for "de"-words, wool, rgb, Dutch for "het"-words)
    "white": ("White", "Witte", "white_wool", (236, 234, 228), "Wit"),
    "light_gray": ("Light Gray", "Lichtgrijze", "light_gray_wool", (176, 178, 182), "Lichtgrijs"),
    "charcoal": ("Charcoal", "Antraciet", "gray_wool", (74, 76, 82), "Antraciet"),
    "blue": ("Blue", "Blauwe", "blue_wool", (66, 98, 150), "Blauw"),
    "green": ("Green", "Groene", "green_wool", (88, 122, 84), "Groen"),
    "camel": ("Camel", "Camelkleurige", "brown_wool", (176, 136, 96), "Camelkleurig"),
}
for i, (c, v) in enumerate(COLORS.items()):
    tex("fabric_" + c, T.fabric(v[3], 30 + i))
    tex("rug_" + c, T.rug(v[3], 40 + i))

tex("oak", T.wood((206, 172, 128)))
tex("oak_plain", T.wood((206, 172, 128), 3, plank=False))
tex("walnut", T.wood((110, 76, 52), 4, plank=False))
tex("white", T.flat((240, 240, 238), 2, 1))
tex("graphite", T.flat((58, 60, 66), 2, 2))
tex("black", T.flat((28, 28, 32), 1, 3))
tex("steel", T.brushed((196, 200, 206)))
tex("chrome", T.brushed((222, 226, 232), 5))
tex("marble", T.marble())
tex("tiles", T.tiles((236, 240, 242), (196, 202, 206)))
tex("glass", T.glass())
tex("leaves", T.leaves())
tex("soil", T.soil())
tex("lamp_on", T.lamp(True))
tex("lamp_off", T.lamp(False))
tex("screen_off", T.screen_off())
anim = {"animation": {"frametime": 3}}
tex("tv_nature", T.frames(T.channel_nature, 20), anim)
tex("tv_news", T.frames(T.channel_news, 12), anim)
tex("tv_sports", T.frames(T.channel_sports, 16), anim)
tex("desktop", T.frames(T.desktop, 4), {"animation": {"frametime": 10}})
tex("keyboard", T.keyboard())
tex("mirror", T.mirror())
tex("books", T.books())
tex("pillow", T.pillow())
tex("ribbed", T.ribbed((238, 238, 236)))
tex("button_on", T.button(True))
tex("button_off", T.button(False))
tex("water", T.water())
tex("washer_off", T.washer_front())
tex("washer_on", T.frames(T.washer_front, 4), {"animation": {"frametime": 4}})
tex("grill_on", T.grill(True))
tex("grill_off", T.grill(False))
tex("fridge_front", T.fridge_front())
tex("stove_top_on", T.stove_top(True))
tex("stove_top_off", T.stove_top(False))
tex("oven_on", T.oven_front(True))
tex("oven_off", T.oven_front(False))
tex("microwave_on", T.microwave_front(True))
tex("microwave_off", T.microwave_front(False))
FINISH = {"white": ((240, 240, 238), (150, 152, 158)), "graphite": ((62, 64, 70), (190, 192, 198)), "oak": ((206, 172, 128), (40, 40, 44))}
for f, (body, handle) in FINISH.items():
    tex(f + "_drawers", T.front_drawers(body, handle))
    tex(f + "_doors", T.front_doors(body, handle))

# ------------------------------------------------------------------ model helpers


def B(x1, y1, z1, x2, y2, z2, t, faces=None, shape=True):
    """A box with texture t on every face (uv from position); faces={'north': 'screen'} puts a full texture on a face."""
    return {"from": [x1, y1, z1], "to": [x2, y2, z2], "t": t, "faces": faces or {}, "shape": shape}


def _fit(a, b):
    """Keep a uv span inside the 0..16 sprite (tall models reach y = 32, which would bleed into other sprites)."""
    if b - a >= 16:
        return 0, 16
    while a < 0:
        a, b = a + 16, b + 16
    while b > 16:
        a, b = a - 16, b - 16
    return (a, b) if a >= 0 else (0, b - a)


def uv(d, f, t):
    x1, y1, z1 = f
    x2, y2, z2 = t
    u, v = {"down": ((x1, x2), (16 - z2, 16 - z1)), "up": ((x1, x2), (z1, z2)), "north": ((16 - x2, 16 - x1), (16 - y2, 16 - y1)),
            "south": ((x1, x2), (16 - y2, 16 - y1)), "west": ((z1, z2), (16 - y2, 16 - y1)), "east": ((16 - z2, 16 - z1), (16 - y2, 16 - y1))}[d]
    u, v = _fit(*u), _fit(*v)
    return [u[0], v[0], u[1], v[1]]


def model_json(boxes, particle=None):
    names = []
    for b in boxes:
        for t in [b["t"]] + list(b["faces"].values()):
            if t and t not in names:
                names.append(t)
    textures = {n: f"{NS}:block/{n}" for n in names}
    textures["particle"] = f"{NS}:block/{particle or (names[0] if names else 'white')}"
    elements = []
    for b in boxes:
        faces = {}
        for d in ("north", "south", "east", "west", "up", "down"):
            t = b["faces"].get(d, b["t"])
            if t is None:
                continue
            face = {"texture": "#" + t, "uv": [0, 0, 16, 16] if d in b["faces"] else uv(d, b["from"], b["to"])}
            faces[d] = face
        elements.append({"from": b["from"], "to": b["to"], "faces": faces})
    return {"parent": "block/block", "textures": textures, "elements": elements}


# ------------------------------------------------------------------ the catalog

ALL = []


def piece(id, en, nl, room, draw, *, kind="furniture", seat=-1, slots=0, modes=1, light=0, redstone=False, links=False,
          effect="NONE", sound="wood", recipe=None, variants=None, color=None, shape_state=None):
    """draw(state) -> boxes; variants = list of state dicts that look different (e.g. [{'mode': 0}, {'mode': 1}])."""
    ALL.append(dict(id=id, en=en, nl=nl, room=room, draw=draw, kind=kind, seat=seat, slots=slots, modes=modes, light=light,
                    redstone=redstone, links=links, effect=effect, sound=sound, recipe=recipe, variants=variants or [{}],
                    color=color, shape_state=shape_state or {}))


def legs(x1, z1, x2, z2, h, t="black", w=1):
    return [B(x1, 0, z1, x1 + w, h, z1 + w, t), B(x2 - w, 0, z1, x2, h, z1 + w, t),
            B(x1, 0, z2 - w, x1 + w, h, z2, t), B(x2 - w, 0, z2 - w, x2, h, z2, t)]


def R(pattern, key, count=1):
    return {"pattern": pattern, "key": key, "count": count}


# ---- living room

def sofa(c, arm_w=2):
    def draw(s):
        link = s.get("link", "single")
        arm_lo = link in ("single", "right")   # arm on the -x side
        arm_hi = link in ("single", "left")    # arm on the +x side
        x1 = arm_w if arm_lo else 0
        x2 = 16 - arm_w if arm_hi else 16
        f = "fabric_" + c
        b = legs(1, 3, 15, 15, 1)
        b += [B(0, 1, 2, 16, 5, 16, f), B(x1, 5, 3, x2, 7, 13, f), B(0, 5, 13, 16, 14, 16, f)]
        if arm_lo:
            b.append(B(0, 5, 2, arm_w, 10, 16, f))
        if arm_hi:
            b.append(B(16 - arm_w, 5, 2, 16, 10, 16, f))
        return b
    return draw


for c, (en, nl, wool, _, nl_het) in COLORS.items():
    piece("sofa_" + c, f"{en} Sofa", f"{nl} bank", "living", sofa(c), seat=0.36, links=True, sound="wool",
          variants=[{"link": l} for l in ("single", "left", "middle", "right")], shape_state={"link": "single"},
          recipe=R(["W  ", "WWW", "S S"], {"W": wool, "S": "stick"}, 2))
    piece("armchair_" + c, f"{en} Armchair", f"{nl} fauteuil", "living", sofa(c, 3), seat=0.36, sound="wool",
          recipe=R(["W W", "WWW", "S S"], {"W": wool, "S": "stick"}))
    piece("rug_" + c, f"{en} Rug", f"{nl_het} vloerkleed", "living", lambda s, c=c: [B(0, 0, 0, 16, 1, 16, "rug_" + c)], sound="wool",
          recipe=R(["WW"], {"W": wool.replace("_wool", "_carpet")}, 1))

for w, en, nl, slab in (("oak", "Oak", "Eiken", "birch_slab"), ("white", "White", "Witte", "quartz_slab")):
    top = "oak_plain" if w == "oak" else "white"
    piece(f"coffee_table_{w}", f"{en} Coffee Table", f"{nl} salontafel", "living",
          lambda s, top=top: legs(1, 3, 15, 13, 6) + [B(1, 6, 3, 15, 8, 13, top), B(2, 2, 4, 14, 3, 12, top)],
          recipe=R(["SSS", "N N"], {"S": slab, "N": "iron_nugget"}))
piece("side_table", "Side Table", "Bijzettafel", "living",
      lambda s: [B(5, 0, 5, 11, 1, 11, "black"), B(7.5, 1, 7.5, 8.5, 9, 8.5, "black"), B(3, 9, 3, 13, 11, 13, "oak_plain")],
      recipe=R(["S", "N", "N"], {"S": "birch_slab", "N": "iron_nugget"}))

TV_SCREENS = ["screen_off", "tv_nature", "tv_news", "tv_sports"]
piece("tv", "Television", "Televisie", "living",
      lambda s: [B(5, 0, 6, 11, 1, 11, "graphite"), B(7, 1, 8, 9, 3, 9, "graphite"), B(0, 3, 8, 16, 14, 9, "black"),
                 B(0.5, 3.5, 7.8, 15.5, 13.5, 8, None, {"north": TV_SCREENS[s.get("mode", 0)]}, shape=False)],
      modes=4, light=7, sound="metal", variants=[{"mode": m} for m in range(4)],
      recipe=R(["GGG", "GRG", " I "], {"G": "black_stained_glass_pane", "R": "redstone", "I": "iron_ingot"}))
piece("tv_stand", "TV Stand", "Tv-meubel", "living",
      lambda s: [B(0, 1, 2, 16, 8, 16, "oak_plain", {"north": "graphite_drawers"}), B(1, 0, 3, 15, 1, 15, "black")],
      slots=9, recipe=R(["SSS", "PCP"], {"S": "birch_slab", "P": "birch_planks", "C": "chest"}))
piece("bookshelf", "Modern Bookshelf", "Moderne boekenkast", "living",
      lambda s: [B(0, 0, 4, 16, 16, 16, "oak_plain", {"north": "books"})], slots=18,
      recipe=R(["PPP", "BCB", "PPP"], {"P": "birch_planks", "B": "book", "C": "chest"}))


def lamp_tex(s):
    return "lamp_on" if s.get("mode", 0) else "lamp_off"


LAMP = dict(modes=2, light=15, redstone=True, sound="glass", variants=[{"mode": 0}, {"mode": 1}])
piece("floor_lamp", "Floor Lamp", "Staande lamp", "living",
      lambda s: [B(5, 0, 5, 11, 1, 11, "black"), B(7.5, 1, 7.5, 8.5, 12, 8.5, "black"), B(4, 12, 4, 12, 16, 12, lamp_tex(s))],
      recipe=R(["W", "T", "N"], {"W": "white_wool", "T": "torch", "N": "iron_ingot"}), **LAMP)
piece("ceiling_lamp", "Pendant Lamp", "Hanglamp", "living",
      lambda s: [B(6, 15, 6, 10, 16, 10, "black"), B(7.5, 10, 7.5, 8.5, 15, 8.5, "black"), B(4, 6, 4, 12, 10, 12, lamp_tex(s))],
      recipe=R(["C", "T", "W"], {"C": "iron_chain", "T": "torch", "W": "white_wool"}), **LAMP)
piece("table_lamp", "Table Lamp", "Tafellamp", "living",
      lambda s: [B(6, 0, 6, 10, 1, 10, "black"), B(7.5, 1, 7.5, 8.5, 6, 8.5, "black"), B(5, 6, 5, 11, 10, 11, lamp_tex(s))],
      recipe=R(["W", "T", "S"], {"W": "white_wool", "T": "torch", "S": "stone_slab"}), **dict(LAMP, light=12))
piece("wall_light", "Wall Light", "Wandlamp", "living",
      lambda s: [B(6, 6, 15, 10, 12, 16, "black"), B(6, 8, 11, 10, 11, 15, lamp_tex(s))],
      recipe=R(["NT"], {"N": "iron_nugget", "T": "torch"}), **dict(LAMP, light=13))
piece("plant_monstera", "Potted Monstera", "Monstera in pot", "living",
      lambda s: [B(5, 0, 5, 11, 6, 11, "white"), B(5.5, 6, 5.5, 10.5, 6.2, 10.5, "soil", shape=False),
                 B(7.5, 6, 7.5, 8.5, 10, 8.5, "leaves", shape=False), B(3, 9, 4, 9, 14, 10, "leaves"), B(8, 10, 6, 13, 15, 12, "leaves"),
                 B(5, 12, 8, 10, 16, 13, "leaves")], sound="grass",
      recipe=R(["L", "P"], {"L": "oak_leaves", "P": "flower_pot"}))
piece("plant_snake", "Potted Snake Plant", "Vrouwentong in pot", "living",
      lambda s: [B(5, 0, 5, 11, 6, 11, "graphite"), B(5.5, 6, 5.5, 10.5, 6.2, 10.5, "soil", shape=False),
                 B(6, 6, 7, 7, 15, 8, "leaves"), B(8, 6, 6, 9, 13, 7, "leaves"), B(9, 6, 9, 10, 14, 10, "leaves"),
                 B(7, 6, 9, 8, 12, 10, "leaves")], sound="grass",
      recipe=R(["L", "P"], {"L": "sugar_cane", "P": "flower_pot"}))

# ---- kitchen

for f, en, nl in (("white", "White", "Wit"), ("graphite", "Graphite", "Grafiet"), ("oak", "Oak", "Eiken")):
    body = "oak_plain" if f == "oak" else f
    piece(f"kitchen_cabinet_{f}", f"{en} Kitchen Cabinet", f"{nl} keukenkastje", "kitchen",
          lambda s, body=body, f=f: [B(0, 1, 1, 16, 14, 16, body, {"north": f + "_drawers"}), B(1, 0, 2, 15, 1, 16, "black"),
                                     B(0, 14, 0, 16, 16, 16, "marble")], slots=9, sound="wood",
          recipe=R(["MMM", "PCP"], {"M": "quartz_slab" if f != "graphite" else "smooth_stone_slab",
                                    "P": {"white": "birch_planks", "graphite": "dark_oak_planks", "oak": "oak_planks"}[f], "C": "chest"}))
    piece(f"kitchen_wall_cabinet_{f}", f"{en} Wall Cabinet", f"{nl} bovenkastje", "kitchen",
          lambda s, body=body, f=f: [B(0, 4, 8, 16, 16, 16, body, {"north": f + "_doors"})], slots=9,
          recipe=R(["PCP"], {"P": {"white": "birch_planks", "graphite": "dark_oak_planks", "oak": "oak_planks"}[f], "C": "chest"}))
piece("fridge", "Fridge", "Koelkast", "kitchen",
      lambda s: [B(1, 0, 1, 15, 20, 16, "white", {"north": "fridge_front"}), B(1, 20, 1, 15, 31, 16, "white", {"north": "fridge_front"}),
                 B(12.5, 4, 0.5, 13.5, 16, 1, "chrome", shape=False), B(12.5, 23, 0.5, 13.5, 29, 1, "chrome", shape=False)],
      kind="tall", slots=27, sound="metal", recipe=R(["III", "ICI", "IRI"], {"I": "iron_ingot", "C": "chest", "R": "redstone"}))
piece("stove", "Stove", "Fornuis", "kitchen",
      lambda s: [B(0, 0, 1, 16, 14, 16, "steel", {"north": "oven_on" if s.get("lit") else "oven_off"}),
                 B(0, 14, 0, 16, 15, 16, "steel", {"up": "stove_top_on" if s.get("lit") else "stove_top_off"})],
      kind="appliance", sound="metal", variants=[{"lit": False}, {"lit": True}],
      recipe=R(["III", "IFI", "IRI"], {"I": "iron_ingot", "F": "smoker", "R": "redstone"}))
piece("microwave", "Microwave", "Magnetron", "kitchen",
      lambda s: [B(2, 0, 4, 14, 8, 14, "white", {"north": "microwave_on" if s.get("lit") else "microwave_off"})],
      kind="appliance", sound="metal", variants=[{"lit": False}, {"lit": True}],
      recipe=R(["III", "GFR"], {"I": "iron_ingot", "G": "glass_pane", "F": "smoker", "R": "redstone"}))
piece("kitchen_sink", "Kitchen Sink", "Gootsteen", "kitchen",
      lambda s: [B(0, 1, 1, 16, 14, 16, "white", {"north": "white_doors"}), B(1, 0, 2, 15, 1, 16, "black"),
                 B(0, 14, 0, 16, 16, 3, "marble"), B(0, 14, 12, 16, 16, 16, "marble"), B(0, 14, 3, 3, 16, 12, "marble"),
                 B(13, 14, 3, 16, 16, 12, "marble"), B(3, 11, 3, 13, 12, 12, "steel", shape=False),
                 B(7.5, 16, 13, 8.5, 21, 14, "chrome", shape=False), B(7.5, 20, 9, 8.5, 21, 13, "chrome", shape=False)],
      modes=2, effect="TAP", sound="stone", recipe=R(["I I", "MCM"], {"I": "iron_ingot", "M": "quartz_slab", "C": "cauldron"}))
piece("range_hood", "Range Hood", "Afzuigkap", "kitchen",
      lambda s: [B(5, 10, 10, 11, 16, 16, "steel"), B(2, 7, 6, 14, 10, 16, "steel", {"down": lamp_tex(s)})],
      modes=2, light=12, sound="metal", variants=[{"mode": 0}, {"mode": 1}],
      recipe=R(["I", "T", "I"], {"I": "iron_ingot", "T": "torch"}))
for w, en, nl, top, slab, leg in (("oak", "Oak", "Eiken", "oak_plain", "birch_slab", "oak_plain"),
                                  ("white", "White", "Witte", "white", "quartz_slab", "black")):
    piece(f"dining_table_{w}", f"{en} Dining Table", f"{nl} eettafel", "kitchen",
          lambda s, top=top, leg=leg: legs(1, 1, 15, 15, 14, leg, 2) + [B(0, 14, 0, 16, 16, 16, top)],
          recipe=R(["SSS", "P P", "P P"], {"S": slab, "P": "birch_planks" if w == "oak" else "quartz_block"}))
    piece(f"dining_chair_{w}", f"{en} Dining Chair", f"{nl} eetkamerstoel", "kitchen",
          lambda s, top=top, leg=leg: legs(3, 3, 13, 13, 7, leg) + [B(3, 7, 3, 13, 9, 13, top), B(3, 9, 12, 13, 19, 13, top)],
          seat=0.5, recipe=R(["P  ", "PPP", "S S"], {"P": "birch_planks" if w == "oak" else "quartz_block", "S": "stick"}, 2))
piece("bar_stool", "Bar Stool", "Barkruk", "kitchen",
      lambda s: [B(5, 0, 5, 11, 1, 11, "black"), B(7.5, 1, 7.5, 8.5, 12, 8.5, "chrome"), B(5, 5, 5, 11, 6, 11, "chrome", shape=False),
                 B(4, 12, 4, 12, 14, 12, "fabric_charcoal")],
      seat=0.81, recipe=R(["W", "I", "I"], {"W": "gray_wool", "I": "iron_ingot"}))

# ---- bedroom

BEDS = {"white": "white", "light_gray": "light_gray", "blue": "blue", "green": "green"}


def bed(c):
    def draw(s):
        f = "fabric_" + c
        if s.get("part") == "head":
            return [B(0, 0, 0, 16, 4, 16, "oak_plain"), B(0, 0, 0, 16, 20, 2, "oak_plain"), B(1, 4, 2, 15, 8, 16, "white"),
                    B(2, 8, 2.5, 14, 10, 7, "pillow"), B(0.5, 4, 8, 15.5, 9, 16, f)]
        return [B(0, 0, 0, 16, 4, 16, "oak_plain"), B(1, 4, 0, 15, 8, 15, "white"), B(0.5, 4, 0, 15.5, 9, 15.5, f)]
    return draw


for c in BEDS:
    en, _, wool, _, nl = COLORS[c]
    piece("bed_" + c, f"{en} Modern Bed", f"{nl} modern bed", "bedroom", bed(c), kind="bed", color=c, sound="wool",
          variants=[{"part": "head"}, {"part": "foot"}], recipe=R(["WWW", "PPP"], {"W": wool, "P": "birch_planks"}),
          shape_state={"part": "foot"})
piece("nightstand", "Nightstand", "Nachtkastje", "bedroom",
      lambda s: [B(2, 1, 3, 14, 10, 15, "oak_plain", {"north": "oak_drawers"}), B(3, 0, 4, 13, 1, 14, "black")], slots=9,
      recipe=R(["SSS", "PCP"], {"S": "birch_slab", "P": "birch_planks", "C": "barrel"}))
piece("wardrobe", "Wardrobe", "Kledingkast", "bedroom",
      lambda s: [B(0, 0, 2, 16, 31, 16, "oak_plain", {"north": "oak_doors"})], kind="tall", slots=27,
      recipe=R(["PPP", "PCP", "PPP"], {"P": "birch_planks", "C": "chest"}))

# ---- bathroom

piece("shower", "Shower", "Douche", "bathroom",
      lambda s: [B(0, 0, 0, 16, 1, 16, "tiles"), B(0, 1, 15, 16, 32, 16, "tiles"), B(0, 1, 0, 1, 30, 15, "glass"),
                 B(15, 1, 0, 16, 30, 15, "glass"), B(7.5, 20, 14, 8.5, 30, 15, "chrome", shape=False),
                 B(6, 29, 9, 10, 30, 14, "chrome", shape=False)],
      kind="tall", modes=2, effect="SHOWER", sound="glass",
      recipe=R(["IGI", "G G", "TBT"], {"I": "iron_ingot", "G": "glass_pane", "T": "white_terracotta", "B": "water_bucket"}))
piece("toilet", "Toilet", "Wc", "bathroom",
      lambda s: [B(4, 0, 2, 12, 7, 12, "white"), B(4, 7, 2, 12, 8, 12, "white"), B(4, 8, 12, 12, 15, 16, "white"),
                 B(4, 0, 12, 12, 8, 16, "white"), B(7, 15, 13.5, 9, 15.5, 14.5, "chrome", shape=False)],
      seat=0.44, effect="FLUSH", sound="stone",
      recipe=R(["Q  ", "QQQ", " Q "], {"Q": "quartz_block"}))
piece("bathroom_sink", "Bathroom Sink", "Wastafel", "bathroom",
      lambda s: [B(1, 1, 2, 15, 12, 16, "oak_plain", {"north": "oak_drawers"}), B(0, 12, 0, 16, 14, 16, "white"),
                 B(4, 14, 3, 12, 17, 11, "white"), B(7.5, 14, 12, 8.5, 20, 13, "chrome", shape=False),
                 B(7.5, 19, 8, 8.5, 20, 12, "chrome", shape=False)],
      modes=2, effect="TAP", sound="stone", recipe=R(["I Q", "PCP"], {"I": "iron_ingot", "Q": "quartz_slab", "P": "birch_planks", "C": "cauldron"}))
piece("mirror", "Mirror", "Spiegel", "bathroom",
      lambda s: [B(2, 2, 15, 14, 14, 16, "black"), B(3, 3, 14.9, 13, 13, 15, None, {"north": "mirror"}, shape=False)],
      sound="glass", recipe=R(["NGN"], {"N": "iron_nugget", "G": "glass_pane"}))


def bathtub(s):
    link = s.get("link", "single")
    lo, hi = link in ("single", "right"), link in ("single", "left")  # an end wall on the -x / +x side
    b = [B(0, 0, 1, 16, 2, 15, "white"), B(0, 2, 1, 16, 9, 3, "white"), B(0, 2, 13, 16, 9, 15, "white")]
    if lo:
        b += [B(0, 2, 3, 2, 9, 13, "white"), B(0.5, 9, 7.5, 1.5, 12, 8.5, "chrome", shape=False),
              B(1.5, 11, 7.5, 4, 12, 8.5, "chrome", shape=False)]
    if hi:
        b.append(B(14, 2, 3, 16, 9, 13, "white"))
    if s.get("mode"):
        b.append(B(2 if lo else 0, 2, 3, 14 if hi else 16, 7, 13, "water", shape=False))
    return b


piece("bathtub", "Bathtub", "Ligbad", "bathroom", bathtub, seat=0.1, modes=2, links=True, sound="stone",
      variants=[{"link": l, "mode": m} for l in ("single", "left", "middle", "right") for m in (0, 1)],
      shape_state={"link": "single", "mode": 0}, recipe=R(["Q Q", "QQQ"], {"Q": "quartz_block"}, 2))
piece("washing_machine", "Washing Machine", "Wasmachine", "bathroom",
      lambda s: [B(0, 0, 1, 16, 16, 16, "white", {"north": "washer_on" if s.get("mode") else "washer_off"})],
      slots=9, modes=2, sound="metal", variants=[{"mode": 0}, {"mode": 1}],
      recipe=R(["III", "IGI", "IRI"], {"I": "iron_ingot", "G": "glass_pane", "R": "redstone"}))
piece("towel_rail", "Towel Rail", "Handdoekenrek", "bathroom",
      lambda s: [B(2, 10, 14, 3, 12, 16, "chrome"), B(13, 10, 14, 14, 12, 16, "chrome"), B(2, 11, 14, 14, 12, 15, "chrome"),
                 B(4, 4, 13.5, 12, 12.5, 15.5, "fabric_white")],
      sound="metal", recipe=R(["NWN"], {"N": "iron_nugget", "W": "white_wool"}))
piece("bath_mat", "Bath Mat", "Badmat", "bathroom", lambda s: [B(1, 0, 3, 15, 1, 13, "rug_light_gray")], sound="wool",
      recipe=R(["WWW"], {"W": "light_gray_carpet"}))
piece("mirror_cabinet", "Mirror Cabinet", "Spiegelkast", "bathroom",
      lambda s: [B(1, 3, 11, 15, 15, 16, "white", {"north": "mirror"})], slots=9, sound="glass",
      recipe=R(["QGQ", "QCQ"], {"Q": "quartz_slab", "G": "glass_pane", "C": "chest"}))

# ---- garden

piece("garden_chair", "Garden Chair", "Tuinstoel", "garden",
      lambda s: legs(2, 2, 14, 14, 5, "walnut") + [B(2, 5, 2, 14, 7, 14, "walnut"), B(3, 7, 3, 13, 9, 12, "fabric_white"),
                                                   B(2, 7, 12, 14, 17, 14, "walnut"), B(2, 7, 2, 3, 11, 12, "walnut"),
                                                   B(13, 7, 2, 14, 11, 12, "walnut")],
      seat=0.5, recipe=R(["W  ", "SSS", "T T"], {"W": "white_wool", "S": "dark_oak_slab", "T": "stick"}, 2))
piece("garden_table", "Garden Table", "Tuintafel", "garden",
      lambda s: legs(1, 1, 15, 15, 13, "walnut", 2) + [B(0, 13, 0, 16, 15, 16, "walnut")],
      recipe=R(["SSS", "T T"], {"S": "dark_oak_slab", "T": "stick"}))
piece("parasol", "Parasol", "Parasol", "garden",
      lambda s: [B(5, 0, 5, 11, 2, 11, "graphite"), B(7.5, 2, 7.5, 8.5, 31, 8.5, "chrome")] + (
          [B(6.5, 14, 6.5, 9.5, 30, 9.5, "fabric_white", shape=False)] if s.get("mode") else
          [B(-8, 28, -8, 24, 29, 24, "fabric_white", shape=False), B(-3, 29, -3, 19, 30, 19, "fabric_white", shape=False),
           B(3, 30, 3, 13, 31, 13, "fabric_white", shape=False)]),
      kind="tall", modes=2, sound="wool", variants=[{"mode": 0}, {"mode": 1}], shape_state={"mode": 0},
      recipe=R(["WWW", " S ", " S "], {"W": "white_wool", "S": "stick"}))
piece("barbecue", "Barbecue", "Barbecue", "garden",
      lambda s: legs(3, 3, 13, 13, 8, "black") + [B(2, 8, 2, 14, 12, 14, "black", {"up": "grill_on" if s.get("lit") else "grill_off"}),
                                                  B(14, 11, 4, 16, 12, 12, "walnut")],
      kind="appliance", sound="metal", variants=[{"lit": False}, {"lit": True}],
      recipe=R(["III", "ICI", "N N"], {"I": "iron_ingot", "C": "charcoal", "N": "iron_nugget"}))
piece("planter", "Planter with Hedge", "Plantenbak met haag", "garden",
      lambda s: [B(0, 0, 3, 16, 7, 13, "graphite"), B(1, 7, 4, 15, 15, 12, "leaves")], sound="stone",
      recipe=R(["LLL", "SSS"], {"L": "oak_leaves", "S": "smooth_stone_slab"}, 2))
piece("garden_lamp", "Garden Lamp", "Tuinlamp", "garden",
      lambda s: [B(6, 0, 6, 10, 10, 10, "graphite"), B(6.5, 10, 6.5, 9.5, 14, 9.5, lamp_tex(s)), B(6, 14, 6, 10, 15, 10, "graphite")],
      recipe=R(["G", "T", "I"], {"G": "glass_pane", "T": "torch", "I": "iron_ingot"}), **dict(LAMP, light=13))

# ---- study / garage

for w, en, nl, top, slab in (("oak", "Oak", "Eiken", "oak_plain", "birch_slab"), ("white", "White", "Wit", "white", "quartz_slab")):
    piece(f"desk_{w}", f"{en} Desk", f"{nl} bureau", "study",
          lambda s, top=top, w=w: [B(0, 12, 1, 16, 14, 16, top), B(10, 0, 2, 16, 12, 16, top, {"north": ("oak" if w == "oak" else "white") + "_drawers"}),
                                   B(1, 0, 2, 2, 12, 3, "black"), B(1, 0, 14, 2, 12, 15, "black")],
          slots=9, recipe=R(["SSS", "P C"], {"S": slab, "P": "stick", "C": "chest"}))
piece("office_chair", "Office Chair", "Bureaustoel", "study",
      lambda s: [B(3, 0, 7, 13, 1, 9, "black"), B(7, 0, 3, 9, 1, 13, "black"), B(7.5, 1, 7.5, 8.5, 6, 8.5, "chrome"),
                 B(3, 6, 3, 13, 8, 13, "fabric_charcoal"), B(3, 8, 12, 13, 18, 13.5, "fabric_charcoal"),
                 B(2, 8, 5, 3, 11, 11, "black"), B(13, 8, 5, 14, 11, 11, "black")],
      seat=0.5, sound="wool", recipe=R(["W  ", "WWW", "NIN"], {"W": "gray_wool", "N": "iron_nugget", "I": "iron_ingot"}))
piece("computer", "Computer", "Computer", "study",
      lambda s: [B(6, 0, 8, 10, 1, 12, "graphite"), B(7.5, 1, 10, 8.5, 4, 11, "graphite"), B(2, 4, 9, 14, 12, 10, "black"),
                 B(2.5, 4.5, 8.8, 13.5, 11.5, 9, None, {"north": "desktop" if s.get("mode") else "screen_off"}, shape=False),
                 B(3, 0, 2, 13, 0.5, 7, "black", {"up": "keyboard"})],
      modes=2, light=5, sound="metal", variants=[{"mode": 0}, {"mode": 1}],
      recipe=R(["GGG", "GRG", "III"], {"G": "glass_pane", "R": "redstone_block", "I": "iron_ingot"}))
piece("laptop", "Laptop", "Laptop", "study",
      lambda s: [B(3, 0, 4, 13, 1, 13, "steel", {"up": "keyboard"}), B(3, 1, 12, 13, 8, 13, "steel"),
                 B(3.5, 1.5, 11.8, 12.5, 7.5, 12, None, {"north": "desktop" if s.get("mode") else "screen_off"}, shape=False)],
      modes=2, light=4, sound="metal", variants=[{"mode": 0}, {"mode": 1}],
      recipe=R(["G", "R", "I"], {"G": "glass_pane", "R": "redstone", "I": "iron_ingot"}))
piece("doorbell", "Doorbell", "Deurbel", "study",
      lambda s: [B(6, 6, 15, 10, 12, 16, "graphite", {"north": "button_on" if s.get("mode") else "button_off"})],
      effect="BELL", sound="metal", variants=[{"mode": 0}, {"mode": 1}],
      recipe=R(["B", "N"], {"B": "stone_button", "N": "note_block"}))
piece("garage_door", "Garage Door", "Garagedeur", "study",
      lambda s: [B(0, 15, 7, 16, 16, 9, "ribbed")] if s.get("mode") else [B(0, 0, 7, 16, 16, 9, "ribbed")],
      kind="garage", modes=2, sound="metal", variants=[{"mode": 0}, {"mode": 1}], shape_state={"mode": 0},
      recipe=R(["TT", "TT"], {"T": "iron_trapdoor"}, 4))

# ------------------------------------------------------------------ writing


def wipe(path):
    if os.path.isdir(path):
        shutil.rmtree(path)
    os.makedirs(path)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)


def suffix(state):
    return "".join(f"_{k}_{str(v).lower()}" for k, v in state.items())


ROT = {"north": 0, "east": 90, "south": 180, "west": 270}


def main():
    for sub in ("blockstates", "models/block", "models/item", "items", "textures/block"):
        wipe(os.path.join(A, sub))
    for sub in ("loot_table/blocks", "recipe", "advancement/recipes"):
        wipe(os.path.join(D, sub))
    for name, (im, meta) in TEX.items():
        im.save(os.path.join(A, "textures/block", name + ".png"))
        if meta:
            dump(os.path.join(A, "textures/block", name + ".png.mcmeta"), meta)
    en, nl = {"itemGroup.modernliving": "Modern Living"}, {"itemGroup.modernliving": "Modern Living"}
    java = []
    for p in ALL:
        id = p["id"]
        # models: one per look; tall/bed get an empty top/other half where needed
        models = {}
        for st in p["variants"]:
            name = id + suffix(st)
            dump(os.path.join(A, "models/block", name + ".json"), model_json(p["draw"](st)))
            models[json.dumps(st, sort_keys=True)] = name
        if p["kind"] == "tall":
            dump(os.path.join(A, "models/block", id + "_upper.json"),
                 {"textures": {"particle": model_json(p["draw"](p["variants"][0]))["textures"]["particle"]}})
        # blockstate
        variants = {}
        looks = [(st, st) for st in p["variants"]]  # (state, the look it uses)
        if "mode" in p["variants"][0]:  # MODE runs 0..3 for every piece; the unused values look like "off"
            looks += [(dict(st, mode=m), st) for st in p["variants"] if st["mode"] == 0 for m in range(1 + max(v["mode"] for v in p["variants"]), 4)]
        for facing, y in ROT.items():
            for st, look in looks:
                keys = [f"facing={facing}"] + [f"{k}={str(v).lower()}" for k, v in st.items()]
                halves = [("half=lower", None), ("half=upper", id + "_upper")] if p["kind"] == "tall" else [(None, None)]
                for half, override in halves:
                    k = ",".join(keys + ([half] if half else []))
                    m = {"model": f"{NS}:block/{override or models[json.dumps(look, sort_keys=True)]}"}
                    if y and not override:
                        m["y"] = y
                    variants[k] = m
        dump(os.path.join(A, "blockstates", id + ".json"), {"variants": variants})
        # item: the first look (beds: the foot and head together is too big, the foot reads well)
        first = p["variants"][0] if p["kind"] != "bed" else {"part": "foot"}
        item_model = f"{NS}:block/{id}{suffix(first)}"
        if p["kind"] == "tall":  # two blocks high: shrink it in hands and slots
            dump(os.path.join(A, "models/item", id + ".json"), {"parent": item_model, "display": {
                "gui": {"rotation": [30, 225, 0], "translation": [0, -2.5, 0], "scale": [0.4, 0.4, 0.4]},
                "ground": {"translation": [0, 3, 0], "scale": [0.2, 0.2, 0.2]},
                "fixed": {"scale": [0.35, 0.35, 0.35]},
                "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.25, 0.25, 0.25]},
                "firstperson_righthand": {"rotation": [0, 45, 0], "scale": [0.3, 0.3, 0.3]},
                "firstperson_lefthand": {"rotation": [0, 225, 0], "scale": [0.3, 0.3, 0.3]}}})
            item_model = f"{NS}:item/{id}"
        dump(os.path.join(A, "items", id + ".json"), {"model": {"type": "minecraft:model", "model": item_model}})
        # loot: tall drops from the lower half, beds from the head (like vanilla)
        cond = {"tall": ("half", "lower"), "bed": ("part", "head")}.get(p["kind"])
        entry = {"type": "minecraft:item", "name": f"{NS}:{id}"}
        pool = {"rolls": 1, "entries": [entry], "conditions": [{"condition": "minecraft:survives_explosion"}]}
        if cond:
            pool["conditions"].append({"condition": "minecraft:block_state_property", "block": f"{NS}:{id}",
                                       "properties": {cond[0]: cond[1]}})
        dump(os.path.join(D, "loot_table/blocks", id + ".json"),
             {"type": "minecraft:block", "pools": [pool], "random_sequence": f"{NS}:blocks/{id}"})
        # recipe + the advancement that unlocks it
        r = p["recipe"]
        dump(os.path.join(D, "recipe", id + ".json"),
             {"type": "minecraft:crafting_shaped", "category": "building", "pattern": r["pattern"],
              "key": {k: "minecraft:" + v for k, v in r["key"].items()}, "result": {"id": f"{NS}:{id}", "count": r["count"]}})
        unlock = sorted(set(r["key"].values()))[:3]
        crit = {f"has_{i}": {"trigger": "minecraft:inventory_changed", "conditions": {"items": [{"items": "minecraft:" + i}]}} for i in unlock}
        crit["has_the_recipe"] = {"trigger": "minecraft:recipe_unlocked", "conditions": {"recipes": f"{NS}:{id}"}}
        dump(os.path.join(D, "advancement/recipes", id + ".json"),
             {"parent": "minecraft:recipes/root", "criteria": crit, "requirements": [list(crit)],
              "rewards": {"recipes": [f"{NS}:{id}"]}})
        en[f"block.{NS}.{id}"] = p["en"]
        nl[f"block.{NS}.{id}"] = p["nl"]
        # Java
        st = dict(first, **p["shape_state"])
        boxes = [b for b in p["draw"](st) if b["shape"]]
        arr = ", ".join("{" + ", ".join(f"{v:g}" for v in b["from"] + b["to"]) + "}" for b in boxes)
        java.append(f'        new Entry("{id}", "{p["kind"]}", "{p["sound"]}", "{p["room"]}", {json.dumps(p["color"])}, '
                    f'new FurnitureBlock.Spec("{id}", new double[][]{{{arr}}}, {p["seat"]}, {p["slots"]}, {p["modes"]}, '
                    f'{p["light"]}, {str(p["redstone"]).lower()}, {str(p["links"]).lower()}, FurnitureBlock.Effect.{p["effect"]}))')
    MC = os.path.join(RES, "data", "minecraft", "tags", "block")
    tool = {"wood": "axe", "wool": "axe", "metal": "pickaxe", "stone": "pickaxe", "glass": "pickaxe"}
    for t in ("axe", "pickaxe"):
        dump(os.path.join(MC, "mineable", t + ".json"),
             {"replace": False, "values": [f"{NS}:{p['id']}" for p in ALL if tool.get(p["sound"]) == t and p["kind"] != "bed"]})
    dump(os.path.join(MC, "beds.json"), {"replace": False, "values": [f"{NS}:{p['id']}" for p in ALL if p["kind"] == "bed"]})
    for f, d in (("en_us", en), ("nl_nl", nl)):
        dump(os.path.join(A, "lang", f + ".json"), d)
    src = f"""package nl.modernliving.registry;

import nl.modernliving.block.FurnitureBlock;

import java.util.List;

/** Generated by tools/generate.py: every piece of furniture, its shape and what it does. Do not edit by hand. */
public final class Catalog {{
    /** kind: furniture, tall, appliance, bed, garage; sound: wood, wool, metal, stone, glass, grass; color: bed colour. */
    public record Entry(String id, String kind, String sound, String room, String color, FurnitureBlock.Spec spec) {{}}

    private Catalog() {{}}

    public static final List<Entry> ALL = List.of(
{(","+chr(10)).join(java)});
}}
"""
    with open(os.path.join(ROOT, "java/nl/modernliving/registry/Catalog.java"), "w") as f:
        f.write(src)
    print(f"{len(ALL)} pieces, {len(TEX)} textures")


if __name__ == "__main__":
    main()

"""Shot lists for the four videos of 21-24 Dec (written to <name>.json for rec.py)."""
import json
M = "modernliving"
LIGHTS = ["fill 1 -57 80 3 -57 80 {b}", "setblock 2 -58 82 {b}", "setblock 1 -57 84 {b}", "setblock 3 -57 84 {b}", "setblock 2 -59 79 {b}"]
lights_on = [c.format(b="minecraft:light[level=15]") for c in LIGHTS]
lights_off = [c.format(b="minecraft:air") for c in LIGHTS]


def lamps(m):
    return [f"setblock 4 -60 85 {M}:floor_lamp[facing=north,mode={m}]", f"setblock 1 -58 85 {M}:wall_light[facing=north,mode={m}]",
            f"setblock 3 -58 85 {M}:wall_light[facing=north,mode={m}]", f"setblock 2 -57 83 {M}:ceiling_lamp[facing=north,mode={m}]"]


def tv(m):
    return f"setblock 2 -59 85 {M}:tv[facing=north,mode={m}]"


sofa = lambda x, link: f"setblock {x} -60 81 {M}:sofa_blue[facing=south,link={link}]"
wall, nowall = "fill 0 -60 79 4 -57 79 minecraft:white_concrete", "fill 0 -60 79 4 -57 79 minecraft:air"
day = ["time set noon", nowall] + lights_on + lamps(1) + [tv(1), sofa(3, "right"), sofa(2, "middle"), sofa(1, "left")]
living = [
    {"name": "l1", "dur": 2.35, "pre": day, "cam": [[0, 2.5, -58.3, 79.3, 0, 8], [2.35, 2.5, -58.2, 80.5, 0, 9]]},
    {"name": "l2", "dur": 1.35, "cam": [[0, 2.5, -58.5, 82.5, 0, 2], [1.35, 2.5, -58.55, 83.3, 0, 1]]},
    {"name": "l3", "dur": 2.45, "cam": [[0, 2.5, -58.55, 83.7, 0, 0], [2.45, 2.5, -58.55, 84.1, 0, 0]],
     "events": [[0.55, tv(2)], [1.25, tv(3)], [1.95, tv(1)]]},
    {"name": "l4", "dur": 2.45, "pre": [wall, "fill 1 -60 81 3 -60 81 minecraft:air", "setblock 4 -60 83 minecraft:air"], "cam": [[0, 4.4, -58.2, 84.7, 153, 13], [2.45, 4.3, -58.3, 84.4, 154, 14]],
     "events": [[0.3, sofa(3, "single")], [0.95, sofa(2, "left")], [1.6, sofa(1, "left")]]},
    {"name": "l5", "dur": 2.25, "pre": ["time set midnight", f"setblock 4 -60 83 {M}:armchair_blue[facing=west]"] + lights_off + lamps(0), "cam": [[0, 2.5, -58.3, 80.3, 0, 8], [2.25, 2.5, -58.3, 80.5, 0, 8]],
     "events": [[0.35, lamps(1)[0]], [0.9, lamps(1)[1]], [0.91, lamps(1)[2]], [1.45, lamps(1)[3]]]},
    {"name": "l6", "dur": 2.35, "pre": day, "cam": [[0, 2.5, -58.2, 80.5, 0, 9], [2.35, 2.5, -58.3, 79.3, 0, 8]]},
]
json.dump(living, open("living.json", "w"), indent=1)

C = "cozykitchen"
feast = lambda name, x, n: f"setblock {x} -59 102 {C}:{name}[facing=north,servings={n}]"
full = [feast("pizza", 1, 4), feast("roast_chicken", 2, 4), feast("apple_pie", 3, 4)]
kitchen = [
    {"name": "k1", "dur": 2.15, "pre": full, "cam": [[0, 2.5, -57.8, 99.4, 0, 24], [2.15, 2.5, -57.9, 100.2, 0, 27]]},
    {"name": "k2", "dur": 2.75, "cam": [[0, 3.9, -58.2, 100.35, 0, 36], [2.75, 1.1, -58.2, 100.35, 0, 36]]},
    {"name": "k3", "dur": 2.45, "cam": [[0, 1.5, -58.0, 100.85, 0, 38], [2.45, 1.5, -58.05, 101.0, 0, 39]],
     "events": [[0.5, feast("pizza", 1, 3)], [1.1, feast("pizza", 1, 2)], [1.7, feast("pizza", 1, 1)]]},
    {"name": "k4", "dur": 1.35, "cam": [[0, 3.5, -58.0, 100.85, 0, 38], [1.35, 3.5, -58.05, 101.0, 0, 39]], "events": [[0.65, feast("apple_pie", 3, 3)]]},
    {"name": "k5", "dur": 1.35, "cam": [[0, 1.9, -58.35, 100.75, 0, 52], [1.35, 1.9, -58.42, 100.82, 0, 54]]},
    {"name": "k6", "dur": 1.35, "cam": [[0, 3.1, -58.35, 100.75, 0, 52], [1.35, 3.1, -58.42, 100.82, 0, 54]]},
    {"name": "k7", "dur": 1.65, "pre": full, "cam": [[0, 2.5, -57.9, 100.2, 0, 27], [1.65, 2.5, -57.8, 99.4, 0, 24]]},
]
json.dump(kitchen, open("kitchen.json", "w"), indent=1)

drive = {"@e[tag=car1]": [[0, 2.5, -60, 181, 180, 0], [2.45, 2.5, -60, 159.5, 180, 0]]}
joyride = [
    {"name": "j1", "dur": 3.05, "pre": ["tp @e[tag=car1] -60 -60 200 180 0"], "cam": [[0, 10.5, -58.3, 144.2, 0, 9], [3.05, -9.0, -58.3, 144.2, 0, 9]]},
    {"name": "j2", "dur": 1.35, "cam": [[0, 8.3, -58.7, 145.5, -19, 9], [1.35, 8.3, -58.7, 145.5, 20, 9]]},
    {"name": "j3", "dur": 1.35, "cam": [[0, 2.8, -58.9, 145.6, 0, 9], [1.35, 2.8, -58.95, 146.2, 0, 10]]},
    {"name": "j4", "dur": 1.35, "cam": [[0, 1.4, -59.0, 147.6, 34, 10], [1.35, 1.0, -59.0, 147.9, 30, 11]]},
    {"name": "j5", "dur": 1.75, "cam": [[0, -6.4, -58.6, 145.8, 30, 6], [1.75, -6.9, -58.6, 146.3, 27, 6]]},
    {"name": "j6", "dur": 2.45, "cam": [[0, 4.0, -59.4, 157.6, 4, 4], [1.7, 4.0, -59.4, 157.6, 10, 4], [2.45, 4.0, -59.35, 157.6, 36, 8]], "move": drive},
]
json.dump(joyride, open("joyride.json", "w"), indent=1)

xl = lambda m: [f"setblock 1 -58 125 {M}:wall_light[facing=north,mode={m}]", f"setblock 2 -57 122 {M}:ceiling_lamp[facing=north,mode={m}]",
                f"setblock 0 -57 121 {M}:ceiling_lamp[facing=north,mode={m}]", f"setblock 4 -57 121 {M}:ceiling_lamp[facing=north,mode={m}]"]
fire = lambda lit: f"setblock 2 -60 126 minecraft:campfire[lit={lit}]"
xmas = [
    {"name": "x1", "dur": 2.25, "pre": ["time set midnight", fire("true")] + xl(1), "cam": [[0, 2.5, -57.6, 119.3, 0, 22], [2.25, 2.5, -57.7, 120.1, 0, 24]]},
    {"name": "x2", "dur": 2.05, "cam": [[0, 4.4, -58.0, 120.5, 43, 24], [2.05, 3.9, -58.0, 120.8, 40, 25]]},
    {"name": "x3", "dur": 1.15, "cam": [[0, 1.5, -57.9, 121.0, 0, 44], [1.15, 1.5, -57.95, 121.12, 0, 45]]},
    {"name": "x4", "dur": 1.35, "cam": [[0, 3.5, -57.9, 121.0, 0, 44], [1.35, 3.5, -57.95, 121.12, 0, 45]]},
    {"name": "x5", "dur": 1.15, "cam": [[0, 2.5, -57.75, 121.2, 0, 50], [1.15, 2.5, -57.8, 121.3, 0, 52]]},
    {"name": "x6", "dur": 1.15, "pre": xl(0), "cam": [[0, 2.5, -57.7, 119.9, 0, 20], [1.15, 2.5, -57.7, 120.1, 0, 20]],
     "events": [[0.35, xl(1)[0]], [0.36, xl(1)[1]], [0.37, xl(1)[2]], [0.38, xl(1)[3]]]},
    {"name": "x7", "dur": 1.45, "pre": [fire("false")], "cam": [[0, 2.5, -59.2, 124.2, 0, 6], [1.45, 2.5, -59.25, 124.5, 0, 7]], "events": [[0.35, fire("true")]]},
    {"name": "x8", "dur": 1.55, "cam": [[0, 2.5, -57.7, 120.1, 0, 24], [1.55, 2.5, -57.6, 119.3, 0, 22]]},
]
json.dump(xmas, open("xmas.json", "w"), indent=1)

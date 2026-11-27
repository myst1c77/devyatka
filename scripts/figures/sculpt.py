"""Construct original hand-styled, painted football miniatures from the collection roster."""

import hashlib
import math
import random
from geometry import Mesh, add, sub, mix, mul, unit, cross, dot, rotate_y, rgb, tint
from kits import KITS

SKIN = ["f4cfae", "e9b98f", "d7a077", "bc855f", "a96b48", "965836", "75432d"]
HAIR = {
    "blond": "dac088",
    "sand": "a8845e",
    "ginger": "ac5a36",
    "chestnut": "805940",
    "espresso": "4b3732",
    "ebony": "342c2c",
}
SIZES = {
    "tall": (0.98, 1.035),
    "compact": (1.0, 0.965),
    "slim": (0.93, 0.995),
    "stocky": (1.07, 0.975),
    "strong": (1.04, 1.005),
}
# Left/right knee, ankle, elbow, wrist. A pose changes the entire silhouette from any angle.
POSES = {
    "stride": (
        (-0.20, 0.70, 0.16),
        (-0.25, 0.23, 0.30),
        (0.18, 0.70, -0.07),
        (0.25, 0.39, -0.38),
        (-0.39, 1.45, -0.18),
        (-0.39, 1.36, -0.35),
        (0.41, 1.51, 0.13),
        (0.33, 1.65, 0.35),
    ),
    "dribble": (
        (-0.24, 0.73, 0.21),
        (-0.32, 0.23, 0.24),
        (0.18, 0.73, 0.07),
        (0.36, 0.26, 0.04),
        (-0.40, 1.42, 0.05),
        (-0.53, 1.32, 0.24),
        (0.37, 1.47, -0.04),
        (0.52, 1.43, -0.16),
    ),
    "finish": (
        (-0.15, 0.74, 0.17),
        (-0.23, 0.23, 0.24),
        (0.25, 0.64, -0.13),
        (0.38, 0.51, -0.42),
        (-0.45, 1.49, 0.12),
        (-0.58, 1.50, 0.26),
        (0.44, 1.48, -0.03),
        (0.55, 1.41, -0.20),
    ),
    "turn": (
        (-0.23, 0.74, 0.06),
        (-0.39, 0.23, 0.12),
        (0.13, 0.70, 0.20),
        (0.20, 0.28, 0.30),
        (-0.39, 1.47, -0.12),
        (-0.50, 1.52, -0.18),
        (0.45, 1.48, 0.10),
        (0.55, 1.54, 0.20),
    ),
    "drive": (
        (-0.22, 0.70, 0.18),
        (-0.33, 0.23, 0.15),
        (0.20, 0.75, -0.02),
        (0.28, 0.40, -0.40),
        (-0.39, 1.41, -0.16),
        (-0.37, 1.39, -0.36),
        (0.36, 1.49, 0.16),
        (0.25, 1.62, 0.31),
    ),
    "burst": (
        (-0.27, 0.79, 0.26),
        (-0.31, 0.47, 0.15),
        (0.20, 0.71, -0.15),
        (0.27, 0.23, -0.27),
        (-0.39, 1.48, -0.15),
        (-0.46, 1.52, -0.32),
        (0.35, 1.52, 0.18),
        (0.26, 1.70, 0.35),
    ),
    "strike": (
        (-0.19, 0.67, 0.08),
        (-0.31, 0.23, 0.14),
        (0.25, 0.80, 0.20),
        (0.39, 0.77, 0.58),
        (-0.46, 1.53, 0.00),
        (-0.63, 1.54, 0.12),
        (0.43, 1.51, -0.16),
        (0.57, 1.49, -0.25),
    ),
    "leap": (
        (-0.26, 0.78, 0.16),
        (-0.39, 0.23, 0.16),
        (0.21, 0.83, 0.19),
        (0.33, 0.52, -0.09),
        (-0.43, 1.69, 0.02),
        (-0.40, 1.85, 0.20),
        (0.46, 1.65, 0.01),
        (0.54, 1.79, 0.16),
    ),
    "carry": (
        (-0.18, 0.72, 0.10),
        (-0.23, 0.23, 0.16),
        (0.16, 0.68, -0.08),
        (0.26, 0.26, -0.24),
        (-0.36, 1.45, 0.04),
        (-0.42, 1.28, 0.14),
        (0.38, 1.48, -0.08),
        (0.44, 1.45, -0.22),
    ),
    "glide": (
        (-0.19, 0.71, -0.08),
        (-0.26, 0.24, -0.28),
        (0.21, 0.77, 0.20),
        (0.38, 0.36, 0.27),
        (-0.43, 1.53, 0.19),
        (-0.54, 1.64, 0.33),
        (0.40, 1.44, -0.08),
        (0.55, 1.41, -0.30),
    ),
    "balance": (
        (-0.21, 0.71, -0.02),
        (-0.28, 0.23, 0.00),
        (0.18, 0.85, 0.24),
        (0.40, 0.57, 0.34),
        (-0.48, 1.59, 0.01),
        (-0.68, 1.59, 0.07),
        (0.46, 1.60, -0.03),
        (0.66, 1.63, -0.08),
    ),
    "pass": (
        (-0.22, 0.70, 0.12),
        (-0.31, 0.23, 0.19),
        (0.17, 0.70, 0.00),
        (0.35, 0.28, 0.18),
        (-0.46, 1.49, 0.08),
        (-0.58, 1.44, 0.18),
        (0.42, 1.48, 0.00),
        (0.53, 1.42, -0.16),
    ),
    "trick": (
        (-0.21, 0.70, 0.07),
        (-0.31, 0.23, 0.15),
        (0.24, 0.85, 0.19),
        (0.35, 0.49, 0.22),
        (-0.47, 1.54, 0.05),
        (-0.63, 1.51, 0.20),
        (0.43, 1.49, -0.05),
        (0.55, 1.56, -0.12),
    ),
    "celebrate": (
        (-0.21, 0.70, 0.01),
        (-0.39, 0.23, 0.04),
        (0.21, 0.70, -0.04),
        (0.43, 0.23, -0.02),
        (-0.42, 1.44, -0.04),
        (-0.53, 1.20, -0.03),
        (0.42, 1.44, -0.04),
        (0.53, 1.20, -0.03),
    ),
    "salute": (
        (-0.19, 0.71, 0.06),
        (-0.28, 0.23, 0.12),
        (0.18, 0.70, -0.07),
        (0.25, 0.28, -0.24),
        (-0.38, 1.50, -0.05),
        (-0.43, 1.34, 0.09),
        (0.46, 1.88, 0.00),
        (0.51, 2.12, 0.06),
    ),
    "captain": (
        (-0.21, 0.70, -0.03),
        (-0.29, 0.23, 0.03),
        (0.20, 0.70, 0.05),
        (0.28, 0.23, 0.12),
        (-0.40, 1.46, 0.01),
        (-0.24, 1.31, 0.09),
        (0.40, 1.46, 0.01),
        (0.24, 1.31, 0.09),
    ),
}


def foot(m, ankle, sign, solecolor):
    x, y, z = ankle
    shoe = [
        (y - 0.129, 0.062, 0.152, x, z + 0.045),
        (y - 0.119, 0.084, 0.164, x, z + 0.058),
        (y - 0.094, 0.089, 0.169, x, z + 0.06),
        (y - 0.068, 0.085, 0.154, x, z + 0.055),
        (y - 0.044, 0.073, 0.127, x, z + 0.044),
        (y - 0.015, 0.063, 0.093, x, z + 0.013),
        (y + 0.020, 0.061, 0.067, x, z - 0.002),
    ]
    m.rings(shoe, lambda r, i, a: solecolor if r < 2 else "313338", 18)
    for i in range(3):
        m.stroke(
            [
                (x - 0.033, y - 0.025 - i * 0.009, z + 0.061 + i * 0.020),
                (x + 0.031, y - 0.025 - i * 0.009, z + 0.056 + i * 0.020),
            ],
            0.0045,
            "c3bca6",
        )
    for side in [-1, 1]:
        m.stroke(
            [
                (x + side * 0.078, y - 0.090, z + 0.143),
                (x + side * 0.084, y - 0.075, z + 0.088),
                (x + side * 0.073, y - 0.058, z + 0.025),
            ],
            0.0045,
            solecolor,
        )


def leg(m, hip, knee, ankle, sign, palette, skin):
    shirt, shorts, socks, alt, trim, pattern = palette
    m.bone(
        ankle,
        knee,
        [
            (0, 0.063, 0.068),
            (0.12, 0.070, 0.071),
            (0.43, 0.088, 0.096),
            (0.65, 0.100, 0.098),
            (0.78, 0.093, 0.090),
        ],
        socks,
    )
    m.bone(ankle, knee, [(0.72, 0.096, 0.094), (0.79, 0.096, 0.091)], trim)
    m.bone(ankle, knee, [(0.79, 0.090, 0.091), (0.96, 0.086, 0.085), (1.07, 0.083, 0.081)], skin)
    m.bone(
        knee,
        hip,
        [(-0.04, 0.079, 0.080), (0.20, 0.093, 0.096), (0.61, 0.111, 0.115), (1, 0.119, 0.122)],
        skin,
    )
    m.bone(
        knee,
        hip,
        [(0.46, 0.110, 0.126), (0.50, 0.124, 0.135), (0.87, 0.144, 0.140), (1.07, 0.127, 0.130)],
        shorts,
        16,
    )
    m.bone(knee, hip, [(0.475, 0.121, 0.132), (0.51, 0.126, 0.136)], tint(shorts, 1.14))
    foot(m, ankle, sign, "cbab78")


SHIRT = [
    (1.135, 0.206, 0.145),
    (1.156, 0.227, 0.154),
    (1.193, 0.223, 0.151),
    (1.24, 0.215, 0.144),
    (1.32, 0.214, 0.142),
    (1.42, 0.230, 0.152),
    (1.52, 0.254, 0.165),
    (1.61, 0.264, 0.164),
    (1.70, 0.271, 0.143),
    (1.756, 0.243, 0.123),
    (1.788, 0.161, 0.100),
    (1.80, 0.080, 0.080),
]


def torso_surface(x, y, back=False):
    for (lo, rx, rz), (hi, rx2, rz2) in zip(SHIRT, SHIRT[1:]):
        if lo <= y <= hi:
            t = (y - lo) / (hi - lo)
            a = rx + (rx2 - rx) * t
            b = rz + (rz2 - rz) * t
            return math.sqrt(max(0.01, 1 - (x / a) ** 2)) * b * (-1 if back else 1)
    return 0.1


DIGITS = {
    "0": "01110/11011/11011/11011/11011/11011/01110",
    "1": "00110/01110/00110/00110/00110/00110/01111",
    "2": "01110/11011/00011/00110/01100/11000/11111",
    "3": "11110/00011/00011/01110/00011/00011/11110",
    "4": "00011/00111/01111/11011/11111/00011/00011",
    "5": "11111/11000/11000/11110/00011/00011/11110",
    "6": "01110/11000/11000/11110/11011/11011/01110",
    "7": "11111/00011/00110/00110/01100/01100/01100",
    "8": "01110/11011/11011/01110/11011/11011/01110",
    "9": "01110/11011/11011/01111/00011/00011/01110",
}


def digits(m, num, cy, size, color, back):
    verts = []
    faces = []
    sgn = -1 if back else 1
    width = (len(num) * 6 - 1) * size
    for d, digit in enumerate(num):
        for row, line in enumerate(DIGITS[digit].split("/")):
            for col, value in enumerate(line):
                if value == "0":
                    continue
                left = d * 6 * size + col * size - width / 2
                top = cy + (3.5 - row) * size
                points = [
                    (left, top - size),
                    (left + size, top - size),
                    (left + size, top),
                    (left, top),
                ]
                k = len(verts)
                for x, y in points:
                    x *= sgn
                    z = torso_surface(x, y, back) + 0.004 * sgn
                    verts.append((x, y, z))
                faces.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    if faces:
        m.patch(verts, faces, [color] * len(faces))


def shirt(m, palette, num):
    main, shorts, socks, second, trim, pattern = palette

    def color(row, i, a):
        sx = math.sin(a)
        if pattern == "stripes" and int((sx + 1) * 3.5) % 2 == 1:
            return second
        if pattern == "horiz" and row in [2, 4, 6, 8, 10]:
            return second
        if pattern == "checks" and (int((sx + 1) * 3) + row) % 2 == 1:
            return second
        if pattern == "half" and sx > 0:
            return second
        if pattern == "samp" and row in [5, 6]:
            return "b83c3d" if row == 5 else second
        if row == 0:
            return tint(main, 0.88)
        return main

    m.rings([(y, x, z, 0, 0) for y, x, z in SHIRT], color, 36)
    ink = "202d3a" if sum(rgb(main)) > 505 else "f1e8cf"
    # Retro rib collar, shirt number and gold stitch on the left chest.
    collar = [
        (-0.085, 1.787, 0.073),
        (-0.057, 1.751, 0.119),
        (0, 1.714, 0.145),
        (0.057, 1.751, 0.119),
        (0.085, 1.787, 0.073),
    ]
    m.stroke(collar, 0.013, trim)
    m.stroke(
        [
            (-0.127, 1.64, torso_surface(-0.127, 1.64) + 0.004),
            (-0.095, 1.64, torso_surface(-0.095, 1.64) + 0.004),
        ],
        0.007,
        trim,
    )
    digits(m, num, 1.515, 0.013, ink, False)
    digits(m, num, 1.535, 0.023, ink, True)


def arm(m, shoulder, elbow, wrist, skin, palette, sign, band):
    main, shorts, socks, sec, trim, pattern = palette
    m.bone(
        elbow,
        shoulder,
        [
            (-0.03, 0.074, 0.071),
            (0.15, 0.079, 0.078),
            (0.50, 0.086, 0.089),
            (0.82, 0.089, 0.093),
            (1, 0.073, 0.077),
        ],
        skin,
    )
    m.bone(
        elbow,
        wrist,
        [
            (-0.02, 0.069, 0.067),
            (0.19, 0.079, 0.073),
            (0.48, 0.068, 0.063),
            (0.93, 0.045, 0.047),
            (1, 0.044, 0.044),
        ],
        skin,
    )
    sleeve = sec if pattern == "sleeves" else main
    m.bone(
        shoulder,
        elbow,
        [
            (-0.1, 0.064, 0.077),
            (0, 0.100, 0.108),
            (0.18, 0.113, 0.114),
            (0.43, 0.105, 0.102),
            (0.64, 0.096, 0.090),
        ],
        sleeve,
        14,
    )
    m.bone(shoulder, elbow, [(0.605, 0.099, 0.095), (0.657, 0.097, 0.093)], trim, 14)
    if band:
        m.bone(shoulder, elbow, [(0.34, 0.109, 0.110), (0.48, 0.106, 0.104)], "d8ad48", 14)
    hand = add(wrist, mul(unit(sub(wrist, elbow)), 0.076))
    m.bone(
        wrist,
        hand,
        [(0, 0.043, 0.041), (0.35, 0.051, 0.043), (0.75, 0.054, 0.037), (1.10, 0.043, 0.032)],
        skin,
    )
    tip = add(hand, mul(unit(sub(wrist, elbow)), 0.046))
    m.bone(hand, tip, [(-0.1, 0.046, 0.036), (0.55, 0.045, 0.035), (1, 0.026, 0.022)], skin)
    m.oval(add(mix(wrist, hand, 0.77), (-sign * 0.04, 0, 0.014)), (0.021, 0.040, 0.026), skin, 9, 5)


# Silhouette studies: jaw, nose, cheek width, hairline, eyes, lips.
PORTRAITS = {
    "thierry-henry": (1.07, 1.24, 0.96, 0.032, 0.99, 1.16),
    "cristiano-ronaldo": (1.21, 0.87, 1.01, 0.005, 0.96, 1.05),
    "lionel-messi": (1.11, 1.15, 0.98, -0.002, 1.04, 0.90),
    "pele": (0.99, 1.25, 1.04, 0.006, 1.0, 1.22),
    "diego-maradona": (1.18, 1.14, 1.08, -0.022, 1.03, 1.12),
    "ronaldo": (1.21, 1.27, 1.07, 0.022, 1.02, 1.17),
    "ronaldinho": (0.93, 1.21, 1.01, -0.011, 1.12, 1.26),
    "kylian-mbappe": (1.18, 1.18, 1.06, 0.023, 0.97, 1.14),
    "zlatan-ibrahimovic": (1.22, 1.32, 0.98, 0.014, 0.94, 0.94),
    "zinedine-zidane": (1.10, 1.25, 1.02, 0.041, 1.01, 0.89),
    "erling-haaland": (1.24, 1.17, 1.09, 0.018, 0.90, 1.02),
    "johan-cruyff": (0.89, 0.90, 0.94, -0.010, 1.07, 0.88),
    "ferenc-puskas": (1.24, 1.06, 1.06, 0.024, 0.93, 0.96),
    "mohamed-salah": (0.93, 1.11, 1.0, 0.003, 0.99, 1.06),
}


def face(m, skin, hair, ink, beard, rng, build, pid):
    w = {"tall": 0.96, "stocky": 1.06, "compact": 1.04, "strong": 1, "slim": 0.97}[build] * rng.uniform(
        0.97, 1.032
    )
    chin = rng.uniform(0.88, 1.12)
    nose = rng.uniform(0.87, 1.13)
    jaw, nose_scale, width, hairline, eye_width, lips = PORTRAITS.get(pid, (1, 1, 1, 0, 1, 1))
    chin *= jaw
    nose *= nose_scale
    w *= width
    levels = [
        (0.000, 0.065, 0.085, 0.014),
        (0.028, 0.109 * chin, 0.112, 0.010),
        (0.076, 0.147 * chin, 0.139, 0.008),
        (0.142, 0.175, 0.159, 0.008),
        (0.202, 0.188, 0.171, 0.006),
        (0.258, 0.183, 0.168, 0.002),
        (0.326, 0.186, 0.165, -0.003),
        (0.392, 0.181, 0.166, -0.012),
        (0.446, 0.168, 0.148, -0.013),
        (0.493, 0.132, 0.117, -0.015),
        (0.520, 0.070, 0.080, -0.016),
        (0.529, 0.012, 0.016, -0.016),
    ]

    def face_planes(p, angle, row):
        x, y, z = p
        if z < 0.016:
            return p
        side = abs(x)
        cheek = 0.014 * math.exp(-(((side - 0.106) / 0.048) ** 2) - ((y - 0.201) / 0.040) ** 2)
        brow = 0.010 * math.exp(-(((side - 0.073) / 0.055) ** 2) - ((y - 0.310) / 0.023) ** 2)
        socket = 0.007 * math.exp(-(((side - 0.066) / 0.042) ** 2) - ((y - 0.25) / 0.026) ** 2)
        return (x, y, z + cheek + brow - socket)

    def skin_ink(row, i, angle):
        if pid == "thierry-henry" and levels[row][0] >= 0.446:
            return tint(skin, 0.96 if row == 8 else 0.90)
        return skin

    m.rings([(y, rx * w, rz, 0, cz) for y, rx, rz, cz in levels], skin_ink, 32, face_planes)
    # Ear helices, angled eyes, eyelid ridges and a shaped nose bridge.
    for side in (-1, 1):
        m.oval((side * 0.181 * w, 0.203, 0.005), (0.034, 0.064, 0.031), skin)
        m.oval((side * 0.201 * w, 0.205, 0.018), (0.013, 0.033, 0.015), tint(skin, 0.79), 9, 5)
        eye = 0.075 * side * w
        y = 0.258 + rng.uniform(-0.002, 0.002)
        m.oval((eye, y, 0.150), (0.047 * eye_width, 0.013, 0.014), "e1d6bd", 14, 5)
        m.oval((eye - 0.003, y, 0.163), (0.012, 0.011, 0.005), "45372f", 9, 5)
        m.stroke(
            [
                (eye - 0.043, y, 0.155),
                (eye - 0.014, y + 0.012, 0.163),
                (eye + 0.018, y + 0.012, 0.161),
                (eye + 0.043, y + 0.004, 0.153),
            ],
            0.0048,
            tint(ink, 0.98),
        )
        m.stroke(
            [
                (side * 0.031 * w, 0.296, 0.165),
                (side * 0.071 * w, 0.305, 0.164),
                (side * 0.117 * w, 0.298, 0.139),
            ],
            0.011,
            tint(ink, 1.07),
        )
    m.rings(
        [
            (0.172, 0.021, 0.019, 0, 0.171),
            (0.181, 0.040 * nose, 0.025, 0, 0.179),
            (0.196, 0.034 * nose, 0.037, 0, 0.183),
            (0.217, 0.023, 0.026, 0, 0.172),
            (0.27, 0.019, 0.018, 0, 0.160),
            (0.292, 0.022, 0.013, 0, 0.155),
        ],
        skin,
        14,
    )
    lip = tint(skin, 0.86)
    m.stroke(
        [(-0.053, 0.116, 0.158), (-0.016, 0.120, 0.173), (0.011, 0.119, 0.175), (0.051, 0.117, 0.160)],
        0.0065 * lips,
        lip,
    )
    m.oval((0, 0.107, 0.164), (0.040 * lips, 0.009 * lips, 0.011), tint(skin, 0.91), 10, 5)
    if pid in ("pele", "ronaldinho", "kylian-mbappe"):
        smile = [
            (-0.059, 0.128, 0.158),
            (-0.025, 0.119, 0.171),
            (0, 0.116, 0.178),
            (0.034, 0.125, 0.170),
            (0.062, 0.138, 0.152),
        ]
        m.stroke(smile, 0.007, tint(skin, 0.65), 7)
        m.stroke(smile[1:4], 0.0043, "ece0bd", 7)
    if beard == "full":

        def beard_shape(p, a, row):
            x, t, z = p
            c = math.cos(a)
            side = abs(math.sin(a))
            top = 0.123 + 0.098 * side**2 - 0.020 * (1 - max(c, 0))
            y = 0.020 + (top - 0.020) * t
            for lo, hi in zip(levels, levels[1:]):
                if y <= hi[0]:
                    f = (y - lo[0]) / (hi[0] - lo[0])
                    rx = (lo[1] + (hi[1] - lo[1]) * f) * w + 0.007
                    rz = lo[2] + (hi[2] - lo[2]) * f + 0.008
                    cz = lo[3] + (hi[3] - lo[3]) * f
                    return (rx * math.sin(a), y - 0.006 * (1 - t), cz + rz * c)
            return p

        m.rings([(t / 5, 1, 1, 0, 0) for t in range(6)], ink, 28, beard_shape)
        m.oval((0, 0.113, 0.170), (0.047, 0.016, 0.006), skin, 12, 6)
        m.stroke([(-0.039, 0.116, 0.174), (0, 0.116, 0.180), (0.039, 0.115, 0.174)], 0.004, lip)
    if beard in ("stubble", "goatee"):
        shade = ink if beard != "stubble" else tint(skin, 0.67)
        for side in [-1, 1]:
            if beard != "goatee":
                m.stroke(
                    [
                        (side * 0.167, 0.212, 0.075),
                        (side * 0.160, 0.153, 0.085),
                        (side * 0.130, 0.096, 0.104),
                        (side * 0.090, 0.056, 0.109),
                        (side * 0.041, 0.036, 0.116),
                    ],
                    0.018 if beard == "full" else 0.009,
                    shade,
                )
        m.oval((0, 0.045, 0.108), (0.075 if beard == "full" else 0.044, 0.031, 0.013), shade, 14, 5)
    # Nostril cuts and the upper lip establish expression at small display sizes.
    for side in [-1, 1]:
        m.oval((side * 0.022 * nose, 0.182, 0.199), (0.008, 0.004, 0.005), tint(skin, 0.66), 8, 4)
    if beard in ("full", "goatee", "stache"):
        for side in [-1, 1]:
            m.stroke(
                [
                    (side * 0.002, 0.149, 0.169),
                    (side * 0.028, 0.151, 0.165),
                    (side * 0.051, 0.141, 0.155),
                ],
                0.009 if beard == "stache" else 0.007,
                ink,
            )
    if hair == "bald" or pid == "thierry-henry":
        return
    if hair == "wedge":
        # The distinctive 2002 crescent, following the front of a shaved scalp.
        verts = []
        faces = []
        for row in range(5):
            t = row / 4
            for i in range(15):
                f = (i - 7) / 7
                x = f * 0.139
                y = 0.452 + 0.049 * (1 - f * f) + t * (0.006 + 0.035 * (1 - f * f))
                yy = min(y, 0.518)
                for lo, hi in zip(levels, levels[1:]):
                    if yy <= hi[0]:
                        f2 = (yy - lo[0]) / (hi[0] - lo[0])
                        rx = (lo[1] * (1 - f2) + hi[1] * f2) * w
                        rz = lo[2] * (1 - f2) + hi[2] * f2
                        cz = lo[3] * (1 - f2) + hi[3] * f2
                        break
                z = cz + rz * math.sqrt(max(0.02, 1 - (x / rx) ** 2)) + 0.012
                verts.append((x, y, z))
                if row and i:
                    j = len(verts) - 1
                    faces.extend([(j - 16, j - 15, j), (j - 16, j, j - 1)])
        m.patch(verts, faces, [ink] * len(faces))
        return
    height = {
        "buzz": 0.004,
        "receding": 0.014,
        "crop": 0.019,
        "curly": 0.037,
        "curlsLong": 0.05,
        "fauxhawk": 0.035,
        "quiff": 0.036,
        "sweep": 0.032,
    }.get(hair, 0.024)

    def outline(y):
        for l, h in zip(levels, levels[1:]):
            if y <= h[0]:
                f = max(0, (y - l[0]) / (h[0] - l[0]))
                return tuple(l[i] + (h[i] - l[i]) * f for i in (1, 2, 3))
        return (0.012, 0.016, -0.016)

    def hair_top(p, a, row):
        _, t, _ = p
        c = math.cos(a)
        s = math.sin(a)
        bottom = 0.249 + 0.126 * max(0, c) ** 0.85 + 0.021 * abs(s) + hairline
        if hair in ("buzz", "crop"):
            bottom += 0.006 + 0.025 * abs(s) * max(0, c)
        if hair in ("quiff", "fauxhawk"):
            bottom += 0.02 * abs(s) * max(0, c)
        if hair == "buzz":
            bottom += 0.018
        if hair in ("retro", "long", "locs", "curlsLong", "headband", "ponytail", "bun"):
            bottom -= 0.032 + 0.070 * max(0, -c)
        if hair == "receding":
            bottom += 0.043 + 0.067 * max(0, c) ** 2
        if hair in ("side", "sweep", "quiff"):
            bottom -= 0.041 * max(0, c) * max(0, s)
        if hair in ("curly", "crop", "curlsLong"):
            bottom += 0.008 * math.sin(11 * a + 0.8)
        y = bottom + (0.529 - bottom) * t
        rx, rz, cz = outline(y)
        ripple = 1 + 0.013 * math.sin(12 * a + 2 * t) * math.sin(math.pi * t)
        vol = (0.010 + height * 0.32) * (1 - t**3)
        if hair in ("curly", "retro", "long", "curlsLong"):
            vol += 0.014 * math.sin(math.pi * t)
        lift = (
            (0.047 if hair == "quiff" else 0.026 if hair == "sweep" else 0)
            * max(0, c)
            * math.sin(math.pi * t)
        )
        return (
            (rx * w + vol) * s * ripple + 0.012 * t * t,
            y + height * (0.10 + 0.9 * t) + lift,
            cz + (rz + vol) * c * ripple + lift * 0.28,
        )

    cap = ink
    if hair == "buzz":
        skin_channels = rgb(skin)
        hair_channels = rgb(ink)
        cap = "".join(f"{round(a * 0.56 + b * 0.44):02x}" for a, b in zip(skin_channels, hair_channels))

    def cap_ink(row, i, a):
        if hair not in ("quiff", "sweep", "fauxhawk", "side"):
            return cap
        # The short faded sides lighten progressively towards the temples.
        side = (1 - max(0, math.cos(a)) ** 1.7) * max(0, 1 - row / 9)
        smudge = 0.48 * side
        return "".join(
            f"{round(sh * (1 - smudge) + sk * smudge):02x}" for sh, sk in zip(rgb(ink), rgb(skin))
        )

    m.rings([(x / 12, 1, 1, 0, 0) for x in range(13)], cap_ink, 32, hair_top)
    if hair in ("curly", "curlsLong", "crop"):
        # Layer overlapping individual curls with silhouette-breaking outline.
        # Short, dense coils and Maradona's voluminous mane have distinct scales.
        length = {"crop": 0.016, "curly": 0.029, "curlsLong": 0.044}[hair]
        for layer, (qty, t) in enumerate(
            [(23, 0.08), (20, 0.29), (17, 0.48), (13, 0.67), (8, 0.85), (3, 0.97)]
        ):
            for i in range(qty):
                a = math.tau * (i + 0.46 * layer) / qty + rng.uniform(-0.04, 0.04)
                p = hair_top((0, t + rng.uniform(-0.025, 0.025), 0), a, 0)
                rr = length * rng.uniform(0.86, 1.21)
                if hair == "curlsLong":
                    p = add(p, (math.sin(a) * 0.015, 0, math.cos(a) * 0.014))
                m.oval(p, (rr * 1.09, rr * 0.91, rr * 0.90), tint(ink, rng.uniform(0.89, 1.38)), 8, 5)
    if hair in ("side", "sweep", "retro", "quiff"):
        # Asymmetric side-part: locks originate from one part and sweep over the brow.
        for i in range(11):
            t = i / 10
            a = hair_top((0, 0.32 + 0.049 * i, 0), -0.91, 0)
            b = hair_top((0, 0.22 + 0.045 * i, 0), 0.14 + 0.09 * i, 0)
            c = hair_top((0, 0.025 + 0.033 * i, 0), 0.85 + 0.094 * i, 0)
            lift = 0.012 if hair != "quiff" else 0.033
            b = add(b, (0.006, lift, 0.013))
            c = add(c, (0.008, -0.007, 0.006))
            shade = tint(ink, 1.05 + 0.16 * (i % 3) / 2)
            m.bone(
                a,
                b,
                [(0, 0.005, 0.005), (0.22, 0.013, 0.012), (0.7, 0.018, 0.016), (1, 0.015, 0.014)],
                shade,
                8,
            )
            m.bone(
                b,
                c,
                [(0, 0.015, 0.014), (0.40, 0.014, 0.014), (0.76, 0.010, 0.009), (1, 0.002, 0.002)],
                shade,
                8,
            )
    if hair in ("curly", "curlsLong", "crop"):
        # Fluted individual locks follow the crown instead of a spherical helmet.
        for i in range(21 if hair != "crop" else 16):
            a = math.tau * i / (21 if hair != "crop" else 16)
            pts = [
                hair_top((0, t, 0), a + 0.07 * math.sin(t * 8 + i * 0.3), 1)
                for t in [0.025, 0.18, 0.32, 0.46, 0.57]
            ]
            m.stroke(pts, 0.009 if hair != "crop" else 0.0035, tint(ink, rng.uniform(1.02, 1.16)), 6)
    if hair in ("quiff", "sweep", "side", "fauxhawk", "retro"):
        for i in range(14):
            a = -1.75 + i * 0.27
            pts = [
                hair_top((0, t, 0), a + (0.59 * t if hair != "fauxhawk" else 0), 0)
                for t in [0.03, 0.22, 0.44, 0.65, 0.82]
            ]
            m.stroke(pts, 0.0055, tint(ink, 1.17 if i % 2 == 0 else 1.09), 5)
    if hair == "quiff":
        for i in range(5):
            x = (i - 2) * 0.030
            m.bone(
                (x - 0.014, 0.483, 0.095),
                (x + 0.018, 0.552 - 0.007 * abs(i - 2), 0.023),
                [(0, 0.020, 0.018), (0.35, 0.029, 0.032), (0.75, 0.024, 0.024), (1, 0.008, 0.007)],
                tint(ink, 1.02 + 0.02 * i),
                9,
            )
    if hair == "fauxhawk":
        m.oval((0, 0.514, 0.010), (0.050, 0.036, 0.096), tint(ink, 1.12), 12, 6)
    if hair in ("bun", "ponytail", "long", "curlsLong", "headband", "locs"):
        if hair in ("bun", "ponytail"):
            m.oval((0, 0.32, -0.168), (0.073, 0.067, 0.080), ink)
        if hair == "ponytail":
            m.bone(
                (0, 0.32, -0.17),
                (0.013, 0.125, -0.19),
                [(0, 0.039), (0.25, 0.053), (0.7, 0.047), (1, 0.020)],
                ink,
            )
        if hair in ("headband", "long", "locs", "curlsLong"):
            for i in range(13):
                a = math.pi * 0.56 + i * math.pi * 0.88 / 12
                p = (math.sin(a) * 0.169, 0.317, math.cos(a) * 0.158 - 0.01)
                end = (p[0] * 1.07, 0.114 + rng.uniform(-0.035, 0.035), p[2] * 1.16)
                m.bone(
                    p,
                    end,
                    [(0, 0.030), (0.49, 0.035), (0.89, 0.024), (1, 0.009)],
                    tint(ink, rng.uniform(0.96, 1.06)),
                    7,
                )
        if hair == "headband":
            m.rings(
                [(0.327, 0.211 * w, 0.202, 0, -0.008), (0.361, 0.212 * w, 0.204, 0, -0.008)],
                "efe5c8",
                32,
            )
            for i in range(7):
                a = 0.8 * math.pi + i * 0.23
                start = (math.sin(a) * 0.182, 0.295, math.cos(a) * 0.165 - 0.032)
                end = (start[0] + 0.044 * math.sin(a), 0.039 + 0.025 * (i % 2), start[2] - 0.055)
                m.bone(
                    start,
                    end,
                    [(0, 0.034), (0.38, 0.038), (0.67, 0.032), (0.91, 0.021), (1, 0.009)],
                    tint(ink, 1 + 0.05 * (i % 3)),
                    8,
                )


def football(m, p, r=0.134):
    """Truncate an icosahedron: twelve pentagonal and twenty hexagonal leather panels."""
    phi = (1 + math.sqrt(5)) / 2
    verts = []
    for a in (-1, 1):
        for b in (-phi, phi):
            verts.extend([(0, a, b), (a, b, 0), (b, 0, a)])
    verts = [unit(v) for v in verts]
    neighbors = [[j for j, w in enumerate(verts) if 0.44 < dot(v, w) < 0.46] for v in verts]

    def cut(a, b):
        return unit(mix(verts[a], verts[b], 1 / 3))

    def panel(points, color):
        center = unit(tuple(sum(v[i] for v in points) for i in range(3)))
        xa = unit(sub(points[0], mul(center, dot(center, points[0]))))
        ya = cross(center, xa)
        points.sort(key=lambda q: math.atan2(dot(q, ya), dot(q, xa)))
        v = [add(p, mul(center, r))]
        fs = []
        for q in points:
            v.append(add(p, mul(q, r * 0.989)))
        for i in range(len(points)):
            fs.append((0, 1 + i, 1 + (i + 1) % len(points)))
        m.patch(v, fs, [color] * len(fs))

    for a, nears in enumerate(neighbors):
        panel([cut(a, b) for b in nears], "3c3a36")
        for b in nears:
            for c in neighbors[b]:
                if a < b < c and a in neighbors[c]:
                    panel([cut(a, b), cut(b, a), cut(b, c), cut(c, b), cut(c, a), cut(a, c)], "eee4cc")


def sculpture(style):
    pid, uniform, num, skin_index, hair, ink_name, beard, pose, build = style
    rng = random.Random(hashlib.sha256(pid.encode()).digest())
    palette = KITS[uniform]
    skin = SKIN[int(skin_index) - 1]
    ink = HAIR[ink_name]
    width, height = SIZES[build]
    m = Mesh()
    normal = lambda p: (p[0] * width, p[1] * height, p[2])
    # Cast-metal plinth with a thin brass reveal and a turf-coloured top.
    m.rings(
        [
            (0.010, 0.57, 0.344, 0, 0),
            (0.023, 0.595, 0.364, 0, 0),
            (0.055, 0.595, 0.364, 0, 0),
            (0.062, 0.587, 0.357, 0, 0),
            (0.070, 0.590, 0.360, 0, 0),
            (0.089, 0.581, 0.352, 0, 0),
            (0.099, 0.56, 0.337, 0, 0),
        ],
        lambda row, i, a: ["292a2a", "343335", "ba925f", "4c473f", "304f43", "496653"][row],
        44,
    )
    # Legs carry the weight on the support foot; boot depth defines the foot angle.
    m.transform = normal
    lk, la, rk, ra, le, lw, re, rw = POSES[pose]
    hips = [(-0.125, 1.16, -0.014), (0.125, 1.16, -0.014)]
    for h, k, a, sgn in [(hips[0], lk, la, -1), (hips[1], rk, ra, 1)]:
        leg(m, h, k, a, sgn, palette, skin)
    m.rings(
        [
            (1.00, 0.162, 0.136, 0, -0.012),
            (1.07, 0.213, 0.150, 0, -0.010),
            (1.13, 0.219, 0.152, 0, -0.003),
            (1.18, 0.197, 0.145, 0, 0),
        ],
        palette[1],
        22,
    )
    twist = {
        "dribble": -0.10,
        "turn": 0.16,
        "stride": -0.10,
        "finish": 0.08,
        "burst": -0.13,
        "pass": 0.15,
        "strike": -0.20,
        "glide": 0.10,
        "balance": 0.10,
    }.get(pose, 0)
    lean = {
        "dribble": 0.11,
        "turn": 0.07,
        "stride": 0.065,
        "burst": 0.13,
        "drive": 0.095,
        "trick": 0.065,
        "glide": 0.055,
    }.get(pose, 0.025)

    def upper(p):
        x, y, z = rotate_y(p, twist)
        return normal((x, y, z + max(0, y - 1.14) * lean))

    m.transform = upper
    shirt(m, palette, num)
    for s, e, wr, side in [((-0.237, 1.70, 0), le, lw, -1), ((0.237, 1.70, 0), re, rw, 1)]:
        band = side == 1 and pid in (
            "lionel-messi",
            "cristiano-ronaldo",
            "diego-maradona",
            "franz-beckenbauer",
            "francesco-totti",
            "steven-gerrard",
            "michael-ballack",
            "harry-kane",
        )
        arm(m, s, e, wr, skin, palette, side, band)
    m.rings(
        [
            (1.759, 0.096, 0.084, 0, 0),
            (1.800, 0.079, 0.079, 0, 0.002),
            (1.865, 0.070, 0.074, 0, 0.005),
            (1.914, 0.081, 0.081, 0, 0.009),
        ],
        skin,
        16,
    )
    headturn = rng.uniform(-0.13, 0.13) + {"dribble": 0.09, "strike": -0.15, "turn": -0.14}.get(pose, 0)

    def head(p):
        x, y, z = rotate_y(p, headturn)
        return upper((x, y + 1.859, z + 0.012))

    m.transform = head
    face(m, skin, hair, ink, beard, rng, build, pid)
    m.transform = lambda p: p
    ball_at = {
        "trick": (0.34, 0.245, 0.30),
        "strike": (0.45, 0.73, 0.73),
        "balance": (0.48, 0.43, 0.28),
        "leap": (-0.39, 0.225, 0.22),
        "finish": (-0.37, 0.225, 0.23),
        "celebrate": (0.02, 0.226, 0.23),
    }.get(pose, (0.35, 0.225, 0.22))
    football(m, ball_at)
    return m

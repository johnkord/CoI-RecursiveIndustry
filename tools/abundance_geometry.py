"""Original geometry for the Age of Abundance buildings, in world units."""

from math import cos, sin, tau, sqrt


SITES = {
    "research_foundry": (12, 8, 10), "industrial_harbor": (14, 10, 14), "reclamation": (14, 10, 14),
    "research_campus": (14, 10, 14), "orbital_optics": (14, 10, 14), "metropolis": (14, 10, 14),
    "preventive_care": (22, 8, 14), "learning_hall": (22, 8, 14), "public_gardens": (22, 8, 14),
}
STONE, WHITE, STEEL, DARK = "AFBDBD", "DEE6DF", "697E87", "30434B"
TEAL, GLASS, GOLD, RED, BLUE = "269495", "26586D", "F3AF39", "BB5138", "4D79A0"
WOOD, LEAF, LAWN, LAMP = "A47048", "397748", "7DAB55", "FFE699"


class Geometry:
    def __init__(self, detail):
        self.detail = detail
        self.faces = {"structure": [], "illumination": []}

    def face(self, color, points):
        first, second, third = points[:3]
        ax, ay, az = (value - origin for value, origin in zip(second, first))
        bx, by, bz = (value - origin for value, origin in zip(third, first))
        normal = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
        length = sqrt(sum(value * value for value in normal))
        target = "illumination" if color == LAMP else "structure"
        self.faces[target].append((color, tuple(value / length for value in normal), points))

    def prism(self, color, outline, bottom, height, taper=1):
        center_x, center_z = (sum(column) / len(outline) for column in zip(*outline))
        lower = [(pos_x, bottom, pos_z) for pos_x, pos_z in outline]
        upper = [(center_x + (pos_x - center_x) * taper, bottom + height,
                  center_z + (pos_z - center_z) * taper) for pos_x, pos_z in outline]
        self.face(color, lower)
        self.face(color, upper[::-1])
        for index in range(len(outline)):
            self.face(color, [lower[index-1], upper[index-1], upper[index], lower[index]])

    def box(self, color, pos_x, pos_z, width, depth, height, bottom=.24, angle=0, taper=1):
        outline = [(pos_x + side * width * cos(angle) - end * depth * sin(angle),
                    pos_z + side * width * sin(angle) + end * depth * cos(angle))
                   for side, end in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
        self.prism(color, outline, bottom, height, taper)

    def drum(self, color, pos_x, pos_z, radius, height, bottom=.24, taper=1):
        count = (16, 10, 6)[self.detail]
        self.prism(color, [(pos_x + radius * cos(tau * index / count), pos_z + radius * sin(tau * index / count))
                           for index in range(count)], bottom, height, taper)

    def hall(self, color, pos_x, pos_z, width, depth, height):
        self.box(color, pos_x, pos_z, width, depth, height)
        self.box(DARK, pos_x, pos_z, width + .18, depth + .18, .26, height + .24)
        self.box(GLASS, pos_x, pos_z, width + .05, depth + .05, .63, height - .64)
        if self.detail < 2:
            self.box(STEEL, pos_x, pos_z, width * .58, depth * .56, .25, height + .5)
            for side in (-1, 1):
                self.box(WHITE, pos_x + side * width * .41, pos_z, .23, depth + .16, height + .13)
        if not self.detail:
            for index in range(1, int(width * 1.5)):
                self.box(STEEL, pos_x + width * (index / int(width * 1.5) - .5), pos_z, .055, depth + .13, .74, height - .69)

    def tree(self, pos_x, pos_z, size):
        self.box(WOOD, pos_x, pos_z, .22, .22, size)
        self.drum(LEAF, pos_x, pos_z, size * .43, size * .98, size * .54, .25)
        if self.detail < 2:
            self.drum(LAWN, pos_x, pos_z, size * .32, size * .68, size, .12)


def research_foundry(site):
    site.hall(DARK, 0, -1.7, 10, 4.4, 3.45)
    for side in (-1, 1):
        center = side * 2.72
        site.drum(TEAL, center, 1.65, 1.95, 5.2)
        site.drum(WHITE, center, 1.65, 2.06, .42, 5.44)
        site.drum(RED, center, 1.65, 1.94, 1.02, 5.86, .44)
        site.drum(DARK, center, 1.65, .78, .5, 6.88)
        site.box(GOLD, side * 5.28, 1.65, .32, .52, 7.26)
        for level in range((4, 2, 0)[site.detail]):
            site.drum(STEEL, center, 1.65, 2, .12, 1.2 + level)
    site.box(GOLD, 0, 1.65, 10.9, .56, .38, 7.45)
    site.box(LAMP, 0, -3.95, 9, .15, .16, 3.17)


def industrial_harbor(site):
    for side in (-1, 1):
        site.box(STEEL, side * 4.7, 0, .56, 13, .32)
        for end in (-1, 1):
            site.box(GOLD, side * 4.7, end * 2, .8, .8, 7.92)
            site.box(DARK, side * 4.7, end * 2, 1.2, 1.5, .85, .56)
        site.box(GOLD, side * 4.7, 0, 1, 5, .45, 8)
        site.box(RED, 0, side * 2, 12.8, .87, .76, 8.38)
        site.box(LAMP, 0, side * 2.46, 10.4, .08, .15, 8.6)
    site.box(DARK, -1.35, 0, 2.55, 4.95, .55, 9.12)
    for side in (-1, 1):
        site.box(STEEL, -1.35, side * 1.15, .13, .13, 4.65, 4.5)
    site.box(TEAL, -1.35, 0, 2.8, 3.6, 1.65, 3.36)
    for row in range(3):
        for index in range(3):
            if row == 1 and index != 2:
                continue
            pos_x, pos_z = (index - 1) * 2.63, (row - 1) * 4.2
            height = 1.33 * (1 + (row + index) % 2)
            site.box((BLUE, RED, TEAL, WHITE)[(index + row) % 4], pos_x, pos_z, 2.45, 3.75, height)
            if not site.detail:
                for ridge in range(-3, 4):
                    site.box(STEEL, pos_x, pos_z + ridge * .48, 2.48, .08, height)


def reclamation(site):
    site.hall(LEAF, 0, 3.85, 10.6, 4, 3.8)
    for side in (-1, 1):
        center = 3.25 * side
        site.drum(STEEL, center, -1.45, 1.15, 2.55, .24, 2.15)
        site.drum(TEAL if side < 0 else GOLD, center, -1.45, 2.47, 2.45, 2.79)
        site.drum(DARK, center, -1.45, 2.58, .35, 5.24)
        site.drum(WOOD, center, -1.45, 2.3, .77, 5.58, .2)
        site.box(STEEL, center, -4.76, 1.42, 3.55, .48)
        site.box(LAMP, center, -6.5, .92, .1, .2, .44)
        site.box(GOLD, center, 2.2, .36, .36, 6.2)
        if site.detail < 2:
            for offset in (-1.95, 1.95):
                site.box(DARK, center + offset, -1.45, .25, .36, 3.1)
    site.box(GOLD, 0, 2.2, 7.1, .62, .34, 6.42)


def research_campus(site):
    site.hall(WHITE, 0, 3.7, 11.5, 4.3, 4.1)
    for side in (-1, 1):
        site.hall(TEAL, side * 4.1, -2.25, 3.16, 6.3, 3.1)
    site.drum(WHITE, 0, .5, 2.2, 7.8)
    for level in (2.6, 4.4, 6.2, 7.95):
        site.drum(GLASS, 0, .5, 2.29, .8, level)
        site.drum(LAMP, 0, .5, 2.32, .13, level + .8)
    site.drum(TEAL, 0, .5, 2.45, .56, 8.88, .8)
    site.box(STEEL, 0, -3.6, 6, 1.3, .7, 2.95)


def orbital_optics(site):
    site.hall(BLUE, 0, 2.2, 11.8, 6.9, 3.25)
    site.drum(DARK, 0, 1.9, 3.54, 1.25, 3.95)
    site.drum(WHITE, 0, 1.9, 3.44, 2.15, 5.2, .76)
    site.drum(GLASS, 0, 1.9, 2.62, 1.28, 7.35, .49)
    site.drum(LAMP, 0, 1.9, 1.28, .22, 8.63)
    site.box(GOLD, 0, 1.9, .54, 5.54, .27, 7.34)
    for side in (-1, 1):
        site.drum(STEEL, 3.25 * side, -3.74, .57, 2.2)
        site.drum(WHITE, 3.25 * side, -3.74, .7, 1.18, 2.44, 3.25)
        site.drum(BLUE, 3.25 * side, -3.74, 2.14, .12, 3.62)
        site.drum(GOLD, 3.25 * side, -3.74, .13, 1.12, 3.74)


def metropolis(site):
    for side in (-1, 1):
        site.hall(WHITE, side * 3.2, .3, 5.6, 8.6, 3.45)
        site.box(RED if side < 0 else TEAL, side * 3.2, .3, 6, 9, 1.44, 3.95, taper=.55)
    site.box(WHITE, 0, -1.48, 2.65, 5.48, 7.02)
    site.box(GLASS, 0, -1.48, 2.8, 5.6, 1.18, 6.05)
    site.box(GOLD, 0, -1.48, 3.1, 5.91, 1.42, 7.23, taper=.35)
    site.box(LAMP, 0, -4.33, 1.87, .12, .45, 6.4)
    for side in (-1, 1):
        site.tree(4.87 * side, -5.27, 2.27)


def preventive_care(site):
    site.hall(WHITE, 0, 1.8, 17.4, 6.48, 5.45)
    for side in (-1, 1):
        site.hall(TEAL, side * 6, -2.76, 4.35, 5.08, 3.2)
        site.tree(side * 9.45, -3.76, 2.1)
    site.box(TEAL, 0, 1.8, 5.75, 1.5, .25, 6.21)
    site.box(TEAL, 0, 1.8, 1.5, 5.6, .25, 6.22)
    site.box(STEEL, 0, -2.55, 7.67, 2.54, .29, 2.53)
    site.box(LAMP, 0, -3.85, 5.8, .12, .19, 2.59)


def learning_hall(site):
    site.hall(WOOD, 0, 1.56, 16.5, 7.4, 3.75)
    for side in (-1, 1):
        for index in range(3):
            site.box(RED if side < 0 else GOLD, side * (1.5 + index * 2.74), 1.56, 2.8, 8.25,
                     1.02 + index * .78, 4.22, taper=.92)
    for index in range(-4, 5):
        site.box(WHITE, index * 1.88, -3.53, .43, .51, 3.74)
    site.box(WHITE, 0, -2.97, 17.5, 2.21, .48, 3.98)
    site.box(LAMP, 0, -4.1, 16.08, .12, .22, 4.08)
    for index in range(3):
        site.box(STONE, 0, -5.8 + index * .74, 16 - index, .74, .16 + index * .15)


def public_gardens(site):
    site.box(LAWN, 0, 0, 20.25, 12.2, .16)
    for direction in (0, 1):
        site.box(STONE, 0, 0, 20 if not direction else 2, 12 if direction else 2, .12, .31 + direction * .01)
    site.drum(WHITE, 0, 0, 3.4, .52, .4)
    site.drum(TEAL, 0, 0, 3.13, .13, .92)
    site.drum(WHITE, 0, 0, .65, 2.63, 1, .6)
    site.drum(LAMP, 0, 0, .65, .6, 3.6, .12)
    for side in (-1, 1):
        for end in (-1, 1):
            site.box(LEAF, side * 6.3, end * 3.8, 6.32, 3.8, .54, .36)
            site.tree(side * 5, end * 3.6, 3.5)
            site.tree(side * 8.2, end * 3.87, 2.94)
            if not site.detail:
                for offset in range(6):
                    site.box(GOLD if offset % 2 else RED, side * (3.8 + offset), end * 2.27, .56, .58, .61, .43)


def design(key, detail):
    width, height, depth = SITES[key]
    site = Geometry(detail)
    site.box(DARK, 0, 0, width - .5, depth - .5, .24, 0)
    globals()[key](site)
    if detail < 2:
        for side in (-1, 1):
            site.box(STEEL, side * (width / 2 - .44), 0, .22, depth - .82, .18)
        if detail == 0:
            for index in range(-3, 4):
                site.box(STONE, index * 1.45, -.5 * depth + .57, .84, .2, .038)
    return site.faces
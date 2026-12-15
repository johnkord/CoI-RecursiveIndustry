"""Island Works: building silhouettes in the original world-space envelopes."""

from math import cos, pi, sin, sqrt, tau

from abundance_geometry import Geometry, DARK, GLASS, GOLD, LEAF, LAMP, RED, STEEL, STONE, TEAL, WHITE, WOOD


INK = "213542"
SALT = "E9EAD7"
ZINC = "8BA6AE"
SEA = "237D85"
FOAM = "55C5B5"
NAVY = "305588"
COPPER = "CE7445"
OXIDE = "9E422F"
SAFFRON = "F5B838"
PULSE = "EE7158"
MOSS = "779B43"
JADE = "27765D"
SKY = "55A9C5"
WATER = "24889D"
VIOLET = "735B98"


def unit(direction):
    length = sqrt(sum(value * value for value in direction))
    return tuple(value / length for value in direction)


def cross(first, second):
    return (first[1] * second[2] - first[2] * second[1], first[2] * second[0] - first[0] * second[2],
            first[0] * second[1] - first[1] * second[0])


class Site(Geometry):
    def __init__(self, spec, detail):
        super().__init__(detail)
        self.width, self.height, self.depth = (spec[field] for field in ("width", "height", "depth"))
        self.origin = spec.get("origin_z", 0)
        self.sign = spec.get("sign", False)
        self.near = detail == 0
        self.middle = detail <= 1

    def face(self, color, points):
        if self.origin:
            points = [(pos_x, pos_y, pos_z + self.origin) for pos_x, pos_y, pos_z in points]
        super().face(color, points)

    def beam(self, color, start, end, thickness=.16, breadth=None):
        axis = unit(tuple(high - low for high, low in zip(end, start)))
        lateral = unit(cross(axis, (0, 1, 0) if abs(axis[1]) < .95 else (0, 0, 1)))
        vertical = cross(axis, lateral)
        corners = [tuple((side * thickness * side_axis + up * (breadth or thickness) * up_axis) / 2
                         for side_axis, up_axis in zip(lateral, vertical)) for side, up in ((-1,-1), (1,-1), (1,1), (-1,1))]
        ends = [[tuple(value + shift for value, shift in zip(point, corner)) for corner in corners] for point in (start, end)]
        self.face(color, ends[0][::-1])
        self.face(color, ends[1])
        for index in range(4):
            self.face(color, [ends[0][index-1], ends[0][index], ends[1][index], ends[1][index-1]])

    def ring(self, color, center, radius, thickness, depth, upright=False):
        segments = (20, 12, 8)[self.detail]
        def point(index, length, offset):
            angle = tau * index / segments
            delta = (length * cos(angle), length * sin(angle), offset) if upright else (length * cos(angle), offset, -length * sin(angle))
            return tuple(base + value for base, value in zip(center, delta))
        for index in range(segments):
            coords = [(radius, -depth / 2), (radius, depth / 2), (radius - thickness, depth / 2), (radius - thickness, -depth / 2)]
            for edge, pair in enumerate(coords):
                other = coords[edge - 1]
                self.face(color, [point(index, *other), point(index+1, *other), point(index+1, *pair), point(index, *pair)])

    def plinth(self, accent):
        width, depth = self.width, self.depth
        self.box(INK, 0, 0, width - .25, depth - .25, .22, 0)
        self.box(STONE, 0, 0, width - .42, depth - .42, .08, .22)
        if self.middle:
            for side in (-1, 1):
                self.box(DARK, 0, side * (depth / 2 - .34), width - .86, .14, .11, .29)
                self.box(accent, side * (width / 2 - .38), 0, .14, depth - 1, .07, .31)
        if self.near:
            for side in (-1, 1):
                for index in range(4):
                    self.box(SALT, side * (width / 2 - .84), index * .56 - 1, .61, .18, .07, .36, side * .35)
                self.box(DARK, side * (width / 2 - .68), -depth / 2 + .69, .56, .56, .56)
                self.box(LAMP, side * (width / 2 - .68), -depth / 2 + .69, .42, .42, .16, .8)

    def block(self, color, pos_x, pos_z, width, depth, roof, base=.3):
        self.box(color, pos_x, pos_z, width, depth, roof-base, base)
        self.box(INK, pos_x, pos_z, width+.12, depth+.12, .18, roof)
        if self.middle:
            self.box(ZINC, pos_x, pos_z, width-.18, depth-.18, .07, roof+.18)
            self.box(GLASS, pos_x, pos_z, width+.05, depth+.05, min(.6, (roof-base)*.35), roof-min(.7,(roof-base)*.45))
        if self.near:
            count = max(2, int(width / 1.15))
            for index in range(count):
                center = pos_x + (index+.5-count/2) * width/count
                self.box(STEEL, center, pos_z, .08, depth+.1, roof-base, base)
            self.box(LAMP, pos_x, pos_z - depth / 2 - .06, width*.78, .08, .09, roof-.26)

    def tower(self, color, pos_x, pos_z, radius, top, base=.3):
        self.drum(color, pos_x, pos_z, radius, top-base, base)
        self.drum(INK, pos_x, pos_z, radius*1.05, .19, top)
        self.drum(STONE, pos_x, pos_z, radius, .22, top+.19, .66)
        if self.middle:
            for fraction in (.21, .77):
                self.drum(STEEL, pos_x, pos_z, radius*1.04, .11, base+(top-base)*fraction)
        if self.near:
            self.box(DARK, pos_x, pos_z-radius, .28, .12, top-base, base)
            for index in range(1, int((top-base)*1.6)):
                self.box(SALT, pos_x, pos_z-radius-.07, .32, .11, .08, base+index*.6)

    def duct(self, color, *route, diameter=.29):
        for start, end in zip(route, route[1:]):
            self.beam(color, start, end, diameter)
        if self.middle:
            for pos_x, height, pos_z in route[1:-1]:
                self.box(STEEL, pos_x, pos_z, diameter*1.34, diameter*1.34, diameter*1.34, height-diameter*.67)

    def gantry(self, color, pos_x, pos_z, width, height, foot=.28):
        for side in (-1, 1):
            post = pos_x + side*width/2
            self.box(color, post, pos_z, .46, .58, height-foot, foot)
            self.box(INK, post, pos_z, .72, .86, .47, foot)
            if self.middle:
                self.beam(STEEL, (post, height-1.48, pos_z), (post-side*1.23, height, pos_z), .19)
        self.box(color, pos_x, pos_z, width+.96, .66, .54, height)
        if self.near:
            self.box(DARK, pos_x, pos_z, width+.84, .37, .11, height+.54)
            for side in (-1, 1):
                self.box(LAMP, pos_x+side*width*.46, pos_z-.34, .54, .09, .21, height+.15)

    def skylights(self, center, pos_z, top, width, depth, number):
        for index in range(number):
            pos_x = center + ((index+.5)/number-.5)*width
            self.box(GLASS, pos_x, pos_z, width/number*.77, depth, .56, top, taper=.78)
            if self.middle:
                self.box(SKY, pos_x, pos_z, width/number*.5, depth*.9, .08, top+.56)
            if self.near:
                for side in (-1,1):
                    self.box(WHITE, pos_x, pos_z+side*depth*.23, width/number*.63, .08, .07, top+.64)

    def spindle(self, pos_x, pos_z, height, color, base=.3):
        self.box(DARK, pos_x, pos_z, .38, .38, height-base, base)
        self.box(color, pos_x, pos_z, .68, .68, .62, height-.83)
        self.box(LAMP, pos_x, pos_z, .29, .29, .26, height)
        if self.middle:
            for direction in (0, pi/2):
                self.box(STEEL, pos_x, pos_z, 1.45, .12, .14, height-1.23, direction)

    def finish(self, accent):
        if self.sign:
            surface = -self.depth * .36
            height = self.height * .47
            self.box(INK, 0, surface+.18, 1.91, .21, 1.88, height-.94)
            self.box(accent, 0, surface+.08, 1.83, .10, 1.76, height-.88)
            self.box(DARK, 0, surface+.2, .22, .25, height-.65)
            self.box(LAMP, 0, surface, 1.8, .22, .1, height+.94)
        if not self.faces["illumination"]:
            self.box(LAMP, 0, -self.depth*.46, self.width*.34, .15, .09, .34)


def accelerator_works(site):
    site.block(NAVY, 0, .7, 9.45, 6.8, 3.45)
    site.box(INK, 0, .75, 7.8, 5.35, .66, 3.65)
    for side in (-1, 1):
        site.box(COPPER, side*4.16, .65, .77, 5.64, 2.21, 3.64)
        site.box(SALT, side*4.16, .65, .87, 5.8, .32, 5.78)
        site.beam(FOAM, (side*4.16, 5.96, -1.87), (side*4.16, 5.96, 3.17), .29)
    fins = (11, 7, 4)[site.detail]
    for index in range(fins):
        pos_x = (index/(fins-1) - .5) * 6.5
        site.box(ZINC if index%2 else WHITE, pos_x, .8, 3.75/fins, 4.7, 2.66-abs(pos_x)*.26, 4.28)
    for end in (-1, 1):
        site.box(TEAL, 0, .76+end*2.45, 8.65, .35, .47, 5.23)
    site.box(LAMP, 0, -2.78, 7.9, .1, .17, 2.54)


def curation_office(site):
    for index, color in enumerate((SEA, WHITE, COPPER)):
        pos_x, pos_z = (index-1)*3.07, .16+index*.51
        height = (4.55, 6.95, 5.75)[index]
        site.block(color, pos_x, pos_z, 2.79, 5.81, height)
        for floor in range(1, int(height/1.42)):
            site.box(INK, pos_x, pos_z, 2.94, 5.92, .45, floor*1.33)
            if site.middle:
                site.box(LAMP, pos_x, pos_z-2.99, 2.27, .10, .17, floor*1.33+.1)
    site.box(SALT, 0, -2.72, 9.96, .97, .35, 2.03)
    if site.middle:
        for side in (-1,1):
            site.tree(side*4.92, -2.15, 1.6)


def model_development_center(site):
    site.block(STEEL, 0, .5, 9.4, 6.2, 2.16)
    for side in (-1, 1):
        site.tower(NAVY, side*3.46, 1.25, 1.45, 4.97, 2.31)
        site.beam(SALT, (side*3.7, 2.4, -.48), (side*1.7, 6.8, -.48), .39)
    site.ring(TEAL, (0, 4.91, -.47), 2.6, .93, 1.8, True)
    site.ring(FOAM, (0, 4.91, -1.4), 2.45, .35, .15, True)
    site.drum(COPPER, 0, 2.5, 1.42, 1.3, 2.4)
    site.box(LAMP, 0, -1.19, 1.08, .36, 1.08, 4.38, pi/4)
    if site.middle:
        for side in (-1,1):
            site.beam(GOLD,(side*1.8,4.91,-1),(side*.5,4.91,-1),.18)


def electronics_cell(site):
    site.block(WHITE, 0, .45, 9.4, 5.7, 2.68)
    site.box(TEAL, 0, .36, 5.25, 5.2, 1.13, 2.9, pi/4, taper=.85)
    site.box(INK, 0, .36, 3.87, 3.87, .59, 4, pi/4)
    site.box(FOAM, 0, .36, 2.82, 2.82, .39, 4.56, pi/4)
    for side in (-1, 1):
        for index in range(3 if site.middle else 2):
            site.box(SAFFRON, side*4.07, -1.2+index*1.54, 1.68, .61, .63, 2.86)
        site.spindle(side*4.08, 2.91, 6.1, GOLD)
    site.box(LAMP, 0, .36, 1.34, 1.34, .09, 4.96, pi/4)


def reclaimer(site):
    site.block(STEEL, 0, 1.46, 9.5, 4.65, 3.03)
    for side in (-1, 1):
        pos_x = side*2.51
        site.drum(INK, pos_x, 1.49, 2, 1.19, 3.25)
        site.drum(JADE, pos_x, 1.49, 1.65, 1.43, 4.34, 1.21)
        site.ring(FOAM, (pos_x, 5.77, 1.49), 2.03, .32, .28)
        site.drum(DARK, pos_x, 1.49, 1.66, .06, 5.51)
        site.drum(GOLD, pos_x, 1.49, .54, .5, 5.57, .62)
        site.beam(TEAL, (pos_x, .82, -3.86), (pos_x, 3.58, -.39), 1.54, .48)
        if site.middle:
            for step in range(5):
                site.box(SALT, pos_x, -3.61+step*.61, 1.38, .14, .14, 1.28+step*.49)


def institute(site):
    site.block(WHITE, -.94, .63, 7.35, 6.23, 3.21)
    site.drum(SEA, -1.34, 1.22, 2.76, 1.39, 3.42)
    site.drum(SALT, -1.34, 1.22, 2.72, 1.25, 4.81, .81)
    site.drum(SKY, -1.34, 1.22, 2.22, .89, 6.05, .28)
    site.box(DARK, -1.34, 1.22, .45, 4.07, .34, 6.03)
    site.box(LAMP, -1.34, 1.22, .21, 2.16, .88, 6.1)
    site.tower(COPPER, 3.88, -.24, 1.3, 4.13)
    site.spindle(3.88, -.24, 7.1, WHITE, 4.36)
    site.duct(INK, (1,3.83,2.58), (3.9,3.83,2.58), (3.9,3.83,.73))


def pilot(site):
    site.block(WHITE, -2.92, .53, 4.5, 6.15, 3.38)
    site.skylights(-2.92,.53,3.63,3.77,4.82,3)
    site.drum(STEEL, 2.15, .39, 2.21, 2.72)
    site.drum(FOAM, 2.15, .39, 2.28, .88, 3)
    site.drum(SALT, 2.15, .39, 2.23, 1.41, 3.87, .4)
    site.drum(TEAL, 2.15, .39, .9, 1.19, 5.28)
    site.drum(LAMP, 2.15, .39, 1.01, .16, 6.47)
    site.duct(COPPER, (-2.5,3.28,3.23), (-2.5,6.14,3.23), (2.2,6.14,3.23), (2.2,6.14,.7), diameter=.46)


def systems(site):
    for side in (-1, 1):
        site.block(NAVY, side*3.25, .48, 3.5, 6.65, 4.38)
        site.skylights(side*3.25, .48, 4.63, 2.99, 5.86, 2)
        site.beam(TEAL,(side*4.8, 4.51, -1.2), (side*.9,6.55,1.33), .53)
        site.beam(COPPER,(side*4.8, 4.51, 2.8), (side*.9,6.55,.29), .53)
    site.box(WHITE,0,.79,3.4,3.21,4.22,2.25,pi/4)
    site.box(INK,0,.79,3.72,3.42,.29,6.46,pi/4)
    site.box(LAMP,0,.79,2.44,2.34,.12,6.76,pi/4)


def gateway(site):
    site.block(SEA,0,0,5.57,4.92,2.46)
    for side in (-1,1):
        site.block(WHITE,side*2.24,0,1.36,3.94,6.97,2.57)
        site.box(FOAM,side*1.49,0,.24,3.22,4.4,2.52)
    for level in (3.43,4.85,6.27):
        site.box(INK,0,0,3.23,2.42,.82,level-.4)
        site.box(LAMP,0,-1.21,2.39,.18,.22,level)
    site.box(SKY,0,0,6.42,4.28,.35,7.21)


def local_controller(site):
    site.drum(INK,0,0,2.34,1.18)
    site.drum(FOAM,0,0,2.37,.36,1.48)
    site.drum(WHITE,0,0,1.89,1.32,1.84,.66)
    site.drum(TEAL,0,0,1.29,.86,3.16,1.49)
    site.drum(GLASS,0,0,1.71,.18,4.02)
    site.spindle(0,0,5.66,GOLD,4.18)


def assurance(site):
    site.block(SALT,0,.34,10,6.96,2.43)
    for index in range(3):
        pos_x = (index-1)*3.16
        site.block(SEA,pos_x,.52,2.67,5.4,4.69,2.66)
        site.drum(INK,pos_x,.06,1.26,1.25,4.94)
        site.drum(FOAM,pos_x,.06,1.13,.22,6.19)
        site.box(LAMP,pos_x,.06,1.66,.26,.12,6.41,pi/4)
    site.gantry(SAFFRON,0,3.49,9.22,6.81)


def microchip(site):
    site.block(WHITE,0,.07,12.55,5.74,1.81)
    site.box(INK,0,0,7.9,5.58,.28,2.03)
    for side in (-1,1):
        site.drum(NAVY,side*2,0,1.82,.35,2.34)
        site.drum(SKY,side*2,0,1.69,.11,2.68)
        if site.middle:
            for line in (-.94,-.31,.31,.94):
                for angle in (0,pi/2):
                    site.box(GLASS,side*2+line*sin(angle),line*cos(angle),2.57,.052,.08,2.79,angle)
        for row in (-1,0,1):
            site.box(COPPER,side*5.14,row*1.79,1.64,1.12,.93,2.06)
            site.box(LAMP,side*5.14,row*1.79,1.19,.21,.08,2.99)


def fabrication_matrix(site):
    site.block(ZINC,0,.55,9.38,5.57,2.12)
    for pos_x in (-2.81,0,2.81):
        for end in (-1,1):
            site.box(INK,pos_x,.5+end*1.36,2.35,2.28,1.44,2.31)
            site.box(GOLD,pos_x,.5+end*1.36,1.98,1.91,.44,3.74,pi/4,.52)
    for end in (-1,1):
        site.gantry(OXIDE,0,.5+end*2.86,9.66,5.45)
    site.box(SALT,0,.5,3.43,6.55,.51,6.11)
    site.box(INK,0,.5,2.63,2.33,.42,6.62)
    site.box(LAMP,0,.5,1.84,1.48,.08,7.04)


def mission(site):
    site.block(WHITE,0,.3,12.31,5.89,1.68)
    for pos_x in (-4,4):
        site.drum(NAVY,pos_x,.28,1.85,1.03,1.9,.9)
        site.drum(FOAM,pos_x,.28,1.68,.17,2.94)
        site.drum(DARK,pos_x,.28,1.24,.31,3.1,.6)
    site.drum(INK,0,.3,1.8,.43,1.87)
    site.drum(SALT,0,.3,.8,1.01,2.3,2.36)
    site.drum(SKY,0,.3,1.84,.13,3.31)
    site.drum(LAMP,0,.3,.22,.52,3.44)
    if site.middle:
        for side in (-1,1):
            site.duct(COPPER,(-5.45,1.43,side*2.63),(-5.45,2.24,side*2.63),(5.45,2.24,side*2.63),(5.45,1.43,side*2.63))


def frontier(site):
    for side in (-1,1):
        site.block(NAVY,side*4.58,.33,2.45,10.21,4.78)
        site.gantry(SAFFRON,0,side*2.56,7.21,8.25)
        site.box(DARK,side*3.57,0,.4,10,.38,8.91)
    site.box(TEAL,0,.2,5.89,6.55,2.36)
    site.drum(ZINC,0,.27,2.29,1.84,2.63)
    site.drum(WHITE,0,.27,2.32,2.32,4.46,.4)
    site.box(RED,.62,0,1.78,6.34,.51,8.89)
    site.box(LAMP,.62,-3.21,1.33,.19,.16,9.13)
    if site.middle:
        for side in (-1,1):
            for index in range(-2,3):
                site.box(SKY,side*4.58,index*1.86,1.71,1.32,.48,5.02)


def integration_array(site):
    site.block(DARK,0,.41,9.92,5.33,2.21)
    for index in range(3):
        pos_z = (index-1)*1.99+.51
        site.ring((TEAL,WHITE,COPPER)[index],(0,4.75,pos_z),2.78,.72,.76,True)
        if site.middle:
            site.ring(INK,(0,4.75,pos_z-.4),2.64,.28,.12,True)
    site.box(LAMP,0,.46,.81,6.89,.81,4.34)
    for side in (-1,1):
        site.box(NAVY,side*3.65,.42,1.66,5.21,1.96,2.4)
        site.skylights(side*3.65,.42,4.38,1.51,4.83,2)


def nexus(site):
    site.drum(DARK,0,.48,3.96,1.76)
    site.drum(STEEL,0,.48,3.66,1.23,2.04)
    site.ring(SAFFRON,(0,3.39,.48),3.52,.52,.39)
    site.drum(INK,0,.48,1.73,2.67,3.24)
    site.drum(COPPER,0,.48,1.84,.63,5.87,.8)
    for side in (-1,1):
        site.box(OXIDE,side*4.33,.48,1.32,2.76,5.22)
        site.beam(GOLD,(side*4.33,5.29,.48),(side*1.92,7.04,.48),.82,.68)
        site.box(STEEL,side*1.91,.48,.84,.84,1.74,5.56)
    site.box(LAMP,0,.48,1.45,1.45,.26,6.47,pi/4)


def power_array(site):
    for row in (-1, 1):
        for column in (-1, 1):
            pos_x,pos_z = column*5.84,row*4.36
            site.drum(INK,pos_x,pos_z,1.63,1.75)
            site.drum(WHITE,pos_x,pos_z,1.39,1.62,1.98,2.21)
            site.drum(NAVY,pos_x,pos_z,2.96,.22,3.6)
            site.ring(SKY,(pos_x,3.89,pos_z),2.63,.29,.12)
            site.spindle(pos_x,pos_z,5.37,GOLD,3.7)
            if site.middle:
                for angle in (0,pi/3,2*pi/3):
                    site.box(WHITE,pos_x,pos_z,5.71,.13,.16,3.91,angle)
    site.tower(TEAL,0,0,2.12,6.74)
    site.drum(LAMP,0,0,1.1,.52,7.11,.52)


def office_wing(site, pos_x, pos_z, width, depth, top, accent, base=.3):
    site.box(GLASS, pos_x, pos_z, width, depth, top-base, base)
    site.box(accent, pos_x, pos_z, width+.76, depth+.64, .88, top)
    site.box(STEEL, pos_x, pos_z, width*.75, depth*.8, .47, top+.88)
    floors = max(1, round((top-base)/(2.65 if site.middle else 5.4)))
    for index in range(floors):
        level = base+(top-base)*index/floors
        site.box(SALT, pos_x, pos_z, width+.48, depth+.43, .52, level)
        if site.near:
            site.box(LAMP, pos_x, pos_z-depth/2-.06, width*.85, .19, .19, level+.61)
    for side in (-1, 1):
        site.box(accent, pos_x+side*(width/2-.59), pos_z, 1.12, depth+.9, top-base, base)
        if site.middle:
            for index in range(3):
                site.box(ZINC, pos_x+(index-1)*width*.25, pos_z+side*depth/2, .33, .61, top-base, base)


def campus(site, tier):
    site.box(STONE, 0, 1.03, 70.5, 21.1, 2.12)
    site.box(TEAL, 0, -10.9, 22, 5.51, .49)
    for side in (-1, 1):
        office_wing(site, side*24.1, .65, 20.56, 16, 7.26+tier*1.18, WHITE, 2.35)
        site.box(LEAF, side*24.99, -11.44, 21.58, 4.44, .28, .33)
        if site.middle:
            for index in range(4):
                site.tree(side*(17.9+index*4.74),-11.48,2.65)
    site.box(GLASS,0,-3.45,32.64,12,4.4,2.31)
    site.box(COPPER,0,-7.41,32.04,7.87,.61,6.65)
    site.box(LAMP,0,-11.34,25.34,.3,.49,6.65)
    if tier == 1:
        office_wing(site, 0, 2.21, 25.12, 15.73, 12.73, TEAL, 5.94)
        site.skylights(0, 2.21, 14.09, 18, 10.1, 6)
    elif tier == 2:
        for side in (-1,1):
            office_wing(site, side*11.66, 2.5, 14.51, 14.31, 21.39, SKY, 5.91)
        site.box(WHITE,0,2.32,9.37,9.41,2.91,15.32)
        site.box(FOAM,0,-2.51,9.68,.38,1.21,16.31)
    else:
        for index in range(3):
            pos_x = (index-1)*14.23
            top = (19.41,28.91,23.11)[index]
            office_wing(site, pos_x, 2.67, 12.94, 14.25, top, (TEAL,WHITE,COPPER)[index], 5.91)
            site.box(DARK,pos_x,2.67,6.7,9.19,.64,top+1.35)
        for side in (-1,1):
            site.beam(WHITE,(side*21,10,-5),(side*6.44,25,-5),.91,1.07)
        site.box(FOAM,0,-4.78,1.36,.88,21.64,7.26)


def greenhouse(site):
    for side in (-1,1):
        site.box(STONE,side*58.09,0,1.27,77.63,.58,0)
        site.box(STONE,0,side*38.19,116.5,1.27,.58,0)
        site.box(JADE,side*58.09,0,.61,77.42,.47,.58)
    site.block(SALT,50.12,-25.62,13.33,22.12,5.8)
    site.skylights(50.12,-25.62,6.02,11.5,18.34,3)
    site.box(TEAL,50.12,-36.83,13.74,1.66,.74,4.21)
    site.block(TEAL,-54.13,-24.82,5.28,19.1,3.85)
    site.spindle(-54.1,-28.08,10.89,SAFFRON,4.07)
    frames = (7,4,2)[site.detail]
    for bay in range(8):
        center = 50.3616 if bay==7 else (-.43+(bay+.5)*.8/7)*117.12
        half = 6.55872 if bay==7 else .39*117.12/7
        front, back = (-13.8744 if bay==7 else -35.4568),36.228
        for index in range(frames):
            pos_z = front+(back-front)*index/(frames-1)
            for side in (-1,1):
                eave = center+half*side
                site.box(WHITE,eave,pos_z,.31,.41,6.56,0)
                site.beam(WHITE,(eave,6.5424,pos_z),(center,9.4752,pos_z),.41)
        site.box(JADE,center,(front+back)/2,.66,back-front,.46,9.33)
        if site.middle:
            site.box(SEA,center-half,(front+back)/2,.47,back-front,.51,6.19)
        if site.near:
            for pos_z in (front,back):
                site.box(TEAL,center,pos_z,half*2,.55,.42,6.4)
                site.box(LAMP,center,pos_z,2.78,.6,.36,5.97)
        site.box(FOAM,center,front-.32,half*1.14,.51,.74,6.59)
    site.box(LAMP,50.12,-37.61,9.83,.31,.42,4.32)


def ventilation(site, pos_x, pos_z, roof, height):
    site.drum(INK,pos_x,pos_z,1.23,height-roof-.11,roof)
    site.ring(ZINC,(pos_x,height,pos_z),1.21,.22,.49)
    site.ring(SAFFRON,(pos_x,height+.29,pos_z),1.22,.21,.12)


def poultry(site):
    site.block(SALT,-8.2944,-2.14,10.69,13.61,4.18)
    ventilation(site,-8.2944,-4.5496,4.39,5.16)
    for end in (-1,1):
        site.block(WHITE,5.46,end*4.34,15.23,7.57,3.22)
        site.box(OXIDE,5.46,end*4.34,15.61,7.94,1.82,3.41,taper=.6)
        site.box(COPPER,5.46,end*4.34,9.47,1.32,.51,5.22)
    for center in (-12.4,-8.09,-3.78):
        site.tower(SAFFRON,center,7.26,1.71,4.84)
    site.box(SEA,-8.28,-9.11,11.03,1.08,.61,3.55)
    if site.middle:
        site.skylights(-8.32,1.26,4.45,8.64,4.14,5)


def companion_center(site):
    site.block(WHITE,0,3.0268,18.56,5.13,3.13)
    ventilation(site,0,3.0268,3.34,3.84)
    site.box(MOSS,0,-2.34,10.86,5.26,.23,.31)
    for side in (-1,1):
        site.block(SALT,side*7.49,-2.66,4.02,6.13,3.39)
        site.box(JADE,side*7.49,-2.66,4.46,6.68,1.55,3.58,taper=.48)
        site.tower(COPPER,side*6.17,3.03,1.75,4.77,3.31)
        site.tree(side*4.1,-2.21,2.09)
        site.box(WOOD,side*3.42,-5.09,4.64,.36,1.07,.31)
    site.box(SEA,0,.26,7.86,1.59,.53,2.45)
    site.box(LAMP,0,-.57,6.91,.21,.17,2.61)
    if site.middle:
        for side in (-1,1):
            for index in range(5):
                site.box(SALT,side*(1.28+index*1.03),-5.09,.21,.51,1.46,.31)


def electronics_integration(site):
    site.block(WHITE,0,.11,12.37,5.83,2.31)
    for side in (-1,1):
        site.box(TEAL,side*3.61,0,4.37,5.38,1.63,2.57)
        site.box(DARK,side*3.61,0,3.41,4.73,.39,4.18)
        for index in range(-2,3):
            site.box(GOLD,side*3.61,index*.88,3.31,.41,.61,4.53)
    site.box(GLASS,0,.2,3.21,4.43,2.37,2.57)
    site.box(WHITE,0,.2,3.42,4.61,.32,4.93)
    site.box(LAMP,0,.2,2.26,2.89,.14,5.25)


def civic_model_center(site):
    site.block(WHITE,0,.42,9.69,6.61,2.2)
    site.drum(DARK,0,.42,3.38,1.12,2.41)
    site.drum(GLASS,0,.42,3.11,2.15,3.53)
    site.ring(TEAL,(0,5.7,.42),3.54,.72,.55)
    site.drum(WHITE,0,.42,2.87,1.11,5.61,.51)
    site.drum(GOLD,0,.42,1.53,.77,6.72,.55)
    for index in range(9):
        angle = index*tau/9
        site.box(WHITE,3.15*sin(angle),.42+3.15*cos(angle),.49,.47,2.87,3, -angle)


def commons(site):
    site.block(WHITE,0,2.89,18.54,5.18,3.22)
    for side in (-1,1):
        site.box(GLASS,side*5.69,-1.08,7.16,6.87,3.41,.31)
        site.beam(WOOD,(side*1.92,3.99,-1.08),(side*9.42,6.12,-1.08),7.53,.76)
        site.beam(TEAL,(side*1.86,4.44,-1.08),(side*9.51,6.57,-1.08),7.6,.25)
        for index in range(5):
            site.box(WHITE,side*(2.08+index*1.72),-4.52,.4,.48,3.74+index*.47,.35)
        site.tree(side*8.5,-5.61,1.52)
        site.box(LEAF,side*5.75,-5.62,6.81,1.33,.38,.32)
    site.skylights(0,3.09,3.51,15.24,3.16,4)
    site.box(TEAL,0,-.74,4.22,6.49,.54,3.71)


def planetary(site):
    site.box(WHITE,0,1.12,69.81,20.26,4.28,.29)
    for side in (-1,1):
        site.box(LEAF,side*24.28,-10.96,19.77,3.61,.63,.33)
        office_wing(site,side*23,1.51,19.87,14.1,13.27,TEAL,4.57)
        site.beam(WHITE,(side*33.56,5.14,-6.29),(side*5.3,21.8,-6.29),1.36,1.53)
    site.drum(DARK,0,.24,10.59,3.63,4.57)
    site.drum(GLASS,0,.24,8.03,11.28,8.2)
    site.drum(TEAL,0,.24,8.69,2.1,19.44)
    site.ring(GOLD,(0,19.58,.24),11.69,1.27,1.83,True)
    site.ring(WHITE,(0,22.27,.24),10.73,1.18,1.32)
    site.drum(WHITE,0,.24,6.75,3.33,21.54,.61)
    site.drum(GOLD,0,.24,4.18,1.39,24.87,.62)


LANDMARKS = {
    "electronics_integration": (14,6,8), "civic_model_center": (12,8,10),
    "knowledge_commons": (22,8,14), "planetary_coordination_center": (76,32,30),
}


DESIGNS = {
    "accelerator_works": (accelerator_works, COPPER), "curation_office": (curation_office, SEA),
    "model_development_center": (model_development_center, TEAL), "ai_electronics_cell": (electronics_cell, FOAM),
    "electronics_reclaimer": (reclaimer, JADE), "ai_science_institute": (institute, SKY),
    "pilot_science_complex": (pilot, TEAL), "systems_integration_complex": (systems, NAVY),
    "control_deployment_gateway": (gateway, FOAM), "local_deployment_controller": (local_controller, TEAL),
    "deployment_assurance_campus": (assurance, GOLD), "autonomous_microchip_complex": (microchip, SKY),
    "capital_fabrication_matrix": (fabrication_matrix, SAFFRON), "orbital_mission_complex": (mission, NAVY),
    "frontier_project_complex": (frontier, SAFFRON), "recursive_integration_array": (integration_array, TEAL),
    "autonomous_construction_nexus": (nexus, GOLD), "orbital_power_array": (power_array, SKY),
    "ai_operations_i": (lambda site: campus(site,1), TEAL), "ai_operations_ii": (lambda site: campus(site,2), SKY),
    "ai_operations_iii": (lambda site: campus(site,3), COPPER), "sensor_guided_greenhouse": (greenhouse, JADE),
    "monitored_poultry_farm": (poultry, OXIDE), "companion_animal_center": (companion_center, JADE),
    "electronics_integration": (electronics_integration, GOLD), "civic_model_center": (civic_model_center, TEAL),
    "knowledge_commons": (commons, TEAL), "planetary_coordination_center": (planetary, GOLD),
}


def model(spec, detail):
    from island_industry import FACTORIES

    builder, accent = (FACTORIES if spec.get("universal") else DESIGNS)[spec["key"]]
    site = Site(spec, detail)
    if builder != greenhouse:
        site.plinth(accent)
    builder(site)
    site.finish(accent)
    return site.faces
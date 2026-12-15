"""Equipment-led industrial silhouettes for the 27 specialist factories."""

from math import cos, pi, sin, tau

from island_architecture import (
    COPPER, DARK, FOAM, GLASS, GOLD, INK, JADE, LAMP, LEAF, MOSS, NAVY, OXIDE, PULSE,
    RED, SAFFRON, SALT, SEA, SKY, STEEL, STONE, TEAL, VIOLET, WATER, WHITE, WOOD, ZINC,
)


def hopper(site, pos_x, pos_z, radius, top, paint):
    site.drum(STEEL, pos_x, pos_z, radius*.44, top*.52, top*.27, 2.19)
    site.drum(paint, pos_x, pos_z, radius, top*.21, top*.79)
    site.ring(INK, (pos_x, top+.05, pos_z), radius*1.05, radius*.15, .18)
    site.drum(DARK, pos_x, pos_z, radius*.91, .06, top)
    if site.middle:
        for side in (-1, 1):
            site.box(DARK, pos_x+side*radius*.82, pos_z, .26, .26, top*.74)


def track(site, pos_x, pos_z, length, width, deck, color, rolls=8):
    site.box(INK, pos_x, pos_z, width, length, .3, deck)
    for side in (-1, 1):
        site.box(color, pos_x+side*width*.5, pos_z, .16, length, .43, deck-.02)
    if site.middle:
        for index in range(rolls if site.near else rolls//2):
            step = (index+.5) / (rolls if site.near else rolls//2) - .5
            site.box(STEEL, pos_x, pos_z+step*length, width-.18, .19, .15, deck+.28)


def flue(site, pos_x, pos_z, radius, top, paint):
    site.drum(DARK, pos_x, pos_z, radius*1.4, top*.31)
    site.drum(paint, pos_x, pos_z, radius, top*.66, top*.31, .78)
    site.drum(SALT, pos_x, pos_z, radius*.88, top*.09, top*.79)
    site.drum(INK, pos_x, pos_z, radius*.92, top*.06, top*.94)
    if site.middle:
        site.drum(STEEL, pos_x, pos_z, radius*1.28, .19, top*.58)


def fan(site, pos_x, pos_z, top, radius):
    site.drum(INK, pos_x, pos_z, radius, .29, top)
    site.ring(ZINC, (pos_x, top+.3, pos_z), radius, radius*.12, .19)
    site.drum(TEAL, pos_x, pos_z, radius*.24, .26, top+.29)
    for blade in range(4 if site.middle else 2):
        site.box(STEEL, pos_x, pos_z, radius*1.63, radius*.18, .07, top+.31, pi*blade/(4 if site.middle else 2))


def arm(site, pos_x, pos_z, side, top, paint):
    site.drum(INK, pos_x, pos_z, .74, 1.04)
    elbow = (pos_x+side*.34, top, pos_z+.4)
    tool = (pos_x+side*2.72, top-.86, pos_z-.56)
    site.beam(paint, (pos_x, 1.26, pos_z), elbow, .72, .86)
    site.beam(paint, elbow, tool, .61, .71)
    site.box(STEEL, elbow[0], elbow[2], 1.04, 1.06, .94, top-.47)
    site.box(DARK, tool[0], tool[2], .65, .66, 1.07, tool[1]-1)
    site.box(LAMP, tool[0], tool[2], .37, .38, .21, tool[1]-1.21)
    if site.near:
        site.beam(INK, (pos_x, 1.26, pos_z-.4), (elbow[0], top-.25, pos_z-.05), .15)


def comminution(site):
    site.block(STEEL, -1.31, .48, 6.24, 5.23, 2.51)
    hopper(site, -1.83, .54, 2.61, 6.78, GOLD)
    track(site, 3.14, -.15, 8.04, 2.48, .74, COPPER)
    site.beam(INK, (-1.2, 4.12, .64), (3.4, 2.16, .64), 2.31, .75)
    site.box(OXIDE, 3.27, .68, 2.64, 2.57, 1.45, 1.64, taper=.82)
    site.gantry(GOLD, 0, 3.62, 9.12, 4.17)


def minerals(site):
    site.block(STONE, -.25, -2.8, 10.45, 4.64, 3.12)
    for pos_x, top in ((-4.05, 6.85), (0, 8.64), (4.05, 6.85)):
        site.tower(SALT, pos_x, 2.4, 1.8, top)
        site.drum(SAFFRON, pos_x, 2.4, 1.86, .78, top-1.2)
        site.duct(SEA, (pos_x, top-.85, 1.9), (pos_x, top-.85, -.86), (pos_x, 3.31, -.86))
    site.skylights(0, -3, 3.36, 8.95, 2.83, 5)


def arc_smelter(site):
    site.drum(INK, -.52, -.43, 4.51, 1.74)
    site.drum(RED, -.52, -.43, 4.12, 2.52, 2, .88)
    site.ring(STEEL, (-.52, 4.54, -.43), 3.85, .97, .52)
    site.drum(GOLD, -.52, -.43, 2.91, .22, 4.33)
    site.ring(LAMP, (-.52, 4.56, -.43), 2.65, .29, .09)
    for index in range(3):
        angle = tau*index/3
        pos_x, pos_z = -.52+1.38*cos(angle), -.43+1.38*sin(angle)
        site.drum(DARK, pos_x, pos_z, .59, 4.21, 4.52)
        site.drum(COPPER, pos_x, pos_z, .71, .78, 7.78)
        site.beam(STEEL, (pos_x, 8.23, pos_z), (pos_x, 8.23, 5), .45)
    site.gantry(OXIDE, -.52, 5, 8.79, 7.93)
    flue(site, 4.79, -2.2, 1.04, 9.27, RED)
    site.duct(STEEL, (2.57, 4.2, .15), (4.79, 5.3, .15), (4.79, 5.3, -2.2), diameter=1.15)


def fuel_smelter(site):
    site.block(OXIDE, -1.05, -.59, 7.24, 5.85, 3.72)
    site.box(INK, -1.05, -.59, 7.26, 5.84, 1.82, 3.92, taper=.45)
    for index in (-1, 0, 1):
        center = -1.05 + index*2.24
        site.box(DARK, center, -3.57, 1.81, .4, 2.3)
        site.box(PULSE, center, -3.84, 1.29, .19, 1.48, .56)
        site.box(LAMP, center, -3.97, 1.12, .1, .42, .7)
    for end in (-1, 1):
        flue(site, 4.06, end*2.13, .98, 7.59, RED)
        site.duct(COPPER, (.4, 4.93, end), (4.06, 4.93, end), (4.06, 4.93, end*2.13), diameter=.62)


def aluminum(site):
    for end in (-1, 1):
        site.block(ZINC, 0, end*2.83, 13.12, 4, 2.71)
        for index in range(5):
            center = (index-2)*2.51
            site.box(INK, center, end*2.83, 2.12, 3.35, .88, 2.94)
            site.box(WHITE, center, end*2.83, 1.97, 3.13, 1.08, 3.8, taper=.71)
            if site.middle:
                site.box(COPPER, center, end*2.39, .38, 3.22, .34, 4.79)
                site.box(LAMP, center, end*3.1, .77, .72, .1, 5.14)
    site.box(COPPER, 0, 0, 14.31, .65, 4.4)
    for side in (-1, 1):
        site.gantry(NAVY, side*4.56, 0, 3.36, 6.45)
    site.box(TEAL, 0, 0, 13.22, 1.09, .53, 6.9)


def alloy_glass(site):
    for side in (-1, 1):
        center = side*2.6
        site.drum(OXIDE if side < 0 else SEA, center, .3, 2.33, 3.34, .3, .88)
        site.drum(COPPER if side < 0 else SKY, center, .3, 2.09, 1.65, 3.63, .52)
        site.drum(DARK, center, .3, 1.09, .79, 5.28)
        site.ring(LAMP, (center, 6.05, .3), 1.16, .31, .18)
    site.duct(STEEL, (-2.6, 5.76, .3), (-2.6, 6.93, .3), (2.6, 6.93, .3), (2.6, 5.76, .3), diameter=.49)
    site.block(STEEL, 0, -3.11, 8.04, 1.54, 1.91)


def casting(site):
    site.block(COPPER, 0, 2.52, 8.74, 3.14, 3.65)
    for side in (-1, 1):
        center = side*2.1
        track(site, center, -1.02, 6.16, 2.84, .78, STEEL, 10)
        site.box(RED, center, -.67, 1.69, 3.79, .29, 1.28)
        site.gantry(GOLD, center, -.68, 3.32, 3.24)
        site.box(STEEL, center, -.68, 1.86, 1.07, 2.56, 2.67)
        site.drum(DARK, center, -.68, .66, 1.27, 5.23)
    site.box(INK, 0, 2.44, 7.89, 1.73, 1.09, 3.84, taper=.78)


def refinery(site):
    for pos_x, pos_z, radius, top, coat in ((-4.8, 3, 1.45, 9.39, RED), (-.74, 2, 1.65, 8.37, SALT),
                                             (3.51, 4.4, 1.24, 7.29, COPPER), (5.51, -.31, .88, 6.58, ZINC)):
        site.tower(coat, pos_x, pos_z, radius, top)
        if site.middle:
            for floor in (.35, .61, .91):
                site.drum(DARK, pos_x, pos_z, radius*1.24, .16, top*floor)
        site.duct(GOLD, (pos_x, top-.6, pos_z), (pos_x, top-.6, pos_z-1.74), (pos_x, 3.41, pos_z-1.74), (pos_x, 3.41,-2.29))
    site.block(OXIDE, -.41, -4.46, 12.55, 4.58, 2.66)
    for index in range(4):
        site.box(STEEL, -1, -5.64+index*.78, 10.03, .36, .39, 2.9)
    site.gantry(STEEL, 0, -2.3, 12.33, 3.2)


def fertilizer(site):
    for side in (-1,1):
        pos_x = side*3.17
        site.tower(SALT, pos_x, 2.01, 2.45, 6.1)
        site.drum(JADE, pos_x, 2.01, 2.54, 1.12, 4.47)
        site.drum(MOSS, pos_x, 2.01, 1.62, .96, 6.51, .42)
        site.duct(SAFFRON, (pos_x,7.37,2.01),(pos_x,8.52,2.01),(0,8.52,2.01),(0,3.08,-3.15),diameter=.43)
    site.block(JADE, 0, -3.34, 10.8, 3.15, 2.74)
    site.skylights(0,-3.34,3,9,2,5)


def materials_chemistry(site):
    site.block(WHITE, 0, .63, 11.17, 9.29, 2.24)
    for pos_x in (-3.23, 3.23):
        for end in (-1, 1):
            site.tower(SEA if end > 0 else VIOLET, pos_x, .34+end*2.42, 1.9, 5.55, 2.46)
        site.duct(STEEL, (pos_x,5.95,-2.1), (pos_x,7.52,-2.1), (pos_x,7.52,2.73), (pos_x,5.95,2.73), diameter=.5)
    site.duct(SAFFRON, (-3.23,7.59,.37),(0,7.59,.37),(3.23,7.59,.37),diameter=.46)
    site.spindle(0,.37,9.14,SALT,2.45)


def medical(site):
    site.block(SALT, 0, 0, 5.04, 11.61, 4.28)
    site.block(WHITE, 0, 0, 11.69, 5.05, 4.33)
    site.drum(GLASS, 0, 0, 2.62, 2.29, 4.53)
    site.drum(TEAL, 0, 0, 2.83, .41, 6.78)
    for angle in (0, pi/2):
        site.box(LAMP, 0, 0, 3.52, .95, .22, 7.2, angle)
    for side in (-1, 1):
        for end in (-1, 1):
            site.tower(SKY, side*4.16, end*4.16, 1.42, 3.16)


def food_processing(site):
    site.block(WHITE,-1.61,.46,7.82,10.85,3.47)
    for row in range(3):
        pos_z = (row-1)*3.2+.58
        site.box(RED,-1.6,pos_z,7.97,3.05,1.69,3.71,taper=.66)
        site.box(STONE,-1.6,pos_z,5.17,2.04,.14,5.38)
        site.tower(SAFFRON,4.07,pos_z,1.41,6.91)
        site.duct(COPPER,(4.07,7.16,pos_z),(4.07,8.13,pos_z),(.2,8.13,pos_z),(.2,5.35,pos_z))


def food_pack(site):
    for index in (-1,0,1):
        pos_x = index*3.61
        track(site,pos_x,0,11.45,3.12,1.02,TEAL)
        site.block(SALT,pos_x,1,3.24,5.49,4.52,1.43)
        site.box(JADE,pos_x,1,3.4,4.46,1.41,4.71,taper=.64)
        site.box(GOLD,pos_x,1,.56,4.53,1.45,4.73)
        site.box(RED,pos_x,-3.59,2.04,1.71,.96,1.49)
    site.gantry(SEA,0,4.59,11.38,5.87)


def crop_soil(site):
    site.block(JADE,-2.23,0,5.33,7.35,3.53)
    site.skylights(-2.23,0,3.78,4.9,6.54,4)
    for index in range(2):
        pos_z = (index-.5)*3.96
        hopper(site,2.66,pos_z,1.84,5.62+index, MOSS if index else COPPER)
    site.duct(SAFFRON,(-4,4.55,2.44),(-4,6.78,2.44),(.73,6.78,2.44),(.73,2.4,2.44),diameter=.53)


def digestion(site):
    site.drum(JADE,-1.6,0,3.51,2.83)
    site.drum(WHITE,-1.6,0,3.64,.39,3.13)
    site.drum(MOSS,-1.6,0,3.58,1.48,3.52,.82)
    site.drum(LEAF,-1.6,0,2.94,1.12,5,.48)
    site.drum(SAFFRON,-1.6,0,1.42,.45,6.12,.5)
    site.tower(TEAL,3.94,1.47,1.36,4.53)
    flue(site,4.15,-1.93,.59,7.43,COPPER)
    site.duct(GOLD,(-1.6,6.3,0),(1.86,6.3,0),(3.94,4.96,1.47),diameter=.23)


def water(site):
    for side in (-1,1):
        center = side*2.68
        site.drum(STONE,center,-.57,2.46,1.48)
        site.drum(WATER,center,-.57,2.26,.11,1.77)
        site.ring(SALT,(center,1.87,-.57),2.51,.21,.29)
        site.drum(DARK,center,-.57,.39,1.14,1.84)
        site.box(SAFFRON,center,-.57,4.93,.29,.26,2.57,side*.68)
    site.block(TEAL,0,3.14,10.16,1.77,3.22)
    site.tower(NAVY,0,3.02,1.18,5.53,3.33)


def chiller(site):
    site.block(SKY,0,0,6.16,6.16,3.85)
    for side in (-1,1):
        for end in (-1,1):
            fan(site,side*1.54,end*1.54,4.11,1.42)
    if site.middle:
        for row in range(5):
            site.box(WHITE,0,-3.15,5.51,.15,.16,1.05+row*.48)


def desalination(site):
    for index in range(4):
        center = (index-1.5)*2.51
        height = 2.97+index*1.09
        site.block(SEA,center,.11,2.29,6.3,height)
        site.box(WHITE,center,.14,1.87,5.76,.69,height+.23,taper=.8)
        site.duct(SKY,(center,height+.91,2.24),(center,height+1.32,2.24),(center,height+1.32,-2.12),(center,height+.74,-2.12))
    site.box(NAVY,0,3.77,10.29,.61,1.26)
    site.box(COPPER,0,-3.74,10.29,.84,.69)


def scrubbers(site):
    site.block(STEEL,0,-1.69,9.75,4.54,2.18)
    for index in (-1,0,1):
        pos_x = index*3.25
        flue(site,pos_x,2.21,1.01,7.58 if index==0 else 6.19,SEA)
        site.duct(ZINC,(pos_x,2.35,-1.13),(pos_x,4.16,-1.13),(pos_x,4.16,2.3),diameter=.98)
        hopper(site,pos_x,-2.38,1.25,4.05,DARK)


def recovery(site):
    track(site,-2.09,0,8.26,3.22,1.05,JADE)
    for end in (-1,1):
        site.gantry(LEAF,-2.09,end*1.67,4.13,3.52)
        site.box(SAFFRON,-2.09,end*1.67,2.82,1.14,1.32,1.91)
    site.block(SEA,2.53,0,3.88,6.18,3.96)
    site.ring(GOLD,(2.52,4.63,0),1.77,.51,.86,True)
    site.box(STEEL,2.53,0,.92,2.29,1.44,3.52)
    if site.middle:
        for index in range(3):
            site.box((GOLD,RED,SKY)[index],2.48,(index-1)*1.63,3.01,1.43,.7,1.62)


def fuel_front(site):
    site.block(INK,0,0,12.72,12.85,2.31)
    for index in range(5):
        angle = tau*index/5
        pos_x, pos_z = 4.29*cos(angle),4.29*sin(angle)
        site.tower(WHITE,pos_x,pos_z,1.58,5.83,2.57)
        site.drum(SAFFRON,pos_x,pos_z,1.66,.52,4.23)
        site.beam(TEAL,(pos_x,5.81,pos_z),(0,7.24,0),.49)
    site.tower(NAVY,0,0,2.12,8.94,2.56)
    site.ring(LAMP,(0,9.42,0),1.61,.39,.14)


def reprocessing(site):
    site.block(NAVY,-.23,.12,9.93,7.27,2.3)
    site.box(WATER,-.23,.12,8.97,6.29,.22,2.48)
    for side in (-1,1):
        site.gantry(SAFFRON,0,side*2.86,9,5.36)
        site.box(STEEL,side*3.57,0,.47,7.07,.46,5.95)
    site.box(COPPER,1.27,0,2.12,6.77,.82,6.07)
    site.box(INK,1.27,0,1.04,1.05,3.34,2.71)
    if site.middle:
        for index in range(6):
            site.box(ZINC,-3.57+index*.62,0,.34,4.63,.28,2.69)


def fuel_fabrication(site):
    site.block(STONE,0,.28,9.2,6.88,2.49)
    for index in range(4):
        center = (index-1.5)*2.1
        site.box(NAVY,center,.28,1.71,5.04,2.13,2.68)
        site.drum(GOLD,center,.67,.74,1.17,4.81)
        site.drum(INK,center,.67,.52,.42,5.98)
        site.box(FOAM,center,-2.26,.76,.25,1.34,2.95)
    site.duct(STEEL,(-4,3.14,3.33),(-4,6.29,3.33),(4,6.29,3.33),(4,3.14,3.33),diameter=.54)


def precision(site):
    site.block(WHITE,0,.42,10.05,6.11,2.62)
    for side in (-1,1):
        pos_x = side*2.45
        site.drum(NAVY,pos_x,.62,2.23,1.36,2.84)
        site.drum(FOAM,pos_x,.62,2.08,.51,4.2,.71)
        site.drum(GLASS,pos_x,.62,1.47,.78,4.71,.53)
        site.ring(COPPER,(pos_x,5.57,.62),1.19,.37,.23)
    site.gantry(STEEL,0,-2.11,8.51,5.21)


def robotics(site):
    track(site,0,0,11.43,3.94,1.26,NAVY,12)
    for index in (-1,1):
        arm(site,4.17*index,2.48,-index,6.19,SAFFRON)
        arm(site,4.17*index,-1.89,-index,4.63,COPPER)
    site.block(WHITE,0,4.51,10.86,2.72,3.44)
    site.skylights(0,4.51,3.69,9.98,2.03,5)
    site.box(SKY,0,-3.57,2.05,2.14,.63,1.91,pi/4)


def manufacturing(site):
    site.block(STEEL,0,.62,11.47,9.16,3.86)
    for index in range(4):
        center = (index-1.5)*2.77
        site.box(WHITE,center,.62,2.53,9.03,1.42,4.07,taper=.62)
        site.box(SKY,center,.62,1.36,5.82,.22,5.43)
        site.box(INK,center,-4.03,2.25,.45,2.23)
        site.box(SAFFRON,center,-4.49,1.86,1.35,.19,2.68)
    site.gantry(OXIDE,0,-5.38,11.53,4.17)
    site.box(GOLD,-1.24,-5.38,1.94,1.52,1.04,4.78)


def orbital_fab(site):
    site.block(NAVY,0,.14,9.35,6.88,2.18)
    site.drum(ZINC,0,.24,2.42,1.27,2.38)
    site.drum(WHITE,0,.24,2.38,2.04,3.64,.49)
    site.drum(INK,0,.24,1.19,.68,5.67)
    site.drum(FOAM,0,.24,1.13,.36,6.35,.56)
    for side in (-1,1):
        site.box(COPPER,side*3.74,0,.45,5.83,3.12,2.44)
        site.box(INK,side*3.74,0,2.27,5.89,.18,5.51)
        for index in range(4):
            site.box(BLUE_PANEL,side*3.74,(index-1.5)*1.4,2.06,1.26,.16,5.68)
    site.box(LAMP,0,-3.36,8.26,.22,.13,1.66)


BLUE_PANEL = "4677AB"
FACTORIES = {
    "comminution_hub": (comminution, GOLD), "mineral_products_works": (minerals, COPPER),
    "primary_smelter": (arc_smelter, RED), "fuel_smelter": (fuel_smelter, OXIDE),
    "precision_metals_works": (aluminum, ZINC), "alloy_glass_works": (alloy_glass, COPPER),
    "casting_finishing_works": (casting, GOLD), "refinery_complex": (refinery, RED),
    "gas_fertilizer_complex": (fertilizer, JADE), "materials_chemistry_complex": (materials_chemistry, VIOLET),
    "medical_chemistry_complex": (medical, TEAL), "food_processing_campus": (food_processing, RED),
    "food_pack_campus": (food_pack, TEAL), "crop_soil_bioprocessing": (crop_soil, MOSS),
    "bioenergy_center": (digestion, LEAF), "water_utility": (water, WATER),
    "process_water_chiller": (chiller, SKY), "thermal_desalination_works": (desalination, SEA),
    "thermal_emissions_utility": (scrubbers, ZINC), "materials_recovery_center": (recovery, JADE),
    "nuclear_fuel_complex": (fuel_front, GOLD), "nuclear_reprocessing_center": (reprocessing, NAVY),
    "nuclear_fuel_fabrication_cell": (fuel_fabrication, TEAL), "precision_components_fab": (precision, COPPER),
    "robotic_components_fab": (robotics, GOLD), "general_manufacturing_fab": (manufacturing, OXIDE),
    "orbital_fabrication_fab": (orbital_fab, SKY),
}
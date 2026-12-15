"""Hand-drawn 64-unit symbols, rasterized as transparent 1024 px masters."""

from math import cos, sin, tau

from PIL import Image, ImageDraw, ImageFilter

from abundance_icons import BLUE, GREEN, INK, PALE, RED, SUN, TEAL


SEA, COBALT, RUST, PINE, STEEL, LILAC = "#198489", "#37649c", "#ab4535", "#367346", "#8aa7b6", "#b29af7"
ALIASES = {
    "autonomous_electronics_integration_complex": "electronics_integration",
    "autonomous_capital_fabrication_matrix": "capital_fabrication_matrix",
    "orbital_power_relay": "orbital_power_array",
}


class Pen:
    def __init__(self):
        self.canvas = Image.new("RGBA", (1024, 1024))
        self.draw = ImageDraw.Draw(self.canvas)

    def plate(self, color, left, top, right, bottom, curve=1, edge=2.8):
        bounds = tuple(round(num*16) for num in (left, top, right, bottom))
        self.draw.rounded_rectangle(bounds, round(curve*16), color, INK if edge else None, round(edge*16))

    def oval(self, color, center, level, radius, high=None, edge=2.8):
        high = high or radius
        bounds = tuple(round(num*16) for num in (center-radius,level-high,center+radius,level+high))
        self.draw.ellipse(bounds, color, INK if edge else None, round(edge*16))

    def shape(self, color, *points, edge=2.8):
        self.draw.polygon([(round(pos_x*16),round(pos_y*16)) for pos_x,pos_y in points], color,
                          INK if edge else None, round(edge*16))

    def line(self, color, *points, width=4, edge=2.3):
        coords = [(round(pos_x*16),round(pos_y*16)) for pos_x,pos_y in points]
        for paint, radius in ((INK, width/2+edge), (color, width/2)):
            self.draw.line(coords, paint, round(radius*32), joint="curve")
            for pos_x,pos_y in (coords[0],coords[-1]):
                self.draw.ellipse((pos_x-radius*16,pos_y-radius*16,pos_x+radius*16,pos_y+radius*16),paint)

    def mark(self, color, *points, width=3):
        self.line(color,*points,width=width,edge=0)

    def ring(self, color, center, level, radius, inner=INK):
        self.oval(color,center,level,radius)
        self.oval(inner,center,level,radius*.51,edge=0)

    def star(self, color, center, level, radius):
        self.shape(color,*[(center+radius*sin(tau*index/8)*(.44 if index%2 else 1),
                           level-radius*cos(tau*index/8)*(.44 if index%2 else 1)) for index in range(8)],edge=2.3)

    def drop(self, color, center, level, radius):
        self.shape(color,(center,level-radius*1.82),(center+radius,level),(center+radius*.68,level+radius*.74),
                   (center,level+radius),(center-radius*.68,level+radius*.74),(center-radius,level))
        self.mark(PALE,(center-radius*.5,level),(center-radius*.32,level+radius*.35),width=radius*.19)

    def leaf(self, center, level, size, side=1):
        self.shape(GREEN, (center,level), (center+side*size*.05,level-size*.65),
                   (center+side*size,level-size), (center+side*size*.81,level-size*.21))
        self.mark(PINE,(center+side*size*.25,level-size*.25),(center+side*size*.53,level-size*.53),width=2.1)

    def building(self, color, left, top, right, bottom, windows=True):
        self.plate(color,left,top,right,bottom,2)
        self.plate(INK,right-6,top+2,right,bottom,0,0)
        if windows:
            self.mark(INK,(left+4.5,top+6),(right-6,top+6),width=3.7)
        self.plate(PALE,left-1.5,top-3.2,right+1,top+2.5,1.1,2)

    def silo(self, color, center, top, base, width):
        self.plate(color,center-width,top,center+width,base,min(6,width*.7))
        self.oval(PALE,center,top+3.4,width,5,2.5)
        self.mark(INK,(center-width+2,base-7),(center+width-2,base-7),width=3.4)

    def chip(self, color, center, level, radius):
        for shift in (-radius*.57,0,radius*.57):
            self.line(SUN,(center+shift,level-radius-4),(center+shift,level+radius+4),width=3.3,edge=1.9)
            self.line(SUN,(center-radius-4,level+shift),(center+radius+4,level+shift),width=3.3,edge=1.9)
        self.plate(color,center-radius,level-radius,center+radius,level+radius,4)
        self.plate(INK,center-radius*.54,level-radius*.54,center+radius*.54,level+radius*.54,2)

    def check(self, center, level):
        self.oval(GREEN,center,level,13)
        self.mark(INK,(center-5.5,level),(center-1.5,level+4.5),(center+6,level-4.5),width=4)

    def fan(self, center, level, radius):
        self.oval(INK,center,level,radius)
        for index in range(4):
            angle = tau*index/4
            self.shape(PALE, *[(center+radius*cos(angle+delta)*reach, level+radius*sin(angle+delta)*reach)
                               for delta,reach in ((0,.1),(-.3,.6),(.28,.77),(.87,.62),(.38,.22))], edge=0)
        self.oval(TEAL,center,level,radius*.28,edge=1.8)

    def finish(self):
        alpha = self.canvas.getchannel("A").resize((256,256),Image.Resampling.BOX)
        back = Image.new("RGBA",self.canvas.size,PALE)
        back.putalpha(alpha.filter(ImageFilter.MaxFilter(7)).resize(self.canvas.size,Image.Resampling.BILINEAR))
        return Image.alpha_composite(back,self.canvas)


def labs(pen, key):
    if key == "accelerator_works":
        pen.building(COBALT,9,23,55,54)
        for center in (16,27,38,49):
            pen.plate(RED,center-5,10,center+5,36)
        pen.line(TEAL,(8,44),(56,44),width=5)
        pen.plate(SUN,23,35,41,55,3)
        pen.plate(INK,29,41,35,49)
    elif key == "curation_office":
        for index,color in enumerate((TEAL,PALE,SUN)):
            center=15+index*17
            pen.building(color,center-8,30-index*9,center+8,55)
            pen.mark(INK,(center-2,43),(center-2,49))
        pen.line(INK,(7,55),(57,55),width=2.5,edge=0)
    elif key == "model_development_center":
        pen.plate(COBALT,6,27,58,55,3)
        pen.ring(TEAL,32,28,24)
        pen.shape(SUN,(32,17),(43,23),(43,34),(32,40),(21,34),(21,23))
        pen.mark(INK,(23,24),(32,29),(41,24),width=2)
        pen.mark(INK,(32,29),(32,38),width=2)
    elif key == "ai_electronics_cell":
        pen.chip(TEAL,32,32,20)
        pen.shape(PALE,(32,19),(45,32),(32,45),(19,32))
    elif key == "electronics_reclaimer":
        pen.ring(GREEN,32,32,24)
        pen.shape(GREEN,(5,12),(25,15),(13,31))
        pen.shape(GREEN,(59,52),(39,49),(51,33))
        pen.plate(SUN,23,23,41,41,2)
        pen.mark(INK,(30,26),(35,32),(30,38),width=3.5)
    elif key == "ai_science_institute":
        pen.oval(BLUE,30,34,22)
        pen.line(PALE,(29,32),(44,15),width=9)
        pen.star(SUN,48,14,11)
        pen.building(TEAL,7,43,54,56,False)
    elif key == "pilot_science_complex":
        pen.building(BLUE,6,25,30,54)
        pen.shape(PALE,(31,10),(46,10),(46,28),(59,47),(55,55),(22,55),(18,47),(31,28))
        pen.shape(TEAL,(30,37),(47,37),(54,49),(23,49),edge=0)
        pen.line(SUN,(29,11),(48,11),width=4)
        pen.oval(INK,39,31,2.8)
    elif key == "systems_integration_complex":
        for center in (15,49):
            pen.building(BLUE,center-9,17,center+9,52)
        pen.line(TEAL,(12,36),(52,36),width=7)
        pen.shape(PALE,(32,6),(47,22),(32,38),(17,22))
        pen.oval(SUN,32,22,6,edge=2.3)
    elif key == "capital_fabrication_matrix":
        pen.line(RED,(9,52),(9,12),(55,12),(55,52),width=5)
        for center in (24,40):
            for level in (28,45):
                pen.plate(SUN,center-8,level-8,center+8,level+8,2)
        pen.plate(PALE,22,6,42,19)
    elif key == "orbital_mission_complex":
        pen.shape(TEAL,(6,23),(49,10),(50,23),(44,35),(33,41),(20,39),(11,33))
        pen.line(PALE,(30,38),(35,53),width=7)
        pen.line(PALE,(20,53),(50,53),width=5)
        pen.line(SUN,(30,29),(23,13),width=3)
        pen.oval(SUN,22,11,7)
    elif key == "frontier_project_complex":
        pen.line(SUN,(11,54),(11,11),(53,11),(53,54),width=5)
        pen.shape(PALE,(32,15),(42,28),(42,48),(22,48),(22,28))
        pen.plate(TEAL,23,29,41,39)
        pen.plate(RED,17,45,47,56,2)
    elif key == "recursive_integration_array":
        for index,color in enumerate((RED,PALE,TEAL)):
            pen.ring(color,20+index*12,40-index*8,16)
        pen.oval(SUN,44,24,5,edge=1)
    elif key == "autonomous_construction_nexus":
        pen.ring(RED,32,34,23)
        pen.line(SUN,(8,37),(12,17),(24,9),width=6)
        pen.line(SUN,(56,37),(52,17),(40,9),width=6)
        pen.shape(PALE,(32,21),(45,34),(32,47),(19,34))
    elif key == "control_deployment_gateway":
        pen.plate(INK,10,12,54,54)
        for level in (22,33,44):
            pen.mark(TEAL,(19,level),(45,level),width=5)
        for center in (12,52):
            pen.plate(PALE,center-6,9,center+6,56,2)
        pen.plate(BLUE,5,6,59,16)
    elif key == "local_deployment_controller":
        pen.shape(PALE,(22,21),(42,21),(50,54),(14,54))
        pen.plate(TEAL,10,43,54,56,4)
        pen.oval(SEA,32,22,21,9)
        pen.line(SUN,(32,23),(32,10),width=4)
        pen.oval(SUN,32,10,6.5)
    elif key == "deployment_assurance_campus":
        for center in (15,32,49):
            pen.silo(TEAL,center,14,51,9)
        pen.line(SUN,(8,10),(55,10),width=4)
        pen.check(41,44)
    elif key == "autonomous_microchip_complex":
        pen.plate(PALE,5,16,59,50,4)
        for center,level in ((22,37),(42,26)):
            pen.oval(BLUE,center,level,16)
            pen.mark(COBALT,(center,level-12),(center,level+12),width=3)
            pen.mark(COBALT,(center-12,level),(center+12,level),width=3)
            pen.star(PALE,center-4,level-5,6)
    elif key == "orbital_power_array":
        for center in (16,48):
            for level in (16,48):
                pen.oval(BLUE,center,level,12)
                pen.line(PALE,(center,level),(32,32),width=3)
        pen.star(SUN,32,32,20)
    elif key == "electronics_integration":
        for center in (16,48):
            pen.plate(TEAL,center-10,12,center+10,53,3)
            for level in (21,32,43):
                pen.plate(SUN,center-6,level-4,center+6,level+4,1,2)
        pen.plate(PALE,23,20,41,45,3)
        pen.mark(INK,(32,27),(32,38),width=5)
    elif key == "civic_model_center":
        pen.silo(TEAL,32,17,55,21)
        pen.oval(PALE,32,21,20,13)
        pen.oval(SUN,32,14,10)
        for center in (21,32,43):
            pen.mark(INK,(center,36),(center,45),width=4)
    elif key == "knowledge_commons":
        pen.plate(TEAL,8,32,56,53,3)
        pen.shape(PALE,(5,11),(21,13),(32,21),(43,13),(59,11),(59,41),(44,42),(32,50),(20,42),(5,41))
        pen.mark(INK,(32,21),(32,48),width=3.3)
        pen.mark(SEA,(13,24),(23,27),width=4)
        pen.mark(SEA,(41,27),(51,24),width=4)
    elif key == "planetary_coordination_center":
        pen.ring(SUN,32,26,22)
        pen.oval(TEAL,32,26,14)
        pen.mark(INK,(20,26),(45,26),width=2.5)
        pen.line(PALE,(8,47),(32,36),(56,47),width=6)
        pen.plate(SEA,7,46,57,57,2)
    elif key.startswith("ai_operations_"):
        tier=("i","ii","iii").index(key.removeprefix("ai_operations_"))+1
        pen.building(TEAL,6,37,58,55)
        for index in range(tier):
            center=32+(index-(tier-1)/2)*17
            top=21-tier*3+(6 if tier==3 and index!=1 else 0)
            pen.building((PALE,BLUE,SUN)[index],center-8,top,center+8,46)
            pen.mark(INK,(center-2,top+15),(center-2,41),width=3)
        pen.plate(RED,17,46,47,56,1)
    elif key == "sensor_guided_greenhouse":
        for center in (18,46):
            pen.shape(TEAL,(center-14,25),(center,9),(center+14,25),(center+14,52),(center-14,52))
            pen.mark(PALE,(center-6,28),(center-6,44))
        pen.line(GREEN,(32,52),(32,36),width=5)
        pen.leaf(32,42,17,-1)
        pen.leaf(32,39,18)
    elif key == "monitored_poultry_farm":
        pen.plate(PALE,8,22,56,54)
        pen.shape(RED,(4,28),(15,11),(49,11),(60,28))
        pen.fan(23,39,12)
        pen.oval(SUN,44,41,8,11)
    elif key == "companion_animal_center":
        pen.shape(PALE,(6,25),(32,6),(58,25),(58,55),(6,55))
        pen.line(TEAL,(7,26),(32,8),(57,26),width=4)
        pen.oval(SEA,32,43,10,7,0)
        for pos_x,pos_y in ((19,35),(27,27),(37,27),(45,35)):
            pen.oval(SEA,pos_x,pos_y,4,4.7,0)
    else:
        raise ValueError(key)


def industry(pen, key):
    if key == "comminution_hub":
        pen.shape(SUN,(6,13),(58,13),(40,42),(24,42))
        pen.oval(INK,32,15,26,8)
        pen.shape(STEEL,(15,15),(23,7),(31,14),(42,6),(49,16),(24,20),edge=1.8)
        pen.plate(RED,20,38,44,49,2)
        pen.line(PALE,(11,55),(53,55),width=3)
    elif key == "mineral_products_works":
        for center,top in ((15,21),(49,21),(32,9)):
            pen.silo(PALE,center,top,54,10)
            pen.plate(SUN,center-9,top+9,center+9,top+18,0,2)
    elif key == "primary_smelter":
        pen.shape(RED,(6,29),(58,29),(49,54),(15,54))
        pen.oval(SUN,32,30,26,11)
        for center in (19,32,45):
            pen.line(STEEL,(center,10),(center,29),width=5.5)
            pen.mark(PALE,(center,17),(center,21),width=4)
        pen.plate(RUST,12,5,52,15,2)
    elif key == "fuel_smelter":
        for center in (18,46):
            pen.plate(RED,center-7,7,center+7,44,2)
            pen.mark(PALE,(center-4,17),(center+4,17),width=4)
        pen.shape(RUST,(6,37),(19,25),(45,25),(58,37),(58,55),(6,55))
        for center in (16,32,48):
            pen.plate(SUN,center-6,34,center+6,52,5)
    elif key == "precision_metals_works":
        pen.line(RED,(8,53),(8,12),(56,12),(56,53),width=4)
        for level in (27,45):
            for center in (21,43):
                pen.shape(PALE,(center-11,level+7),(center-7,level-7),(center+7,level-7),(center+11,level+7))
        pen.line(BLUE,(32,10),(32,53),width=3)
    elif key == "alloy_glass_works":
        pen.line(STEEL,(18,30),(18,10),(46,10),(46,30),width=5)
        for center,color in ((18,RED),(46,TEAL)):
            pen.shape(color,(center-7,17),(center+7,17),(center+14,33),(center+11,53),(center-11,53),(center-14,33))
            pen.mark(PALE,(center-5,32),(center-5,44))
        pen.star(SUN,33,40,11)
    elif key == "casting_finishing_works":
        pen.plate(STEEL,8,11,56,53,3)
        for center in (20,44):
            pen.plate(RED,center-8,22,center+8,57)
            for level in (37,47):
                pen.mark(INK,(center-5,level),(center+5,level),width=3)
        pen.line(SUN,(8,25),(56,25),width=6)
        pen.plate(PALE,25,5,39,30)
    elif key == "refinery_complex":
        for center,top,color in ((13,29,PALE),(28,7,RED),(48,16,STEEL)):
            pen.silo(color,center,top,56,8)
        pen.line(SUN,(11,45),(38,45),(38,30),(54,30),width=3)
    elif key == "gas_fertilizer_complex":
        for center in (18,46):
            pen.silo(PALE,center,11,52,13)
            pen.plate(GREEN,center-12,24,center+12,36)
        pen.leaf(24,56,27)
    elif key == "materials_chemistry_complex":
        for center,level,color in ((18,19,TEAL),(46,19,TEAL),(18,45,LILAC),(46,45,LILAC)):
            pen.ring(color,center,level,14)
        pen.line(SUN,(18,43),(18,19),(46,19),(46,43),width=3)
    elif key == "medical_chemistry_complex":
        pen.oval(TEAL,32,31,25)
        pen.shape(PALE,(24,12),(40,12),(40,24),(52,24),(52,39),(40,39),(40,51),(24,51),(24,39),(12,39),(12,24),(24,24))
        pen.plate(RED,33,40,58,53,6)
        pen.mark(INK,(45,43),(45,50),width=2.7)
    elif key == "food_processing_campus":
        pen.silo(SUN,47,9,55,11)
        for level in (14,28,42):
            pen.shape(RED,(5,level+11),(12,level),(32,level),(40,level+11),(40,level+14),(5,level+14))
            pen.mark(PALE,(14,level+7),(28,level+7),width=2.5)
    elif key == "food_pack_campus":
        for center in (15,32,49):
            pen.plate(TEAL,center-9,16,center+9,51,2)
            pen.shape(PALE,(center-9,19),(center-5,8),(center+5,8),(center+9,19))
            pen.mark(SUN,(center,26),(center,37),width=5)
        pen.line(RED,(8,54),(56,54),width=3)
    elif key == "crop_soil_bioprocessing":
        pen.plate(PINE,5,31,59,53,4)
        pen.line(SUN,(9,43),(23,43),(31,49),(42,43),(55,43),width=4)
        pen.line(GREEN,(32,38),(32,24),width=5)
        pen.leaf(32,32,22,-1)
        pen.leaf(32,29,23)
    elif key == "bioenergy_center":
        pen.plate(RED,45,8,56,48)
        pen.oval(GREEN,29,36,24)
        pen.plate(PINE,5,34,53,54,5)
        pen.shape(SUN,(31,10),(17,35),(29,35),(24,54),(42,26),(32,26))
    elif key == "water_utility":
        for center in (18,46):
            pen.oval(BLUE,center,42,14,11)
            pen.mark(PALE,(center-7,40),(center+7,44))
        pen.drop(TEAL,32,26,13)
    elif key == "process_water_chiller":
        pen.plate(BLUE,5,5,59,59,7)
        for center in (20,44):
            for level in (20,44):
                pen.fan(center,level,11)
    elif key == "thermal_desalination_works":
        for index in range(4):
            left=6+index*13
            pen.building(TEAL,left,36-index*8,left+13,54)
        pen.drop(BLUE,22,32,14)
    elif key == "thermal_emissions_utility":
        for center,top in ((15,19),(49,19),(32,7)):
            pen.shape(STEEL,(center-6,top),(center+6,top),(center+9,52),(center-9,52))
            pen.plate(TEAL,center-8,top,center+8,top+9)
        pen.line(PALE,(10,52),(10,36),(53,36),(53,52),width=4)
    elif key == "materials_recovery_center":
        pen.plate(SEA,6,30,57,54,2)
        pen.ring(SUN,41,22,17)
        pen.line(GREEN,(11,44),(11,13),(25,13),(25,36),width=5)
        pen.plate(RED,17,37,38,49)
    elif key == "nuclear_fuel_complex":
        for index in range(5):
            angle=tau*index/5
            pen.oval(PALE,32+18*sin(angle),33-18*cos(angle),10)
        pen.ring(SUN,32,33,15,COBALT)
    elif key == "nuclear_reprocessing_center":
        pen.plate(BLUE,7,21,57,55,4)
        for center in (18,30,42):
            pen.mark(INK,(center,30),(center,47),width=5)
        pen.line(SUN,(8,14),(56,14),width=6)
        pen.plate(RED,33,7,48,34)
    elif key == "nuclear_fuel_fabrication_cell":
        pen.plate(TEAL,5,24,59,54,5)
        for center in (14,26,38,50):
            pen.plate(COBALT,center-6,15,center+6,46)
            pen.oval(SUN,center,16,7)
        pen.plate(PALE,6,44,58,54)
    elif key == "precision_components_fab":
        pen.plate(PALE,7,24,57,54,2)
        for center in (19,45):
            pen.ring(TEAL,center,28,15)
        pen.star(SUN,32,14,11)
    elif key == "robotic_components_fab":
        pen.plate(COBALT,6,46,38,57,3)
        pen.line(SUN,(20,46),(15,23),(34,12),(49,24),width=8)
        for center,level in ((15,23),(34,12)):
            pen.oval(PALE,center,level,7)
        pen.line(RED,(41,36),(49,25),(57,36),width=4)
        pen.plate(TEAL,41,40,56,54)
    elif key == "general_manufacturing_fab":
        pen.plate(RED,47,9,56,40)
        pen.shape(PALE,(6,30),(22,16),(22,30),(38,16),(38,30),(54,16),(58,54),(6,54))
        for center in (16,32,48):
            pen.plate(TEAL,center-6,36,center+6,52)
    elif key == "orbital_fabrication_fab":
        pen.line(PALE,(9,33),(55,33),width=6)
        for center in (12,52):
            pen.plate(BLUE,center-8,14,center+8,51)
            for level in (26,38):
                pen.mark(INK,(center-6,level),(center+6,level))
        pen.shape(PALE,(32,7),(42,21),(42,47),(32,56),(22,47),(22,21))
        pen.plate(TEAL,23,21,41,36,3)
        pen.line(SUN,(28,12),(36,12),width=4)
    else:
        raise ValueError(key)


def supplies(pen, key):
    if key in ("accelerator_module", "spent_accelerator"):
        active = key == "accelerator_module"
        pen.plate(TEAL if active else STEEL,6,11,58,50,4)
        for center in (15,26,37,48):
            pen.plate(SUN if active else RUST,center-4,45,center+4,56,1,1.7)
        pen.plate(INK,11,16,39,42,2)
        pen.fan(25,29,13)
        for level in (21,30,39):
            pen.mark(INK,(45,level),(51,level),width=4)
        if not active:
            pen.line(RED,(36,24),(55,45),width=5)
            pen.line(RED,(55,24),(36,45),width=5)
    elif key in ("accelerator_rack_i", "frontier_rack_ii", "recursive_rack_iii"):
        tier=("accelerator_rack_i","frontier_rack_ii","recursive_rack_iii").index(key)+1
        color=(TEAL,BLUE,LILAC)[tier-1]
        pen.plate(INK,10,6,54,58,4)
        for level in (15,26,37):
            pen.plate(color,14,level-4,50,level+4,1,0)
            pen.mark(INK,(30,level),(44,level),width=2.5)
            pen.oval(PALE,21,level,2.5,edge=0)
        for index in range(tier):
            center=32+(index-(tier-1)/2)*12
            pen.plate(SUN,center-4,46,center+4,54,1,0)
    elif key == "dataset_archive":
        for level in (38,25,12):
            pen.plate(TEAL,10,level+2,54,level+17,5)
            pen.oval(PALE,32,level+3,22,8)
            pen.mark(INK,(19,level+11),(24,level+11),width=2.4)
    elif key == "model_archive":
        pen.shape(BLUE,(32,5),(56,18),(56,45),(32,59),(8,45),(8,18))
        pen.line(PALE,(12,20),(32,32),(52,20),width=3)
        pen.line(PALE,(32,32),(32,54),width=3)
        pen.oval(SUN,32,32,9)
    elif key == "validated_control_package":
        pen.shape(SUN,(32,5),(55,16),(55,43),(32,56),(8,43),(8,16))
        pen.mark(INK,(9,17),(31,28),(54,17))
        pen.mark(INK,(31,28),(31,53))
        pen.line(PALE,(20,13),(42,23),(42,31),width=4)
        pen.check(45,45)
    elif key in ("experiment_program", "frontier_program", "validated_research_dossier"):
        pen.plate((RED if key=="experiment_program" else BLUE),8,13,44,56,3)
        pen.shape(PALE,(16,6),(42,6),(54,18),(54,50),(16,50))
        pen.shape(STEEL,(41,6),(41,19),(54,19),edge=2)
        if key == "experiment_program":
            pen.line(TEAL,(24,38),(31,27),(37,34),(46,22),width=3)
            pen.oval(SUN,26,23,5,edge=2)
        elif key == "frontier_program":
            pen.star(SUN,35,30,15)
            pen.mark(INK,(25,44),(44,44),width=2.6)
        else:
            for level in (21,30,39):
                pen.mark(INK,(23,level),(35,level))
            pen.check(45,44)
    elif key == "frontier_expansion_project":
        pen.line(PALE,(15,9),(15,54),width=4)
        pen.shape(RED,(15,7),(57,17),(15,32))
        pen.line(TEAL,(7,55),(22,44),(35,52),(48,31),(57,48),width=5)
        pen.oval(SUN,25,17,5,edge=1.7)
    elif key == "orbital_power_calibration":
        pen.ring(BLUE,32,32,22)
        for side in (-1,1):
            pen.line(PALE,(32+side*15,32),(32+side*26,32),width=3)
            pen.line(PALE,(32,32+side*15),(32,32+side*26),width=3)
        pen.star(SUN,32,32,15)
    elif key == "access_fiber":
        pen.line(TEAL,(9,52),(18,30),(37,30),(43,12),width=9)
        pen.line(PALE,(10,52),(19,30),(38,30),(44,12),width=2,edge=0)
        pen.plate(TEAL,32,6,56,21,3)
        pen.mark(INK,(39,14),(48,14),width=4)
    elif key == "backbone_fiber":
        for index,color in enumerate((BLUE,TEAL,SUN)):
            pen.line(color,(10+index*13,52),(27+index*13,12),width=6)
        pen.plate(INK,10,25,54,39,3)
        for center in (18,32,46):
            pen.oval(PALE,center,32,3,edge=0)
    elif key == "fiber_junction":
        for end in ((32,8),(32,56),(8,32),(56,32)):
            pen.line(TEAL,(32,32),end,width=7)
        pen.shape(PALE,(32,11),(53,32),(32,53),(11,32))
        pen.oval(SUN,32,32,9)
    elif key == "industrial_control_stream":
        pen.line(TEAL,(7,33),(17,33),(25,13),(36,51),(44,33),(54,33),width=5)
        pen.shape(PALE,(44,20),(60,33),(44,46))
    elif key == "civic_knowledge_stream":
        pen.shape(PALE,(6,27),(32,37),(58,27),(58,49),(32,58),(6,49))
        pen.mark(INK,(32,37),(32,56))
        pen.line(TEAL,(16,20),(32,10),(48,20),width=4)
        pen.oval(SUN,32,25,7)
    elif key == "companion_provisions":
        for center,level in ((17,24),(44,22),(31,15),(30,30)):
            pen.oval(SUN,center,level,8)
        pen.shape(RED,(6,30),(58,30),(50,53),(14,53))
        pen.mark(PALE,(23,42),(41,42),width=5)
    elif key == "contract_coordination":
        pen.plate(PALE,18,7,48,56,4)
        for level in (16,23):
            pen.mark(INK,(25,level),(41,level))
        pen.line(TEAL,(9,43),(26,33),(38,41),width=9)
        pen.line(SUN,(55,33),(42,33),(31,44),width=7)
    elif key == "fleet_optimization":
        pen.line(TEAL,(10,44),(10,15),(46,15),width=4)
        pen.shape(SUN,(39,5),(58,15),(39,25))
        pen.plate(PALE,15,24,39,46)
        pen.shape(BLUE,(38,29),(49,29),(57,39),(57,46),(38,46))
        for center in (25,48):
            pen.oval(INK,center,49,7)
            pen.oval(PALE,center,49,3,edge=0)
    elif key == "orbital_lift_coordination":
        pen.oval(BLUE,30,43,23,14)
        pen.line(PALE,(32,45),(32,14),width=6)
        pen.line(SUN,(19,23),(32,10),(45,23),width=5)
        pen.mark(INK,(13,44),(23,47),(32,48),(48,44),width=2.7)
    elif key == "planetary_extraction":
        for level,color in ((45,RED),(34,SUN),(23,TEAL)):
            pen.shape(color,(5,level-5),(21,level+1),(43,level-1),(59,level-6),(59,level+6),(36,level+12),(5,level+8))
        pen.line(PALE,(32,8),(32,36),width=4)
        pen.line(PALE,(21,28),(32,39),(43,28),width=4)
    elif key == "precision_irrigation":
        pen.line(TEAL,(10,12),(53,12),width=5)
        pen.drop(BLUE,32,31,11)
        pen.leaf(31,57,20,-1)
        pen.leaf(32,57,20)
    elif key == "predictive_maintenance":
        pen.line(PALE,(13,50),(43,20),width=10)
        pen.shape(STEEL,(29,16),(37,7),(42,6),(41,18),(46,23),(57,19),(56,27),(47,34),(33,30))
        pen.oval(INK,14,49,4,edge=0)
        pen.line(TEAL,(7,24),(15,24),(20,13),(26,32),(33,24),width=3.5)
    else:
        raise ValueError(key)


def wheels(pen, centers, level, radius):
    for center in centers:
        pen.oval(INK,center,level,radius)
        pen.oval(PALE,center,level,radius*.49,edge=0)
        if radius >= 8:
            pen.oval(STEEL,center,level,radius*.22,edge=0)


def truck(pen, key):
    floating = "amphibious" in key
    pen.shape(TEAL if floating else SUN,(5,38),(12,19),(28,19),(28,45),(5,45))
    pen.shape(INK,(14,23),(23,23),(23,33),(10,33),edge=0)
    if key == "tank_hauler":
        pen.plate(BLUE,25,13,58,41,11)
        pen.drop(PALE,42,29,8)
    elif key == "dump_hauler":
        pen.shape(RED,(13,9),(28,9),(55,20),(49,42),(35,42),(23,19),(13,19))
        pen.mark(INK,(34,19),(46,24),width=3.5)
    elif key in ("hauler", "amphibious_hauler"):
        pen.shape(TEAL if floating else SUN,(23,14),(60,14),(53,39),(29,39))
        pen.mark(INK,(32,22),(50,22),width=3.1)
    else:
        raise ValueError(key)
    pen.plate(STEEL,6,37,57,46,2)
    wheels(pen,(17,46),45,9)
    if floating:
        pen.line(BLUE,(7,52),(19,55),(32,50),(45,55),(57,52),width=4)


def excavator(pen, key):
    floating=key=="amphibious_excavator"
    color=TEAL if floating else SUN
    pen.plate(STEEL,5,40,44,52,6)
    pen.mark(INK,(13,46),(35,46),width=3.5)
    pen.plate(color,6,24,33,41,2)
    pen.plate(COBALT,14,17,29,34,3)
    pen.line(color,(29,32),(42,10),(55,32),width=6)
    pen.oval(PALE,42,11,5)
    pen.shape(RED,(43,33),(58,29),(59,43),(41,43),(36,38))
    if floating:
        pen.line(BLUE,(8,53),(20,56),(33,52),(46,56),(57,53),width=3.4)
    else:
        pen.line(PALE,(8,13),(26,13),width=3)


def forestry(pen, planter):
    pen.plate(TEAL if planter else SUN,6,29,40,46,2)
    pen.plate(COBALT,10,18,28,38)
    pen.line(PALE,(9,18),(29,18),width=3.3)
    wheels(pen,(16,35),46,9)
    if planter:
        pen.line(PINE,(44,43),(44,25),width=4)
        pen.leaf(45,32,17,-1)
        pen.leaf(43,23,16)
        pen.line(SUN,(39,48),(55,48),width=3)
    else:
        pen.line(SUN,(30,32),(40,14),(50,32),width=5)
        pen.plate(RED,44,25,57,51,5)
        pen.oval(SUN,50,47,8)
        pen.oval(INK,50,47,3,edge=0)


def train(pen, key):
    family = key.split("_")[0]
    color = {"captains":SUN, "turbine":RED, "steam":STEEL, "fireless":TEAL, "electric":BLUE,
             "hydrogen":TEAL, "diesel":SUN, "nuclear":LILAC}[family]
    tender = "tender" in key
    second = key.endswith("_ii")
    if tender or key in ("nuclear_locomotive_reactor", "nuclear_locomotive_condenser"):
        if tender and family=="steam":
            if second:
                pen.plate(PALE,13,13,50,39,8)
                pen.drop(BLUE,32,29,8)
            else:
                pen.shape(STEEL,(8,34),(15,22),(24,20),(32,13),(43,21),(52,20),(56,35))
            pen.shape(BLUE if second else RUST,(6,29),(58,29),(53,45),(11,45))
        elif tender:
            pen.plate(RED,8,15,56,44,10)
            pen.fan(32,28,12)
        elif key.endswith("reactor"):
            pen.oval(LILAC,32,30,22)
            pen.plate(PALE,7,30,57,45,3)
            pen.ring(SUN,32,29,11)
        else:
            pen.plate(LILAC,7,16,57,45,4)
            for center in (20,44):
                pen.fan(center,28,10)
    elif family in ("steam","fireless","captains"):
        roof = 10 if second else 16
        pen.plate(RED if family=="steam" else color,36,roof,57,45,2)
        pen.plate(INK,42,roof+5,52,32)
        pen.line(PALE,(36,roof),(56,roof),width=3)
        if family != "fireless":
            pen.shape(color,(9,10),(25,10),(21,27),(14,27))
        pen.plate(color,7,24,41,45,8)
        pen.oval(PALE,15,34,9)
        if second:
            pen.oval(SUN,30,20,6)
        elif family == "captains":
            pen.star(SUN,30,21,12)
        elif family == "fireless":
            pen.plate(PALE,18,13,33,25,5)
    else:
        roof = 10 if second else 17
        pen.shape(color,(5,43),(5,33),(12,roof),(29,roof),(37,24),(57,24),(59,44))
        pen.shape(INK,(14,roof+5),(25,roof+5),(25,30),(10,30),edge=0)
        pen.mark(PALE,(11,37),(19,37),width=3.3)
        if family == "electric":
            pen.line(SUN,(33,22),(26,14),(36,8),(50,8),width=3)
            pen.shape(PALE,(42,18),(32,34),(41,34),(39,44),(52,26),(43,26))
        elif family == "hydrogen":
            pen.plate(TEAL,31,12,57,43,8)
            pen.drop(PALE,44,31,9)
        elif family == "diesel":
            pen.plate(STEEL,39,12,48,25,2)
            for center in (35,43,51):
                pen.mark(INK,(center,28),(center,37),width=3.6)
        elif family == "turbine":
            pen.fan(44,28,15)
        elif family == "nuclear":
            pen.ring(PALE,44,30,10)
        else:
            raise ValueError(key)
        if second:
            pen.line(PALE,(10,9),(27,9),width=4)
            pen.mark(PALE,(18,17),(18,28),width=2.8)
    pen.plate(INK,5,41,59,47,1)
    wheels(pen,(13,32,51) if second or family=="captains" else (16,47),47,8)
    if not tender and family in ("steam","captains"):
        pen.line(RED,(16,48),(48,48),width=2.8,edge=1.5)


def master(name):
    from island_architecture import DESIGNS
    from island_industry import FACTORIES

    pen = Pen()
    key = ALIASES.get(name, name)
    if key in DESIGNS:
        labs(pen, key)
    elif key in FACTORIES:
        industry(pen, key)
    elif key.startswith("autonomous_"):
        vehicle = key.removeprefix("autonomous_")
        if "locomotive" in vehicle or "tender" in vehicle:
            train(pen,vehicle)
        elif vehicle.endswith("hauler"):
            truck(pen,vehicle)
        elif vehicle.endswith("excavator"):
            excavator(pen,vehicle)
        elif vehicle in ("tree_planter","large_tree_harvester"):
            forestry(pen,vehicle=="tree_planter")
        else:
            raise ValueError(key)
    else:
        supplies(pen,key)
    return pen.finish()
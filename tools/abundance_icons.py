"""Flat authored symbols for the twelve new display identities."""

from PIL import Image, ImageDraw

from abundance_geometry import SITES


ICONS = (*SITES, "consignment", "care_parcel", "collection")
ROOT = "Assets/RecursiveIndustry/AbundanceIcons"
INK, PALE, TEAL, SUN, RED, GREEN, BLUE = "#13242f", "#eff4de", "#45dbcb", "#ffca4c", "#f58362", "#92d653", "#6fbfff"


def icon(key):
    image = Image.new("RGBA", (1024, 1024))
    pen = ImageDraw.Draw(image)

    def plate(color, left, top, right, bottom, round_shape=False):
        bounds = (left * 16, top * 16, right * 16, bottom * 16)
        if round_shape:
            pen.ellipse(bounds, fill=color, outline=INK, width=38)
        else:
            pen.rectangle(bounds, fill=color, outline=INK, width=38)

    def line(color, *points, width=4):
        coords = [(pos_x * 16, pos_y * 16) for pos_x, pos_y in points]
        pen.line(coords, fill=INK, width=16 * (width + 4), joint="curve")
        pen.line(coords, fill=color, width=16 * width, joint="curve")

    def cross():
        line(TEAL, (17, 32), (47, 32), width=10)
        line(TEAL, (32, 17), (32, 47), width=10)
        pen.rectangle((390, 438, 635, 585), fill=TEAL)

    if key == "research_foundry":
        for center in (20, 44):
            plate(TEAL, center-10, 18, center+10, 52)
            plate(RED, center-10, 12, center+10, 27, True)
        line(SUN, (6, 11), (58, 11))
        plate(PALE, 8, 39, 56, 54)
        line(INK, (18, 47), (46, 47), width=2)
    elif key == "industrial_harbor":
        line(SUN, (12, 51), (12, 12), (56, 12), width=6)
        line(PALE, (44, 14), (44, 30), width=3)
        plate(RED, 29, 27, 58, 44)
        line(TEAL, (6, 55), (56, 55))
    elif key == "reclamation":
        for offset, color in ((0, TEAL), (11, SUN), (22, GREEN)):
            line(color, (7, 34-offset), (32, 52-offset), (57, 34-offset), width=6)
    elif key == "research_campus":
        plate(TEAL, 12, 11, 52, 53, True)
        line(PALE, (7, 24), (57, 24))
        line(PALE, (7, 40), (57, 40))
        plate(SUN, 23, 23, 41, 41, True)
    elif key == "orbital_optics":
        plate(BLUE, 12, 12, 52, 52, True)
        plate(INK, 21, 21, 43, 43, True)
        plate(PALE, 23, 21, 33, 31, True)
        line(SUN, (5, 47), (59, 17), width=3)
    elif key == "metropolis":
        plate(PALE, 22, 8, 42, 54)
        plate(TEAL, 6, 24, 25, 54)
        plate(RED, 39, 18, 58, 54)
        for level in (19, 30, 41):
            line(INK, (29, level), (35, level), width=1)
    elif key == "preventive_care":
        plate(PALE, 6, 6, 58, 58, True)
        cross()
    elif key == "learning_hall":
        for center in (15, 32, 49):
            line(PALE, (center, 20), (center, 49), width=6)
        line(SUN, (6, 24), (32, 8), (58, 24), width=6)
        line(RED, (6, 52), (58, 52), width=6)
    elif key == "public_gardens":
        line(SUN, (32, 24), (32, 53), width=6)
        for center, top in ((20, 19), (44, 19), (32, 6)):
            plate(GREEN, center-14, top, center+14, top+26, True)
        line(TEAL, (14, 54), (50, 54))
    elif key == "consignment":
        plate(SUN, 6, 12, 58, 52)
        for center in (14, 50):
            line(RED, (center, 14), (center, 50), width=4)
        line(PALE, (21, 32), (42, 32))
        line(PALE, (32, 22), (42, 32), (32, 42))
    elif key == "care_parcel":
        plate(RED, 6, 10, 58, 54)
        cross()
    elif key == "collection":
        for offset, color in ((0, BLUE), (15, SUN), (30, TEAL)):
            plate(color, 9+offset, 13-offset//5, 24+offset, 54)
            line(PALE, (12+offset, 40), (21+offset, 40), width=2)
    else:
        raise ValueError(key)
    return image.resize((512, 512), Image.Resampling.LANCZOS)
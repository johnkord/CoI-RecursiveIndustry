"""Normalized belt and storage models for the Great Works products."""

import struct

from PIL import Image, ImageDraw

from abundance_geometry import Geometry, WHITE, DARK, STEEL, GOLD, RED, TEAL, BLUE, WOOD


ROOT = "Assets/RecursiveIndustry/AbundanceCargo"
PRODUCTS = {"consignment": "frontier_program", "care_parcel": "companion_provisions", "collection": "experiment_program"}
PALETTE = (WHITE, DARK, STEEL, GOLD, RED, TEAL, BLUE, WOOD)


def cargo(key, level):
    shape = Geometry(level)
    if key == "consignment":
        shape.box(GOLD, 0, 0, .89, .84, .65, -.31)
        shape.box(DARK, 0, 0, .96, .9, .09, -.4)
        for side in (-1, 1):
            shape.box(RED, side * .29, 0, .1, .89, .72, -.33)
            if level < 3:
                shape.box(STEEL, 0, side * .385, .94, .065, .07, .34)
            if level == 0:
                shape.box(WHITE, 0, side * .423, .26, .018, .17, -.06)
                shape.box(WOOD, side * .31, 0, .18, .85, .075, -.475)
    elif key == "care_parcel":
        shape.box(WHITE, 0, 0, .91, .78, .58, -.41)
        shape.box(RED, 0, 0, .97, .84, .14, .17)
        shape.box(DARK, 0, 0, .42, .12, .07, .403)
        for side in (-1, 1):
            shape.box(DARK, side * .18, 0, .06, .12, .13, .3)
            if level < 3:
                shape.box(TEAL, 0, side * .397, .36, .04, .105, -.17)
                shape.box(TEAL, 0, side * .397, .105, .04, .36, -.3)
            if level == 0:
                shape.box(STEEL, side * .35, 0, .09, .86, .15, .09)
    elif key == "collection":
        shape.box(WOOD, 0, 0, .94, .8, .12, -.43)
        for index, (color, height) in enumerate(((BLUE, .64), (GOLD, .73), (TEAL, .78))):
            center = (index - 1) * .29
            shape.box(color, center, 0, .265, .72, height, -.31)
            if level < 3:
                shape.box(WHITE, center, 0, .18, .59, .016, height - .31)
            if level == 0:
                for side in (-1, 1):
                    shape.box(WHITE, center, side * .364, .18, .016, .07, -.21)
    else:
        raise ValueError(key)
    return shape.faces["structure"]


def cargo_geometry(key, level):
    vertices, indices, positions = bytearray(), [], []
    for color, normal, points in cargo(key, level):
        offset = len(positions)
        tile = PALETTE.index(color)
        tangent = (normal[2], 0, -normal[0], 1) if normal[1] == 0 else (1, 0, 0, 1)
        for index, (point, uv) in enumerate(zip(points, ((.06, .06), (.06, .94), (.94, .94), (.94, .06)), strict=True)):
            positions.append(point)
            vertices.extend(struct.pack("<12f", *point, *normal, *tangent, (tile % 4 + uv[0]) / 4, (tile // 4 + uv[1]) / 2))
            if index > 1:
                indices.extend((offset, offset + index - 1, offset + index))
    return bytes(vertices), struct.pack(f"<{len(indices)}H", *indices), positions


def texture(key):
    if key == "cargo-normals":
        image = Image.new("RGBA", (512, 512), (255, 128, 128, 128))
    elif key == "cargo-smoothmetal":
        image = Image.new("RGBA", (512, 512), (46, 0, 0, 86))
        ImageDraw.Draw(image).rectangle((256, 0, 383, 255), fill=(185, 0, 0, 162))
    else:
        image = Image.new("RGB", (512, 512))
        pen = ImageDraw.Draw(image)
        for tile, color in enumerate(PALETTE):
            left, top = (tile % 4) * 128, (tile // 4) * 256
            base = bytes.fromhex(color)
            trim = tuple(int(value * .7) for value in base)
            pen.rectangle((left, top, left + 127, top + 255), fill=tuple(base))
            if key == "consignment" and color == GOLD:
                for offset in range(30, 244, 30):
                    pen.line((left + 8, top + offset, left + 120, top + offset), fill=trim, width=4)
            elif key == "collection" and color in (BLUE, TEAL, GOLD):
                for offset in (25, 37, 217):
                    pen.line((left + 7, top + offset, left + 121, top + offset), fill="#EAE9B4", width=5)
            elif key == "care_parcel" and color == WHITE:
                pen.rectangle((left + 32, top + 108, left + 96, top + 148), fill="#298F91")
                pen.rectangle((left + 54, top + 63, left + 74, top + 193), fill="#298F91")
    levels = [image.tobytes()]
    while image.width > 1:
        image = image.resize((image.width // 2, image.height // 2), Image.Resampling.BOX)
        levels.append(image.tobytes())
    return b"".join(levels)
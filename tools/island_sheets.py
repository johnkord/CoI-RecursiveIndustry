"""Orthographic software proofs from decoded player-bundle buffers."""

from io import BytesIO
from math import ceil

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from build_abundance_assets import require
from island_icons import ALIASES


RESAMPLE = Image.Resampling.LANCZOS
PAPER, DARK, ACCENT = "#e4ebe8", "#162e36", "#278879"
LABELS = {
    "ai_operations_i": "AI Operations I", "ai_operations_ii": "AI Operations II", "ai_operations_iii": "AI Operations III",
    "precision_metals_works": "Aluminum Works", "electronics_integration": "Electronics Integration",
    "sensor_guided_greenhouse": "Sensor-Guided Greenhouse", "planetary_coordination_center": "Planetary Coordination Center",
    "capital_fabrication_matrix": "Capital Fabrication Matrix", "autonomous_construction_nexus": "Construction Nexus",
    "autonomous_microchip_complex": "Microchip Complex", "nuclear_fuel_fabrication_cell": "Nuclear Fuel Fabrication",
}


def png(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def raster(color, depth, triangle, tint, glass=False):
    left, top = np.maximum(0, np.floor(triangle[:,:2].min(axis=0)).astype(int))
    right, bottom = np.minimum(depth.shape[::-1],np.ceil(triangle[:,:2].max(axis=0)).astype(int))
    if right <= left or bottom <= top:
        return
    origin, first, second = triangle
    along, down, near = first-origin
    across, rise, far = second-origin
    determinant = along*rise - down*across
    if abs(determinant) < 1e-7:
        return
    rows, columns = np.ogrid[top:bottom,left:right]
    delta_x, delta_y = columns+.5-origin[0], rows+.5-origin[1]
    alpha = (delta_x*rise-delta_y*across)/determinant
    beta = (along*delta_y-down*delta_x)/determinant
    distance = origin[2]+near*alpha+far*beta
    buffer = depth[top:bottom,left:right]
    visible = (alpha>=0) & (beta>=0) & (alpha+beta<=1) & (distance>=buffer)
    target = color[top:bottom,left:right]
    if glass:
        target[visible] = target[visible]*.76 + np.array([119,191,199,255])*.24
    else:
        target[visible] = tint
    buffer[visible] = distance[visible]


def render(parts):
    width, height = 1260, 900
    forward = np.array([.46,.63,-.68])
    forward /= np.linalg.norm(forward)
    right = np.cross(forward,[0,1,0])
    right /= np.linalg.norm(right)
    project = np.stack((right,np.cross(forward,right),forward),axis=1)
    points = np.concatenate([part[0] for part in parts.values()]) @ project
    low, high = points[:,:2].min(axis=0), points[:,:2].max(axis=0)
    scale = min((width-86)/(high[0]-low[0]),(height-76)/(high[1]-low[1]))
    origin = (np.array([width,height]) - (high+low)*scale)/2
    pixels = np.zeros((height,width,4),dtype=np.uint8)
    depth = np.full((height,width),-np.inf)
    for positions, triangles, normals, colors, material in sorted(parts.values(),key=lambda part:part[-1]=="greenhouse_glazing"):
        vertices = positions @ project
        vertices[:,:2] = vertices[:,:2]*scale + origin
        glass = material == "greenhouse_glazing"
        active = triangles if glass else triangles[normals[triangles[:,0]] @ forward > 1e-6]
        shade = .66 + normals @ [-.31,.43,-.23]
        if material == "building_windows":
            shade[:] = 1.05
        if material == "building_sign":
            colors = np.tile([.94,.89,.68],(len(positions),1))
        tints = np.column_stack((np.clip(255*colors*shade[:,None],0,255),np.full(len(positions),255))).astype(np.uint8)
        for indices in active:
            raster(pixels,depth,vertices[indices],tints[indices[0]],glass)
    image = Image.fromarray(pixels).resize((840,600),RESAMPLE)
    visible = sum(image.getchannel("A").histogram()[64:])
    require(visible > 7200, "Blank decoded mesh")
    return image, visible


def label(key):
    words = key.removeprefix("autonomous_").split("_")
    names = {"ai":"AI", "i":"I", "ii":"II", "iii":"III", "captains":"Captain's"}
    return LABELS.get(key, " ".join(names.get(word, word.title()) for word in words))


def heading(width, height, title, subject):
    image = Image.new("RGB",(width,height),PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0,0,width,75),fill=DARK)
    draw.rectangle((0,0,10,75),fill="#ffbb48")
    draw.text((28,18),"RECURSIVE INDUSTRY   /   "+title,font=ImageFont.load_default(size=29),fill="#f5faf4")
    draw.text((width-28,26),subject,anchor="ra",font=ImageFont.load_default(size=18),fill="#90dbc9")
    return image,draw


def gallery(models, icons):
    columns, width, height = 5,340,258
    image,draw = heading(width*columns,76+height*ceil(len(models)/columns),"ISLAND WORKS",
                         "55 buildings     /     Bundle geometry, not in-game captures")
    labels = {ALIASES.get(name,name):image for name,image in icons.items()}
    font = ImageFont.load_default(size=17)
    for index,(key,preview) in enumerate(models.items()):
        left,top = index%columns*width,76+index//columns*height
        if (index//columns)%2:
            draw.rectangle((left,top,left+width,top+height),fill="#d5e1e0")
        tile = preview.crop(preview.getbbox())
        tile.thumbnail((width-40,height-75),RESAMPLE)
        offset = (left+(width-tile.width)//2,top+103-tile.height//2)
        mask = tile.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda value:value*.21)
        image.paste(DARK,(offset[0]+3,offset[1]+7,offset[0]+3+tile.width,offset[1]+7+tile.height),mask)
        image.paste(tile,offset,tile)
        symbol = labels[key].resize((43,43),RESAMPLE)
        image.paste(symbol,(left+19,top+202),symbol)
        text = label(key)
        face = font if font.getlength(text) < width-85 else ImageFont.load_default(size=15)
        draw.text((left+71,top+214),text,font=face,fill=DARK)
    return image


def icon_sheet(images, gray=False):
    columns, width, height = 7,236,103
    mode = "Grayscale" if gray else "Color"
    image,draw = heading(columns*width,76+ceil(len(images)/columns)*height,"ICON INDEX",
                         f"105 symbols     /     {mode}     /     24, 32, 48 px")
    for index,(key,source) in enumerate(images.items()):
        left, top = index%columns*width,76+index//columns*height
        name = label(ALIASES.get(key,key)).replace("Locomotive", "Loco").replace("Amphibious", "Amphib.")
        font=ImageFont.load_default(size=13)
        require(font.getlength(name) < width-12, "Proof label too long: " + name)
        draw.text((left+width//2,top+9),name,font=font,fill=DARK,anchor="ma")
        if gray:
            mono = ImageOps.grayscale(source).convert("RGBA")
            mono.putalpha(source.getchannel("A"))
            source = mono
        for offset,back in ((0,"#f5f7f2"),(118,"#233038")):
            draw.rectangle((left+offset,top+31,left+offset+117,top+94),fill=back)
            for center,side in ((16,24),(47,32),(91,48)):
                tile = source.resize((side,side),RESAMPLE)
                image.paste(tile,(left+offset+center-side//2,top+63-side//2),tile)
    return image
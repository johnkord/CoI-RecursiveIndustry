"""Author original landmarks from owned prefab scaffolds. No game installation required."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import struct

import UnityPy
from PIL import Image, ImageDraw, ImageFont
from UnityPy.files.SerializedFile import SerializedType
from UnityPy.streams import EndianBinaryReader

import abundance_cargo as cargo
from abundance_geometry import SITES, design
from abundance_icons import ICONS, ROOT as ICON_ROOT, icon


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mods/RecursiveIndustry"
BUNDLES = MOD / "AssetBundles"
ART = ROOT / "art/RecursiveIndustry/Abundance"
SHARED = "buildings_cfa7"
VERTEX = struct.Struct("<12f")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(payload):
    return hashlib.sha256(payload).hexdigest().upper()


def bundle_name(path):
    return path.replace("\\", "/").split("/")[-1].split(".")[0].lower() + "_" + hashlib.md5(path.encode()).hexdigest()[:4]


def prefab_path(key):
    return f"Assets/RecursiveIndustry/Landmarks/{key}.prefab"


def objects(file, kind):
    return [item for item in file.objects.values() if item.type.name == kind]


def vector(values):
    return dict(zip("xyz", values))


def cabinet(key):
    return "CAB-" + hashlib.sha256(("RecursiveIndustry/0.32.0b/" + key).encode()).hexdigest()[:32]


def stream_texture(texture, pixels, content, name, stream):
    require(len(content) == pixels["m_CompleteImageSize"], "Wrong texture byte count: " + pixels["m_Name"])
    stream.extend(bytes(-len(stream) % 16))
    pixels["image data"] = b""
    source = cabinet(name)
    pixels["m_StreamData"] = {"offset": len(stream), "size": len(content), "path": f"archive:/{source}/{source}.resS"}
    texture.save_typetree(pixels)
    stream.extend(content)


class EditorType:
    def __init__(self, file, reader):
        start = reader.Position
        self.metadata = SerializedType(reader, file, False)
        self.payload = reader.bytes[start:reader.Position]

    def write(self, file, writer, is_ref_type):
        require(not is_ref_type, "Unexpected reference type in mod-owned template")
        writer.write_bytes(self.payload)


def editor_types(file):
    require(file.header.version == 22 and file.header.endian == "<", "Expected Windows Unity serialized format 22")
    reader = EndianBinaryReader(file.reader.bytes, endian=file.header.endian)
    reader.Position = 48
    require(reader.read_string_to_null() == file.unity_version and reader.read_int() == 19 and reader.read_boolean(),
            "Editor type tree missing or wrong platform")
    return [EditorType(file, reader) for _ in range(reader.read_int())]


class AlignedObject:
    def __init__(self, item):
        self.item = item

    def write(self, header, metadata, data):
        data.align_stream(16)
        self.item.write(header, metadata, data)
        self.end = data.Position


def editor_layout(file, mesh_source=None):
    types = editor_types(file)
    if mesh_source is not None:
        types.append(editor_types(mesh_source.assets_file)[mesh_source.type_id])
    require([entry.metadata.class_id for entry in types] == [entry.class_id for entry in file.types], "Editor schema changed")
    previous_types, previous_objects = file.types, file.objects
    try:
        file.types = types
        file.objects = {index: AlignedObject(item) for index, item in sorted(previous_objects.items())}
        data = bytearray(file.save())
        recorded_size, data_offset = struct.unpack_from(">QQ", data, 24)
        final_size = data_offset + next(reversed(file.objects.values())).end
        require(recorded_size == len(data) and 0 <= recorded_size - final_size < 8 and not any(data[final_size:]),
            "Unexpected serialized file padding")
        struct.pack_into(">Q", data, 24, final_size)
        serialized = EndianBinaryReader(bytes(data[:final_size]))
        serialized.flags = file.flags
        return serialized
    finally:
        file.types, file.objects = previous_types, previous_objects


def assemble(bundle, file, key, container, stream=None, mesh_source=None):
    header, = objects(file, "AssetBundle")
    container["m_Name"] = container["m_AssetBundleName"] = key
    container["m_Container"].sort(key=lambda entry: entry[0])
    pointers = container["m_PreloadTable"]
    for _, record in container["m_Container"]:
        start = record["preloadIndex"]
        end = start + record["preloadSize"]
        pointers[start:end] = sorted(pointers[start:end], key=lambda value: (-value["m_FileID"], value["m_PathID"]))
    header.save_typetree(container)
    file.name = cabinet(key)
    bundle.files = {file.name: editor_layout(file, mesh_source)}
    if stream:
        resource = EndianBinaryReader(bytes(stream))
        resource.flags = 0
        bundle.files[file.name + ".resS"] = resource
    payload = bundle.save(packer="original")
    packed = UnityPy.load(payload).file
    serialized = packed.files[file.name]
    require(list(serialized.objects) == sorted(serialized.objects), "Unsorted Unity object table: " + key)
    require(all(obj.byte_start % 16 == 0 for obj in serialized.objects.values()), "Unaligned object: " + key)
    require(packed.dataflags == bundle.dataflags, "Bundle format differs from original: " + key)
    if stream:
        require(packed.files[file.name + ".resS"].Length == len(stream), "Missing texture stream: " + key)
    return payload


def mesh_data(faces):
    vertices, indices, positions = bytearray(), [], []
    for color, normal, points in faces:
        rgb = tuple(value / 255 for value in bytes.fromhex(color))
        offset = len(positions)
        for index, point in enumerate(points):
            positions.append(point)
            vertices.extend(VERTEX.pack(*point, *normal, *rgb, 1, point[0], point[2]))
            if index > 1:
                indices.extend((offset, offset + index - 1, offset + index))
    columns = list(zip(*positions))
    bounds = {"m_Center": vector((min(column) + max(column)) / 2 for column in columns),
              "m_Extent": vector((max(column) - min(column)) / 2 for column in columns)}
    return bytes(vertices), struct.pack(f"<{len(indices)}I", *indices), bounds


def clone_reader(template):
    item = object.__new__(type(template))
    vars(item).update(vars(template))
    return item


def mesh(template, file, identifier, name, faces):
    item = clone_reader(template)
    item.assets_file = file
    item.type_id = len(file.types) - 1
    item.path_id = identifier
    require(identifier not in file.objects, "Duplicate local mesh id")
    file.objects[identifier] = item
    data = template.read_typetree()
    vertices, triangles, bounds = mesh_data(faces)
    require(data["m_IndexFormat"] == 1 and len(data["m_VertexData"]["m_DataSize"]) == data["m_VertexData"]["m_VertexCount"] * VERTEX.size,
            "The owned mesh layout changed")
    data["m_Name"] = name
    data["m_VertexData"].update(m_VertexCount=len(vertices) // VERTEX.size, m_DataSize=vertices)
    data["m_IndexBuffer"] = list(triangles)
    data["m_SubMeshes"][0].update(indexCount=len(triangles) // 4, vertexCount=len(vertices) // VERTEX.size, localAABB=bounds)
    data["m_LocalAABB"] = bounds
    item.save_typetree(data)


def prefab(key, template):
    source = "pilot_science_complex_3b0b" if key == "research_foundry" else "medical_chemistry_complex_f2d7"
    bundle = UnityPy.load((BUNDLES / source).read_bytes()).file
    file, = bundle.files.values()
    file.types.append(template.serialized_type)
    header, = objects(file, "AssetBundle")
    container = header.read_typetree()
    path = prefab_path(key)
    reference = container["m_Container"][0][1]
    container["m_Container"] = [(path.lower(), reference)]
    root = file.objects[reference["asset"]["m_PathID"]]
    root.save_typetree({**root.read_typetree(), "m_Name": key})
    levels = [design(key, detail) for detail in range(3)]
    local = set()
    for part in objects(file, "MeshFilter"):
        data = part.read_typetree()
        child = file.objects[data["m_GameObject"]["m_PathID"]].read_typetree()
        if child["m_Name"] == "sign":
            transform = file.objects[child["m_Component"][0]["component"]["m_PathID"]]
            placement = transform.read_typetree()
            placement["m_LocalPosition"] = vector((0, -.92, -.64))
            transform.save_typetree(placement)
            continue
        layer, rung = child["m_Name"].split("_lod")
        identifier = data["m_Mesh"]["m_PathID"]
        local.add(identifier)
        mesh(template, file, identifier, key + "_" + child["m_Name"], levels[int(rung)][layer])
        data["m_Mesh"]["m_FileID"] = 0
        part.save_typetree(data)
    for pointer in container["m_PreloadTable"]:
        if pointer["m_FileID"] == 1 and pointer["m_PathID"] in local:
            pointer["m_FileID"] = 0
    width, height, depth = SITES[key]
    center = vector((0, height / 2, 0))
    collider, = objects(file, "BoxCollider")
    collider.save_typetree({**collider.read_typetree(), "m_Center": center, "m_Size": vector((width - .4, height, depth - .4))})
    group, = objects(file, "LODGroup")
    group.save_typetree({**group.read_typetree(), "m_LocalReferencePoint": center, "m_Size": max(width, height, depth)})
    return assemble(bundle, file, bundle_name(path), container, mesh_source=template)


def check_prefab(key, payload, shared):
    environment = UnityPy.load(payload)
    file, = environment.file.files.values()
    header, = objects(file, "AssetBundle")
    record = header.read_typetree()
    require(record["m_AssetBundleName"] == bundle_name(prefab_path(key)) and record["m_Dependencies"] == [SHARED], "Wrong bundle dependency")
    require(list(environment.container) == [prefab_path(key).lower()], "Wrong player asset path")
    require(len(file.externals) == 1 and file.externals[0].path.endswith('/' + shared.name), "Unknown external asset reference")
    for pointer in record["m_PreloadTable"]:
        target = (file, shared)[pointer["m_FileID"]]
        require(pointer["m_PathID"] in target.objects, "Unresolvable preload reference")
    root = record["m_Container"][0][1]["asset"]["m_PathID"]
    collider, = objects(file, "BoxCollider")
    group, = objects(file, "LODGroup")
    require(collider.read_typetree()["m_GameObject"]["m_PathID"] == root, "Missing root picking collider")
    levels = group.read_typetree()["m_LODs"]
    require(len(levels) == 3, "Missing detail level")
    for detail, level in enumerate(levels):
        expected = [f"structure_lod{detail}", f"illumination_lod{detail}"]
        if key == "research_foundry":
            expected.append("sign")
        renderers = [file.objects[part["renderer"]["m_PathID"]].read_typetree() for part in level["renderers"]]
        actual = [file.objects[renderer["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"] for renderer in renderers]
        require(actual == expected, "Missing or misplaced LOD renderer: " + key)
    names = {obj.read_typetree()["m_Name"] for obj in objects(file, "GameObject")}
    require(key in names and ("sign" in names) == (key == "research_foundry"), "Foundry sign or root mismatch")
    meshes = {item.path_id: item.read_typetree() for item in objects(file, "Mesh")}
    require(len(meshes) == 6, "Missing authored mesh")
    width, height, depth = SITES[key]
    counts = [0, 0, 0]
    for part in objects(file, "MeshFilter"):
        data = part.read_typetree()
        child = file.objects[data["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
        ref = data["m_Mesh"]
        if child == "sign":
            require(ref["m_FileID"] == 1 and ref["m_PathID"] in shared.objects, "Sign mesh missing")
            continue
        model = meshes[ref["m_PathID"]]
        layer, detail = child.split("_lod")
        require(ref["m_FileID"] == 0 and model["m_Name"] == key + "_" + child, "Mesh points at another building")
        vertices, indices, _ = mesh_data(design(key, int(detail))[layer])
        require(model["m_VertexData"]["m_DataSize"] == vertices and bytes(model["m_IndexBuffer"]) == indices, "Lost geometry in bundle")
        counts[int(detail)] += len(indices) // 12
        for pos_x, pos_y, pos_z, *_ in VERTEX.iter_unpack(vertices):
            require(abs(pos_x) <= width / 2 and 0 <= pos_y <= height and abs(pos_z) <= depth / 2, "Model overhang: " + key)
    require(6000 >= counts[0] > counts[1] > counts[2] > 0 and counts[2] <= .65 * counts[0], "Invalid LOD triangle reduction")
    return counts


def symbols():
    bundle = UnityPy.load((BUNDLES / "uiicons_5287").read_bytes()).file
    file = next(iter(bundle.files.values()))
    header, = objects(file, "AssetBundle")
    container = header.read_typetree()
    sprites = sorted(objects(file, "Sprite"), key=lambda item: item.path_id)
    retain = {header.path_id: header}
    preload, entries = [], []
    name = bundle_name(ICON_ROOT.replace("/", "\\"))
    stream = bytearray()
    for key, sprite in zip(sorted(ICONS), sprites):
        path = f"{ICON_ROOT}/{key}.png"
        data = sprite.read_typetree()
        render = data["m_RD"]
        texture = file.objects[render["texture"]["m_PathID"]]
        pixels = texture.read_typetree()
        require((pixels["m_TextureFormat"], pixels["m_MipCount"], pixels["m_Width"], pixels["m_Height"]) == (4, 1, 512, 512), "Unexpected icon format")
        pixels["m_Name"] = data["m_Name"] = key
        stream_texture(texture, pixels, icon(key).transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(), name, stream)
        guid = struct.unpack("<4I", hashlib.sha256(path.encode()).digest()[:16])
        data["m_RenderDataKey"] = ({f"data[{index}]": value for index, value in enumerate(guid)}, 21300000)
        data["m_PhysicsShape"] = []
        render["textureRect"] = data["m_Rect"]
        render["textureRectOffset"] = {"x": 0.0, "y": 0.0}
        render["settingsRaw"] = 0
        render["m_SubMeshes"][0].update(indexCount=6, vertexCount=4)
        render["m_IndexBuffer"] = list(struct.pack("<6H", 0, 1, 2, 0, 2, 3))
        corners = ((0, 0), (0, 1), (1, 1), (1, 0))
        positions = b"".join(struct.pack("<3f", (pos_x-.5)*5.12, (pos_y-.5)*5.12, 0) for pos_x, pos_y in corners)
        coords = b"".join(struct.pack("<2f", *corner) for corner in corners)
        render["m_VertexData"].update(m_VertexCount=4, m_DataSize=positions + coords)
        sprite.save_typetree(data)
        start = len(preload)
        for item in (texture, sprite):
            retain[item.path_id] = item
            pointer = {"m_FileID": 0, "m_PathID": item.path_id}
            preload.append(pointer)
            entries.append((path.lower(), {"preloadIndex": start, "preloadSize": 2, "asset": pointer}))
    file.objects = retain
    container.update(m_PreloadTable=preload, m_Container=entries)
    payload = assemble(bundle, file, name, container, stream)
    loaded = UnityPy.load(payload)
    require(set(loaded.container) == {f"{ICON_ROOT}/{key}.png".lower() for key in ICONS}, "Icon inventory changed")
    for item in loaded.objects:
        if item.type.name == "Texture2D":
            image = item.read()
            require(image.image.tobytes() == icon(image.m_Name).tobytes(), "Wrong bundled pixels: " + image.m_Name)
        if item.type.name == "Sprite":
            data = item.read_typetree()
            image = item.assets_file.objects[data["m_RD"]["texture"]["m_PathID"]]
            require(image.read_typetree()["m_Name"] == data["m_Name"], "Wrong sprite binding")
    return name, payload


def cargo_bundle():
    bundle = UnityPy.load((BUNDLES / "world_7fef").read_bytes()).file
    file = next(iter(bundle.files.values()))
    header, = objects(file, "AssetBundle")
    container = header.read_typetree()
    name = bundle_name(cargo.ROOT.replace("/", "\\"))
    records, preload, stream = [], [], bytearray()
    selected = {header.path_id: header}
    paths = {key + f"-lod{level}.obj": (target + f"-LOD{level}.obj", target, level)
             for target, key in cargo.PRODUCTS.items() for level in range(5)}
    for target, key in cargo.PRODUCTS.items():
        paths[key + "-albedo.png"] = (target + "-albedo.png", target, None)
    for key in ("cargo-normals", "cargo-smoothmetal"):
        paths[key + ".png"] = (key + ".png", key, None)
    ranges = {}
    for path, record in container["m_Container"]:
        source = path.rsplit("/", 1)[-1]
        if source not in paths:
            continue
        filename, key, level = paths[source]
        if source not in ranges:
            start = record["preloadIndex"]
            values = container["m_PreloadTable"][start:start + record["preloadSize"]]
            ranges[source] = len(preload)
            preload.extend(values)
            for pointer in values:
                if pointer["m_FileID"]:
                    continue
                identifier = pointer["m_PathID"]
                item = file.objects[identifier]
                selected[identifier] = item
                if item.type.name == "GameObject" and identifier == record["asset"]["m_PathID"]:
                    item.save_typetree({**item.read_typetree(), "m_Name": filename[:-4]})
                elif item.type.name == "Texture2D":
                    pixels = item.read_typetree()
                    pixels["m_Name"] = filename[:-4]
                    require(pixels["m_MipCount"] == 10 and pixels["m_TextureFormat"] == (4 if key.startswith("cargo-") else 3), "Cargo texture format changed")
                    stream_texture(item, pixels, cargo.texture(key), name, stream)
                elif item.type.name == "Mesh":
                    model = item.read_typetree()
                    require(model["m_IndexFormat"] == 0 and model["m_IsReadable"] and not model["m_StreamData"]["size"], "Cargo needs readable inline meshes")
                    vertices, indices, positions = cargo.cargo_geometry(key, level)
                    columns = list(zip(*positions))
                    bounds = {"m_Center": vector((max(axis) + min(axis)) / 2 for axis in columns),
                              "m_Extent": vector((max(axis) - min(axis)) / 2 for axis in columns)}
                    model["m_Name"] = filename[:-4]
                    model["m_VertexData"].update(m_VertexCount=len(positions), m_DataSize=vertices)
                    model["m_IndexBuffer"] = list(indices)
                    model["m_SubMeshes"][0].update(indexCount=len(indices) // 2, vertexCount=len(positions), localAABB=bounds)
                    model["m_LocalAABB"] = bounds
                    item.save_typetree(model)
        records.append((f"{cargo.ROOT}/{filename}".lower(), {**record, "preloadIndex": ranges[source]}))
    require(set(ranges) == set(paths), "Missing original cargo record templates")
    file.objects = selected
    container.update(m_Container=records, m_PreloadTable=preload)
    payload = assemble(bundle, file, name, container, stream)
    loaded = UnityPy.load(payload)
    require(set(loaded.container) == {f"{cargo.ROOT}/{value[0]}".lower() for value in paths.values()}, "Unexpected transport model inventory")
    stored = next(iter(loaded.file.files.values()))
    meshes = {item.read_typetree()["m_Name"]: item.read_typetree() for item in objects(stored, "Mesh")}
    for key in cargo.PRODUCTS:
        for level in range(5):
            vertices, indices, positions = cargo.cargo_geometry(key, level)
            model = meshes[f"{key}-LOD{level}"]
            require(model["m_IsReadable"] and model["m_VertexData"]["m_DataSize"] == vertices and bytes(model["m_IndexBuffer"]) == indices,
                    "Cargo did not round trip: " + key)
            require(all(abs(value) <= .5 for point in positions for value in point), "Oversize cargo: " + key)
    for item in objects(stored, "Texture2D"):
        data = item.read_typetree()
        key = data["m_Name"].removesuffix("-albedo")
        require(item.read().get_image_data() == cargo.texture(key), "Cargo mipmap mismatch: " + key)
    return name, payload, sorted(value[0] for value in paths.values())


def preview(key):
    import numpy as np

    extent = 620
    width, _, depth = SITES.get(key, (1.1, 1, 1.1))
    scale = extent / ((width + depth) * .79)
    color = np.zeros((extent, extent, 4), dtype=np.uint8)
    zbuffer = np.full((extent, extent), -np.inf)
    model = design(key, 0) if key in SITES else {"structure": cargo.cargo(key, 0)}
    for group, faces in model.items():
        for tint, normal, vertices in faces:
            face = np.asarray(vertices)
            camera = np.array([.46, .61, -.64])
            if np.dot(camera, normal) <= 0:
                continue
            shade = 1 if group == 'illumination' else .63 + .41 * np.dot([-.18, .81, -.55], normal)
            pixel = [*np.clip(np.array(tuple(bytes.fromhex(tint))) * shade, 0, 255), 255]
            coords = np.stack((face @ [.81, 0, .58] * scale + extent * .5,
                               face @ [.35, -.79, -.49] * scale + extent * (.64 if key in SITES else .5), face @ camera), axis=1)
            for index in range(2, len(coords)):
                triangle = coords[[0, index-1, index]]
                left, top = np.maximum(0, np.floor(triangle[:, :2].min(axis=0)).astype(int))
                right, bottom = np.minimum(extent, np.ceil(triangle[:, :2].max(axis=0)).astype(int))
                if left >= right or top >= bottom:
                    continue
                origin, first, second = triangle
                horizontal, vertical, zfirst = first - origin
                side, rise, zsecond = second - origin
                determinant = horizontal * rise - vertical * side
                if abs(determinant) < 1e-8:
                    continue
                rows, columns = np.mgrid[top:bottom, left:right]
                delta_x, delta_y = columns + .5 - origin[0], rows + .5 - origin[1]
                alpha = (delta_x * rise - delta_y * side) / determinant
                beta = (horizontal * delta_y - vertical * delta_x) / determinant
                distance = origin[2] + zfirst * alpha + zsecond * beta
                buffer = zbuffer[top:bottom, left:right]
                active = (alpha >= 0) & (beta >= 0) & (alpha + beta <= 1) & (distance >= buffer)
                buffer[active] = distance[active]
                color[top:bottom, left:right][active] = pixel
    image = Image.fromarray(color)
    require(image.getbbox() is not None, "Blank model: " + key)
    return image.crop(image.getbbox())


def gallery():
    sheet = Image.new("RGB", (1200, 1374), "#e2ebe8")
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.load_default(size=26)
    label = ImageFont.load_default(size=18)
    draw.text((32, 20), "RECURSIVE INDUSTRY     /     AGE OF ABUNDANCE", font=title, fill="#163832")
    draw.text((1165, 26), "Geometry preview  /  Not an in-game capture", anchor="ra", font=label, fill="#276353")
    for index, key in enumerate(SITES):
        left, top = index % 3 * 400, 64 + index // 3 * 308
        model = preview(key)
        model.thumbnail((345, 237), Image.Resampling.LANCZOS)
        sheet.paste(model, (left + 200 - model.width // 2, top + 244 - model.height), model)
        symbol = icon(key).resize((42, 42), Image.Resampling.LANCZOS)
        sheet.paste(symbol, (left + 40, top + 255), symbol)
        draw.text((left + 95, top + 265), key.replace('_', ' ').title(), font=label, fill="#193c37")
    for index, (key, name) in enumerate(zip(cargo.PRODUCTS, ("Harbor Consignment", "Preventive Care Parcel", "Public Collection"), strict=True)):
        model = preview(key)
        model.thumbnail((220, 158), Image.Resampling.LANCZOS)
        center = 200 + index * 400
        sheet.paste(model, (center - model.width // 2, 1162 - model.height), model)
        draw.text((center, 1182), name, anchor="ma", font=label, fill="#193c37")
    draw.rectangle((0, 1226, 1200, 1299), fill="#1a2731")
    draw.rectangle((0, 1300, 1200, 1374), fill="#f4f5ee")
    for index, key in enumerate(ICONS):
        image = icon(key)
        for size, top in ((24, 1251), (32, 1320)):
            symbol = image.resize((size, size), Image.Resampling.LANCZOS)
            sheet.paste(symbol, (50 + index * 100 - size // 2, top), symbol)
    buffer = io.BytesIO()
    sheet.save(buffer, format="PNG")
    return buffer.getvalue()


def generate():
    for source_name in ("uiicons_5287", "pilot_science_complex_3b0b", "medical_chemistry_complex_f2d7", "world_7fef"):
        original = next(iter(UnityPy.load((BUNDLES / source_name).read_bytes()).file.files.values()))
        require(editor_layout(original).bytes == original.reader.bytes, "Changed original serialized data: " + source_name)
    source = UnityPy.load((BUNDLES / SHARED).read_bytes())
    shared, = source.file.files.values()
    template = next(obj for obj in objects(shared, "Mesh") if obj.read_typetree()["m_Name"] == "medical_chemistry_complex_structure_lod0")
    bundles, entries = {}, {}
    for key in SITES:
        payload = prefab(key, template)
        counts = check_prefab(key, payload, shared)
        name = bundle_name(prefab_path(key))
        print(name, counts, len(payload))
        bundles[name] = payload
        entries[name] = {"key": key, "triangles": counts, "prefab": prefab_path(key), "dependencies": [SHARED]}
    name, payload = symbols()
    print(name, len(ICONS), "icons", len(payload))
    bundles[name] = payload
    entries[name] = {"icons": [f"{ICON_ROOT}/{key}.png" for key in ICONS], "dependencies": []}
    name, payload, paths = cargo_bundle()
    print(name, len(paths), "cargo assets", len(payload))
    bundles[name] = payload
    entries[name] = {"cargo": [f"{cargo.ROOT}/{path}" for path in paths], "dependencies": []}
    for name, payload in bundles.items():
        entries[name].update(sha256=digest(payload), size_bytes=len(payload))
    manifest = {"schema": 1, "scope": "Authored meshes, binary round-trip and software preview only", "bundles": entries}
    return {**{BUNDLES / name: payload for name, payload in bundles.items()},
            ART / "asset-manifest.json": (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode(),
            ART / "gallery.png": gallery()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    options = parser.parse_args()
    for path, payload in generate().items():
        if options.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists() or path.read_bytes() != payload:
                path.write_bytes(payload)
        require(path.read_bytes() == payload, "Stale generated asset: " + str(path))
    print("PASS: nine verified prefab structures, twelve sprite identities and three five-level cargo models")
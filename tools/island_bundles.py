"""Re-author the four mod-owned shared bundles and their original prefab bindings."""

import json
from copy import deepcopy

import numpy as np
from PIL import Image
import UnityPy
from UnityPy.streams import EndianBinaryReader

from abundance_geometry import LAWN
from build_abundance_assets import BUNDLES, ROOT, SHARED, digest, editor_layout, mesh_data, objects, require, vector
import island_architecture as art
from island_icons import master


CIVIC = "reconstruction_9aa2"
ICONS = {"uiicons_5287": 94, "producticons_84e1": 8, CIVIC: 3}
ART = ROOT / "art/RecursiveIndustry"
CATALOG = ROOT / "data/building-models.json"


def specifications():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    require(len(catalog["models"]) == 51 and set(catalog["retained_reconstruction_models"]) == set(art.LANDMARKS),
            "Expected 51 catalog and four retained buildings")
    return catalog["models"] + [dict(key=key, width=width, height=height, depth=depth)
                                for key, (width, height, depth) in art.LANDMARKS.items()]


def open_bundle(name):
    bundle = UnityPy.load((BUNDLES / name).read_bytes()).file
    file = next(iter(bundle.files.values()))
    header, = objects(file, "AssetBundle")
    require(header.read_typetree()["m_AssetBundleName"] == name, "Wrong template: " + name)
    return bundle, file


def packed(bundle, file, name, replaceable):
    bundle.files[file.name] = editor_layout(file)
    payload = bundle.save(packer="original")
    output = UnityPy.load(payload).file
    require(list(output.files) == list(bundle.files) and output.dataflags == bundle.dataflags, "CAB or flags changed: " + name)
    check = output.files[file.name]
    require(list(check.objects) == sorted(file.objects), "Signed Unity object table drift: " + name)
    for item in check.objects.values():
        before = file.objects[item.path_id]
        require(item.byte_start % 16 == 0 and item.type_id == before.type_id, "Object alignment or class drift: " + name)
        if item.path_id not in replaceable:
            require(item.get_raw_data() == before.get_raw_data(), "Protected object changed: " + name)
    return payload, check


def legacy_material(key, color):
    if color in (art.TEAL, art.SEA, art.FOAM):
        return "civic"
    if color in (art.GLASS, art.LAMP, art.SKY):
        return "glass"
    if color in (art.LEAF, LAWN):
        return "planting"
    if color in (art.GOLD, art.SAFFRON):
        return "safety"
    if color == art.WOOD:
        return "timber"
    if color in (art.DARK, art.INK) and key != "knowledge_commons":
        return "frame"
    if color in (art.SALT, art.WHITE, art.STONE):
        return "concrete"
    require(color in (art.STEEL, art.ZINC, art.DARK, art.INK), "Unknown retained surface: " + color)
    return "roof"


def designs(specs, civic):
    for spec in specs:
        key = spec["key"]
        if (key in art.LANDMARKS) != civic:
            continue
        if civic:
            materials = {}
            for faces in art.model(spec, 0).values():
                for face in faces:
                    materials.setdefault(legacy_material(key, face[0]), []).append(face)
            for part, faces in materials.items():
                yield f"{key}_{part}", faces
        else:
            for detail in range(3):
                for part, faces in art.model(spec, detail).items():
                    yield f"{key}_{part}_lod{detail}", faces


def replace_mesh(item, faces, civic):
    data = item.read_typetree()
    vertices, indices, bounds = mesh_data(faces)
    count = len(vertices) // 48
    if civic:
        vertices = np.frombuffer(vertices, "<f4").reshape(-1, 12)[:, (0, 1, 2, 3, 4, 5, 10, 11)].tobytes()
    layout = data["m_VertexData"]
    require(len(data["m_SubMeshes"]) == 1 and data["m_IndexFormat"] == 1 and data["m_IsReadable"]
            and len(layout["m_DataSize"]) == layout["m_VertexCount"] * (32 if civic else 48), "Unexpected vertex format: " + data["m_Name"])
    layout.update(m_VertexCount=count, m_DataSize=vertices)
    data["m_IndexBuffer"] = list(indices)
    data["m_SubMeshes"][0].update(indexCount=len(indices)//4, vertexCount=count, localAABB=bounds)
    data["m_LocalAABB"] = bounds
    item.save_typetree(data)
    return digest(vertices + indices)


def replace_sprites(bundle, file, name, collect):
    _, reference = open_bundle("abundanceicons_be6a")
    template = objects(reference, "Sprite")[0].read_typetree()
    expected = ICONS[name]
    stream_name = file.name + ".resS"
    stream = bytearray(bundle.files[stream_name].bytes)
    require(len(stream) == expected*512*512*4 and len(objects(file,"Sprite")) == len(objects(file,"Texture2D")) == expected,
            "Unexpected icon inventory: " + name)
    offsets, pixels = set(), {}
    for sprite in objects(file, "Sprite"):
        data = sprite.read_typetree()
        key, render = data["m_Name"], data["m_RD"]
        texture = file.objects[render["texture"]["m_PathID"]].read_typetree()
        location = texture["m_StreamData"]
        start, size = location["offset"], location["size"]
        require(key == texture["m_Name"] and key not in pixels and start not in offsets and size == 512*512*4
                and start % size == 0 and start + size <= len(stream) and location["path"].endswith("/" + stream_name)
                and (texture["m_Width"], texture["m_Height"], texture["m_MipCount"], texture["m_TextureFormat"]) == (512,512,1,4),
                "Invalid sprite texture: " + key)
        require(all(data[field] == template[field] for field in ("m_Rect", "m_Offset", "m_Pivot", "m_PixelsToUnits")),
                "Unexpected sprite frame: " + key)
        original = master(key)
        image = original.resize((512,512), Image.Resampling.LANCZOS)
        collect(name, key, original, image)
        pixels[key] = digest(image.tobytes())
        offsets.add(start)
        stream[start:start+size] = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
        data["m_PhysicsShape"] = []
        for field in ("m_IndexBuffer", "m_VertexData", "m_SubMeshes", "textureRect", "textureRectOffset", "settingsRaw"):
            render[field] = deepcopy(template["m_RD"][field])
        sprite.save_typetree(data)
    resource = EndianBinaryReader(bytes(stream))
    resource.flags = bundle.files[stream_name].flags
    bundle.files[stream_name] = resource
    return pixels


def shared_bundle(name, specs, collect):
    bundle, file = open_bundle(name)
    meshes = {item.peek_name():item for item in objects(file, "Mesh")}
    replaced, expected, pixels = set(), {}, {}
    if name in (SHARED, CIVIC):
        for part, faces in designs(specs, name == CIVIC):
            item = meshes[part]
            expected[part] = replace_mesh(item, faces, name == CIVIC)
            replaced.add(item.path_id)
        protected = {key for key in meshes if key.endswith(("_sign", "_ventilation_rotor")) or "_glazing_lod" in key}
        require(set(expected) == meshes.keys() - protected and len(expected) == (25 if name == CIVIC else 306),
                "Incomplete mesh coverage: " + name)
    if name in ICONS:
        pixels = replace_sprites(bundle, file, name, collect)
        replaced.update(item.path_id for item in objects(file, "Sprite"))
    payload, check = packed(bundle, file, name, replaced)
    for item in objects(check, "Mesh"):
        key = item.peek_name()
        if key in expected:
            data = item.read_typetree()
            actual = digest(bytes(data["m_VertexData"]["m_DataSize"]) + bytes(data["m_IndexBuffer"]))
            require(actual == expected[key], "Wrong packed mesh data: " + key)
    for sprite in objects(check, "Sprite"):
        data = sprite.read_typetree()
        render = data["m_RD"]
        texture = check.objects[render["texture"]["m_PathID"]].read()
        key = data["m_Name"]
        require(texture.m_Name == key and render["m_VertexData"]["m_VertexCount"] == 4 and render["textureRect"] == data["m_Rect"]
                and digest(texture.image.tobytes()) == pixels[key], "Wrong packed sprite or pixels: " + key)
    return payload, check


def xyz(values):
    return np.array([values[axis] for axis in "xyz"])


def decode_mesh(mesh, position, material, civic):
    data = mesh.read_typetree()
    key = data["m_Name"]
    stream = data["m_VertexData"]
    vertices = np.frombuffer(bytes(stream["m_DataSize"]), "<f4").reshape(-1, 8 if civic else 12)
    triangles = np.frombuffer(bytes(data["m_IndexBuffer"]), "<u4").reshape(-1, 3)
    subset, = data["m_SubMeshes"]
    require(data["m_IndexFormat"] == 1 and subset["indexCount"] == len(triangles)*3 and subset["topology"] == 0
            and triangles.max() < len(vertices) == subset["vertexCount"] == stream["m_VertexCount"]
            and np.isfinite(vertices).all() and np.allclose(np.linalg.norm(vertices[:,3:6], axis=1), 1, atol=.001),
            "Invalid decoded mesh: " + key)
    bounds = data["m_LocalAABB"]
    center, extent = xyz(bounds["m_Center"]), xyz(bounds["m_Extent"])
    require(np.allclose(vertices[:,:3].min(axis=0), center-extent, atol=.001)
            and np.allclose(vertices[:,:3].max(axis=0), center+extent, atol=.001), "Bad mesh bounds: " + key)
    name = material["m_Name"]
    if civic:
        require(key.endswith("_" + name), "Incorrect landmark material: " + key)
        tint = dict(material["m_SavedProperties"]["m_Colors"])["_Color"]
        colors = np.tile([tint[channel] for channel in "rgb"], (len(vertices), 1))
    else:
        colors = vertices[:,6:9]
    return vertices[:,:3]+position, triangles, vertices[:,3:6], colors, name


def components(file, shared, spec):
    key = spec["key"]
    header, = objects(file, "AssetBundle")
    record = header.read_typetree()
    require(len(file.externals) == 1 and file.externals[0].path.endswith("/" + shared.name), "Missing shared CAB: " + key)
    for pointer in record["m_PreloadTable"]:
        require(pointer["m_PathID"] in (file,shared)[pointer["m_FileID"]].objects, "Missing preload: " + key)
    root = record["m_Container"][0][1]["asset"]["m_PathID"]
    collider, = objects(file, "BoxCollider")
    require(file.objects[root].peek_name() == key and collider.read_typetree()["m_GameObject"]["m_PathID"] == root,
            "Wrong picking root: " + key)
    transforms = {data["m_GameObject"]["m_PathID"]:xyz(data["m_LocalPosition"])
                  for data in (item.read_typetree() for item in objects(file,"Transform"))}
    filters = {data["m_GameObject"]["m_PathID"]:data["m_Mesh"]
               for data in (item.read_typetree() for item in objects(file,"MeshFilter"))}
    civic = key in art.LANDMARKS
    parts, signatures = {}, []
    for renderer in objects(file, "MeshRenderer"):
        info = renderer.read_typetree()
        node = info["m_GameObject"]["m_PathID"]
        material, = info["m_Materials"]
        pointer = filters[node]
        require(pointer["m_FileID"] == material["m_FileID"] == 1, "Expected shared mesh and material: " + key)
        mesh = shared.objects[pointer["m_PathID"]]
        label = mesh.peek_name()
        require(label.startswith(key+"_"), "Other building bound: " + label)
        part = label.removeprefix(key+"_")
        if not civic:
            require(part == file.objects[node].peek_name(), "Misplaced component: " + label)
        require(part=="ventilation_rotor" or not transforms[node].any(), "Unexpected translation: " + label)
        parts[renderer.path_id] = (part, decode_mesh(mesh, transforms[node],shared.objects[material["m_PathID"]].read_typetree(),civic))
        signatures.append(digest(mesh.get_raw_data()))
    require(len(parts) == len(filters), "Orphan mesh: " + key)
    levels = []
    if civic:
        levels.append(dict(parts.values()))
    else:
        group, = objects(file,"LODGroup")
        for detail,level in enumerate(group.read_typetree()["m_LODs"]):
            active = dict(parts[row["renderer"]["m_PathID"]] for row in level["renderers"])
            expected = {f"structure_lod{detail}", f"illumination_lod{detail}"}
            if spec.get("sign"):
                expected.add("sign")
            if spec.get("animated"):
                expected.add("ventilation_rotor")
            if key == "sensor_guided_greenhouse":
                expected.add(f"glazing_lod{detail}")
            require(set(active) == expected and len(active)==len(level["renderers"]) and
                    abs(level["screenRelativeHeight"] - (.16,.055,.004)[detail]) < .0001, "LOD links changed: " + key)
            levels.append(active)
        require(len(levels)==3 and len(objects(file,"Animator"))==int(spec.get("animated",False)), "Native LOD/animation drift: " + key)
    vertices = np.concatenate([part[0] for label,part in parts.values()])
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    center, size = (low+high)/2, high-low
    require(abs(center[0])+size[0]/2 <= spec["width"]/2+.001 and low[1] >= -.001 and high[1] <= spec["height"]+.001
            and abs(center[2]-spec.get("origin_z",0))+size[2]/2 <= spec["depth"]/2+.001, "Overhang: " + key)
    counts = [sum(len(part[1]) for part in level.values()) for level in levels]
    if civic:
        require(0 < counts[0] < 2000, "Landmark budget: " + key)
    else:
        require(6000 >= counts[0] > counts[1] > counts[2] > 0 and counts[2] <= counts[0]*.65, "LOD budget: " + key)
    geometry = digest("".join(sorted(signatures)).encode("ascii"))
    return levels, center.tolist(), size.tolist(), counts, geometry


def prefab(spec, shared):
    key = spec["key"]
    source, = BUNDLES.glob(key + "_????")
    bundle, file = open_bundle(source.name)
    levels, center, size, counts, geometry = components(file,shared,spec)
    collider, = objects(file,"BoxCollider")
    collider.save_typetree({**collider.read_typetree(), "m_Center":vector(center), "m_Size":vector(size)})
    replaced = {collider.path_id}
    for group in objects(file,"LODGroup"):
        group.save_typetree({**group.read_typetree(), "m_LocalReferencePoint":vector(center), "m_Size":max(size)})
        replaced.add(group.path_id)
    payload, check = packed(bundle,file,source.name,replaced)
    bounds = check.objects[collider.path_id].read_typetree()
    require(np.allclose(xyz(bounds["m_Center"]),center) and np.allclose(xyz(bounds["m_Size"]),size), "Stale collider: " + key)
    center, size = xyz(bounds["m_Center"]).tolist(), xyz(bounds["m_Size"]).tolist()
    if key in art.LANDMARKS:
        stats = dict(center=center, size=size, vertices=sum(len(part[0]) for part in levels[0].values()),
                     triangles=counts[0], renderer_count=len(levels[0]), geometry_sha256=geometry)
    else:
        stats = dict(bounds_center=center,bounds_size=size,triangles_per_lod=counts,
                     renderers_per_lod=list(map(len,levels)),geometry_sha256=geometry)
    return source,payload,levels,stats
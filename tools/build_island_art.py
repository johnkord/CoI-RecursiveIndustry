"""Build Island Works from the mod's own stable cabinet schemas, or verify all generated outputs."""

import argparse
import json
from pathlib import Path

from build_abundance_assets import BUNDLES, ROOT, SHARED, digest, require
from island_bundles import ART, CATALOG, CIVIC, ICONS, art, prefab, shared_bundle, specifications
from island_sheets import RESAMPLE, gallery, icon_sheet, png, render


VERSION = "0.33.0a"
GROUPS = {SHARED:"Buildings", CIVIC:"Reconstruction", "uiicons_5287":"UiIcons", "producticons_84e1":"ProductIcons"}


def identity(path, payload):
    return {"path":path.relative_to(ROOT).as_posix(), "size_bytes":len(payload), "sha256":digest(payload)}


def generate():
    require(json.loads(CATALOG.read_bytes())["version"] == VERSION, "Wrong building release")
    outputs = {}
    manifests, symbols, models = {}, {}, {}
    for name, group in GROUPS.items():
        manifests[name] = json.loads((ART / group / "asset-manifest.json").read_bytes())

    def emit(path, payload):
        require(path.resolve().is_relative_to(ROOT) and path not in outputs, "Unsafe or repeated output: " + str(path))
        outputs[path] = payload
        return identity(path,payload)

    def collect(name,key,master,image):
        require(key not in symbols and master.getbbox() is not None, "Duplicate or blank symbol: " + key)
        left,top,right,bottom = master.getbbox()
        require(min(left,top,master.width-right,master.height-bottom)>0, "Clipped symbol: " + key)
        symbols[key] = image
        rows = manifests[name]["icons"]
        if name == CIVIC:
            row, = (row for row in rows if Path(row["path"]).stem==key)
            row.update(emit(ART / GROUPS[name] / "icons" / (key+".png"),png(image)))
            return
        row, = (row for row in rows if Path(row["unity_path"]).stem==key)
        for field,picture,folder,suffix in (("master",master,"masters","-master.png"),("export",image,"exports",".png")):
            info = emit(ART / GROUPS[name] / folder / (key+suffix),png(picture))
            if name == "producticons_84e1":
                require(row[field]==info["path"], "Product source path drift: " + key)
                row[field+"_sha256"],row[field+"_size_bytes"] = info["sha256"],info["size_bytes"]
            else:
                require(row[field]["path"]==info["path"], "UI source path drift: " + key)
                row[field] = info

    specs = specifications()
    for name,group in GROUPS.items():
        manifest = manifests[name]
        payload,shared = shared_bundle(name,specs,collect)
        bundle = emit(BUNDLES / name,payload)
        if name in ICONS:
            manifest["bundle"].update(bundle)
        if name in (SHARED,CIVIC):
            civic = name == CIVIC
            for spec in specs:
                key = spec["key"]
                if (key in art.LANDMARKS) != civic:
                    continue
                source, data, levels, stats = prefab(spec,shared)
                emit(source,data)
                preview, area = render(levels[0])
                models[key] = preview
                record, = (record for record in manifest["models"] if record["name" if civic else "key"] == key)
                record.update(stats,nonblank_pixels=area)
                preview_path = ART / group / "previews" / (key+".png")
                require(ROOT / record["preview_path"] == preview_path, "Preview address drift: " + key)
                emit(preview_path,png(preview))
            for row in manifest["bundles"]:
                path = ROOT / row["path"]
                row.update(identity(path, outputs[path]))
            manifest["previews"] = [identity(ROOT / row["preview_path"],outputs[ROOT / row["preview_path"]]) for row in manifest["models"]]
            manifest["origin" if civic else "provenance"] = (
                "Island Works. Original models on the retained mod-owned Unity prefab, shader and animation scaffolds. "
                "Software previews of decoded mesh buffers. Native motion evidence inherited only for unchanged rotors and clips.")
        else:
            manifest["generator"] = "Island Works original symbols, 1024 px RGBA masters and 512 px exports"
            manifest["generator_path"] = "tools/island_icons.py"
            manifest["generator_sha256"] = digest((ROOT / manifest["generator_path"]).read_bytes())
            manifest.pop("generated_date",None)
            info = manifest["bundle"]
            if "unity_manifest" in info:
                manifest["editor_template"] = {"unity_manifest":info.pop("unity_manifest"),
                                               "unity_manifest_sha256":info.pop("unity_manifest_sha256"),"crc":info.pop("crc")}
        print(name, bundle["size_bytes"], "bytes", len(manifest.get("models",[])), "models", len(manifest.get("icons",[])), "symbols")
    require(len(models) == 55 and len(symbols)==105, "Partial island coverage")
    for size in (24,32,48):
        thumbnails = [image.resize((size,size),RESAMPLE).convert("LA") for image in symbols.values()]
        require(len({image.tobytes() for image in thumbnails})==105 and
                min(sum(image.getchannel("A").histogram()[128:]) for image in thumbnails)>size*size*.12,
                f"Blank or repeated {size}px icon")
    buildings = manifests[SHARED]
    buildings["catalog"] = identity(CATALOG,CATALOG.read_bytes())
    buildings["gallery"] = emit(ART / "Buildings/gallery.png",png(gallery(models,symbols)))
    generator = Path(__file__).resolve()
    buildings["generator"] = identity(generator,generator.read_bytes())
    sources = [generator.with_name(name+".py") for name in ("island_architecture","island_industry","island_icons","island_bundles","island_sheets")]
    buildings["art_sources"] = [identity(source,source.read_bytes()) for source in sources]
    review = manifests["uiicons_5287"]["visual_review"]
    review["runtime_status"] = "OPEN_SUCCESSOR_" + VERSION.upper()
    review["scope"] = "All 105 Island Works symbols on light and dark backgrounds, offline only"
    for field,mode in (("size_proof",False),("grayscale_proof",True)):
        picture = icon_sheet(dict(sorted(symbols.items())),mode)
        review[field] = emit(ROOT / review[field]["path"],png(picture))
    manifests["producticons_84e1"]["visual_status"] = "Island Works software proofs reviewed; standalone visual acceptance open"
    for name,group in GROUPS.items():
        manifests[name]["art_version"] = VERSION
        indent = 4 if name in (SHARED,CIVIC) else 2
        emit(ART / group / "asset-manifest.json",(json.dumps(manifests[name],indent=indent,ensure_ascii=False)+"\n").encode("utf-8"))
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update the public source assets, never an installed game")
    args = parser.parse_args()
    outputs = generate()
    for path, payload in outputs.items():
        if args.write and (not path.exists() or path.read_bytes() != payload):
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(payload)
        require(path.read_bytes() == payload, "Stale Island Works output: " + str(path))
    print(f"PASS: 55 building models, 105 icons, {len(outputs)} verified outputs")


if __name__ == "__main__":
    main()
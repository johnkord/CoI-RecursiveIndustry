"""Exercise complete building coverage and the final visual-contract failures."""

from copy import deepcopy
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import audit_building_models as building_art
import island_architecture


class BuildingModelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = building_art.load_json(ROOT / "data/building-models.json")
        self.manifest = building_art.load_json(ROOT / building_art.ASSET_MANIFEST)

    def test_all_final_artwork_and_assignments_pass(self) -> None:
        self.assertEqual(building_art.audit(), [])

    def test_older_landmarks_and_icon_families_cannot_share_replacements(self) -> None:
        civic, products, ui = (building_art.load_json(ROOT / "art/RecursiveIndustry" / group / "asset-manifest.json")
                               for group in ("Reconstruction", "ProductIcons", "UiIcons"))
        validate = building_art.validate_island_art
        validate(self.manifest, civic, products, ui)
        other = deepcopy(civic)
        other["models"][0]["geometry_sha256"] = self.manifest["models"][0]["geometry_sha256"]
        with self.assertRaisesRegex(ValueError, "Repeated building"):
            validate(self.manifest, other, products, ui)
        other = deepcopy(ui)
        other["icons"][0]["export"]["sha256"] = products["icons"][0]["export_sha256"]
        with self.assertRaisesRegex(ValueError, "repeated Island Works symbol"):
            validate(self.manifest, civic, products, other)
        next(row for row in ui["icons"] if row["name"] == "orbital_power_relay")["unity_path"] = "wrong.png"
        with self.assertRaisesRegex(ValueError, "without matching symbol"):
            validate(self.manifest, civic, products, ui)

    def test_original_sign_faces_and_rotor_sweeps_are_clear(self) -> None:
        rotors = {"companion_animal_center": (0, 3.84, 3.0268), "monitored_poultry_farm": (-8.2944, 5.16, -6.5496)}
        for spec in self.catalog["models"]:
            key = spec["key"]
            if not spec.get("sign") and key not in rotors:
                continue
            for detail in range(3):
                with self.subTest(key=key, detail=detail):
                    for faces in island_architecture.model(spec,detail).values():
                        for _, _, points in faces:
                            horizontal, high, depth = zip(*points)
                            if key in rotors:
                                center, top, offset = rotors[key]
                                if max(high) < top-.05 or min(high) > top+.05:
                                    continue
                                self.assertGreater(min(math.hypot(pos_x-center, pos_z-offset) for pos_x, _, pos_z in points), .8)
                                self.assertFalse(min(horizontal)<=center<=max(horizontal) and min(depth)<=offset<=max(depth))
                            elif min(horizontal) < .75 and max(horizontal) > -.75:
                                middle = spec["height"]*.47
                                if min(high)<middle+.75 and max(high)>middle-.75:
                                    self.assertGreaterEqual(min(depth),-spec["depth"]*.36-.05)

    def test_missing_model_fails(self) -> None:
        self.manifest["models"].pop()
        with self.assertRaisesRegex(ValueError, "51 unique"):
            building_art.validate_records(self.catalog, self.manifest)

    def test_collider_emission_and_sign_fail_closed(self) -> None:
        for field in ("root_collider", "native_emission", "recipe_sign"):
            with self.subTest(field=field):
                changed = deepcopy(self.manifest)
                changed["models"][0][field] = False
                with self.assertRaises(ValueError):
                    building_art.validate_records(self.catalog, changed)

    def test_missing_native_animation_fails(self) -> None:
        for field in ("native_animation", "sampled_animation_motion"):
            with self.subTest(field=field):
                changed = deepcopy(self.manifest)
                next(model for model in changed["models"] if model["key"] == "monitored_poultry_farm")[field] = False
                with self.assertRaisesRegex(ValueError, "animation"):
                    building_art.validate_records(self.catalog, changed)

    def test_unreduced_lod_and_overhang_fail(self) -> None:
        for field, value in (("triangles_per_lod", [100, 100, 100]), ("bounds_center", [40, 4, 0])):
            with self.subTest(field=field):
                changed = deepcopy(self.manifest)
                changed["models"][0][field] = value
                with self.assertRaises(ValueError):
                    building_art.validate_records(self.catalog, changed)

    def test_duplicate_geometry_fails(self) -> None:
        self.manifest["models"][1]["geometry_sha256"] = self.manifest["models"][0]["geometry_sha256"]
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            building_art.validate_records(self.catalog, self.manifest)

    def test_foreign_dependency_and_asset_fail(self) -> None:
        changed = deepcopy(self.manifest)
        changed["dependencies"][0]["dependencies"] = ["base_game_mesh"]
        with self.assertRaisesRegex(ValueError, "Foreign"):
            building_art.validate_records(self.catalog, changed)
        self.manifest["asset_paths"].append("assets/base/borrowed.prefab")
        with self.assertRaisesRegex(ValueError, "Foreign"):
            building_art.validate_records(self.catalog, self.manifest)

    def test_wrong_poultry_origin_fails(self) -> None:
        next(model for model in self.catalog["models"] if model["key"] == "monitored_poultry_farm")["origin_z"] = 2
        with self.assertRaisesRegex(ValueError, "origin"):
            building_art.validate_records(self.catalog, self.manifest)

    def test_missing_assignment_or_sign_fails(self) -> None:
        read_source = building_art.source_text
        for before, after in (("BuildingModelPaths.AcceleratorWorks", "VerticalSliceProofLayout.PrefabPath"), (".AddSign()", "")):
            def changed(root: Path, filename: str) -> str:
                source = read_source(root, filename)
                return source.replace(before, after) if filename == "AcceleratorWorksData.cs" else source
            with self.subTest(before=before), patch.object(building_art, "source_text", changed), self.assertRaises(ValueError):
                building_art.validate_source(ROOT, self.catalog)

    def test_lost_cargo_mesh_map_or_recipe_icon_is_rejected(self) -> None:
        manifest = (ROOT / "mods/RecursiveIndustry/AssetBundles/mafi_bundles.manifest").read_text(encoding="utf-8")
        for bundle, field, suffix in (("abundanceicons_be6a", "icons", "care_parcel.png"),
                                      ("abundancecargo_09c5", "cargo", "collection-LOD4.obj"),
                                      ("abundancecargo_09c5", "cargo", "cargo-normals.png")):
            changed = building_art.load_json(ROOT / building_art.ABUNDANCE)
            changed["bundles"][bundle][field].remove("Assets/RecursiveIndustry/" + ("AbundanceIcons/" if field == "icons" else "AbundanceCargo/") + suffix)
            with self.subTest(asset=suffix), patch.object(building_art, "load_json", return_value=changed):
                with self.assertRaisesRegex(ValueError, "Incorrect Great Work"):
                    building_art.validate_landmarks(ROOT, manifest)

    def test_works_cannot_duplicate_an_owner_or_bypass_commissioning(self) -> None:
        original = building_art.source_text
        for before, after in (("Machines.InternationalIndustrialHarbor,", "Machines.GrandReclamationWorks,"),
                              ("Product(1, RecursiveIndustryIds.Products.FrontierExpansionProject)", "Product(1, Ids.Products.Gold)"),
                              ("Settlements.PublicGardens,", "Settlements.ArtsAndLearningHall,")):
            def changed(root, filename):
                return original(root, filename).replace(before, after)
            with self.subTest(before=before), patch.object(building_art, "source_text", changed):
                with self.assertRaises(ValueError):
                    building_art.validate_source(ROOT, self.catalog)


if __name__ == "__main__":
    unittest.main()
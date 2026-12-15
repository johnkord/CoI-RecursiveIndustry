from fractions import Fraction
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from generate_recursive_industry_universal_source import load_catalog
from generate_research_tree import load as load_research
from model_reconstruction_bridge import parse_machine, parse_recipe

SOURCE = ROOT / "mods/RecursiveIndustry/src"


class BreakthroughTests(unittest.TestCase):
    def test_selected_power_classes_and_conserved_totals(self):
        facilities = {row["key"]: row for row in load_catalog()["facilities"]}
        expected = {"precision_metals_works": (35500,96,4,28), "alloy_glass_works": (4500,32,0,13),
                    "water_utility": (2500,64,4,28), "process_water_chiller": (4500,32,0,6)}
        for key, values in expected.items():
            self.assertEqual(tuple(facilities[key][field] for field in ("power_kw","selected_computing","workers","maintenance_per_month")), values)
        self.assertEqual(sum(row["selected_computing"] for row in facilities.values()),3392)
        self.assertEqual(sum(row["selected_packages"] for row in facilities.values()),1024)
        self.assertEqual(len(facilities),27)
        bindings = [binding["recipe_id"] for row in facilities.values() for binding in row["direct_bindings"]]
        self.assertEqual(len(bindings),231)
        self.assertEqual(len(set(bindings)),231)

    def test_power_classes_have_exact_native_sources(self):
        facilities = {row["key"]:row for row in load_catalog()["facilities"]}
        expected = {"precision_metals_works":{"AluminumCell"}, "alloy_glass_works":{"AlloyMixer","CopperElectrolysis","GlassMakerT2","SiliconCrystallizer"},
                    "water_utility":{"WaterTreatmentPlant"}, "process_water_chiller":{"WaterChiller"}}
        for key, sources in expected.items():
            self.assertEqual({row["source_machine_id"] for row in facilities[key]["direct_bindings"]},sources)

    def test_economy_is_exact_source_owned_and_local(self):
        data = load_catalog()
        self.assertEqual({row["source_recipe_id"] for row in data["economy_recipes"]},{"WaterTreatment","WaterTreatmentT2"})
        self.assertTrue(all(row["machine"] == "water_utility" and row["power_multiplier_percent"] == 30 for row in data["economy_recipes"]))
        source = (SOURCE / "UniversalIndustryData.cs").read_text(encoding="utf-8")
        block = source.split("private static ResolvedCustomRecipe ResolveEconomyRecipe(",1)[1].split("private static Duration ResolveEffectiveDuration(",1)[0]
        self.assertIn("source.SourceBinding.Multiplier * 4",block)
        self.assertIn("source.SourceBinding.Duration * 2",block)
        self.assertIn("output.TriggerAtStart",block)
        self.assertNotIn("IndustrialControlStream",block)
        self.assertNotIn("ValidatedControlPackage",block)

    def test_water_modes_have_the_selected_absolute_power(self):
        data = load_catalog()
        water = next(row for row in data["facilities"] if row["key"] == "water_utility")
        integrated = next(row for row in data["integrated_recipes"] if row["key"] == "integrated_water_recovery")
        self.assertEqual(water["power_kw"] * Fraction(integrated["power_multiplier_percent"],100),4500)
        self.assertEqual(water["power_kw"] * 2,5000)
        self.assertEqual((water["source_power_percent"],water["power_rounding_kw"]),(100,250))

    def test_repair_vector_and_ports_are_exact(self):
        source = (SOURCE / "ElectronicsReclaimerData.cs").read_text(encoding="utf-8")
        recipe = parse_recipe(source,"reclaimer","RemanufactureAcceleratorModules",{})
        self.assertEqual(recipe.inputs,{"SpentAccelerator":4,"Microchips":2,"Electronics3":2,"TitaniumAlloy":2,"ValidatedControlPackage":1})
        self.assertEqual(recipe.outputs,{"AcceleratorModule":4,"Waste":2})
        self.assertEqual((recipe.duration,recipe.power_percent),(240,200))
        self.assertIn('"D#>[4][4][4][4][4][4]   "',source)
        self.assertIn('"E#>[5][5][4][4][4][4]   "',source)
        self.assertNotIn("UseAllRecipesAtStartOrAfterUnlock",source)

    def test_local_controller_uses_selected_capital_and_yield(self):
        source = (SOURCE / "IndustrialControlGatewayData.cs").read_text(encoding="utf-8")
        local = source.split("var local =",1)[1]
        machine = parse_machine(local)
        recipe = parse_recipe(local,"local","DeployLocalIndustrialControl",{})
        self.assertEqual((machine.computing,machine.power_kw,machine.workers,machine.maintenance_t3),(32,250,2,2))
        self.assertEqual(machine.capital,{"ConstructionParts4":160,"Electronics4":32,"ValidatedControlPackage":8,"FrontierProgram":1,"ValidatedResearchDossier":1})
        self.assertEqual(recipe.inputs,{"ValidatedControlPackage":1})
        self.assertEqual(recipe.outputs,{"IndustrialControlStream":105})
        self.assertEqual(recipe.duration,60)

    def test_new_unlocks_are_in_the_selected_branches(self):
        nodes = {row["key"]:row for row in load_research()["nodes"]}
        self.assertEqual(len(nodes),59)
        self.assertEqual(nodes["openIntegration"]["parents"], ["advanced", "autonomousElectronicsIntegration", "industrialControl"])
        self.assertEqual(nodes["openIntegration"]["unlock"], {"recipes": ["IntegratedElectronicsSideDraw"]})
        self.assertIn("RemanufactureAcceleratorModules",nodes["validatedOperations"]["unlock"]["recipes"])
        self.assertIn("LocalDeploymentController",nodes["industrialControl"]["unlock"]["machines"])
        self.assertEqual(nodes["efficientWaterProcessing"]["parents"],["utilities"])
        self.assertNotIn("lifetime",nodes["efficientWaterProcessing"])
        self.assertNotIn("space",nodes["efficientWaterProcessing"])
        self.assertEqual(sum(row["lane"] == "rail" for row in nodes.values()),12)

    def test_research_foundry_pays_for_density_not_extra_science(self):
        source = (SOURCE / "AppliedScienceData.cs").read_text(encoding="utf-8")
        config = json.loads((SOURCE.parent / "config.json").read_text(encoding="utf-8"))
        nodes = {row["key"]: row for row in load_research()["nodes"]}
        self.assertEqual(nodes["industrialTrials"]["parents"], ["systemsIntegration"])
        self.assertFalse(any("industrialTrials" in node["parents"] for node in nodes.values()))
        pilot = parse_machine(source, "pilot")
        foundry = parse_machine(source, "foundry")
        self.assertEqual((foundry.workers, foundry.power_kw, foundry.computing, foundry.maintenance_t3), (180, 12000, 256, 32))
        self.assertLess(foundry.workers, pilot.workers * 6)
        self.assertGreater(foundry.power_kw, pilot.power_kw * 6)
        self.assertGreater(foundry.computing, pilot.computing * 6)
        self.assertEqual(foundry.capital, {"ConstructionParts4": 2000, "Electronics4": 256, "ValidatedControlPackage": 64, "FrontierProgram": 16})
        self.assertEqual(source.count(".EnableRecyclablesOutput()"), 2)
        self.assertEqual(source.count('(Ids.Products.Recyclables, "Z")'), 2)
        self.assertIn("foundrySeconds = checked(2 * pilotSeconds)", source)
        self.assertIn("foundryDossiers = checked(12 * dossiersPerBatch)", source)
        for setting in ("min", "default", "max"):
            duration = config["pilot_validation_seconds"][setting]
            amount = config["validated_dossiers_per_batch"][setting]
            trial = parse_recipe(source, "pilot", "ValidatePhysicalExperiment", {"pilotSeconds": duration, "dossiersPerBatch": amount})
            batch = parse_recipe(source, "foundry", "ValidateIndustrialTrials", {"foundrySeconds": duration * 2, "foundryDossiers": amount * 12})
            self.assertEqual(batch.inputs, {product: quantity * 12 for product, quantity in trial.inputs.items()})
            self.assertEqual(batch.outputs, {product: quantity * 12 for product, quantity in trial.outputs.items()})
            self.assertEqual(batch.rate("ValidatedResearchDossier"), 6 * trial.rate("ValidatedResearchDossier"))

    def test_nexus_campaigns_preserve_ratios_without_overloading_a_belt(self):
        text = (SOURCE / "RecursiveFrontierData.cs").read_text(encoding="utf-8")
        config = json.loads((SOURCE.parent / "config.json").read_text(encoding="utf-8"))
        machine = parse_machine(text, "constructionNexus")
        self.assertEqual((machine.computing, machine.workers, machine.power_kw, machine.maintenance_t3), (256, 0, 2000, 16))
        self.assertEqual(machine.capital["FrontierExpansionProject"], 1)
        for family, setting, low, high, batch, chips, rates in (
            ("construction", "recursive_cp4_seconds", "ConstructionParts3", "ConstructionParts4", 64, 64, (96, 27, 24)),
            ("vehicle", "recursive_vehicle_parts3_seconds", "VehicleParts2", "VehicleParts3", 32, 16, (120, Fraction(135, 4), 30)),
        ):
            duration = config[setting]["default"]
            factor = 12 if family == "construction" else 24
            self.assertIn(f'GetInt("{setting}", {duration})', text)
            self.assertIn(f'{family}RecoverySeconds = checked({family}PartsSeconds * 4)', text)
            self.assertIn(f'{family}PrecisionSeconds = checked({family}RecoverySeconds * {factor // 4})', text)
            for prefix, suffix, multiple, quantity, materials, power in (
                ("ProduceRecursive", "PartsSeconds", 1, batch, {low: batch * 2, "Electronics2": chips}, 200),
                ("ProducePrecision", "PrecisionSeconds", factor, 216,
                 {low: 384, "Electronics2": 192 * chips // batch, "ValidatedResearchDossier": 1}, 100),
                ("Recover", "RecoverySeconds", 4, batch,
                 {low: batch * 3 // 2, "Electronics2": chips * 3 // 4, "Recyclables": batch}, 100),
            ):
                recipe = parse_recipe(text, "constructionNexus", prefix + high, {family + suffix: duration * multiple})
                self.assertEqual((recipe.inputs, recipe.outputs, recipe.power_percent), (materials, {high: quantity}, power))
                self.assertEqual(recipe.rate(high), rates[(1, factor, 4).index(multiple)])
                self.assertLessEqual(max(quantity, *materials.values()) * 60, 450 * config[setting]["min"] * multiple)

    def test_orbital_observation_cannot_supply_the_calibration_witness(self):
        source = (SOURCE / "OrbitalIndustryData.cs").read_text(encoding="utf-8")
        duration = {"durationSeconds": 3600}
        mission = parse_recipe(source, "machine", "RunOrbitalScienceCampaign", duration)
        observation = parse_recipe(source, "machine", "RunOrbitalObservation", duration)
        self.assertEqual(mission.outputs, {"ValidatedResearchDossier": 12, "OrbitalPowerCalibration": 1})
        self.assertEqual(observation.outputs, {"ValidatedResearchDossier": 12})
        self.assertEqual(observation.inputs, {**mission.inputs, "LabEquipment4": 40, "SpaceStationParts2": 12})
        self.assertEqual((observation.duration, observation.power_percent), (mission.duration, mission.power_percent))
        nodes = {row["key"]: row for row in load_research()["nodes"]}
        self.assertIn("RunOrbitalObservation", nodes["recursiveEpochIV"]["unlock"]["recipes"])
        self.assertEqual(nodes["orbitalBreakthrough"]["lifetime"], [["OrbitalPowerCalibration", 1]])

    def test_codesign_cost_refresh_and_cap_are_safe(self):
        node = next(row for row in load_research()["nodes"] if row["key"] == "algorithmicCoDesign")
        self.assertEqual(node["cost_months"],240)
        self.assertEqual(node["repeatable"],{"levels":2,"bonus_percent":100,"cost_multipliers":[1,3]})
        source = (SOURCE / "ReleaseResearchTree.g.cs").read_text(encoding="utf-8")
        self.assertIn("return checked(baseCost * (level == 0 ? 1 : 3));",source)
        self.assertNotIn("SetSpacePointRequiredFrom",source)

    def test_model_inventory_matches_selected_sizes(self):
        data = json.loads((ROOT / "data/building-models.json").read_text(encoding="utf-8"))
        models = {row["key"]:row for row in data["models"]}
        self.assertEqual(len(models) + len(data["retained_reconstruction_models"]),55)
        for key, dimensions in {"control_deployment_gateway":(8,8),"local_deployment_controller":(6,6),
                                "precision_metals_works":(16,12),"refinery_complex":(16,16),
                                "nuclear_fuel_complex":(16,16),"orbital_power_array":(20,16),"process_water_chiller":(8,8)}.items():
            self.assertEqual((models[key]["width"],models[key]["depth"]),dimensions)


if __name__ == "__main__":
    unittest.main()
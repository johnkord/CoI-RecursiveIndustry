using Mafi.Base;
using MachineID = Mafi.Core.Factory.Machines.MachineProto.ID;
using RecipeID = Mafi.Core.Factory.Recipes.RecipeProto.ID;
using ResearchID = Mafi.Core.Research.ResearchNodeProto.ID;

namespace RecursiveIndustry;

public static partial class RecursiveIndustryIds
{
    public static partial class Machines
    {
        public static readonly MachineID ComminutionHub =
            Ids.Machines.CreateId("RecursiveIndustry_ComminutionHub");

        public static readonly MachineID MineralProductsWorks =
            Ids.Machines.CreateId("RecursiveIndustry_MineralProductsWorks");

        public static readonly MachineID PrimarySmelter =
            Ids.Machines.CreateId("RecursiveIndustry_PrimarySmelter");

        public static readonly MachineID FuelSmelter =
            Ids.Machines.CreateId("RecursiveIndustry_FuelSmelter");

        public static readonly MachineID PrecisionMetalsWorks =
            Ids.Machines.CreateId("RecursiveIndustry_PrecisionMetalsWorks");

        public static readonly MachineID AlloyGlassWorks =
            Ids.Machines.CreateId("RecursiveIndustry_AlloyGlassWorks");

        public static readonly MachineID CastingFinishingWorks =
            Ids.Machines.CreateId("RecursiveIndustry_CastingFinishingWorks");

        public static readonly MachineID RefineryComplex =
            Ids.Machines.CreateId("RecursiveIndustry_RefineryComplex");

        public static readonly MachineID GasFertilizerComplex =
            Ids.Machines.CreateId("RecursiveIndustry_GasFertilizerComplex");

        public static readonly MachineID MaterialsChemistryComplex =
            Ids.Machines.CreateId("RecursiveIndustry_MaterialsChemistryComplex");

        public static readonly MachineID MedicalChemistryComplex =
            Ids.Machines.CreateId("RecursiveIndustry_MedicalChemistryComplex");

        public static readonly MachineID FoodProcessingCampus =
            Ids.Machines.CreateId("RecursiveIndustry_FoodProcessingCampus");

        public static readonly MachineID FoodPackCampus =
            Ids.Machines.CreateId("RecursiveIndustry_FoodPackCampus");

        public static readonly MachineID CropSoilBioprocessing =
            Ids.Machines.CreateId("RecursiveIndustry_CropSoilBioprocessing");

        public static readonly MachineID BioenergyCenter =
            Ids.Machines.CreateId("RecursiveIndustry_BioenergyCenter");

        public static readonly MachineID WaterUtility =
            Ids.Machines.CreateId("RecursiveIndustry_WaterUtility");

        public static readonly MachineID ProcessWaterChiller =
            Ids.Machines.CreateId("RecursiveIndustry_ProcessWaterChiller");

        public static readonly MachineID ThermalDesalinationWorks =
            Ids.Machines.CreateId("RecursiveIndustry_ThermalDesalinationWorks");

        public static readonly MachineID ThermalEmissionsUtility =
            Ids.Machines.CreateId("RecursiveIndustry_ThermalEmissionsUtility");

        public static readonly MachineID MaterialsRecoveryCenter =
            Ids.Machines.CreateId("RecursiveIndustry_MaterialsRecoveryCenter");

        public static readonly MachineID NuclearFuelComplex =
            Ids.Machines.CreateId("RecursiveIndustry_NuclearFuelComplex");

        public static readonly MachineID NuclearReprocessingCenter =
            Ids.Machines.CreateId("RecursiveIndustry_NuclearReprocessingCenter");

        public static readonly MachineID NuclearFuelFabricationCell =
            Ids.Machines.CreateId("RecursiveIndustry_NuclearFuelFabricationCell");

        public static readonly MachineID PrecisionComponentsFab =
            Ids.Machines.CreateId("RecursiveIndustry_PrecisionComponentsFab");

        public static readonly MachineID RoboticComponentsFab =
            Ids.Machines.CreateId("RecursiveIndustry_RoboticComponentsFab");

        public static readonly MachineID GeneralManufacturingFab =
            Ids.Machines.CreateId("RecursiveIndustry_GeneralManufacturingFab");

        public static readonly MachineID OrbitalFabricationFab =
            Ids.Machines.CreateId("RecursiveIndustry_OrbitalFabricationFab");
    }

    public static partial class Recipes
    {
        public static readonly RecipeID IntegratedConcrete =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedConcrete");

        public static readonly RecipeID IntegratedSlagConcrete =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedSlagConcrete");

        public static readonly RecipeID IntegratedSteel =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedSteel");

        public static readonly RecipeID IntegratedScrapSteel =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedScrapSteel");

        public static readonly RecipeID IntegratedTitaniumAlloyCasting =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedTitaniumAlloyCasting");

        public static readonly RecipeID IntegratedMechanicalParts =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedMechanicalParts");

        public static readonly RecipeID IntegratedRefinery =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedRefinery");

        public static readonly RecipeID IntegratedRefineryDiesel =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedRefineryDiesel");

        public static readonly RecipeID IntegratedRefineryGas =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedRefineryGas");

        public static readonly RecipeID IntegratedRefineryHydrogen =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedRefineryHydrogen");

        public static readonly RecipeID IntegratedRefineryPlastic =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedRefineryPlastic");

        public static readonly RecipeID IntegratedRefineryRubber =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedRefineryRubber");

        public static readonly RecipeID IntegratedFertilizer =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedFertilizer");

        public static readonly RecipeID IntegratedFoodPackEggs =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedFoodPackEggs");

        public static readonly RecipeID IntegratedFoodPackMeat =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedFoodPackMeat");

        public static readonly RecipeID IntegratedCrewSupplies =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedCrewSupplies");

        public static readonly RecipeID IntegratedFoodPackTofu =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedFoodPackTofu");

        public static readonly RecipeID IntegratedWaterRecovery =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedWaterRecovery");

        public static readonly RecipeID IntegratedUraniumRods =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedUraniumRods");

        public static readonly RecipeID IntegratedElectronics3 =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedElectronics3");

        public static readonly RecipeID IntegratedElectronicsSideDraw =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedElectronicsSideDraw");

        public static readonly RecipeID IntegratedElectronics4 =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedElectronics4");

        public static readonly RecipeID IntegratedLabEquipment2 =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedLabEquipment2");

        public static readonly RecipeID IntegratedLabEquipment3 =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedLabEquipment3");

        public static readonly RecipeID IntegratedLabEquipment4 =
            Ids.Recipes.CreateId("RecursiveIndustry_IntegratedLabEquipment4");

        public static readonly RecipeID AdaptiveEggFermentation =
            Ids.Recipes.CreateId("RecursiveIndustry_AdaptiveEggFermentation");

        public static readonly RecipeID SerumFreeCulturedMeat =
            Ids.Recipes.CreateId("RecursiveIndustry_SerumFreeCulturedMeat");

        public static readonly RecipeID MycoproteinTrimmings =
            Ids.Recipes.CreateId("RecursiveIndustry_MycoproteinTrimmings");

        public static readonly RecipeID CompanionProvisions =
            Ids.Recipes.CreateId("RecursiveIndustry_CompanionProvisions");

        public static readonly RecipeID PrecisionCement =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionCement");

        public static readonly RecipeID PrecisionSteel =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionSteel");

        public static readonly RecipeID PrecisionFertilizer =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionFertilizer");

        public static readonly RecipeID PrecisionMedicalSupplies =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionMedicalSupplies");

        public static readonly RecipeID PrecisionFoodPackEggs =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionFoodPackEggs");

        public static readonly RecipeID PrecisionFoodPackMeat =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionFoodPackMeat");

        public static readonly RecipeID PrecisionFoodPackTofu =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionFoodPackTofu");

        public static readonly RecipeID PrecisionWaterRecovery =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionWaterRecovery");

        public static readonly RecipeID PrecisionUraniumRods =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionUraniumRods");

        public static readonly RecipeID PrecisionElectronics4 =
            Ids.Recipes.CreateId("RecursiveIndustry_PrecisionElectronics4");

        public static readonly RecipeID EconomyWaterTreatment =
            Ids.Recipes.CreateId("RecursiveIndustry_EconomyWaterTreatment");

        public static readonly RecipeID EconomyWaterTreatmentT2 =
            Ids.Recipes.CreateId("RecursiveIndustry_EconomyWaterTreatmentT2");
    }

    public static partial class Research
    {
        public static readonly ResearchID AutonomousMaterialsSystems =
            Ids.Research.CreateId("RecursiveIndustry_AutonomousMaterialsSystems");

        public static readonly ResearchID AutonomousProcessSystems =
            Ids.Research.CreateId("RecursiveIndustry_AutonomousProcessSystems");

        public static readonly ResearchID AutonomousEssentialSystems =
            Ids.Research.CreateId("RecursiveIndustry_AutonomousEssentialSystems");

        public static readonly ResearchID AutonomousNuclearOperations =
            Ids.Research.CreateId("RecursiveIndustry_AutonomousNuclearOperations");

        public static readonly ResearchID AutonomousAdvancedManufacturing =
            Ids.Research.CreateId("RecursiveIndustry_AutonomousAdvancedManufacturing");
    }
}

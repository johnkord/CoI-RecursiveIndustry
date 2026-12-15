using Mafi;
using Mafi.Base;
using Mafi.Collections.ImmutableCollections;
using Mafi.Core.Mods;

namespace RecursiveIndustry;

internal sealed class RecursiveFrontierData : IModData
{
    public void RegisterData(ProtoRegistrator registrator)
    {
        RecursiveIndustry mod = (RecursiveIndustry)registrator.ActiveMod;
        int projectSeconds =
            mod.JsonConfig.GetInt("frontier_project_seconds", 7200);
        int programSeconds =
            mod.JsonConfig.GetInt("recursive_program_seconds", 720);
        int constructionPartsSeconds =
            mod.JsonConfig.GetInt("recursive_cp4_seconds", 40);
        int vehiclePartsSeconds =
            mod.JsonConfig.GetInt("recursive_vehicle_parts3_seconds", 16);
        int constructionRecoverySeconds = checked(constructionPartsSeconds * 4);
        int vehicleRecoverySeconds = checked(vehiclePartsSeconds * 4);
        int constructionPrecisionSeconds = checked(constructionRecoverySeconds * 3);
        int vehiclePrecisionSeconds = checked(vehicleRecoverySeconds * 6);

        var projectComplex = registrator.MachineProtoBuilder
            .Start(
                "Frontier Project Complex",
                RecursiveIndustryIds.Machines.FrontierProjectComplex)
            .Description("Each Expansion Project commissions one Great Work. Choose a construction Nexus, export Harbor, Reclamation Works, Metropolitan Development, Research Campus or orbital optics. Research the destination while the Project runs.")
            .SetCost(
                Costs.Build
                    .CP4(2400)
                    .Product(256, Ids.Products.SpaceStationParts2)
                    .Product(256, Ids.Products.Electronics4)
                    .Product(
                        64,
                        RecursiveIndustryIds.Products.ValidatedControlPackage)
                    .Product(64, RecursiveIndustryIds.Products.FrontierProgram)
                    .Workers(80)
                        .MaintenanceT3(32))
                    .SetElectricityConsumption(12000.Kw())
            .SetComputingConsumption(Computing.FromTFlops(512))
            .SetCategories(Ids.ToolbarCategories.Production_General)
            .SetLayout(FrontierProjectLayout.Create())
            .SetPrefabPath(BuildingModelPaths.FrontierProjectComplex)
            .SetCustomIconPath(RecursiveIndustryIcons.FrontierProjectComplex)
            .AddSign()
            .BuildAndAdd().WithAssemblerSound(registrator);

        registrator.RecipeProtoBuilder
            .Start(
                RecursiveIndustryIds.Recipes.AssembleFrontierExpansionProject)
            .AddInput(64, RecursiveIndustryIds.Products.FrontierProgram)
            .AddInput(256, Ids.Products.Microchips)
            .AddInput(64, Ids.Products.SpaceStationParts2)
            .AddInput(
                32,
                RecursiveIndustryIds.Products.ValidatedResearchDossier)
            .AddInput(128, Ids.Products.VehicleParts3)
            .AddInput(256, Ids.Products.ConstructionParts4)
            .AddOutput(
                1,
                RecursiveIndustryIds.Products.FrontierExpansionProject)
            .BuildAndAdd()
            .WithCommonInputPorts(
                (RecursiveIndustryIds.Products.FrontierProgram, "A"),
                (Ids.Products.Microchips, "B"),
                (Ids.Products.SpaceStationParts2, "C"),
                (RecursiveIndustryIds.Products.ValidatedResearchDossier, "D"),
                (Ids.Products.VehicleParts3, "E"),
                (Ids.Products.ConstructionParts4, "F"))
            .WithCommonOutputPorts(
                (RecursiveIndustryIds.Products.FrontierExpansionProject, "X"))
            .BindTo(projectComplex, projectSeconds.Seconds());

        var integrationArray = registrator.MachineProtoBuilder
            .Start(
                "Recursive Integration Array",
                RecursiveIndustryIds.Machines.RecursiveIntegrationArray)
            .Description("After 32 lifetime Programs, invest 16 Programs plus capital to build this Array. Make eight Programs per batch with twelve Dossiers, twelve Models, 32 Packages and 24 Electronics IV.")
            .SetCost(
                Costs.Build
                    .CP4(1800)
                    .Product(256, Ids.Products.Electronics4)
                    .Product(
                        64,
                        RecursiveIndustryIds.Products.ValidatedControlPackage)
                    .Product(
                        16,
                        RecursiveIndustryIds.Products.FrontierProgram)
                    .Workers(60)
                    .MaintenanceT3(24))
            .SetElectricityConsumption(6000.Kw())
            .SetComputingConsumption(Computing.FromTFlops(512))
            .SetCategories(Ids.ToolbarCategories.Production_General)
            .SetLayout(SystemsIntegrationLayout.Create())
            .SetPrefabPath(BuildingModelPaths.RecursiveIntegrationArray)
            .SetCustomIconPath(RecursiveIndustryIcons.RecursiveIntegrationArray)
            .AddSign()
            .BuildAndAdd().WithAssemblerSound(registrator);

        registrator.RecipeProtoBuilder
            .Start(RecursiveIndustryIds.Recipes.ScaleFrontierPrograms)
            .AddInput(12, RecursiveIndustryIds.Products.ModelArchive)
            .AddInput(
                32,
                RecursiveIndustryIds.Products.ValidatedControlPackage)
            .AddInput(
                12,
                RecursiveIndustryIds.Products.ValidatedResearchDossier)
            .AddInput(24, Ids.Products.Electronics4)
            .AddOutput(8, RecursiveIndustryIds.Products.FrontierProgram)
            .BuildAndAdd()
            .WithCommonInputPorts(
                (RecursiveIndustryIds.Products.ModelArchive, "A"),
                (RecursiveIndustryIds.Products.ValidatedControlPackage, "B"),
                (RecursiveIndustryIds.Products.ValidatedResearchDossier, "C"),
                (Ids.Products.Electronics4, "D"))
            .WithCommonOutputPorts(
                (RecursiveIndustryIds.Products.FrontierProgram, "X"))
            .BindTo(integrationArray, programSeconds.Seconds());

        var constructionNexus = registrator.MachineProtoBuilder
            .Start(
                "Autonomous Construction Nexus",
                RecursiveIndustryIds.Machines.AutonomousConstructionNexus)
            .Description("Surge spends 4 MW for fast deliveries. Precision makes 216 parts per Dossier in a long batch. Recovery substitutes Recyclables for a quarter of both component inputs. All modes need 256 Computing.")
            .SetCost(
                Costs.Build
                    .CP4(1800)
                    .Product(256, Ids.Products.Electronics4)
                    .Product(
                        64,
                        RecursiveIndustryIds.Products.ValidatedControlPackage)
                    .Product(
                        1,
                        RecursiveIndustryIds.Products.FrontierExpansionProject)
                    .Workers(0)
                    .MaintenanceT3(16))
            .SetElectricityConsumption(2000.Kw())
            .SetComputingConsumption(Computing.FromTFlops(256))
            .SetCategories(Ids.ToolbarCategories.Production_General)
            .SetLayout(ConstructionNexusLayout.Create())
            .SetPrefabPath(BuildingModelPaths.AutonomousConstructionNexus)
            .SetCustomIconPath(RecursiveIndustryIcons.AutonomousConstructionNexus)
            .AddSign()
            .BuildAndAdd().WithAssemblerSound(registrator);

        registrator.RecipeProtoBuilder
            .Start(
                RecursiveIndustryIds.Recipes.ProduceRecursiveConstructionParts4)
            .SetPowerMultiplier(200.Percent())
            .AddInput(128, Ids.Products.ConstructionParts3)
            .AddInput(64, Ids.Products.Electronics2)
            .AddOutput(64, Ids.Products.ConstructionParts4)
            .BuildAndAdd()
            .WithCommonInputPorts(
                (Ids.Products.ConstructionParts3, "A"),
                (Ids.Products.Electronics2, "B"))
            .WithCommonOutputPorts((Ids.Products.ConstructionParts4, "X"))
            .BindTo(constructionNexus, constructionPartsSeconds.Seconds());

        registrator.RecipeProtoBuilder
            .Start(
                RecursiveIndustryIds.Recipes.ProducePrecisionConstructionParts4)
            .AddInput(384, Ids.Products.ConstructionParts3)
            .AddInput(192, Ids.Products.Electronics2)
            .AddInput(
                1,
                RecursiveIndustryIds.Products.ValidatedResearchDossier)
            .AddOutput(216, Ids.Products.ConstructionParts4)
            .BuildAndAdd()
            .WithCommonInputPorts(
                (Ids.Products.ConstructionParts3, "A"),
                (Ids.Products.Electronics2, "B"),
                (RecursiveIndustryIds.Products.ValidatedResearchDossier, "D"))
            .WithCommonOutputPorts((Ids.Products.ConstructionParts4, "X"))
            .BindTo(constructionNexus, constructionPrecisionSeconds.Seconds());

        registrator.RecipeProtoBuilder
            .Start(RecursiveIndustryIds.Recipes.RecoverConstructionParts4)
            .AddInput(96, Ids.Products.ConstructionParts3)
            .AddInput(48, Ids.Products.Electronics2)
            .AddInput(64, Ids.Products.Recyclables)
            .AddOutput(64, Ids.Products.ConstructionParts4)
            .BuildAndAdd()
            .WithCommonInputPorts(
                (Ids.Products.ConstructionParts3, "A"),
                (Ids.Products.Electronics2, "B"),
                (Ids.Products.Recyclables, "E"))
            .WithCommonOutputPorts((Ids.Products.ConstructionParts4, "X"))
            .BindTo(constructionNexus, constructionRecoverySeconds.Seconds());

        registrator.RecipeProtoBuilder
            .Start(
                RecursiveIndustryIds.Recipes.ProduceRecursiveVehicleParts3)
            .SetPowerMultiplier(200.Percent())
            .AddInput(64, Ids.Products.VehicleParts2)
            .AddInput(16, Ids.Products.Electronics2)
            .AddOutput(32, Ids.Products.VehicleParts3)
            .BuildAndAdd()
            .WithCommonInputPorts(
                (Ids.Products.VehicleParts2, "A"),
                (Ids.Products.Electronics2, "B"))
            .WithCommonOutputPorts((Ids.Products.VehicleParts3, "X"))
            .BindTo(constructionNexus, vehiclePartsSeconds.Seconds());

        registrator.RecipeProtoBuilder
            .Start(RecursiveIndustryIds.Recipes.ProducePrecisionVehicleParts3)
            .AddInput(384, Ids.Products.VehicleParts2)
            .AddInput(96, Ids.Products.Electronics2)
            .AddInput(
                1,
                RecursiveIndustryIds.Products.ValidatedResearchDossier)
            .AddOutput(216, Ids.Products.VehicleParts3)
            .BuildAndAdd()
            .WithCommonInputPorts(
                (Ids.Products.VehicleParts2, "A"),
                (Ids.Products.Electronics2, "B"),
                (RecursiveIndustryIds.Products.ValidatedResearchDossier, "D"))
            .WithCommonOutputPorts((Ids.Products.VehicleParts3, "X"))
            .BindTo(constructionNexus, vehiclePrecisionSeconds.Seconds());

        registrator.RecipeProtoBuilder
            .Start(RecursiveIndustryIds.Recipes.RecoverVehicleParts3)
            .AddInput(48, Ids.Products.VehicleParts2)
            .AddInput(12, Ids.Products.Electronics2)
            .AddInput(32, Ids.Products.Recyclables)
            .AddOutput(32, Ids.Products.VehicleParts3)
            .BuildAndAdd()
            .WithCommonInputPorts(
                (Ids.Products.VehicleParts2, "A"),
                (Ids.Products.Electronics2, "B"),
                (Ids.Products.Recyclables, "E"))
            .WithCommonOutputPorts((Ids.Products.VehicleParts3, "X"))
            .BindTo(constructionNexus, vehicleRecoverySeconds.Seconds());
    }
}
using Mafi;
using Mafi.Base;
using Mafi.Collections.ImmutableCollections;
using Mafi.Core.Mods;

namespace RecursiveIndustry;

internal sealed class AppliedScienceData : IModData
{
    public void RegisterData(ProtoRegistrator registrator)
    {
        RecursiveIndustry mod = (RecursiveIndustry)registrator.ActiveMod;
        int programSeconds =
            mod.JsonConfig.GetInt("experiment_program_seconds", 240);
        int programsPerBatch =
            mod.JsonConfig.GetInt("experiment_programs_per_batch", 4);
        int pilotSeconds =
            mod.JsonConfig.GetInt("pilot_validation_seconds", 360);
        int dossiersPerBatch =
            mod.JsonConfig.GetInt("validated_dossiers_per_batch", 1);

        var institute = registrator.MachineProtoBuilder
            .Start(
                "AI Science Institute",
                RecursiveIndustryIds.Machines.AIScienceInstitute)
            .Description("Uses curated data, validated models, and continuous Computing to develop physical Experiment Programs for real-world testing.")
            .SetCost(Costs.Build.CP4(200).Workers(32).MaintenanceT3(6))
            .SetElectricityConsumption(1200.Kw())
            .SetComputingConsumption(Computing.FromTFlops(64))
            .SetCategories(Ids.ToolbarCategories.Production_General)
            .SetLayout(VerticalSliceProofLayout.Create())
            .SetPrefabPath(BuildingModelPaths.AIScienceInstitute)
            .SetCustomIconPath(RecursiveIndustryIcons.AiScienceInstitute)
            .AddSign()
            .BuildAndAdd().WithAssemblerSound(registrator);

        var pilot = registrator.MachineProtoBuilder
            .Start(
                "Pilot Science Complex",
                RecursiveIndustryIds.Machines.PilotScienceComplex)
            .Description("Runs labor- and material-intensive physical trials that turn Experiment Programs into Validated Research Dossiers.")
            .SetCost(Costs.Build.CP4(240).Workers(80).MaintenanceT3(8))
            .SetElectricityConsumption(1600.Kw())
            .SetComputingConsumption(Computing.FromTFlops(8))
            .SetCategories(Ids.ToolbarCategories.Production_General)
            .SetLayout(VerticalSliceProofLayout.Create())
            .SetPrefabPath(BuildingModelPaths.PilotScienceComplex)
            .SetCustomIconPath(RecursiveIndustryIcons.PilotScienceComplex)
            .AddSign()
            .BuildAndAdd().WithAssemblerSound(registrator);

        registrator.RecipeProtoBuilder
            .Start(RecursiveIndustryIds.Recipes.DevelopExperimentPrograms)
            .AddInput(8, RecursiveIndustryIds.Products.DatasetArchive)
            .AddInput(1, RecursiveIndustryIds.Products.ModelArchive)
            .AddOutput(programsPerBatch, RecursiveIndustryIds.Products.ExperimentProgram)
            .BuildAndAdd()
            .WithCommonInputPorts(
                (RecursiveIndustryIds.Products.DatasetArchive, "A"),
                (RecursiveIndustryIds.Products.ModelArchive, "B"))
            .BindTo(institute, programSeconds.Seconds());

        registrator.RecipeProtoBuilder
            .Start(RecursiveIndustryIds.Recipes.ValidatePhysicalExperiment)
            .AddInput(1, RecursiveIndustryIds.Products.ExperimentProgram)
            .AddInput(16, Ids.Products.LabEquipment4)
            .AddInput(4, Ids.Products.TitaniumAlloy)
            .AddOutput(
                dossiersPerBatch,
                RecursiveIndustryIds.Products.ValidatedResearchDossier)
            .EnableRecyclablesOutput()
            .BuildAndAdd()
            .WithCommonInputPorts(
                (RecursiveIndustryIds.Products.ExperimentProgram, "A"),
                (Ids.Products.LabEquipment4, "B"),
                (Ids.Products.TitaniumAlloy, "C"))
            .WithCommonOutputPorts(
                (RecursiveIndustryIds.Products.ValidatedResearchDossier, "X"),
                (Ids.Products.Recyclables, "Z"))
            .BindTo(pilot, pilotSeconds.Seconds());

        var foundry = registrator.MachineProtoBuilder
            .Start("Industrial Research Foundry", RecursiveIndustryIds.Machines.IndustrialResearchFoundry)
            .Description("Runs twelve staffed physical trials together in two Pilot cycles. Replaces six full Pilot lines, but needs 12 MW, 256 Computing and space for the entire batch of supplies and mixed Recyclables.")
            .SetCost(Costs.Build.CP4(2000)
                .Product(256, Ids.Products.Electronics4)
                .Product(64, RecursiveIndustryIds.Products.ValidatedControlPackage)
                .Product(16, RecursiveIndustryIds.Products.FrontierProgram)
                .Workers(180).MaintenanceT3(32))
            .SetElectricityConsumption(12000.Kw())
            .SetComputingConsumption(Computing.FromTFlops(256))
            .SetCategories(Ids.ToolbarCategories.Production_General)
            .SetLayout(VerticalSliceProofLayout.Create())
            .SetPrefabPath(AbundanceArt.Prefab("research_foundry"))
            .SetCustomIconPath(AbundanceArt.Icon("research_foundry"))
            .AddSign()
            .BuildAndAdd().WithAssemblerSound(registrator);

        int foundrySeconds = checked(2 * pilotSeconds);
        int foundryDossiers = checked(12 * dossiersPerBatch);
        registrator.RecipeProtoBuilder
            .Start(RecursiveIndustryIds.Recipes.ValidateIndustrialTrials)
            .AddInput(12, RecursiveIndustryIds.Products.ExperimentProgram)
            .AddInput(192, Ids.Products.LabEquipment4)
            .AddInput(48, Ids.Products.TitaniumAlloy)
            .AddOutput(foundryDossiers, RecursiveIndustryIds.Products.ValidatedResearchDossier)
            .EnableRecyclablesOutput()
            .BuildAndAdd()
            .WithCommonInputPorts(
                (RecursiveIndustryIds.Products.ExperimentProgram, "A"),
                (Ids.Products.LabEquipment4, "B"),
                (Ids.Products.TitaniumAlloy, "C"))
            .WithCommonOutputPorts(
                (RecursiveIndustryIds.Products.ValidatedResearchDossier, "X"),
                (Ids.Products.Recyclables, "Z"))
            .BindTo(foundry, foundrySeconds.Seconds());
    }
}
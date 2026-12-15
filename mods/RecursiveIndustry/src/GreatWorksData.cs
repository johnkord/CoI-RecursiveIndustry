using Mafi;
using Mafi.Base;
using Mafi.Collections.ImmutableCollections;
using Mafi.Core;
using Mafi.Core.Factory.Machines;
using Mafi.Core.Mods;
using Mafi.Core.Products;

namespace RecursiveIndustry;

internal static class AbundanceArt
{
    internal static string Prefab(string site) => "Assets/RecursiveIndustry/Landmarks/" + site + ".prefab";
    internal static string Icon(string key) => "Assets/RecursiveIndustry/AbundanceIcons/" + key + ".png";
}

internal sealed partial class GreatWorksData : IModData
{
    public void RegisterData(ProtoRegistrator registrator)
    {
        RegisterHarbor(registrator);
        RegisterReclamation(registrator);
        RegisterCampus(registrator);
        RegisterOrbitalManufacturing(registrator);
        RegisterMetropolis(registrator);
    }

    private static MachineProto Commission(ProtoRegistrator registrator, MachineProto.ID id, string title,
        string description, int parts, int staff, int maintenance, int powerKw, int computing,
        string site, string[] layout)
    {
        return registrator.MachineProtoBuilder.Start(title, id)
            .Description(description)
            .SetCost(Costs.Build.CP4(parts)
                .Product(128, Ids.Products.VehicleParts3)
                .Product(256, Ids.Products.Electronics4)
                .Product(64, RecursiveIndustryIds.Products.ValidatedControlPackage)
                .Product(1, RecursiveIndustryIds.Products.FrontierExpansionProject)
                .Workers(staff).MaintenanceT3(maintenance))
            .SetElectricityConsumption(powerKw.Kw())
            .SetComputingConsumption(Computing.FromTFlops(computing))
            .SetCategories(Ids.ToolbarCategories.Production_General)
            .SetLayout(layout)
            .SetPrefabPath(AbundanceArt.Prefab(site))
            .SetCustomIconPath(AbundanceArt.Icon(site))
            .BuildAndAdd().WithAssemblerSound(registrator);
    }

    private static void RegisterHarbor(ProtoRegistrator registrator)
    {
        var parts = registrator.PrototypesDb.GetOrThrow<CountableProductProto>(Ids.Products.ConstructionParts4);
        registrator.PrototypesDb.Add(new CountableProductProto(RecursiveIndustryIds.Products.HarborConsignment,
            "Harbor Consignment", CountableProductGraphics.AbundanceCargo(parts, "consignment")));
        var harbor = Commission(registrator, RecursiveIndustryIds.Machines.InternationalIndustrialHarbor,
            "International Industrial Harbor",
            "Landward export hall. Deliver consignments to a Cargo Depot for Settlement 4. Recover Iron Scrap at reputation 2 or Copper Scrap at 4. Reserve parts for local construction before exporting.",
            2400, 48, 24, 3500, 128, "industrial_harbor",
            new[] {
                "   [5][5][5][5][5][5][5]   ",
                "A#>[5][5][5][5][5][5][5]   ",
                "B#>[5][5][5][5][5][5][5]   ",
                "C#>[5][5][5][5][5][5][5]>#X",
                "   [5][5][5][5][5][5][5]   ",
                "   [5][5][5][5][5][5][5]   ",
                "   [5][5][5][5][5][5][5]   " });
        registrator.RecipeProtoBuilder.Start(RecursiveIndustryIds.Recipes.PackHarborConsignments)
            .AddInput(24, Ids.Products.ConstructionParts4)
            .AddInput(8, Ids.Products.VehicleParts3)
            .AddInput(12, Ids.Products.HouseholdGoods)
            .AddOutput(24, RecursiveIndustryIds.Products.HarborConsignment)
            .BuildAndAdd()
            .WithCommonInputPorts((Ids.Products.ConstructionParts4, "A"), (Ids.Products.VehicleParts3, "B"),
                (Ids.Products.HouseholdGoods, "C"))
            .WithCommonOutputPorts((RecursiveIndustryIds.Products.HarborConsignment, "X"))
            .BindTo(harbor, 90.Seconds());
    }

    private static void RegisterReclamation(ProtoRegistrator registrator)
    {
        var works = Commission(registrator, RecursiveIndustryIds.Machines.GrandReclamationWorks,
            "Grand Reclamation Works",
            "Make dumpable Dirt for a new shore or farm terrace. Split the crushed Rock when concrete needs Gravel. The split row needs a clear second outlet. Trucks and dumping designations still shape the land.",
            2000, 16, 28, 6500, 128, "reclamation",
            new[] {
                "   [5][5][5][5][5][5][5]   ",
                "   [5][5][5][5][5][5][5]   ",
                "A~>[5][5][5][5][5][5][5]>~X",
                "   [5][5][5][5][5][5][5]   ",
                "B~>[5][5][5][5][5][5][5]>~Y",
                "   [5][5][5][5][5][5][5]   ",
                "   [5][5][5][5][5][5][5]   " });
        registrator.RecipeProtoBuilder.Start(RecursiveIndustryIds.Recipes.ReclaimTopsoil)
            .AddInput(192, Ids.Products.Rock).AddInput(192, Ids.Products.Compost)
            .AddOutput(384, Ids.Products.Dirt).BuildAndAdd()
            .WithCommonInputPorts((Ids.Products.Rock, "A"), (Ids.Products.Compost, "B"))
            .WithCommonOutputPorts((Ids.Products.Dirt, "X"))
            .BindTo(works, 60.Seconds());
        registrator.RecipeProtoBuilder.Start(RecursiveIndustryIds.Recipes.ReclaimTopsoilAndGravel)
            .AddInput(192, Ids.Products.Rock).AddInput(96, Ids.Products.Compost)
            .AddOutput(192, Ids.Products.Dirt).AddOutput(96, Ids.Products.Gravel).BuildAndAdd()
            .WithCommonInputPorts((Ids.Products.Rock, "A"), (Ids.Products.Compost, "B"))
            .WithCommonOutputPorts((Ids.Products.Dirt, "X"), (Ids.Products.Gravel, "Y"))
            .BindTo(works, 60.Seconds());
    }

    private static void RegisterCampus(ProtoRegistrator registrator)
    {
        var settings = ((RecursiveIndustry)registrator.ActiveMod).JsonConfig;
        int period = System.Math.Max(checked(2 * settings.GetInt("pilot_validation_seconds", 360)),
            checked(4 * settings.GetInt("validation_seconds", 180)));
        int dossiers = checked(24 * settings.GetInt("validated_dossiers_per_batch", 1));
        int packages = checked(8 * settings.GetInt("validation_packages_per_batch", 8));
        var campus = Commission(registrator, RecursiveIndustryIds.Machines.NationalResearchCampus,
            "National Research Campus",
            "Run 24 physical trials and eight validation batches together. Saves staff and buildings but both Dossiers and Packages must move. Retain independent labs if demand is uneven.",
            3200, 144, 56, 26000, 640, "research_campus",
            new[] {
                "   [5][5][5][5][5][5][5]   ",
                "A#>[5][5][5][5][5][5][5]>#X",
                "B#>[5][5][5][5][5][5][5]   ",
                "C#>[5][5][5][5][5][5][5]>#Y",
                "D#>[5][5][5][5][5][5][5]   ",
                "E#>[5][5][5][5][5][5][5]>~Z",
                "   [5][5][5][5][5][5][5]   " });
        registrator.RecipeProtoBuilder.Start(RecursiveIndustryIds.Recipes.JointResearchCampaign)
            .AddInput(24, RecursiveIndustryIds.Products.ExperimentProgram)
            .AddInput(8, RecursiveIndustryIds.Products.ModelArchive)
            .AddInput(400, Ids.Products.LabEquipment4)
            .AddInput(96, Ids.Products.TitaniumAlloy)
            .AddInput(16, Ids.Products.Electronics3)
            .AddOutput(dossiers, RecursiveIndustryIds.Products.ValidatedResearchDossier)
            .AddOutput(packages, RecursiveIndustryIds.Products.ValidatedControlPackage)
            .EnableRecyclablesOutput().BuildAndAdd()
            .WithCommonInputPorts((RecursiveIndustryIds.Products.ExperimentProgram, "A"),
                (RecursiveIndustryIds.Products.ModelArchive, "B"), (Ids.Products.LabEquipment4, "C"),
                (Ids.Products.TitaniumAlloy, "D"), (Ids.Products.Electronics3, "E"))
            .WithCommonOutputPorts((RecursiveIndustryIds.Products.ValidatedResearchDossier, "X"),
                (RecursiveIndustryIds.Products.ValidatedControlPackage, "Y"), (Ids.Products.Recyclables, "Z"))
            .BindTo(campus, period.Seconds());
    }

    private static void RegisterOrbitalManufacturing(ProtoRegistrator registrator)
    {
        var plant = Commission(registrator, RecursiveIndustryIds.Machines.OrbitalManufacturingInitiative,
            "Orbital Manufacturing Initiative",
            "A ground facility for orbital crystal campaigns. Each return delivers Lenses and Sapphire Wafers together. Save one quarter of the polishing inputs at the cost of station hardware and Chemical Fuel.",
            2800, 56, 40, 14000, 384, "orbital_optics",
            new[] {
                "   [5][5][5][5][5][5][5]   ",
                "A~>[5][5][5][5][5][5][5]   ",
                "B#>[5][5][5][5][5][5][5]>#X",
                "C@>[5][5][5][5][5][5][5]   ",
                "D#>[5][5][5][5][5][5][5]>#Y",
                "E#>[5][5][5][5][5][5][5]   ",
                "   [5][5][5][5][5][5][5]   " });
        registrator.RecipeProtoBuilder.Start(RecursiveIndustryIds.Recipes.ReturnOrbitalOptics)
            .AddInput(96, Ids.Products.Alumina).AddInput(48, Ids.Products.DiamondPaste)
            .AddInput(48, Ids.Products.Ethanol).AddInput(4, Ids.Products.SpaceStationParts2)
            .AddInput(8, Ids.Products.ChemicalFuel)
            .AddOutput(64, Ids.Products.Lens).AddOutput(32, Ids.Products.SapphireWafer)
            .BuildAndAdd()
            .WithCommonInputPorts((Ids.Products.Alumina, "A"), (Ids.Products.DiamondPaste, "B"),
                (Ids.Products.Ethanol, "C"), (Ids.Products.SpaceStationParts2, "D"), (Ids.Products.ChemicalFuel, "E"))
            .WithCommonOutputPorts((Ids.Products.Lens, "X"), (Ids.Products.SapphireWafer, "Y"))
            .BindTo(plant, 120.Seconds());
    }
}
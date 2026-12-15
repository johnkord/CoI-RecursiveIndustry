using Mafi;
using Mafi.Base;
using Mafi.Collections.ImmutableCollections;
using Mafi.Core;
using Mafi.Core.Entities.Static;
using Mafi.Core.Entities.Static.Layout;
using Mafi.Core.Mods;
using Mafi.Core.Population;
using Mafi.Core.Products;
using Mafi.Core.Prototypes;
using Products = RecursiveIndustry.RecursiveIndustryIds.Products;
using Settlements = RecursiveIndustry.RecursiveIndustryIds.Settlements;

namespace RecursiveIndustry;

internal sealed partial class GreatWorksData
{
    internal const int ServiceUnitsPerThousand = 8;

    private static void RegisterMetropolis(ProtoRegistrator registrator)
    {
        var database = registrator.PrototypesDb;
        database.Add(new CountableProductProto(Products.PreventiveCareParcel, "Preventive Care Parcel",
            CountableProductGraphics.AbundanceCargo(database.GetOrThrow<CountableProductProto>(Ids.Products.MedicalSupplies3), "care_parcel")));
        database.Add(new CountableProductProto(Products.PublicCollection, "Public Collection",
            CountableProductGraphics.AbundanceCargo(database.GetOrThrow<CountableProductProto>(Ids.Products.ConsumerElectronics), "collection")));
        var works = Commission(registrator, RecursiveIndustryIds.Machines.MetropolitanDevelopment,
            "Metropolitan Development",
            "Supply preventive care and public learning together for 1,000 residents, or run one service separately. Collections need live Civic Knowledge, not Industrial Control. Both joint outputs need customers.",
            2000, 48, 16, 2000, 128, "metropolis",
            new[] {
                "A#>[5][5][5][5][5][5][5]   ",
                "B#>[5][5][5][5][5][5][5]>#X",
                "C#>[5][5][5][5][5][5][5]   ",
                "   [5][5][5][5][5][5][5]   ",
                "D#>[5][5][5][5][5][5][5]   ",
                "E#>[5][5][5][5][5][5][5]>#Y",
                "F:>[5][5][5][5][5][5][5]   " });

        registrator.RecipeProtoBuilder.Start(RecursiveIndustryIds.Recipes.PreparePreventiveCare)
            .SetPowerMultiplier(60.Percent())
            .AddInput(8, Ids.Products.MedicalSupplies3).AddInput(4, Ids.Products.OfficeSupplies)
            .AddInput(1, Products.ValidatedResearchDossier).AddOutput(24, Products.PreventiveCareParcel)
            .BuildAndAdd()
            .WithCommonInputPorts((Ids.Products.MedicalSupplies3, "A"), (Ids.Products.OfficeSupplies, "B"),
                (Products.ValidatedResearchDossier, "C"))
            .WithCommonOutputPorts((Products.PreventiveCareParcel, "X"))
            .BindTo(works, 180.Seconds());
        registrator.RecipeProtoBuilder.Start(RecursiveIndustryIds.Recipes.PreparePublicCollections)
            .SetPowerMultiplier(60.Percent())
            .AddInput(12, Ids.Products.Paper).AddInput(4, Ids.Products.ConsumerElectronics)
            .AddInput(300, Products.CivicKnowledgeStream).AddOutput(24, Products.PublicCollection)
            .BuildAndAdd()
            .WithCommonInputPorts((Ids.Products.Paper, "D"), (Ids.Products.ConsumerElectronics, "E"),
                (Products.CivicKnowledgeStream, "F"))
            .WithCommonOutputPorts((Products.PublicCollection, "Y"))
            .BindTo(works, 180.Seconds());
        registrator.RecipeProtoBuilder.Start(RecursiveIndustryIds.Recipes.SupplyMetropolis)
            .AddInput(8, Ids.Products.MedicalSupplies3).AddInput(4, Ids.Products.OfficeSupplies)
            .AddInput(1, Products.ValidatedResearchDossier).AddInput(12, Ids.Products.Paper)
            .AddInput(4, Ids.Products.ConsumerElectronics).AddInput(300, Products.CivicKnowledgeStream)
            .AddOutput(24, Products.PreventiveCareParcel).AddOutput(24, Products.PublicCollection)
            .BuildAndAdd()
            .WithCommonInputPorts((Ids.Products.MedicalSupplies3, "A"), (Ids.Products.OfficeSupplies, "B"),
                (Products.ValidatedResearchDossier, "C"), (Ids.Products.Paper, "D"),
                (Ids.Products.ConsumerElectronics, "E"), (Products.CivicKnowledgeStream, "F"))
            .WithCommonOutputPorts((Products.PreventiveCareParcel, "X"), (Products.PublicCollection, "Y"))
            .BindTo(works, 180.Seconds());

        RegisterService(registrator, Settlements.PreventiveCareCenter, Settlements.PreventiveCareNeed,
            "Preventive Care Center", "Preventive care",
            "An optional staffed supplement to clinics. At 1,000 residents, supply 8 Care Parcels and remove 2 Waste per month for up to +2 Health. No Unity bonus.",
            "preventive_care", 24, 400, 2, 0,
            Products.PreventiveCareParcel, ServiceUnitsPerThousand, Ids.Products.Waste, 2, "<A#", ">X~");
        RegisterService(registrator, Settlements.ArtsAndLearningHall, Settlements.PublicLearningNeed,
            "Arts and Learning Hall", "Arts and public learning",
            "Exhibitions, lending and public classes. At 1,000 residents, supply 8 Public Collections per month for up to 1 Unity and one returned Dataset Archive.",
            "learning_hall", 16, 300, 0, 1,
            Products.PublicCollection, ServiceUnitsPerThousand, Products.DatasetArchive, 1, "<A#", ">X#");
        RegisterService(registrator, Settlements.PublicGardens, Settlements.UrbanGreeneryNeed,
            "Public Gardens", "Urban green space",
            "A public park for recreation. At 1,000 residents, renew the beds with 20 Dirt per month and return 4 Compost. Up to +1 Health and 0.4 Unity. No global pollution modifier.",
            "public_gardens", 12, 100, 1, 0.4,
            Ids.Products.Dirt, 20, Ids.Products.Compost, 4, "<A~", ">X~");
    }

    private static void RegisterService(ProtoRegistrator registrator, StaticEntityProto.ID building, Proto.ID needId,
        string name, string needName, string description, string site, int staff, int powerKw, int health, double unity,
        ProductProto.ID input, int consumed, ProductProto.ID output, int returned, string inlet, string outlet)
    {
        var database = registrator.PrototypesDb;
        string icon = AbundanceArt.Icon(site);
        var services = database.GetOrThrow<UpointsStatsCategoryProto>(new Proto.ID("UpointsStatsCat_Services"));
        var category = database.Add(new UpointsCategoryProto(needId, icon, services, hideCount: true));
        PopNeedProto.HealthData? benefit = health == 0 ? null : new PopNeedProto.HealthData(health.Percent(),
            database.Add(new HealthPointsCategoryProto(needId, icon)));
        var need = database.Add(new PopNeedProto(needId, Proto.CreateStr(needId, needName, description),
            unity.Upoints(), category, benefit, null, null, new PopNeedProto.Gfx(icon)));
        registrator.SettlementModuleProtoBuilder.Start(name, building)
            .Description(description).SetNeed(need)
            .SetCost(Costs.Build.CP4(320).Product(32, Ids.Products.Electronics4)
                .Product(8, Products.ValidatedControlPackage).Workers(staff).MaintenanceT2(4))
            .SetElectricityConsumed(powerKw.Kw())
            .SetCategories(Ids.ToolbarCategories.Housing)
            .SetLayout(new EntityLayoutParams(null, null, portsCanOnlyConnectToTransports: false, Ids.TerrainTileSurfaces.SettlementPaths),
                "[4][4][4][4][4][4][4][4][4][4][4]   ",
                "[4][4][4][4][4][4][4][4][4][4][4]   ",
                "[4][4][4][4][4][4][4][4][4][4][4]" + inlet,
                "[4][4][4][4][4][4][4][4][4][4][4]   ",
                "[4][4][4][4][4][4][4][4][4][4][4]" + outlet,
                "[4][4][4][4][4][4][4][4][4][4][4]   ",
                "[4][4][4][4][4][4][4][4][4][4][4]   ")
            .SetInput(database.GetOrThrow<ProductProto>(input), (consumed / 1000.0).ToFix64(), consumed * 12)
            .SetOutput(database.GetOrThrow<ProductProto>(output), (returned / 1000.0).ToFix64(), returned * 12)
            .SetPrefabPath(AbundanceArt.Prefab(site))
            .SetCustomIconPath(icon).SetStayConnectedToLogisticsByDefault().BuildAndAdd();
    }
}
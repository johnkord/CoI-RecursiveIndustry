using System;
using System.Collections.Generic;
using System.Linq;
using Mafi;
using Mafi.Base;
using Mafi.Core.Entities.Static.Layout;
using Mafi.Core.Factory.Machines;
using Mafi.Core.Factory.Recipes;
using Mafi.Core.Mods;
using Mafi.Core.Products;
using Mafi.Core.Prototypes;

namespace RecursiveIndustry;

internal sealed class UniversalIndustryData : IModData
{
    public void RegisterData(ProtoRegistrator registrator)
    {
        var directByRecipe = ResolveDirectBindings(registrator.PrototypesDb);
        DataProductProto industrialControlStream = registrator.PrototypesDb
            .GetOrThrow<DataProductProto>(
                RecursiveIndustryIds.Products.IndustrialControlStream);
        var integrated = UniversalIndustryCatalog.IntegratedRecipes
            .Select(spec => ResolveIntegratedRecipe(
                spec,
                directByRecipe,
                industrialControlStream,
                registrator.PrototypesDb))
            .ToArray();
        var authored = UniversalIndustryCatalog.AuthoredRecipes
            .Select(spec => ResolveAuthoredRecipe(
                spec,
                registrator.PrototypesDb))
            .ToArray();
        var precision = UniversalIndustryCatalog.PrecisionRecipes
            .Select(spec => ResolvePrecisionRecipe(
                spec,
                directByRecipe))
            .ToArray();
        var economy = UniversalIndustryCatalog.EconomyRecipes
            .Select(spec => ResolveEconomyRecipe(spec, directByRecipe)).ToArray();

        int directCount = 0;
        foreach (UniversalFacilitySpec facility in UniversalIndustryCatalog.Facilities)
        {
            ResolvedDirectBinding[] direct = facility.DirectBindings
                .Select(spec => directByRecipe[spec.RecipeId])
                .ToArray();
            ResolvedCustomRecipe[] custom = integrated
                .Concat(authored)
                .Concat(precision)
                .Concat(economy)
                .Where(recipe => recipe.MachineKey == facility.Key)
                .ToArray();
            ResolvedCustomRecipe sideDraw = custom.SingleOrDefault(recipe => recipe.Spec is UniversalIntegratedRecipeSpec spec
                && spec.Id.Equals(RecursiveIndustryIds.Recipes.IntegratedElectronicsSideDraw));
            UniversalPortPlan ports = UniversalPortPlan.Create(
                direct.Select(binding => RecipeVector.FromRecipe(binding.Recipe))
                    .Concat(custom.Where(recipe => recipe != sideDraw).Select(recipe => recipe.Vector)), facility.BodyColumns, facility.BodyRows,
                addSideDraw: sideDraw != null, appendDataPort: facility.Key == "alloy_glass_works");
            MachineProto machine = BuildMachine(registrator, facility, direct, ports);

            foreach (ResolvedDirectBinding binding in direct)
            {
                Bind(
                    binding.Recipe,
                    machine,
                    binding.SourceBinding.Duration,
                    multiplier: checked(binding.SourceBinding.Multiplier * 4),
                    binding.SourceBinding.MinPartialUtilization,
                    RecipeVector.FromRecipe(binding.Recipe),
                    ports);
                directCount++;
            }

            foreach (ResolvedCustomRecipe recipe in custom)
            {
                RegisterCustomRecipe(registrator, machine, recipe, ports);
            }
        }

        if (directCount != 231)
        {
            throw new InvalidOperationException(
            $"Universal Industry expected 231 direct bindings, registered {directCount}.");
        }
        Log.Info(
            "RecursiveIndustry: Universal Industry registered "
            + UniversalIndustryCatalog.Facilities.Length
            + " facilities, " + directCount + " direct bindings, "
            + integrated.Length + " Integrated recipes, and "
            + precision.Length + " Precision recipes, plus "
            + authored.Length + " exact authored recipes, and " + economy.Length + " Economy recipes");
    }

    private static Dictionary<string, ResolvedDirectBinding> ResolveDirectBindings(ProtosDb db)
    {
        var result = new Dictionary<string, ResolvedDirectBinding>(StringComparer.Ordinal);
        foreach (UniversalFacilitySpec facility in UniversalIndustryCatalog.Facilities)
        {
            foreach (UniversalDirectBindingSpec spec in facility.DirectBindings)
            {
                if (result.ContainsKey(spec.RecipeId))
                {
                    throw new InvalidOperationException(
                        $"Universal Industry direct recipe '{spec.RecipeId}' has multiple owners.");
                }
                result.Add(
                    spec.RecipeId,
                    ResolveSourceBinding(db, spec.RecipeId, spec.SourceMachineId));
            }
        }
        return result;
    }

    private static ResolvedDirectBinding ResolveSourceBinding(
        ProtosDb db,
        string recipeIdValue,
        string sourceMachineIdValue)
    {
        var recipeId = new RecipeProto.ID(recipeIdValue);
        var sourceMachineId = new MachineProto.ID(sourceMachineIdValue);
        RecipeProto recipe = db.GetOrThrow<RecipeProto>(recipeId);
        MachineProto sourceMachine = db.GetOrThrow<MachineProto>(sourceMachineId);
        MachineRecipeBinding sourceBinding = FindBinding(sourceMachine, recipe);
        if (sourceBinding.Multiplier <= 0)
        {
            throw new InvalidOperationException(
                $"Universal Industry source '{recipeIdValue}' uses non-positive multiplier "
                + sourceBinding.Multiplier + ".");
        }
        return new ResolvedDirectBinding(recipe, sourceMachine, sourceBinding);
    }

    private static MachineRecipeBinding FindBinding(MachineProto machine, RecipeProto recipe)
    {
        foreach (MachineRecipeBinding binding in machine.RecipeBindings)
        {
            if (binding.Recipe == recipe)
            {
                return binding;
            }
        }
        throw new InvalidOperationException(
            $"Recipe '{recipe.Id}' is not bound to declared source machine '{machine.Id}'.");
    }

    private static ResolvedCustomRecipe ResolveIntegratedRecipe(
        UniversalIntegratedRecipeSpec spec,
        IReadOnlyDictionary<string, ResolvedDirectBinding> directByRecipe,
        DataProductProto industrialControlStream,
        ProtosDb db)
    {
        RecipeVector materialVector = Compose(spec, directByRecipe, db);
        if (spec.Id.Equals(RecursiveIndustryIds.Recipes.IntegratedSlagConcrete)
            || spec.Id.Equals(RecursiveIndustryIds.Recipes.IntegratedTitaniumAlloyCasting))
        {
            var first = spec.Id.Equals(RecursiveIndustryIds.Recipes.IntegratedSlagConcrete)
                ? Ids.Products.SlagCrushed : Ids.Products.MoltenTitanium;
            materialVector = new RecipeVector(materialVector.Inputs.OrderByDescending(input => input.Product.Id.Equals(first)).ToArray(), materialVector.Outputs);
        }
        if (spec.Id.Equals(RecursiveIndustryIds.Recipes.IntegratedElectronicsSideDraw))
        {
            ProductAmount primary = materialVector.Outputs.Single(item => item.Product.Id.Equals(Ids.Products.Electronics3));
            ProductAmount intermediate = materialVector.Outputs.Single(item => item.Product.Id.Equals(Ids.Products.Electronics2));
            if (materialVector.Outputs.Length != 2 || primary.Quantity != 16 || intermediate.Quantity != 16)
                throw new InvalidOperationException("Open Integration needs exactly 16 Electronics III and 16 Electronics II.");
            materialVector = new RecipeVector(materialVector.Inputs, new[] { primary, intermediate });
        }
        Duration effectiveDuration = ResolveEffectiveDuration(
            materialVector,
            spec.DurationSeconds.Seconds());
        return new ResolvedCustomRecipe(
            spec,
            AppendIndustrialControlInput(
                materialVector,
                industrialControlStream,
                effectiveDuration),
            effectiveDuration);
    }

    private static ResolvedCustomRecipe ResolvePrecisionRecipe(
        UniversalPrecisionRecipeSpec spec,
        IReadOnlyDictionary<string, ResolvedDirectBinding> directByRecipe)
    {
        RecipeVector materialVector = BuildPrecision(spec, directByRecipe);
        Duration nominalDuration =
            directByRecipe[spec.SourceRecipeId].SourceBinding.Duration * 2;
        Duration effectiveDuration = ResolveEffectiveDuration(
            materialVector,
            nominalDuration);
        return new ResolvedCustomRecipe(
            spec,
            materialVector,
            effectiveDuration);
    }

    private static ResolvedCustomRecipe ResolveAuthoredRecipe(
        UniversalAuthoredRecipeSpec spec,
        ProtosDb db)
    {
        ProductAmount[] ResolveAmounts(UniversalProductAmountSpec[] amounts) =>
            amounts
                .Select(amount => new ProductAmount(
                    db.GetOrThrow<ProductProto>(amount.ProductId),
                    amount.Quantity,
                    amount.TriggerAtStart))
                .ToArray();

        var vector = new RecipeVector(
            ResolveAmounts(spec.Inputs),
            ResolveAmounts(spec.Outputs));
        Duration effectiveDuration = ResolveEffectiveDuration(
            vector,
            spec.DurationSeconds.Seconds());
        return new ResolvedCustomRecipe(spec, vector, effectiveDuration);
    }

    private static ResolvedCustomRecipe ResolveEconomyRecipe(
        UniversalEconomyRecipeSpec spec,
        IReadOnlyDictionary<string, ResolvedDirectBinding> directByRecipe)
    {
        ResolvedDirectBinding source = directByRecipe[spec.SourceRecipeId];
        int multiplier = checked(source.SourceBinding.Multiplier * 4);
        var vector = new RecipeVector(
            source.Recipe.AllInputs.Select(input => new ProductAmount(input.Product, checked(input.Quantity.Value * multiplier), false)).ToArray(),
            source.Recipe.AllOutputs.Select(output => new ProductAmount(output.Product, checked(output.Quantity.Value * multiplier), output.TriggerAtStart)).ToArray());
        return new ResolvedCustomRecipe(spec, vector, ResolveEffectiveDuration(vector, source.SourceBinding.Duration * 2));
    }

    private static Duration ResolveEffectiveDuration(
        RecipeVector materialVector,
        Duration nominalDuration)
    {
        Duration materialTransportFloor = GetMaterialTransportDurationFloor(
            materialVector,
            multiplier: 1);
        return nominalDuration < materialTransportFloor
            ? materialTransportFloor
            : nominalDuration;
    }

    private static RecipeVector AppendIndustrialControlInput(
        RecipeVector materialVector,
        DataProductProto industrialControlStream,
        Duration effectiveDuration)
    {
        int streamQuantity = checked(effectiveDuration.SecondsFloored);
        if (streamQuantity <= 0)
        {
            throw new InvalidOperationException(
                "Industrial Control Stream quantity must be positive.");
        }
        return new RecipeVector(
            materialVector.Inputs
                .Concat(new[]
                {
                    new ProductAmount(
                        industrialControlStream,
                        streamQuantity,
                        false),
                })
                .ToArray(),
            materialVector.Outputs);
    }

    private static RecipeVector Compose(
        UniversalIntegratedRecipeSpec spec,
        IReadOnlyDictionary<string, ResolvedDirectBinding> directByRecipe,
        ProtosDb db)
    {
        var quantities = new Dictionary<ProductProto, int>();
        var triggerAtStart = new Dictionary<ProductProto, bool>();
        foreach (UniversalSourceRecipeSpec source in spec.Sources)
        {
            ResolvedDirectBinding binding;
            if (!directByRecipe.TryGetValue(source.RecipeId, out binding))
            {
                if (string.IsNullOrEmpty(source.SourceMachineId))
                {
                    throw new InvalidOperationException(
                        $"Integrated source '{source.RecipeId}' is not Direct-owned and has no "
                        + "explicit source machine.");
                }
                binding = ResolveSourceBinding(
                    db,
                    source.RecipeId,
                    source.SourceMachineId);
            }
            RecipeProto recipe = binding.Recipe;
            int multiplier = checked(source.Multiplier * binding.SourceBinding.Multiplier);
            foreach (RecipeInput input in recipe.AllInputs)
            {
                AddQuantity(
                    quantities,
                    input.Product,
                    checked(-input.Quantity.Value * multiplier));
            }
            foreach (RecipeOutput output in recipe.AllOutputs)
            {
                AddQuantity(
                    quantities,
                    output.Product,
                    checked(output.Quantity.Value * multiplier));
                if (output.TriggerAtStart)
                {
                    triggerAtStart[output.Product] = true;
                }
            }
        }
        return RecipeVector.FromNet(quantities, triggerAtStart, spec.BatchScale);
    }

    private static RecipeVector BuildPrecision(
        UniversalPrecisionRecipeSpec spec,
        IReadOnlyDictionary<string, ResolvedDirectBinding> directByRecipe)
    {
        ResolvedDirectBinding binding = directByRecipe[spec.SourceRecipeId];
        RecipeProto source = binding.Recipe;
        int sourceMultiplier = binding.SourceBinding.Multiplier;
        return new RecipeVector(
            source.AllInputs
                .Select(input => new ProductAmount(
                    input.Product,
                    checked(input.Quantity.Value * sourceMultiplier * 7),
                    false))
                .ToArray(),
            source.AllOutputs
                .Select(output => new ProductAmount(
                    output.Product,
                    checked(output.Quantity.Value * sourceMultiplier * 8),
                    output.TriggerAtStart))
                .ToArray());
    }

    private static void AddQuantity(
        IDictionary<ProductProto, int> quantities,
        ProductProto product,
        int quantity)
    {
        quantities.TryGetValue(product, out int current);
        quantities[product] = checked(current + quantity);
    }

    private static MachineProto BuildMachine(
        ProtoRegistrator registrator,
        UniversalFacilitySpec spec,
        ResolvedDirectBinding[] direct,
        UniversalPortPlan ports)
    {
        EntityCostsTpl.Builder costs = Costs.Build
            .CP4(spec.Cp4)
            .Product(spec.Electronics4, Ids.Products.Electronics4)
            .Product(spec.Packages, RecursiveIndustryIds.Products.ValidatedControlPackage)
            .Product(spec.Programs, RecursiveIndustryIds.Products.FrontierProgram);
        if (spec.Dossiers > 0)
        {
            costs = costs.Product(
                spec.Dossiers,
                RecursiveIndustryIds.Products.ValidatedResearchDossier);
        }
        if (spec.Calibration > 0)
        {
            costs = costs.Product(
                spec.Calibration,
                RecursiveIndustryIds.Products.OrbitalPowerCalibration);
        }
        costs = costs.Workers(spec.Workers);
        costs = ApplyMaintenance(costs, spec);

        int sourceEquivalentPowerKw = direct.Max(binding => checked(
            (int)(binding.SourceMachine.ElectricityConsumed.Value / Electricity.OneKw.Value)
            * 4));
        int powerQuantum = checked(spec.PowerRoundingKw * 100);
        int minimumPowerKw = Math.Max(500, checked(
            (sourceEquivalentPowerKw * spec.SourcePowerPercent + powerQuantum - 1)
            / powerQuantum * spec.PowerRoundingKw));
        if (spec.PowerKw < minimumPowerKw)
        {
            throw new InvalidOperationException(
                $"Universal facility '{spec.Key}' declares {spec.PowerKw} kW, below its "
                + $"{minimumPowerKw} kW Direct source envelope.");
        }
        bool useChemicalPlantBasis = ports.BodyRows > 5;
        string prefabPath = BuildingModelPaths.Universal(spec.Key);

        MachineProto machine;
        if (useChemicalPlantBasis)
        {
            machine = registrator.MachineProtoBuilder
                .Start(spec.Name, spec.Id)
                .Description(
                    "Direct rows handle four source batches at once. Port capacity can lengthen the cycle. Compare output in Reconstruction Planner.")
                .SetCost(costs)
                .SetElectricityConsumption(spec.PowerKw.Kw())
                .SetComputingConsumption(Computing.FromTFlops(spec.Computing))
                .SetCategories(Ids.ToolbarCategories.Production_General)
                .SetLayout(new EntityLayoutParams(), ports.LayoutRows)
                .SetPrefabPath(prefabPath)
                .SetCustomIconPath(spec.IconPath)
                .BuildAndAdd();
        }
        else
        {
            machine = registrator.MachineProtoBuilder
                .Start(spec.Name, spec.Id)
                .Description(
                    "Direct rows handle four source batches at once. Port capacity can lengthen the cycle. Compare output in Reconstruction Planner.")
                .SetCost(costs)
                .SetElectricityConsumption(spec.PowerKw.Kw())
                .SetComputingConsumption(Computing.FromTFlops(spec.Computing))
                .SetCategories(Ids.ToolbarCategories.Production_General)
                .SetLayout(new EntityLayoutParams(), ports.LayoutRows)
                .SetPrefabPath(prefabPath)
                .SetCustomIconPath(spec.IconPath)
                .BuildAndAdd().WithAssemblerSound(registrator);
        }
        Log.Info(
            "RecursiveIndustry: Universal facility " + spec.Key
            + " power_kw=" + spec.PowerKw
            + " source_equivalent_power_kw=" + sourceEquivalentPowerKw
            + " maintenance=" + machine.Costs.Maintenance
            + " maintenance_tier=" + spec.MaintenanceTier
            + " maintenance_per_month=" + spec.MaintenancePerMonth
            + " logical_port_rows=" + ports.RequiredRows
            + " layout_rows=" + ports.BodyRows
            + " right_side_inputs=" + ports.RightSideInputPorts
            + " top_side_inputs=" + ports.TopSideInputPorts
            + " presentation=" + prefabPath);
        return machine;
    }

    private static EntityCostsTpl.Builder ApplyMaintenance(
        EntityCostsTpl.Builder costs,
        UniversalFacilitySpec spec)
    {
        return spec.MaintenanceTier switch
        {
            UniversalMaintenanceTier.I => costs.MaintenanceT1(spec.MaintenancePerMonth),
            UniversalMaintenanceTier.II => costs.MaintenanceT2(spec.MaintenancePerMonth),
            UniversalMaintenanceTier.III => costs.MaintenanceT3(spec.MaintenancePerMonth),
            _ => throw new InvalidOperationException(
                $"Unknown maintenance tier for universal facility '{spec.Key}'."),
        };
    }

    private static void RegisterCustomRecipe(
        ProtoRegistrator registrator,
        MachineProto machine,
        ResolvedCustomRecipe resolved,
        UniversalPortPlan ports)
    {
        RecipeProto.ID id;
        string name;
        string description;
        int powerMultiplierPercent;
        if (resolved.Spec is UniversalIntegratedRecipeSpec integrated)
        {
            id = integrated.Id;
            name = integrated.Name;
            description = name
                + ". Cross-stage composition requiring continuous Industrial Control Stream.";
            powerMultiplierPercent = integrated.PowerMultiplierPercent;
        }
        else if (resolved.Spec is UniversalPrecisionRecipeSpec precision)
        {
            id = precision.Id;
            name = precision.Name;
            description = name
                + ". Fiber-free high-power process optimization using 12.5% less feedstock per output.";
            powerMultiplierPercent = 200;
        }
        else if (resolved.Spec is UniversalAuthoredRecipeSpec authored)
        {
            id = authored.Id;
            name = authored.Name;
            description = name
                + ". Fiber-free adaptive bioprocessing with explicit material and residual vectors.";
            powerMultiplierPercent = authored.PowerMultiplierPercent;
        }
        else if (resolved.Spec is UniversalEconomyRecipeSpec economy)
        {
            id = economy.Id;
            name = economy.Name;
            description = name + ". Same material yield at half Direct throughput and 30% active process power. Extra hosts retain Computing and maintenance obligations.";
            powerMultiplierPercent = economy.PowerMultiplierPercent;
        }
        else
        {
            throw new InvalidOperationException("Unknown universal recipe specification.");
        }

        RecipeProtoBuilder.State builder = registrator.RecipeProtoBuilder
            .Start(id)
            .Description(description);
        foreach (ProductAmount input in resolved.Vector.Inputs)
        {
            builder.AddInput(input.Product, new Quantity(input.Quantity));
        }
        foreach (ProductAmount output in resolved.Vector.Outputs)
        {
            builder.AddOutput(
                output.Product,
                new Quantity(output.Quantity),
                triggerAtStart: output.TriggerAtStart);
        }
        RecipeProto recipe = builder
            .SetPowerMultiplier(powerMultiplierPercent.Percent())
            .BuildAndAdd()
            .Recipe;
        Bind(
            recipe,
            machine,
            resolved.EffectiveDuration,
            1,
            null,
            resolved.Vector,
            ports);
    }

    private static void Bind(
        RecipeProto recipe,
        MachineProto machine,
        Duration duration,
        int multiplier,
        Percent? minPartialUtilization,
        RecipeVector vector,
        UniversalPortPlan ports)
    {
        Duration materialTransportFloor = GetMaterialTransportDurationFloor(
            vector,
            multiplier,
            wholeSeconds: false);
        Duration dataTransportFloor = GetDataTransportDurationFloor(
            vector,
            multiplier);
        Duration transportFloor = materialTransportFloor < dataTransportFloor
            ? dataTransportFloor
            : materialTransportFloor;
        if (duration < transportFloor)
        {
            Log.Info(
                "RecursiveIndustry: Universal recipe " + recipe.Id
                + " duration raised from " + duration
                + " to " + transportFloor
                + " for single-port transport capacity");
            duration = transportFloor;
        }
        recipe
            .WithCommonInputPorts(ports.MapInputs(vector))
            .WithCommonOutputPorts(ports.MapOutputs(vector))
            .BindTo(machine, duration, multiplier, minPartialUtilization);
    }

    private static Duration GetMaterialTransportDurationFloor(
        RecipeVector vector,
        int multiplier,
        bool wholeSeconds = true)
    {
        int ticksPerSecond = 1.Seconds().Ticks;
        int resolution = wholeSeconds ? 1 : ticksPerSecond;
        int minimum = 0;
        foreach (ProductAmount amount in vector.Inputs.Concat(vector.Outputs))
        {
            int capacity = amount.Product switch
            {
                CountableProductProto or LooseProductProto => 450,
                MoltenProductProto => 120,
                FluidProductProto => 900,
                _ => 0,
            };
            if (capacity == 0) continue;
            int demand = checked(amount.Quantity * multiplier * 60 * resolution);
            minimum = Math.Max(minimum, CeilDiv(demand, capacity));
        }
        return wholeSeconds ? minimum.Seconds() : Duration.FromTicks(minimum);
    }

    private static Duration GetDataTransportDurationFloor(
        RecipeVector vector,
        int multiplier)
    {
        int requiredSeconds = 0;
        foreach (ProductAmount amount in vector.Inputs.Concat(vector.Outputs))
        {
            if (amount.Product is DataProductProto)
            {
                int quantity = checked(amount.Quantity * multiplier);
                int seconds = CeilDiv(checked(quantity * 3), 10);
                requiredSeconds = Math.Max(requiredSeconds, seconds);
            }
        }
        return requiredSeconds.Seconds();
    }

    private static int CeilDiv(int numerator, int denominator)
    {
        return checked((numerator + denominator - 1) / denominator);
    }

    private sealed class ResolvedDirectBinding
    {
        public readonly RecipeProto Recipe;
        public readonly MachineProto SourceMachine;
        public readonly MachineRecipeBinding SourceBinding;

        public ResolvedDirectBinding(
            RecipeProto recipe,
            MachineProto sourceMachine,
            MachineRecipeBinding sourceBinding)
        {
            Recipe = recipe;
            SourceMachine = sourceMachine;
            SourceBinding = sourceBinding;
        }
    }

    private sealed class ResolvedCustomRecipe
    {
        public readonly object Spec;
        public readonly RecipeVector Vector;
        public readonly Duration EffectiveDuration;

        public string MachineKey => Spec switch
        {
            UniversalIntegratedRecipeSpec integrated => integrated.MachineKey,
            UniversalAuthoredRecipeSpec authored => authored.MachineKey,
            UniversalPrecisionRecipeSpec precision => precision.MachineKey,
            UniversalEconomyRecipeSpec economy => economy.MachineKey,
            _ => throw new InvalidOperationException(
                "Unknown universal recipe specification."),
        };

        public ResolvedCustomRecipe(
            object spec,
            RecipeVector vector,
            Duration effectiveDuration)
        {
            Spec = spec;
            Vector = vector;
            EffectiveDuration = effectiveDuration;
        }
    }

    private sealed class RecipeVector
    {
        public readonly ProductAmount[] Inputs;
        public readonly ProductAmount[] Outputs;

        public RecipeVector(ProductAmount[] inputs, ProductAmount[] outputs)
        {
            Inputs = inputs;
            Outputs = outputs;
        }

        public static RecipeVector FromRecipe(RecipeProto recipe)
        {
            return new RecipeVector(
                recipe.AllInputs
                    .Select(input => new ProductAmount(
                        input.Product,
                        input.Quantity.Value,
                        false))
                    .ToArray(),
                recipe.AllOutputs
                    .Select(output => new ProductAmount(
                        output.Product,
                        output.Quantity.Value,
                        output.TriggerAtStart))
                    .ToArray());
        }

        public static RecipeVector FromNet(
            IReadOnlyDictionary<ProductProto, int> quantities,
            IReadOnlyDictionary<ProductProto, bool> triggerAtStart,
            int scale)
        {
            ProductAmount[] inputs = quantities
                .Where(item => item.Value < 0)
                .OrderBy(item => item.Key.Id.Value, StringComparer.Ordinal)
                .Select(item => new ProductAmount(
                    item.Key,
                    checked(-item.Value * scale),
                    false))
                .ToArray();
            ProductAmount[] outputs = quantities
                .Where(item => item.Value > 0)
                .OrderBy(item => item.Key.Id.Value, StringComparer.Ordinal)
                .Select(item => new ProductAmount(
                    item.Key,
                    checked(item.Value * scale),
                    triggerAtStart.TryGetValue(item.Key, out bool trigger) && trigger))
                .ToArray();
            return new RecipeVector(inputs, outputs);
        }
    }

    private sealed class ProductAmount
    {
        public readonly ProductProto Product;
        public readonly int Quantity;
        public readonly bool TriggerAtStart;

        public ProductAmount(ProductProto product, int quantity, bool triggerAtStart)
        {
            Product = product;
            Quantity = quantity;
            TriggerAtStart = triggerAtStart;
        }
    }

    private sealed class UniversalPortPlan
    {
        private const string Names = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
        private static readonly char[] KindOrder = { '#', '~', '\'', '@', ':' };

        private readonly Dictionary<char, string[]> m_inputPorts;
        private readonly Dictionary<char, string[]> m_outputPorts;

        public readonly string[] LayoutRows;

        public readonly int RequiredRows;
        public readonly int BodyRows;
        public readonly int RightSideInputPorts;
        public readonly int TopSideInputPorts;

        private UniversalPortPlan(
            Dictionary<char, string[]> inputPorts,
            Dictionary<char, string[]> outputPorts,
            string[] layoutRows,
            int bodyRows,
            int rightSideInputPorts,
            int topSideInputPorts)
        {
            m_inputPorts = inputPorts;
            m_outputPorts = outputPorts;
            LayoutRows = layoutRows;
            RequiredRows = Math.Max(
                inputPorts.Values.Sum(names => names.Length),
                outputPorts.Values.Sum(names => names.Length));
            BodyRows = bodyRows;
            RightSideInputPorts = rightSideInputPorts;
            TopSideInputPorts = topSideInputPorts;
        }

        public static UniversalPortPlan Create(IEnumerable<RecipeVector> vectors, int selectedColumns = 0, int selectedRows = 0,
            bool addSideDraw = false, bool appendDataPort = false)
        {
            RecipeVector[] all = vectors.ToArray();
            Dictionary<char, int> inputCounts = MaxCounts(all.Select(vector => vector.Inputs));
            Dictionary<char, int> outputCounts = MaxCounts(all.Select(vector => vector.Outputs));
            int nextName = 0;
            if (appendDataPort)
            {
                if (!inputCounts.TryGetValue(':', out int count) || count != 1)
                    throw new InvalidOperationException("Alloy and Glass Works needs one dedicated control input.");
                inputCounts.Remove(':');
            }
            Dictionary<char, string[]> inputs = Allocate(inputCounts, ref nextName);
            Dictionary<char, string[]> outputs = Allocate(outputCounts, ref nextName);
            if (appendDataPort)
            {
                if (nextName != 7) throw new InvalidOperationException("Alloy and Glass Works must retain ports A through G.");
                inputs[':'] = new[] { Names[nextName++].ToString() };
            }
            if (nextName > Names.Length)
            {
                throw new InvalidOperationException(
                    $"Universal Industry layout needs {nextName} ports; maximum is {Names.Length}.");
            }

            var flatInputs = Flatten(inputs);
            var flatOutputs = Flatten(outputs);
            int rows = Math.Max(flatInputs.Count - (appendDataPort ? 1 : 0), flatOutputs.Count);
            bool useChemicalPlantBasis = rows > 5;
            int bodyRows = selectedRows > 0 ? selectedRows : useChemicalPlantBasis ? 7 : Math.Max(rows, 5);
            int bodyColumns = selectedColumns > 0 ? selectedColumns : useChemicalPlantBasis ? 7 : 6;
            if (flatOutputs.Count > bodyRows)
            {
                throw new InvalidOperationException(
                    "Universal Industry layout needs " + flatOutputs.Count
                    + " output edge slots; the selected shell supports "
                    + bodyRows + ".");
            }
            int overflowInputs = Math.Max(0, flatInputs.Count - bodyRows);
            int rightSideInputs = Math.Min(
                overflowInputs,
                bodyRows - flatOutputs.Count);
            int topSideInputs = overflowInputs - rightSideInputs;
            int sideDrawRow = -1;
            if (addSideDraw && outputs['#'].Length < 2)
            {
                sideDrawRow = flatOutputs.Count + rightSideInputs;
                if (outputs['#'].Length != 1 || sideDrawRow >= bodyRows || nextName >= Names.Length)
                    throw new InvalidOperationException("Open Integration cannot add a second countable outlet without moving existing ports.");
                outputs['#'] = new[] { outputs['#'][0], Names[nextName].ToString() };
            }
            if (topSideInputs > bodyColumns)
            {
                throw new InvalidOperationException(
                    "Universal Industry layout needs " + topSideInputs
                    + " top-side input slots; the selected shell supports "
                    + bodyColumns + ".");
            }
            string body = string.Concat(Enumerable.Range(0, bodyColumns).Select(index =>
                !useChemicalPlantBasis ? "[4]" : index < 3 ? "[7]" : index == 3 ? "[6]" : "[5]"));
            int bodyOffset = topSideInputs > 0 ? 1 : 0;
            var layout = new string[bodyRows + bodyOffset];
            if (topSideInputs > 0)
            {
                layout[0] = BuildTopInputRow(
                    flatInputs
                        .Skip(bodyRows + rightSideInputs)
                        .Take(topSideInputs)
                        .ToArray(),
                    bodyColumns);
            }
            for (int index = 0; index < bodyRows; index++)
            {
                string input = index < flatInputs.Count
                    ? flatInputs[index].name + flatInputs[index].kind + ">"
                    : "   ";
                string rightPort;
                if (index < flatOutputs.Count)
                {
                    rightPort = ">" + flatOutputs[index].kind + flatOutputs[index].name;
                }
                else if (index == sideDrawRow)
                {
                    rightPort = ">#" + outputs['#'][1];
                }
                else
                {
                    int rightInputIndex = bodyRows + index - flatOutputs.Count;
                    rightPort = rightInputIndex < bodyRows + rightSideInputs
                        ? "<" + flatInputs[rightInputIndex].kind + flatInputs[rightInputIndex].name
                        : "   ";
                }
                layout[index + bodyOffset] = input + body + rightPort;
            }
            return new UniversalPortPlan(
                inputs,
                outputs,
                layout,
                bodyRows,
                rightSideInputs,
                topSideInputs);
        }

        private static string BuildTopInputRow(
            IReadOnlyList<(char kind, string name)> ports,
            int bodyColumns)
        {
            int leftColumns = (bodyColumns - ports.Count) / 2;
            int rightColumns = bodyColumns - ports.Count - leftColumns;
            return "   "
                + new string(' ', leftColumns * 3)
                + string.Concat(ports.Select(port => port.name + port.kind + "v"))
                + new string(' ', rightColumns * 3)
                + "   ";
        }

        public (ProductProto.ID product, string port)[] MapInputs(RecipeVector vector)
        {
            return Map(vector.Inputs, m_inputPorts);
        }

        public (ProductProto.ID product, string port)[] MapOutputs(RecipeVector vector)
        {
            return Map(vector.Outputs, m_outputPorts);
        }

        private static (ProductProto.ID product, string port)[] Map(
            ProductAmount[] products,
            IReadOnlyDictionary<char, string[]> ports)
        {
            var counters = new Dictionary<char, int>();
            var result = new List<(ProductProto.ID product, string port)>();
            foreach (ProductAmount product in products)
            {
                if (!TryGetKind(product.Product, out char kind))
                {
                    continue;
                }
                counters.TryGetValue(kind, out int index);
                result.Add((product.Product.Id, ports[kind][index]));
                counters[kind] = index + 1;
            }
            return result.ToArray();
        }

        private static Dictionary<char, int> MaxCounts(
            IEnumerable<ProductAmount[]> vectors)
        {
            var maximum = new Dictionary<char, int>();
            foreach (ProductAmount[] vector in vectors)
            {
                var current = new Dictionary<char, int>();
                foreach (ProductAmount product in vector)
                {
                    if (!TryGetKind(product.Product, out char kind))
                    {
                        continue;
                    }
                    current.TryGetValue(kind, out int count);
                    current[kind] = count + 1;
                }
                foreach (KeyValuePair<char, int> item in current)
                {
                    maximum.TryGetValue(item.Key, out int previous);
                    maximum[item.Key] = Math.Max(previous, item.Value);
                }
            }
            return maximum;
        }

        private static Dictionary<char, string[]> Allocate(
            IReadOnlyDictionary<char, int> counts,
            ref int nextName)
        {
            var result = new Dictionary<char, string[]>();
            foreach (char kind in KindOrder)
            {
                counts.TryGetValue(kind, out int count);
                var names = new string[count];
                for (int index = 0; index < count; index++)
                {
                    if (nextName >= Names.Length)
                    {
                        nextName++;
                        continue;
                    }
                    names[index] = Names[nextName++].ToString();
                }
                result[kind] = names;
            }
            return result;
        }

        private static List<(char kind, string name)> Flatten(
            IReadOnlyDictionary<char, string[]> ports)
        {
            var result = new List<(char kind, string name)>();
            foreach (char kind in KindOrder)
            {
                result.AddRange(ports[kind].Select(name => (kind, name)));
            }
            return result;
        }

        private static bool TryGetKind(ProductProto product, out char kind)
        {
            if (product is VirtualProductProto)
            {
                kind = default;
                return false;
            }
            if (product is DataProductProto)
            {
                kind = ':';
                return true;
            }
            if (product is CountableProductProto)
            {
                kind = '#';
                return true;
            }
            if (product is LooseProductProto)
            {
                kind = '~';
                return true;
            }
            if (product is MoltenProductProto)
            {
                kind = '\'';
                return true;
            }
            if (product is FluidProductProto)
            {
                kind = '@';
                return true;
            }
            throw new InvalidOperationException(
                $"Unsupported Universal Industry product type '{product.GetType().FullName}' "
                + $"for product '{product.Id}'.");
        }
    }
}
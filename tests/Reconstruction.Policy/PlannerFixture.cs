using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using RecursiveIndustry.Planner;
using Amounts = System.Collections.Generic.Dictionary<string, RecursiveIndustry.Planner.Exact>;
using Sources = System.Collections.Generic.Dictionary<string, string>;

namespace RecursiveIndustry;

internal static class PlannerFixture
{
    private static int passed;

    private static void Require(bool value, string message)
    {
        if (!value) throw new InvalidOperationException(message);
        passed++;
    }

    internal static PlannerProcess Process(string host, string recipe, Dictionary<string, Exact> inputs,
        Dictionary<string, Exact> outputs, bool available = true) =>
        new(host, recipe, host, "Fixture", 60, 2500, 64, 4, 30, available, "Research",
            inputs, outputs, new Dictionary<string, Exact> { ["Parts"] = 750 },
            new Dictionary<string, Exact> { ["Maintenance"] = 28 });

    internal static int Run()
    {
        passed = 0;
        Require(Exact.TryParse("0.1", out Exact fraction) && fraction == new Exact(1, 10), "Decimal parsing must be exact.");
        Require(default(Exact) + new Exact(2, 3) == new Exact(2, 3), "Default exact value must be zero.");
        Require(new Exact(5, 2).Ceiling() == 3 && new Exact(-5, 2).Ceiling() == -2, "Whole hosts use mathematical ceiling.");
        Require(!Exact.TryParse("NaN", out _) && !Exact.TryParse("1/0", out _), "Invalid numbers must fail.");
        var process = Process("Water", "Direct", new() { ["WasteWater"] = 400 }, new() { ["Water"] = 480, ["Sludge"] = 40 });
        ProcessQuote quote = process.Quote("Water", 240, 1);
        Require(quote.Hosts == 1 && quote.Inputs["WasteWater"] == 200 && quote.Outputs["Sludge"] == 20,
            "Rates must follow requested target, not installed nameplate; co-products remain outputs.");
        Require(quote.PeakPower == 2500 && quote.IdealAveragePower == 1250 && quote.EnergyPerOutput == new Exact(625, 2),
            "Peak power, ideal average, and process energy have distinct units.");
        ProcessQuote restricted = process.Quote("Water", 480, new Exact(1, 2));
        Require(restricted.Hosts == 2 && restricted.Attainable == 480 && restricted.ActiveHosts == 1,
            "Transport bounds increase dedicated hosts, not physical material ratios.");
        var sameRecipe = Process("OtherHost", "Direct", new(), new() { ["Water"] = 480 });
        Require(process.Key != sameRecipe.Key, "Binding identity includes host, not recipe alone.");
        var other = Process("Other", "Consumer", new() { ["Package"] = 3 }, new() { ["Part"] = 1 });
        var terminal = Process("Terminal", "Consumer", new() { ["Package"] = 3 }, new() { ["Part"] = 1 });
        var validator = Process("Validator", "Validate", new() { ["Model"] = 1 }, new() { ["Package"] = 8 });
        var catalog = new[] { other, terminal, validator }.ToDictionary(item => item.Key);
        var selections = new[] { new PlannerProject(other.Key, "Part", 1), new PlannerProject(terminal.Key, "Part", 1) };
        var request = new PlannerRequest(selections, new Sources { ["Package"] = validator.Key }, new Amounts(), new Amounts(), installedComputing: 1000);
        PlannerResult shared = PlannerCalculator.Calculate(catalog, request, milliseconds: 10000);
        Require(shared.Complete && shared.Support.Single().Hosts == 1 && shared.Support.Single().Requested == 6,
            "Shared support demand must aggregate before rounding hosts.");
        request = new PlannerRequest(selections, new Sources { ["Package"] = validator.Key }, new Amounts { ["Package"] = 4 }, new Amounts(), installedComputing: 1000);
        PlannerResult spare = PlannerCalculator.Calculate(catalog, request, milliseconds: 10000);
        Require(spare.Support.Single().Requested == 2 && spare.SpareUsed["Package"] == 4,
            "A shared spare pool cannot be allocated twice.");
        var rack = new PlannerRack("Rack", "Rack III", true, 256, 1500, 0, "Cold", "Water", 0, new Amounts { ["Rack"] = 1 }, new Amounts());
        var shell = new PlannerShell("Shell", "Data Center", true, 8, 10, 20, new Amounts { ["Parts"] = 100 }, new Amounts());
        request = new PlannerRequest(selections, new Sources(), new Amounts(), new Amounts(), installedComputing: 256, committedComputing: 128,
            retiredComputing: 128, temporaryComputing: 256, rack: rack, shell: shell);
        PlannerResult cutover = PlannerCalculator.Calculate(catalog, request, milliseconds: 10000);
        Require(cutover.Complete && cutover.Racks == 0 && cutover.CutoverRacks == 1 && cutover.SteadyDemand == 128 && cutover.CutoverDemand == 512,
            "Existing commitments include the old line; retirement affects only steady state.");
        Require(cutover.CutoverShells == 1 && cutover.CutoverExtraCapital["Rack"] == 1 && cutover.CutoverExtraCapital["Parts"] == 100,
            "Temporary rack and shell capital must remain visible.");
        Require(cutover.CapitalBlockers.Contains("Rack"), "Capital funding includes temporary cutover hardware.");
        request = new PlannerRequest(selections, new Sources(), new Amounts(), new Amounts());
        Require(PlannerCalculator.Calculate(catalog, request, milliseconds: 10000).Status == "Locked or unselected rack",
            "Unselected or locked hardware must not become free Computing.");
        var cycle = Process("Loop", "Loop", new() { ["Package"] = 1 }, new() { ["Model"] = 1 });
        catalog.Add(cycle.Key, cycle);
        request = new PlannerRequest(selections, new Sources { ["Package"] = validator.Key, ["Model"] = cycle.Key }, new Amounts(), new Amounts(), installedComputing: 1000);
        PlannerResult cyclic = PlannerCalculator.Calculate(catalog, request, milliseconds: 10000);
        Require(!cyclic.Complete && cyclic.Status.Contains("cyclic") && cyclic.External["Package"] > 0,
            "A support cycle is a labeled boundary, not a free co-product credit.");
        Require(cyclic.SupplyLoops.Single().SequenceEqual(new[] { "Package", "Model", "Package" }), "Report a named loop in dependency order.");
        var independent = new PlannerRequest(selections, new Sources { ["Package"] = validator.Key, ["Model"] = cycle.Key },
            new Amounts { ["Model"] = 1 }, new Amounts(), installedComputing: 1000);
        PlannerResult safe = PlannerCalculator.Calculate(catalog, independent, milliseconds: 10000);
        Require(safe.Complete && !safe.SupplyLoops.Any(), "An independently supplied product must break the selected dependency loop.");
        CheckTrainingSplit();
        CheckJointOutputs();
        CheckDecisions();
        var portProcess = new PlannerProcess("Ports", "Recipe", "Ports", "Fixture", 60, 1, 0, 0, 4, true, "",
            new Amounts { ["First"] = 300, ["Second"] = 300 }, new Amounts { ["Output"] = 60 }, new Amounts(), new Amounts(), ports: new[] {
                new PlannerPort("A", "Countable", true, new[] { "First", "Second" }),
                new PlannerPort("X", "Fluid", false, new[] { "Output" }) });
        Require(portProcess.MaximumBatches(new Dictionary<string, Exact> { ["Countable"] = 450, ["Fluid"] = 900 }, () => { }) == new Exact(3, 4),
            "Products sharing one physical port must share its typed throughput.");
        Require(portProcess.MaximumBatches(new Dictionary<string, Exact> { ["Fluid"] = 900 }, () => { }) == 0,
            "Missing unlocked countable transport cannot borrow fluid capacity.");
        Require(portProcess.SingleHostTarget("Output", new Amounts { ["Countable"] = 450, ["Fluid"] = 900 }) == "45"
            && portProcess.SingleHostTarget("Output", new Amounts()) == "", "The initial rate must respect shared ports and missing tiers.");
        foreach (int output in new[] { 105, 210, 420 })
        {
            var source = new PlannerProcess("Gateway", "Stream", "Gateway", "Control Infrastructure", 60, 1, 0, 0, 4, true, "",
                new Amounts { ["Package"] = output == 420 ? 2 : 1 }, new Amounts { ["Stream"] = output }, new Amounts(), new Amounts(),
                ports: new[] { new PlannerPort("A", "Countable", true, new[] { "Package" }), new PlannerPort("X", "Fiber", false, new[] { "Stream" }) });
            Require(source.SingleHostRate("Stream", new Amounts { ["Countable"] = 450, ["Fiber"] = 200 }) == Math.Min(output, 200)
                && source.SingleHostRate("Stream", new Amounts { ["Countable"] = 450, ["Fiber"] = 450 }) == output
                && source.SingleHostRate("Stream", new Amounts { ["Countable"] = 450, ["Fluid"] = 900 }) == 0,
                "A Fiber fork cannot bypass the selected source port capacity or borrow ordinary pipe throughput.");
        }
        var project = new PlannerProcess("Project", "Assemble", "Project", "Fixture", 7200, 1, 0, 0, 1, true, "",
            new Amounts(), new Amounts { ["Project"] = 1 }, new Amounts(), new Amounts());
        Require(project.SingleHostTarget("Project", new Amounts()) == "1/120" && project.SingleHostTarget("Unknown", new Amounts()) == "",
            "A fractional single-host target must not round to the wrong number of plants.");
        var repair = new PlannerProcess("Reclaimer", "Repair", "Reclaimer", "Fixture", 240, 1000, 0, 12, 1, true, "",
            new Amounts(), new Amounts { ["Module"] = 4, ["Waste"] = 2 }, new Amounts(), new Amounts());
        Require(repair.SingleHostTarget("Module", new Amounts()) == "1" && repair.SingleHostTarget("Waste", new Amounts()) == "1/2",
            "Use the selected output's rate, not the first co-product or a universal target.");
        var recovery = new PlannerProcess("Recovery", "Shred", "Recovery", "Fixture", 10, 500, 128, 0, 1, true, "",
            new Amounts { ["Retired"] = 4 }, new Amounts(), new Amounts(), new Amounts(), variableOutput: "Recyclables");
        Require(recovery.Outputs.Count == 0 && recovery.SingleHostTarget("Recyclables", new Amounts()) == "",
            "Variable-only bindings can be inspected but cannot produce a numeric target.");
        Require(PlannerCalculator.Calculate(catalog, request, new CancellationToken(true), 10000).Status == "Cancelled", "Cancellation must discard results.");
        Require(PlannerCalculator.Calculate(catalog, request, milliseconds: 0).Status.StartsWith("Incomplete"), "A work limit must not look like a cheap complete result.");
        var detached = new PlannerCatalog(catalog.Values, new Dictionary<string, string>(), Array.Empty<PlannerReference>(),
            new[] { rack }, new[] { shell }, Array.Empty<PlannerTransport>());
        request = new PlannerRequest(selections, new Sources { ["Package"] = validator.Key }, new Amounts { ["Package"] = 4 },
            new Amounts(), installedComputing: 1000);
        using (var work = new PlannerWork())
        {
            int generation = work.Start(detached, request, true, 10000);
            work.Pending.GetAwaiter().GetResult();
            Require(work.TryRead(generation, out var combined) && combined.Single().Result.Support.Single().Requested == 2,
                "Combined projects share one support pool.");
            generation = work.Start(detached, request, false, 10000);
            work.Pending.GetAwaiter().GetResult();
            Require(work.TryRead(generation, out var alternatives) && alternatives.Count == 2 && alternatives.All(row => row.Result.Support.Count == 0),
                "Mutually exclusive alternatives compare against the same capacity, without pretending both can use it simultaneously.");
            work.Cancel();
            Require(!work.TryRead(generation, out _), "A closed or edited view cannot publish an older worker generation.");
        }
        var cooler = Process("Cooler", "Chill", new() { ["Water"] = 10 }, new() { ["Cold"] = 10 });
        catalog.Add(cooler.Key, cooler);
        var cooledRack = new PlannerRack("Rack", "Rack III", true, 256, 1500, 10, "Cold", "Water", 10,
            new Amounts { ["Rack"] = 1 }, new Amounts());
        request = new PlannerRequest(new[] { selections[0] }, new Sources { ["Cold"] = cooler.Key }, new Amounts(), new Amounts(),
            temporaryComputing: 512, rack: cooledRack, shell: shell);
        PlannerResult cooling = PlannerCalculator.Calculate(catalog, request, milliseconds: 10000);
        Require(cooling.Complete && cooling.Racks == 1 && cooling.CutoverRacks == 3, "Cutover must close its own cooling/Computing feedback.");
        Require(cooling.External["Water"] == 10 && cooling.CutoverExternal["Water"] == 30 && cooling.CutoverSupport.Single().Hosts == 3,
            "Temporary cooling demand and dedicated support are not steady-state quantities.");
        Require(cooling.CutoverExtraCapital["Parts"] == 1500 && cooling.CutoverExtraCapital["Rack"] == 2,
            "Extra cutover cooling capital must be counted alongside racks.");
        Console.WriteLine($"PASS: {passed} exact planner process, support, and worker checks.");
        return passed;
    }

    private static void CheckDecisions()
    {
        PlannerProcess Row(string name, int period, Amounts inputs, Amounts outputs) =>
            new(name, name, name, "Fixture", period, 100, 0, 0, 1, true, "", inputs, outputs, new Amounts(), new Amounts());
        var project = Row("Expansion", 7200, new() { ["Programs"] = 64, ["Dossiers"] = 32 }, new() { ["Project"] = 1 });
        var array = Row("Array", 720, new() { ["Dossiers"] = 12 }, new() { ["Programs"] = 8 });
        var civic = Row("Civic", 360, new() { ["Dossiers"] = 1 }, new() { ["Stream"] = 1600 });
        var pilot = Row("Pilot", 360, new(), new() { ["Dossiers"] = 1 });
        var foundry = Row("Foundry", 720, new(), new() { ["Dossiers"] = 12 });
        var campus = Row("Campus", 720, new(), new() { ["Dossiers"] = 24, ["Packages"] = 64 });
        var metro = Row("City", 180, new() { ["Stream"] = 300, ["Dossiers"] = 1 }, new() { ["Care"] = 24, ["Arts"] = 24 });
        ScienceBudget Budget(int residents, PlannerProcess lab, int hosts, bool city = false) => new(project, array, civic,
            "Programs", "Dossiers", "Packages", "Stream", new Exact(residents, 5), metro, "Care", city ? new Exact(residents, 125) : 0,
            (pilot, 1), (lab, hosts));
        var shortage = Budget(1000, foundry, 1);
        Require(shortage.ForPrograms == 96 && shortage.ForProject == 32 && shortage.ForCommons == 15 && shortage.Supply == 140
            && shortage.Balance == -3 && shortage.ProgramLines == new Exact(4, 5), "Commons shares the repeat Project's science budget.");
        Require(Budget(800, foundry, 1).Balance == 0 && Budget(0, foundry, 1).Balance == 12, "Civic demand follows population.");
        var cityBudget = Budget(1000, foundry, 1, true);
        Require(cityBudget.CivicRate == 300 && cityBudget.CivicCenters.Ceiling() == 2 && cityBudget.ForMetropolis == new Exact(95, 2)
            && cityBudget.Balance == new Exact(-101, 2), "Care and learning share one batch but both draw on physical science.");
        Require(Budget(1000, campus, 1).PairedPackages == 640 && Budget(1000, campus, 1).Balance == 117, "Campus Packages require an outlet.");
        Require(Budget(1000, Row("Custom", 1440, new(), new() { ["Dossiers"] = 18 }), 1).Balance == -33,
            "Read configured lab yield and duration rather than a fixed rate.");
        var ore = Row("Ore", 120, new() { ["Ore"] = 192 }, new() { ["Steel"] = 96, ["Slag"] = 72 });
        var scrap = Row("Scrap", 120, new() { ["Scrap"] = 192 }, new() { ["Steel"] = 96 });
        var catalog = new[] { ore, scrap }.ToDictionary(row => row.Key);
        PlannerComparison Compare(PlannerProcess row, int rate)
        {
            var targets = new[] { new PlannerProject(row.Key, "Steel", rate) };
            var request = new PlannerRequest(targets, new Sources(), new Amounts(), new Amounts());
            return new PlannerComparison(targets, PlannerCalculator.Calculate(catalog, request, milliseconds: 10000));
        }
        var first = Compare(ore, 48);
        var second = Compare(scrap, 48);
        var change = PlannerDelta.Between(first, second);
        Require(change.LostOutputs["Slag"] == 36 && change.ExtraInputs["Scrap"] == 96 && change.ReleasedInputs["Ore"] == 96,
            "Replacing ore steel must reveal the missing aggregate stream.");
        Require(PlannerDelta.Between(second, first).ExtraOutputs["Slag"] == 36 && PlannerDelta.Between(first, Compare(scrap, 40)) == null,
            "Only compare alternatives at equal requested output.");
        second.Result.Status = "Unavailable";
        Require(PlannerDelta.Between(first, second) == null, "An incomplete quote cannot imply savings.");
    }

    private static void CheckJointOutputs()
    {
        var fab = new PlannerProcess("Fab", "Open", "Fab", "Materials", 120, 2000, 128, 0, 1, true, "",
            new Amounts { ["Chips"] = 16, ["Stream"] = 120 }, new Amounts { ["II"] = 16, ["III"] = 16 },
            new Amounts { ["Parts"] = 1000 }, new Amounts { ["Maintenance"] = 14 });
        var user = Process("Assembly", "Use", new() { ["II"] = 2, ["III"] = 1 }, new() { ["Part"] = 1 });
        var smelter = Process("Smelter", "OreSteel", new() { ["Stream"] = 60 }, new() { ["Steel"] = 48, ["Slag"] = 36 });
        var catalog = new[] { fab, user, smelter }.ToDictionary(row => row.Key);
        PlannerProject Target(string product, int rate) => new(fab.Key, product, rate);
        PlannerRequest Joint(PlannerProject[] items, bool share = true) => new(items, new Sources(), new Amounts(), new Amounts(),
            installedComputing: 1000, temporaryComputing: 10, shareOutputs: share);
        PlannerResult Run(params PlannerProject[] items) => PlannerCalculator.Calculate(catalog, Joint(items), milliseconds: 10000);
        var matched = new[] { Target("II", 8), Target("III", 8) };
        var single = Run(matched);
        Require(single.Complete && single.Processes.Single().Hosts == 1 && single.PeakComputing == 128 && single.External["Stream"] == 60
            && single.Capital["Parts"] == 1000 && single.Maintenance["Maintenance"] == 14 && single.Residuals.Count == 0,
            "Matched co-products need one Fab, not two complete installations.");
        var uneven = Run(Target("III", 3), Target("II", 9));
        Require(uneven.Processes.Single().Hosts == 2 && uneven.Residuals.Single().Value == 6 && uneven.Residuals.ContainsKey("III")
            && uneven.CutoverExternal["Chips"] == 9, "Round hosts after finding the maximum batch demand and show the true surplus.");
        var steel = Run(new PlannerProject(smelter.Key, "Steel", 47), new PlannerProject(smelter.Key, "Slag", 39));
        Require(steel.Processes.Single().Target == "Slag" && steel.Processes.Single().Hosts == 2 && steel.External["Stream"] == 65
            && steel.Residuals.Count == 1 && steel.Residuals["Steel"] == 5, "Size by batches per output, not the larger requested quantity.");
        var repeated = Run(Target("II", 4), Target("III", 8), Target("II", 5));
        Require(repeated.Processes.Single().Targets["II"] == 9 && repeated.Residuals["III"] == 1, "Repeated demands for one product add before sharing.");
        var separate = PlannerCalculator.Calculate(catalog, Joint(matched, false), milliseconds: 10000);
        Require(separate.Processes.Count == 2 && separate.External["Stream"] == 120 && separate.CutoverExternal["Stream"] == 120,
            "Dedicated installations remain available through cutover.");
        Require(!Run(Target("II", 1), Target("Unknown", 1)).Complete, "Joining an existing process cannot hide an unknown product.");
        var request = new PlannerRequest(new[] { new PlannerProject(user.Key, "Part", 4) },
            new Sources { ["II"] = fab.Key, ["III"] = fab.Key }, new Amounts { ["II"] = 3 }, new Amounts(), installedComputing: 1000);
        var merged = PlannerCalculator.Calculate(catalog, request, milliseconds: 10000);
        Require(merged.Support.Single().Hosts == 1 && merged.External["Chips"] == 5 && merged.Residuals["III"] == 1,
            "Explicit support edges share the binding once after spare allocation.");
        var detached = new PlannerCatalog(catalog.Values, new Dictionary<string, string>(), Array.Empty<PlannerReference>(),
            Array.Empty<PlannerRack>(), Array.Empty<PlannerShell>(), Array.Empty<PlannerTransport>());
        using var work = new PlannerWork();
        int generation = work.Start(detached, Joint(matched), true, 10000);
        work.Pending.GetAwaiter().GetResult();
        Require(work.TryRead(generation, out var combined) && combined.Single().Result.Processes.Single().Hosts == 1, "Combined worker uses joint production.");
        generation = work.Start(detached, Joint(matched), false, 10000);
        work.Pending.GetAwaiter().GetResult();
        Require(work.TryRead(generation, out var alternatives) && alternatives.Count == 2 && alternatives.All(row => row.Result.Residuals.Count == 1),
            "Alternatives never share their outputs.");
    }

    private static void CheckTrainingSplit()
    {
        var hardware = new PlannerProcess("Training", "Hardware", "Training", "Fixture", 240, 800, 24, 24, 1, true, "",
            new Amounts { ["Data"] = 8, ["Module"] = 1 }, new Amounts { ["Model"] = 1, ["Spent"] = 1 }, new Amounts(), new Amounts());
        var adaptation = new PlannerProcess("Training", "Adaptation", "Training", "Fixture", 120, 800, 24, 24, 1, true, "",
            new Amounts { ["Data"] = 16 }, new Amounts { ["Model"] = 1 }, new Amounts(), new Amounts());
        var office = new PlannerProcess("Office", "Data", "Office", "Fixture", 120, 200, 0, 80, 1, true, "",
            new Amounts(), new Amounts { ["Data"] = 16 }, new Amounts(), new Amounts());
        var science = Process("Science", "Trial", new() { ["Model"] = 1, ["Data"] = 8 }, new() { ["Trials"] = 1 });
        var validation = Process("Validation", "Packages", new() { ["Model"] = 2 }, new() { ["Packages"] = 1 });
        var main = Process("Main", "Program", new() { ["Model"] = 4, ["Trials"] = 1, ["Packages"] = 1 }, new() { ["Program"] = 1 });
        var locked = Process("Locked", "Adaptation", new(), new() { ["Model"] = 1 }, false);
        var catalog = new[] { hardware, adaptation, office, science, validation, main, locked }.ToDictionary(row => row.Key);
        var sources = new Sources { ["Model"] = hardware.Key, ["Data"] = office.Key, ["Trials"] = science.Key, ["Packages"] = validation.Key };
        PlannerRequest Request(int first, int spare = 0, string second = null) => new(
            new[] { new PlannerProject(main.Key, "Program", new Exact(1, 12)) }, sources,
            new Amounts { ["Model"] = new Exact(spare, 12) }, new Amounts(), installedComputing: 1000, temporaryComputing: 10,
            split: new PlannerSupplySplit("Model", new Exact(first, 12), second ?? adaptation.Key));
        PlannerResult Run(int first, int spare = 0, string second = null) => PlannerCalculator.Calculate(catalog, Request(first, spare, second), milliseconds: 10000);
        var mixed = Run(3);
        Require(mixed.Complete && mixed.Support.Single(row => row.Process == office).Hosts == 1 && mixed.Residuals["Spent"] == new Exact(1, 4)
            && mixed.Support.Single(row => row.Process == adaptation).Requested == new Exact(1, 3), "Split the aggregate seven Models once, then round shared curation.");
        Require(mixed.CutoverSupport.Single(row => row.Process == office).Hosts == 1 && mixed.CutoverExternal["Module"] == new Exact(1, 4), "Cutover must retain the split.");
        Require(Run(0).Support.Single(row => row.Process == office).Hosts == 2 && Run(7).Support.Single(row => row.Process == hardware).Hosts == 3,
            "Both pure routes must match the unsplit host counts.");
        var withSpare = Run(3, 6);
        Require(withSpare.SpareUsed["Model"] == new Exact(1, 2) && withSpare.UnusedFirstLimit == new Exact(1, 6)
            && !withSpare.Support.Any(row => row.Process == adaptation), "Subtract supplied Models once before the first supplier's limit.");
        Require(!Run(3, second: locked.Key).Complete, "Locked remainder supply cannot be free.");
        Require(!Run(3, second: hardware.Key).Complete, "A split needs distinct sources.");
        using var work = new PlannerWork();
        int generation = work.Start(new PlannerCatalog(catalog.Values, new Dictionary<string, string>(), Array.Empty<PlannerReference>(),
            Array.Empty<PlannerRack>(), Array.Empty<PlannerShell>(), Array.Empty<PlannerTransport>()), Request(3), false, 10000);
        work.Pending.GetAwaiter().GetResult();
        Require(work.TryRead(generation, out var quotes) && quotes.Single().Result.External["Module"] == new Exact(1, 4), "Worker scenarios must keep the split.");
    }
}
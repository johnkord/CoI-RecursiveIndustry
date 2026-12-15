using System;
using System.Collections.Generic;
using System.Linq;
using Mafi;
using Mafi.Localization;
using Mafi.Unity.UiToolkit.Component;
using Mafi.Unity.UiToolkit.Library;

namespace RecursiveIndustry.Planner.Native;

public sealed partial class PlannerWindow
{
    private void Browse(string product, bool asInput, string work = null)
    {
        _owner.MatchProduct = product;
        _owner.MatchInput = asInput;
        _owner.Query = work ?? "";
        _owner.Section = work == null ? "All sections" : "Great Works";
        _owner.InspectedOnly = _owner.AvailableOnly = _owner.SameOutput = false;
        _owner.Page = 0;
        _owner.Tab = "Catalog";
        Render(_owner);
    }

    private Row ProductLinks(string title, IEnumerable<string> products, bool asInput)
    {
        var keys = products.OrderBy(_owner.Catalog.ProductName, StringComparer.Ordinal).ToArray();
        string selected = keys[0];
        return new Row(2.pt())
        {
            Choices(keys, selected, _owner.Catalog.ProductName, value => selected = value).Width(315.px()),
            Command(title, () => Browse(selected, asInput)),
        };
    }

    private static string Signed(Exact value) => value < 0 ? "-" + Show(0 - value) : value > 0 ? "+" + Show(value) : "0";

    private void CompareAlternatives(Column scroll)
    {
        var first = new Dictionary<string, int>(StringComparer.Ordinal);
        for (int index = 0; index < _owner.Results.Count; index++)
        {
            PlannerComparison choice = _owner.Results[index];
            if (choice.Projects.Count != 1) continue;
            PlannerProject target = choice.Projects[0];
            if (!first.TryGetValue(target.Product, out int reference))
            {
                first[target.Product] = index;
                continue;
            }
            PlannerComparison baseline = _owner.Results[reference];
            PlannerDelta change = PlannerDelta.Between(baseline, choice);
            if (change == null) continue;
            string before = (reference + 1) + ". " + _owner.Catalog.Processes[baseline.Projects[0].Process].Name;
            string after = (index + 1) + ". " + _owner.Catalog.Processes[target.Process].Name;
            scroll.Add(Text("At " + Show(target.Rate) + " " + _owner.Catalog.ProductName(target.Product) + "/60: " + before + " to " + after).IncFontSize(),
                Text(Signed(change.Workers) + " staff | " + Signed(change.Area) + " occupied tiles | " + Signed(change.Computing)
                    + " Computing | " + Signed(change.PeakKw) + " peak kW").Tooltip(new LocStrFormatted("Quoted processes and support only. External factories and routes are not priced.")));
            if (change.LostOutputs.Count != 0)
            {
                scroll.Add(Text("Co-products lost /60: " + Products(change.LostOutputs)));
                if (_owner.Tab == "Process") scroll.Add(ProductLinks("Find replacement", change.LostOutputs.Keys, false));
            }
            if (change.ExtraOutputs.Count != 0) scroll.Add(Text("New outlets /60: " + Products(change.ExtraOutputs)).TinyFontSize());
            if (change.ExtraInputs.Count != 0) scroll.Add(Text("Extra external supply /60: " + Products(change.ExtraInputs)).TinyFontSize());
            if (change.ReleasedInputs.Count != 0) scroll.Add(Text("Less external supply /60: " + Products(change.ReleasedInputs)).TinyFontSize());
        }
    }

    private void GreatWorks()
    {
        PlannerCatalog catalog = _owner.Catalog;
        var scroll = new ScrollColumn().Gap(3.pt()).MaxHeight(590.px());
        var decisions = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            [RecursiveIndustryIds.Machines.AutonomousConstructionNexus.Value] = "Expand faster | Surge, long Precision batches or Recyclables",
            [RecursiveIndustryIds.Machines.InternationalIndustrialHarbor.Value] = "Export parts | Settlement 4: Iron Scrap at reputation 2, Copper Scrap at 4",
            [RecursiveIndustryIds.Machines.GrandReclamationWorks.Value] = "Reclaim land | Dirt for dumping, optional Gravel for concrete",
            [RecursiveIndustryIds.Machines.MetropolitanDevelopment.Value] = "Invest in town | Care and collections together or separately",
            [RecursiveIndustryIds.Machines.NationalResearchCampus.Value] = "Free lab staff | Coupled Dossiers and Packages, separate outlets",
            [RecursiveIndustryIds.Machines.OrbitalManufacturingInitiative.Value] = "Save polishing inputs | Station parts and fuel for optics",
        };
        foreach (var site in catalog.Processes.Values.Where(row => row.Capital.ContainsKey(RecursiveIndustryIds.Products.FrontierExpansionProject.Value))
            .GroupBy(row => row.HostId).OrderByDescending(group => group.Any(row => row.Available)))
        {
            PlannerProcess work = site.First();
            string opportunity = decisions.TryGetValue(site.Key, out string reason) ? reason : work.Unlocks;
            scroll.Add(new Row(2.pt())
            {
                Text(work.Name + (site.Any(row => row.Available) ? "" : " [locked]")).Width(330.px()).Tooltip(new LocStrFormatted(work.Unlocks)),
                Text(opportunity).FlexGrow(1f).TinyFontSize(),
                Command("View recipes", () => Browse(null, false, work.Name)),
            }, Text("Build: " + Products(work.Capital) + " | " + work.Workers + " staff | " + work.Computing + " Computing").TinyFontSize());
        }
        int? reputation = _owner.HarborReputation;
        string stage = reputation switch
        {
            null => "No global snapshot",
            < 0 => "No explored partner in this snapshot",
            < 2 => "Contact established | Iron recovery at 2",
            < 4 => "Iron recovery open | Copper recovery at 4",
            _ => "Iron and copper recovery open",
        };
        scroll.Add(new Row(2.pt())
        {
            Text("Harbor Compact | " + (reputation >= 0 ? "Reputation " + reputation + " | " : "") + stage).FlexGrow(1f),
            Command("Check partner", () => _owner.Refresh(false)).Tooltip(new LocStrFormatted("Refresh global snapshot. Reputation gates only; a Cargo Depot and an active contract are still required.")),
        }, SciencePanel(catalog));
        _page.Add(scroll);
    }

    private Column SciencePanel(PlannerCatalog catalog)
    {
        var panel = new Column(2.pt());
        var totals = new Column(1.pt());
        panel.Add(Text("Dossier budget | One recurring Expansion Project").IncFontSize());
        PlannerProcess Find(string recipe) => catalog.Processes.Values.FirstOrDefault(row => row.RecipeId == recipe);
        PlannerProcess project = Find(RecursiveIndustryIds.Recipes.AssembleFrontierExpansionProject.Value);
        PlannerProcess array = Find(RecursiveIndustryIds.Recipes.ScaleFrontierPrograms.Value);
        PlannerProcess basic = Find(RecursiveIndustryIds.Recipes.ProduceFrontierProgram.Value);
        PlannerProcess center = Find(RecursiveIndustryIds.Recipes.ProvideCivicKnowledge.Value);
        PlannerProcess pilot = Find(RecursiveIndustryIds.Recipes.ValidatePhysicalExperiment.Value);
        PlannerProcess foundry = Find(RecursiveIndustryIds.Recipes.ValidateIndustrialTrials.Value);
        PlannerProcess campus = Find(RecursiveIndustryIds.Recipes.JointResearchCampaign.Value);
        PlannerProcess metropolis = Find(RecursiveIndustryIds.Recipes.SupplyMetropolis.Value);
        if (new[] { project, array, basic, center, pilot, foundry, campus, metropolis }.Any(row => row == null))
        {
            panel.Add(Text("Science comparison unavailable: missing recipe data."));
            return panel;
        }
        void Update()
        {
            totals.Clear();
            var numbers = new Dictionary<string, int>();
            foreach (var field in _owner.Science)
            {
                if (!Exact.TryParse(field.Value, out Exact amount) || amount < 0 || amount > 1000000000 || !amount.Denominator.IsOne)
                {
                    totals.Add(Text("Incomplete budget: enter whole, nonnegative counts."));
                    return;
                }
                numbers[field.Key] = (int)amount.Numerator;
            }
            var budget = new ScienceBudget(project, _owner.BasicPrograms ? basic : array, center,
                RecursiveIndustryIds.Products.FrontierProgram.Value, RecursiveIndustryIds.Products.ValidatedResearchDossier.Value,
                RecursiveIndustryIds.Products.ValidatedControlPackage.Value, RecursiveIndustryIds.Products.CivicKnowledgeStream.Value,
                new Exact(numbers["residents"], CivicKnowledgeData.ResidentsPerStream),
                metropolis, RecursiveIndustryIds.Products.PreventiveCareParcel.Value,
                _owner.IncludeMetropolis ? new Exact(numbers["residents"], 1000) * GreatWorksData.ServiceUnitsPerThousand : 0,
                (pilot, numbers["pilots"]), (foundry, numbers["foundries"]), (campus, numbers["campuses"]));
            string result = budget.Balance < 0 ? "Shortfall: " + Show(0 - budget.Balance) : "Remaining: " + Show(budget.Balance);
            totals.Add(Text(result + " Dossiers per " + Show(budget.Interval) + " Time | Supply " + Show(budget.Supply)
                + " | Programs " + Show(budget.ForPrograms) + " | Project " + Show(budget.ForProject) + " | Commons " + Show(budget.ForCommons)
                + " | Care and arts " + Show(budget.ForMetropolis)),
                Text("Civic Stream /60: " + Show(budget.CivicRate) + " | Civic Model Centers: at least " + budget.CivicCenters.Ceiling()).TinyFontSize(),
                Text("Program producers: at least " + budget.ProgramLines.Ceiling() + " | Campus Packages needing outlets: " + Show(budget.PairedPackages)).TinyFontSize(),
                Text("Design rates, including locked options. Excludes startup, transport, other users and upstream shortages.").TinyFontSize());
        }
        Row Count(string key, string title) => Number(title, _owner.Science[key], value => { _owner.Science[key] = value; Update(); },
            integer: true, recalculate: false);
        panel.Add(new Toggle().Label(new LocStrFormatted("Use basic Systems Integration instead of the Array")).Value(_owner.BasicPrograms)
                .OnValueChanged(value => { _owner.BasicPrograms = value; Update(); }),
            new Toggle().Label(new LocStrFormatted("Also supply preventive care and arts for the same residents")).Value(_owner.IncludeMetropolis)
                .OnValueChanged(value => { _owner.IncludeMetropolis = value; Update(); }),
            new Row(3.pt()) { Count("residents", "Commons residents"), Count("pilots", "Pilot complexes") },
            new Row(3.pt()) { Count("foundries", "Research foundries"), Count("campuses", "Research campuses") }, totals);
        Update();
        return panel;
    }
}
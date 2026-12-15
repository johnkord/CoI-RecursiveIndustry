using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using Mafi;
using Mafi.Core;
using Mafi.Core.GameLoop;
using Mafi.Localization;
using Mafi.Unity.InputControl;
using Mafi.Unity.Ui.Hud;
using Mafi.Unity.UiStatic.Toolbar;
using Mafi.Unity.UiToolkit.Component;
using Mafi.Unity.UiToolkit.Library;

namespace RecursiveIndustry.Planner.Native;

public sealed partial class PlannerWindow : Window
{
    private const string Plus = "Assets/Unity/UserInterface/General/Plus.svg";
    private const string Minus = "Assets/Unity/UserInterface/General/Minus128.png";
    private const string Previous = "Assets/Unity/UserInterface/General/ArrowLeft128.png";
    private const string Next = "Assets/Unity/UserInterface/General/ArrowRight.svg";
    private readonly Column _content = new Column(2.pt()).Padding(2.pt());
    private readonly Column _status = new(1.pt());
    private readonly Column _page = new(2.pt());
    private Column _catalogRows;
    private Column _results;
    private Controller _owner;

    public PlannerWindow() : base(new LocStrFormatted("Reconstruction Planner"))
    {
        WindowSize(1080.px(), 800.px()).MakeMovableAndEnablePositionSaving();
        Body.Add(_content);
    }

    private static Label Text(string value)
    {
        return new Label(new LocStrFormatted(value ?? string.Empty)).TextOverflow(TextOverflow.Wrap).MinWidth(0.px());
    }
    private static ButtonText Command(string label, Action action) => new(Button.General, new LocStrFormatted(label), action);
    private static string Show(Exact value) => value > 0 && value < new Exact(1, 1000) ? value.ToString() : value.Display();
    private string Products(IReadOnlyDictionary<string, Exact> values) => values.Count == 0 ? "None" : string.Join(" + ", values.Select(item => Show(item.Value) + " " + _owner.Catalog.ProductName(item.Key)));
    private string Recipe(PlannerProcess process)
    {
        string output = process.Outputs.Count == 0 ? "" : Products(process.Outputs);
        if (process.VariableOutput != null) output += (output.Length == 0 ? "" : " + ") + "variable " + process.VariableOutput;
        return Products(process.Inputs) + " -> " + output + " / " + Show(process.Duration) + " Time";
    }

    private static Dropdown<string> Choices(IEnumerable<string> values, string selected, Func<string, string> label, Action<string> changed, string empty = null)
    {
        var dropdown = new Dropdown<string>((value, _, _) => Text(value == null ? empty ?? "None" : label(value)))
            .SetOptions(values.ToArray()).OnValueChanged((value, _) => changed(value));
        if (empty != null) dropdown.IncludeClearOption(new LocStrFormatted(empty), null);
        if (selected != null) dropdown.SetValue(selected);
        return dropdown;
    }

    private Row Number(string label, string value, Action<string> changed, bool integer = false, string tooltip = null, bool positive = false,
        bool recalculate = true)
    {
        var field = new TextField().Text(value).CharLimit(64).ForFieldSetMaxWidth(140.px());
        field.OnValueChanged(text =>
        {
            bool valid = Exact.TryParse(text, out Exact amount) && (positive ? amount > 0 : amount >= 0) && amount <= 1000000000 && (!integer || amount.Denominator.IsOne);
            field.MarkAsError(!valid, new LocStrFormatted(positive ? "Enter a positive rate or fraction." : integer ? "A nonnegative whole number is required." : "A nonnegative number or fraction is required."));
            changed(text);
            if (recalculate) _owner.Changed();
        });
        return new Row(2.pt())
        {
            Text(label).Width(230.px()).Tooltip(new LocStrFormatted(tooltip ?? label)),
            field.Width(150.px()),
        };
    }

    private void Render(Controller owner)
    {
        _owner = owner;
        _content.Clear();
        _page.Clear();
        _results = null;
        _catalogRows = null;
        _content.Add(new Row(2.pt())
        {
            Command("Inspect current", () => owner.Refresh(true)),
            Command("Refresh", () => owner.Refresh(false)),
            Text("Read-only").TinyFontSize().Tooltip(new LocStrFormatted("No construction, demolition, assignment, or recipe commands.")),
        });
        var navigation = new Row(1.pt());
        foreach (string tab in new[] { "Catalog", "Process", "Added support", "Conversion", "Great Works", "References" })
        {
            string target = tab;
            navigation.Add(new ButtonText(owner.Tab == tab ? Button.Primary : Button.General,
                new LocStrFormatted(tab), () => { owner.Tab = target; Render(owner); }).FlexGrow(1f));
        }
        _content.Add(navigation, _status, _page);
        RenderStatus();
        if (owner.Catalog == null) return;
        switch (owner.Tab)
        {
            case "Catalog": Catalog(); break;
            case "Process": Process(); break;
            case "Added support": Support(); break;
            case "Conversion": Conversion(); break;
            case "Great Works": GreatWorks(); break;
            default: References(); break;
        }
    }

    private void RenderStatus()
    {
        _status.Clear();
        _status.Add(Text(_owner.Status).TinyFontSize());
        PlannerSnapshot snapshot = _owner.Selection;
        if (snapshot == null) return;
        _status.Add(Text(snapshot.Name + " | " + snapshot.State + " | " + (snapshot.Constructed ? "Constructed" : "Not constructed")
            + " | " + (snapshot.Paused ? "Paused" : "Unpaused") + " | " + snapshot.Assignments.Count + " assigned recipes").TinyFontSize()
            .Tooltip(new LocStrFormatted("Entity " + snapshot.Entity + ", step " + snapshot.Step + ". Snapshot " + snapshot.Milliseconds.ToString("0.###")
                + " ms. Observed required/charged: " + snapshot.ComputingRequired + "/" + snapshot.ComputingCharged + " Computing, "
                + Show(snapshot.PowerRequired) + "/" + Show(snapshot.PowerCharged) + " kW. Transient values are not guaranteed spare capacity.")));
    }

    private void Catalog()
    {
        if (_owner.MatchProduct != null)
            _page.Add(new Row(2.pt())
            {
                Text((_owner.MatchInput ? "Consumes " : "Produces ") + _owner.Catalog.ProductName(_owner.MatchProduct)).FlexGrow(1f),
                Command("Clear product", () => { _owner.MatchProduct = null; _owner.Page = 0; Render(_owner); }),
            });
        var search = new SearchField().Text(_owner.Query).CharLimit(120).OnValueChanged(value =>
        { _owner.Query = value; _owner.Page = 0; _owner.SearchChanged(); });
        _page.Add(new Row(2.pt())
        {
            search.FlexGrow(1f),
            Choices(new[] { "All sections" }.Concat(_owner.Catalog.Processes.Values.Select(row => row.Section).Distinct()),
                _owner.Section, value => value, value => { _owner.Section = value; _owner.Page = 0; RenderCatalogRows(); }).Width(240.px()),
            new Toggle().Label(new LocStrFormatted("Available only")).Value(_owner.AvailableOnly)
                .OnValueChanged(value => { _owner.AvailableOnly = value; _owner.Page = 0; RenderCatalogRows(); }),
            new Toggle().Label(new LocStrFormatted("Inspected host")).Value(_owner.InspectedOnly)
                .OnValueChanged(value => { _owner.InspectedOnly = value; _owner.Page = 0; RenderCatalogRows(); }).Enabled(_owner.Selection != null),
            new Toggle().Label(new LocStrFormatted("Same output")).Value(_owner.SameOutput)
                .OnValueChanged(value => { _owner.SameOutput = value; _owner.Page = 0; RenderCatalogRows(); }).Enabled(_owner.Projects.Count > 0),
        });
        _catalogRows = new Column(1.pt());
        _page.Add(_catalogRows);
        RenderCatalogRows();
    }

    private void RenderCatalogRows()
    {
        if (_catalogRows == null) return;
        _catalogRows.Clear();
        bool Assigned(PlannerProcess row) => row.HostId == _owner.Selection?.Host && _owner.Selection.Assignments.Contains(row.RecipeId);
        PlannerProcess[] rows = _owner.Catalog.Processes.Values.Where(row =>
            (!_owner.AvailableOnly || row.Available) && (_owner.Section == "All sections" || row.Section == _owner.Section)
            && (_owner.MatchProduct == null || (_owner.MatchInput ? row.Inputs : row.Outputs).ContainsKey(_owner.MatchProduct))
            && (!_owner.InspectedOnly || row.HostId == _owner.Selection?.Host)
            && (!_owner.SameOutput || _owner.Projects.Any(entry => row.Outputs.ContainsKey(entry.Product)))
            && (string.IsNullOrWhiteSpace(_owner.Query) || (row.Name + " " + Recipe(row)).IndexOf(_owner.Query, StringComparison.OrdinalIgnoreCase) >= 0))
            .OrderByDescending(Assigned).ThenByDescending(row => row.HostId == _owner.Selection?.Host).ToArray();
        int pages = Math.Max(1, (rows.Length + 49) / 50);
        _owner.Page = Math.Min(_owner.Page, pages - 1);
        _catalogRows.Add(new Row(2.pt())
        {
            new ButtonIcon(Button.General, Previous, () => { _owner.Page--; RenderCatalogRows(); }).Compact().Enabled(_owner.Page > 0).Tooltip(new LocStrFormatted("Previous page")),
            Text((rows.Length == 0 ? "No matching recipes" : rows.Length + " bindings") + " | Page " + (_owner.Page + 1) + "/" + pages).FlexGrow(1f),
            Text(_owner.Projects.Count + "/8 selected"),
            new ButtonIcon(Button.General, Next, () => { _owner.Page++; RenderCatalogRows(); }).Compact().Enabled(_owner.Page + 1 < pages).Tooltip(new LocStrFormatted("Next page")),
        });
        var scroll = new ScrollColumn().Gap(2.pt()).MaxHeight((_owner.MatchProduct == null ? 565 : 515).px());
        foreach (PlannerProcess process in rows.Skip(_owner.Page * 50).Take(50))
        {
            PlannerProcess chosen = process;
            scroll.Add(new Row(2.pt())
            {
                Text(process.Name + (Assigned(process) ? " [assigned]" : "") + (process.Available ? "" : " [locked]")).Width(215.px()).Tooltip(new LocStrFormatted(process.Unlocks)),
                Text(Recipe(process)).FlexGrow(1f).MaxWidth(580.px()),
                Text(Show(process.PowerKw) + " kW\n" + process.Computing + " Computing").Width(115.px()),
                new ButtonIcon(Button.General, Plus, () => _owner.Add(chosen)).Compact().Enabled(process.Available && process.Outputs.Count > 0 && _owner.Projects.Count < 8)
                    .Tooltip(new LocStrFormatted(process.Outputs.Count == 0 ? "Variable output only. No fixed production rate." : "Add recipe comparison")),
            });
        }
        _catalogRows.Add(scroll);
    }

    private void Process()
    {
        var mode = new Row(2.pt());
        mode.Add(Choices(new[] { "Alternatives", "Combined project" }, _owner.Combined ? "Combined project" : "Alternatives",
            value => value, value => { _owner.Combined = value == "Combined project"; _owner.Changed(); Render(_owner); }).Width(250.px())
            .Tooltip(new LocStrFormatted("Alternatives are mutually exclusive scenarios. Combined projects share support and spare-capacity pools once.")));
        if (_owner.Combined)
            mode.Add(new Toggle().Label(new LocStrFormatted("Share co-products")).Value(_owner.ShareOutputs)
                .OnValueChanged(value => { _owner.ShareOutputs = value; _owner.Changed(); })
                .Tooltip(new LocStrFormatted("Combine selected outputs of the same machine and recipe. Turn off for separate production lines.")));
        _page.Add(mode);
        var projects = new Column(2.pt());
        foreach (Controller.Entry entry in _owner.Projects)
        {
            if (!_owner.Catalog.Processes.TryGetValue(entry.Key, out PlannerProcess process)) continue;
            var controls = new Row(2.pt())
            {
                Text(process.Name).Width(220.px()).Tooltip(new LocStrFormatted(Recipe(process))),
                Choices(process.Outputs.Keys, entry.Product, _owner.Catalog.ProductName, product =>
                {
                    if (product == entry.Product) return;
                    _owner.SelectOutput(entry, process, product);
                    _owner.Changed();
                    Render(_owner);
                }).Width(245.px()),
            };
            if (_owner.Target(entry) == entry)
                controls.Add(Number("Target / 60 Time", entry.Rate, value => entry.Rate = value, positive: true).FlexGrow(1f));
            else
                controls.Add(Text("Shared target").FlexGrow(1f).Tooltip(new LocStrFormatted("Uses the first target for this output in Alternatives.")));
            controls.Add(Command("One host", () =>
            {
                _owner.Target(entry).Rate = process.SingleHostTarget(entry.Product, _owner.Capacities());
                _owner.Changed();
                Render(_owner);
            }).Tooltip(new LocStrFormatted("Set the target to this machine's output bound at the selected transport tiers.")),
                new ButtonIcon(Button.General, Minus, () =>
                {
                    _owner.Remove(entry);
                    _owner.Changed();
                    Render(_owner);
                }).Compact().Tooltip(new LocStrFormatted("Remove comparison")));
            projects.Add(controls);
        }
        WithResults(projects);
    }

    private void WithResults(Column form)
    {
        var scroll = new ScrollColumn().Gap(3.pt()).MaxHeight(570.px());
        _results = new Column(2.pt());
        scroll.Add(form, _results);
        _page.Add(scroll);
        RenderResults();
    }

    private void Support()
    {
        var form = new Column(2.pt());
        PlannerCatalog catalog = _owner.Catalog;
        string[] products = catalog.Processes.Values.SelectMany(row => row.Inputs.Keys).Concat(catalog.Racks.Select(row => row.CoolantInput))
            .Distinct().OrderBy(catalog.ProductName, StringComparer.Ordinal).ToArray();
        if (_owner.SupplyProduct == null || !products.Contains(_owner.SupplyProduct))
            _owner.SupplyProduct = _owner.Projects.Where(entry => catalog.Processes.ContainsKey(entry.Key))
                .SelectMany(entry => catalog.Processes[entry.Key].Inputs.Keys).FirstOrDefault() ?? products.FirstOrDefault();
        form.Add(new Row(2.pt())
        {
            Text("Supply product").Width(230.px()),
            Choices(products, _owner.SupplyProduct, catalog.ProductName, value => { _owner.SupplyProduct = value; Render(_owner); }).Width(450.px()),
        });
        if (_owner.SupplyProduct != null)
        {
            string product = _owner.SupplyProduct;
            _owner.Sources.TryGetValue(product, out string source);
            string[] suppliers = catalog.Processes.Values.Where(row => row.Available && row.Outputs.ContainsKey(product)).Select(row => row.Key).ToArray();
            string Description(string key) => catalog.Processes[key].Name + ": " + Recipe(catalog.Processes[key]);
            form.Add(new Row(2.pt())
            {
                Text("Dedicated source").Width(230.px()),
                Choices(suppliers, source, Description, value =>
                {
                    if (value == source) return;
                    if (value == null) _owner.Sources.Remove(product); else _owner.Sources[product] = value;
                    if (product == RecursiveIndustryIds.Products.ModelArchive.Value) _owner.SecondModel = null;
                    _owner.Changed();
                    Render(_owner);
                }, "External supply").Width(745.px()),
            }, Number("Supplied spare / 60 Time", _owner.Get(_owner.Spare, product), value => _owner.Spare[product] = value,
                tooltip: "Guaranteed supplied capacity, allocated once per combined project. Momentary idle output is not spare supply."));
            if (product == RecursiveIndustryIds.Products.ModelArchive.Value && source != null && suppliers.Length > 1)
            {
                form.Add(new Row(2.pt())
                {
                    Text("Remaining Models").Width(230.px()),
                    Choices(suppliers.Where(key => key != source), _owner.SecondModel, Description, value =>
                    {
                        if (value == _owner.SecondModel) return;
                        _owner.SecondModel = value;
                        _owner.ModelLimit = catalog.Processes[source].SingleHostTarget(product, _owner.Capacities());
                        _owner.Changed();
                        Render(_owner);
                    }, "First source only").Width(745.px()),
                });
                if (_owner.SecondModel != null)
                    form.Add(Number("First source limit / 60 Time", _owner.ModelLimit, value => _owner.ModelLimit = value,
                        tooltip: "After supplied spare, use the first source up to this rate. The second source covers the rest."));
            }
        }
        form.Add(new Row(2.pt())
        {
            Text("Rack generation").Width(230.px()),
            Choices(catalog.Racks.Where(row => row.Available).Select(row => row.Id), _owner.Rack,
                id => { PlannerRack rack = catalog.Racks.First(row => row.Id == id); return rack.Name + " | " + rack.Computing + " Computing, " + Show(rack.Power) + " kW"; },
                value => { _owner.Rack = value; _owner.Changed(); }, "No rack selected").Width(745.px()),
        }, new Row(2.pt())
        {
            Text("Data Center").Width(230.px()),
            Choices(catalog.Shells.Where(row => row.Available).Select(row => row.Id), _owner.Shell,
                id => { PlannerShell shell = catalog.Shells.First(row => row.Id == id); return shell.Name + " | " + shell.Slots + " slots, " + shell.Workers + " staff"; },
                value => { _owner.Shell = value; _owner.Changed(); }, "No Data Center selected").Width(745.px()),
        });
        foreach (var family in catalog.Transports.GroupBy(row => row.Kind))
        {
            string kind = family.Key;
            _owner.Transports.TryGetValue(kind, out string selected);
            form.Add(new Row(2.pt())
            {
                Text(kind == RecursiveIndustryIds.Infrastructure.Data.Value ? "Fiber" : kind.Replace("IoPortShape_", "")).Width(230.px()),
                Choices(family.Where(row => row.Available).Select(row => row.Id), selected,
                    id => { PlannerTransport transport = catalog.Transports.First(row => row.Id == id); return transport.Name + " | " + Show(transport.Capacity) + "/60 Time"; },
                    value => { if (value == null) _owner.Transports.Remove(kind); else _owner.Transports[kind] = value; _owner.Changed(); }, "Unavailable / unselected").Width(745.px())
                    .Tooltip(new LocStrFormatted("Per-port throughput bound, not a route or connectivity guarantee.")),
            });
        }
        foreach (var chosen in _owner.Sources)
            if (catalog.Processes.TryGetValue(chosen.Value, out PlannerProcess producer)) form.Add(Text(catalog.ProductName(chosen.Key) + " <- " + producer.Name).TinyFontSize());
        WithResults(form);
    }

    private void ControlLimits(Column rows, PlannerResult result)
    {
        ServiceLimits(rows, result, RecursiveIndustryIds.Products.IndustrialControlStream.Value, "Industrial Control");
        ServiceLimits(rows, result, RecursiveIndustryIds.Products.CivicKnowledgeStream.Value, "Civic Knowledge");
    }

    private void ServiceLimits(Column rows, PlannerResult result, string stream, string service)
    {
        ProcessQuote[] loads = result.Processes.Concat(result.Support).Where(quote => quote.Inputs.ContainsKey(stream)).ToArray();
        if (loads.Length == 0) return;
        Exact demand = loads.Aggregate(Exact.Zero, (total, quote) => total + quote.Inputs[stream]);
        PlannerPort port = loads.SelectMany(quote => quote.Process.Ports).FirstOrDefault(item => item.Input && item.Products.Contains(stream));
        var capacities = _owner.Capacities();
        string link = port != null && capacities.TryGetValue(port.Kind, out Exact capacity) && capacity > 0
            ? capacity + " per link | minimum links: " + (demand / capacity).Ceiling() : "link limit unknown";
        string supply = "external source";
        if (_owner.Sources.TryGetValue(stream, out string source) && _owner.Catalog.Processes.TryGetValue(source, out PlannerProcess producer))
        {
            Exact rate = producer.SingleHostRate(stream, capacities);
            supply = rate > 0 ? Show(rate) + " per source at selected tiers" : "source capacity unavailable";
        }
        rows.Add(Text(service + " /60: " + demand + " demand | " + supply + " | " + link)
            .Tooltip(new LocStrFormatted("Demand includes spare supply. A junction shares the input line's capacity. Link counts are throughput bounds, not routes or source counts.")));
    }

    private void Conversion()
    {
        var form = new Column(2.pt());
        foreach (var field in new[] {
            ("Installed Computing", "installed"), ("Existing committed Computing", "committed"), ("Reserved Computing", "reserve"),
            ("Declared retired Computing", "retired"), ("Separate temporary Computing", "temporary"), ("Existing spare rack slots", "slots") })
        {
            string key = field.Item2;
            form.Add(Number(field.Item1, _owner.Get(_owner.Numbers, key), value => _owner.Numbers[key] = value, true,
                key == "retired" ? "Explicit retirement only; shared suppliers remain. Subtraction applies only after cutover."
                    : key == "committed" ? "Includes the old line. The planner does not add it twice during cutover." : null));
        }
        string[] products = _owner.Catalog.Products.Keys.OrderBy(_owner.Catalog.ProductName, StringComparer.Ordinal).ToArray();
        _owner.CapitalProduct ??= products.FirstOrDefault();
        form.Add(new Row(2.pt())
        {
            Text("Capital product").Width(230.px()),
            Choices(products, _owner.CapitalProduct, _owner.Catalog.ProductName, value => { _owner.CapitalProduct = value; Render(_owner); }).Width(450.px()),
        });
        if (_owner.CapitalProduct != null)
        {
            string product = _owner.CapitalProduct;
            form.Add(Number("Available stock", _owner.Get(_owner.Stock, product), value => _owner.Stock[product] = value),
                Number("Spare production / 60 Time", _owner.Get(_owner.CapitalRates, product), value => _owner.CapitalRates[product] = value));
        }
        WithResults(form);
    }

    private void References()
    {
        var scroll = new ScrollColumn().Gap(3.pt()).MaxHeight(625.px());
        PlannerCatalog catalog = _owner.Catalog;
        PlannerReference Find(string id) => catalog.References.FirstOrDefault(row => row.Id == id);
        PlannerReference prior = Find(Mafi.Base.Ids.Buildings.FarmT4.Value);
        PlannerReference upgrade = Find(RecursiveIndustryIds.Farms.SensorGuidedGreenhouse.Value);
        PlannerReference commons = Find(RecursiveIndustryIds.Settlements.KnowledgeCommons.Value);
        PlannerProcess center = catalog.Processes.Values.FirstOrDefault(row => row.HostId == RecursiveIndustryIds.Machines.CivicModelCenter.Value
            && row.RecipeId == RecursiveIndustryIds.Recipes.ProvideCivicKnowledge.Value);
        if (prior != null && upgrade != null && commons != null && center != null)
        {
            const int farms = 4;
            const int residents = 1000;
            var demand = new Exact(residents, CivicKnowledgeData.ResidentsPerStream);
            int released = farms * (prior.Workers - upgrade.Workers);
            int staffed = center.Workers + commons.Workers;
            var capital = upgrade.Capital.ToDictionary(pair => pair.Key,
                pair => farms * (pair.Value - PlannerCalculator.Get(prior.Capital, pair.Key)));
            string fiber = string.Join(" | ", catalog.Transports.Where(row => row.Kind == RecursiveIndustryIds.Infrastructure.Data.Value)
                .Select(row => row.Name + ": " + Show(row.Capacity * CivicKnowledgeData.ResidentsPerStream) + " residents per link"));
            scroll.Add(Text("Civic project | Four greenhouses and a Commons").IncFontSize(),
                Text("Upgrade four " + prior.Name + ": " + released + " staff released | Added capital: "
                    + Products(capital.Where(pair => pair.Value > 0).ToDictionary(pair => pair.Key, pair => pair.Value))),
                Text(center.Name + " + " + commons.Name + ": " + staffed + " staff | Balance before upstream staffing: " + (released - staffed)),
                Text("Separate Commons capital: " + Products(commons.Capital)).TinyFontSize(),
                Text(residents + " residents need " + demand + " Civic Stream /60 | " + fiber).TinyFontSize(),
                Text("Research: " + upgrade.Unlocks + " | " + center.Unlocks).TinyFontSize(),
                Command("Quote Center for 1,000 residents", () => _owner.AddCivic(center, demand))
                    .Enabled(center.Available && commons.Available && _owner.Projects.Count < 8
                        && !_owner.Projects.Any(entry => entry.Key == center.Key))
                    .Tooltip(new LocStrFormatted("Production only. Commons costs and greenhouse upgrades are separate. No buildings or recipes are changed.")));
        }
        foreach (PlannerReference reference in _owner.Catalog.References.OrderBy(row => row.Id == _owner.Selection?.Host ? 0 : 1).ThenBy(row => row.Section))
        {
            string footprint = reference.Area >= 0 ? reference.Area + " occupied tiles" : reference.Family == "Transport" ? "Linear" : "Mobile";
            scroll.Add(Text(reference.Name + (reference.Available ? "" : " [locked]")).IncFontSize(),
                Text(reference.Section + " | " + reference.Family + " | " + footprint + " | " + reference.Workers + " staff").TinyFontSize(),
                Text(reference.Description), Text("Capital: " + Products(reference.Capital)).TinyFontSize(),
                Text("Maintenance / month: " + Products(reference.Maintenance)).TinyFontSize(),
                Text("Research: " + reference.Unlocks).TinyFontSize());
        }
        _page.Add(scroll);
    }

    private void CompareDirect(Column rows, ProcessQuote quote)
    {
        UniversalFacilitySpec facility = UniversalIndustryCatalog.Facilities.FirstOrDefault(item => item.Id.Value == quote.Process.HostId);
        UniversalDirectBindingSpec binding = facility?.DirectBindings.FirstOrDefault(item => item.RecipeId == quote.Process.RecipeId);
        if (binding == null || !_owner.Catalog.Processes.TryGetValue(binding.SourceMachineId + "|" + binding.RecipeId, out PlannerProcess native)) return;
        Exact source = native.SingleHostRate(quote.Target, _owner.Capacities());
        if (source <= 0) return;
        Exact direct = quote.Attainable / quote.Hosts;
        rows.Add(Text(_owner.Catalog.ProductName(quote.Target) + " per host /60: " + Show(direct) + " vs " + Show(source) + " on " + native.Name
            + " | " + Show(direct / source) + "x at selected tiers").TinyFontSize()
            .Tooltip(new LocStrFormatted("Capacity bounds at the selected transport tiers. Four times the batch quantity can require a longer cycle.")));
    }

    private void RenderResults()
    {
        RenderStatus();
        if (_results == null) return;
        _results.Clear();
        if (_owner.Results == null) return;
        Column scroll = _results;
        if (!_owner.Combined) CompareAlternatives(scroll);
        foreach (PlannerComparison comparison in _owner.Results)
        {
            PlannerResult summary = comparison.Result;
            if (!summary.Complete) continue;
            foreach (ProcessQuote quote in summary.Processes)
            {
                bool joint = quote.Targets.Count > 1;
                string demand = joint ? Products(quote.Targets) : quote.Requested + " " + _owner.Catalog.ProductName(quote.Target);
                string cadence = !joint && quote.Requested < 1 ? " (1 every " + (60 / quote.Requested) + " Time)" : "";
                string energy = joint ? Show(quote.IdealAveragePower) + " kW average" : Show(quote.EnergyPerOutput) + " kW-Time/output";
                scroll.Add(Text(quote.Hosts + " x " + quote.Process.Name + " | " + demand + "/60" + cadence).IncFontSize(),
                    Text(quote.Process.Workers * quote.Hosts + " direct staff | " + Show(quote.PeakPower) + " kW peak | " + energy + " | "
                        + quote.Process.Computing * quote.Hosts + " Computing").TinyFontSize(),
                    Text("Inputs /60: " + Products(quote.Inputs)).TinyFontSize());
                if (joint) scroll.Add(Text("Shared output /60: " + Products(quote.Outputs) + " | Sized by " + _owner.Catalog.ProductName(quote.Target)).TinyFontSize());
                if (_owner.Tab == "Process") CompareDirect(scroll, quote);
            }
            ControlLimits(scroll, summary);
            if (_owner.SecondModel != null)
                scroll.Add(Text("Unused first Model limit /60: " + summary.UnusedFirstLimit).TinyFontSize());
            scroll.Add(Text("External supply /60: " + Products(summary.External)).TinyFontSize(),
                Text("Unallocated co-products /60: " + Products(summary.Residuals)).TinyFontSize());
            if (_owner.Tab == "Process" && summary.Residuals.Count > 0)
                scroll.Add(ProductLinks("Find customers", summary.Residuals.Keys, true));
        }
        foreach (PlannerComparison comparison in _owner.Results)
        {
            PlannerResult result = comparison.Result;
            string heading = _owner.Combined ? "Combined project" : string.Join(" + ", comparison.Projects.Select(row =>
                _owner.Catalog.Processes[row.Process].Name + " | " + Show(row.Rate) + " " + _owner.Catalog.ProductName(row.Product) + "/60"));
            scroll.Add(Text(heading).IncFontSize(), Text(result.Status).TinyFontSize());
            if (!result.Complete)
            {
                foreach (string[] loop in result.SupplyLoops)
                {
                    scroll.Add(Text("Selected supply loop: " + string.Join(" -> ", loop.Select(_owner.Catalog.ProductName))));
                    string recovery = loop.Contains(RecursiveIndustryIds.Products.ValidatedControlPackage.Value)
                        ? "Keep an independent validation line, a local input supplier or a reserve of Packages for restart."
                        : "Keep an independent supplier or a startup stock of the countable input.";
                    scroll.Add(Text(recovery + " Stored inputs are not a sustained supply rate.").TinyFontSize());
                }
                foreach (string boundary in result.Boundaries) scroll.Add(Text(boundary).TinyFontSize());
                continue;
            }
            if (_owner.Tab == "Process")
            {
                foreach (ProcessQuote quote in result.Processes)
                    scroll.Add(Text(quote.Hosts + " x " + quote.Process.Name + " | " + _owner.Catalog.ProductName(quote.Target) + " requested " + Show(quote.Requested) + ", capacity bound " + Show(quote.Attainable) + "/60"),
                        Text(Recipe(quote.Process)).TinyFontSize(),
                        Text("Ideal average " + Show(quote.IdealAveragePower) + " kW | " + quote.Process.Area * quote.Hosts + " occupied tiles").TinyFontSize(),
                        Text("Research: " + quote.Process.Unlocks).TinyFontSize());
                scroll.Add(Text("Known scope: " + result.Workers + " staff | " + result.Area + " occupied tiles | " + result.PeakComputing + " Computing | "
                    + Show(result.PeakPower + result.RackPower) + " peak kW").TinyFontSize());
            }
            else if (_owner.Tab == "Added support")
            {
                foreach (ProcessQuote quote in result.Support)
                    scroll.Add(Text(quote.Hosts + " x " + quote.Process.Name + " -> " + Products(quote.Targets) + "/60"),
                        Text(Recipe(quote.Process)).TinyFontSize());
                scroll.Add(Text(result.Racks + " racks | " + result.Shells + " Data Centers | rack power " + Show(result.RackPower) + " kW"),
                    Text("Supplied spare allocated /60: " + Products(result.SpareUsed)).TinyFontSize(),
                    Text("Maintenance / month: " + Products(result.Maintenance)).TinyFontSize());
            }
            else
            {
                scroll.Add(Text("Computing: committed " + _owner.Get(_owner.Numbers, "committed") + " | during cutover " + result.CutoverDemand + " | after retirement " + result.SteadyDemand + " | installed " + _owner.Get(_owner.Numbers, "installed")),
                    Text("Cutover: " + result.CutoverRacks + " added racks, " + result.CutoverShells + " added Data Centers, " + Show(result.CutoverRackPower) + " rack kW").TinyFontSize(),
                    Text("Known added cutover power: " + Show(result.CutoverKnownPower) + " kW").TinyFontSize(),
                    Text("Cutover external inputs /60: " + Products(result.CutoverExternal)).TinyFontSize(),
                    Text("Capital: " + Products(result.Capital)).TinyFontSize(),
                    Text("Additional cutover capital: " + Products(result.CutoverExtraCapital)).TinyFontSize(),
                    Text(result.CapitalBlockers.Count == 0 ? "Parallel supply lower bound: " + Show(result.CapitalWait) + " Time"
                        : "Capital supply missing: " + string.Join(", ", result.CapitalBlockers.Select(_owner.Catalog.ProductName))).TinyFontSize()
                        .Tooltip(new LocStrFormatted("Excludes delivery, construction, startup batches, temporary storage, and transport construction.")));
                foreach (ProcessQuote quote in result.CutoverSupport)
                    scroll.Add(Text("Cutover support: " + quote.Hosts + " x " + quote.Process.Name + " -> " + Products(quote.Targets) + "/60").TinyFontSize());
            }
            foreach (string boundary in result.Boundaries) scroll.Add(Text(boundary).TinyFontSize());
        }
    }

    [GlobalDependency(RegistrationMode.AsEverything)]
    public sealed class Controller : WindowController<PlannerWindow>, IToolbarItemController, IDisposable
    {
        internal sealed class Entry
        {
            internal string Key;
            internal string Product;
            internal string Rate;
        }

        private readonly PlannerSnapshots _snapshots;
        private readonly PlannerWork _work = new();
        private int _snapshotGeneration;
        private int _workGeneration;
        private int _epoch;
        private long _changed;
        private long _searchChanged;
        private bool _needsCalculation;
        private bool _disposed;
        private bool _visible = true;
        internal PlannerCatalog Catalog;
        internal PlannerSnapshot Selection;
        internal IReadOnlyList<PlannerComparison> Results;
        internal readonly List<Entry> Projects = new();
        internal readonly Dictionary<string, string> Sources = new(StringComparer.Ordinal);
        internal readonly Dictionary<string, string> Spare = new(StringComparer.Ordinal);
        internal readonly Dictionary<string, string> Numbers = new(StringComparer.Ordinal);
        internal readonly Dictionary<string, string> Stock = new(StringComparer.Ordinal);
        internal readonly Dictionary<string, string> CapitalRates = new(StringComparer.Ordinal);
        internal readonly Dictionary<string, string> Transports = new(StringComparer.Ordinal);
        internal readonly Dictionary<string, string> Science = new(StringComparer.Ordinal)
        {
            ["residents"] = "1000", ["pilots"] = "1", ["foundries"] = "1", ["campuses"] = "0",
        };
        internal bool BasicPrograms;
        internal bool IncludeMetropolis;
        internal int? HarborReputation => _snapshots.HarborReputation;
        internal string MatchProduct;
        internal bool MatchInput;
        internal string Tab = "Catalog";
        internal string Query = "";
        internal string Section = "All sections";
        internal string Status = "Catalog pending";
        internal string Rack;
        internal string Shell;
        internal string SupplyProduct;
        internal string SecondModel;
        internal string ModelLimit;
        internal string CapitalProduct;
        internal bool Combined;
        internal bool ShareOutputs = true;
        internal bool AvailableOnly;
        internal bool InspectedOnly;
        internal bool SameOutput;
        internal int Page;
        public bool DeactivateShortcutsIfNotVisible => false;
        public event Action<IToolbarItemController> VisibilityChanged;
        public bool IsVisible
        {
            get => _visible;
            set { if (_visible == value) return; _visible = value; VisibilityChanged?.Invoke(this); }
        }

        public Controller(ControllerContext context, ToolbarHud toolbar, PlannerSnapshots snapshots) : base(context, null)
        {
            _snapshots = snapshots;
            toolbar.AddMainMenuButton(new LocStrFormatted("Reconstruction Planner"), this, RecursiveIndustryIcons.ControlDeploymentGateway, -109f);
            Context.GameLoop.RenderUpdate.AddNonSaveable(this, RenderUpdate);
            Log.Info("RecursiveIndustry: PLANNER_TOOLBAR_REGISTERED commands=0");
        }

        protected override void OnActivate() { _epoch = _snapshots.Epoch; Refresh(true); }
        protected override void OnDeactivate()
        {
            _snapshots.Cancel();
            _work.Cancel();
            _workGeneration = 0;
            _snapshotGeneration = 0;
            Results = null;
            Selection = null;
            _needsCalculation = false;
            Log.Info("RecursiveIndustry: PLANNER_CLOSED commands=0");
        }

        internal string Get(Dictionary<string, string> values, string key) => values.TryGetValue(key, out string value) ? value : "0";
        internal void Refresh(bool inspect)
        {
            _work.Cancel();
            _workGeneration = 0;
            _needsCalculation = false;
            Catalog = null;
            Results = null;
            Selection = null;
            _snapshotGeneration = _snapshots.RequestCatalog(inspect);
            Status = "Snapshot pending";
            Window.Render(this);
        }

        internal void Add(PlannerProcess process)
        {
            if (Projects.Count >= 8 || !process.Available || process.Outputs.Count == 0) return;
            var entry = new Entry { Key = process.Key };
            string shared = !Combined || SameOutput ? Projects.Select(item => item.Product).FirstOrDefault(process.Outputs.ContainsKey) : null;
            if (Combined && ShareOutputs && Projects.Any(item => item.Key == process.Key))
                shared = process.Outputs.Keys.FirstOrDefault(product => !Projects.Any(item => item.Key == process.Key && item.Product == product)) ?? shared;
            SelectOutput(entry, process, shared ?? process.Outputs.Keys.First());
            AddEntry(entry);
        }

        internal void AddCivic(PlannerProcess process, Exact demand)
        {
            if (Projects.Count >= 8 || !process.Available || Projects.Any(entry => entry.Key == process.Key)) return;
            AddEntry(new Entry { Key = process.Key, Product = RecursiveIndustryIds.Products.CivicKnowledgeStream.Value, Rate = demand.ToString() });
        }

        private void AddEntry(Entry entry)
        {
            Projects.Add(entry);
            Tab = "Process";
            Changed();
            Window.Render(this);
        }

        internal Entry Target(Entry entry) => Combined ? entry : Projects.FirstOrDefault(row => row.Product == entry.Product) ?? entry;

        internal Dictionary<string, Exact> Capacities() => Catalog.Transports
            .Where(row => row.Available && Transports.TryGetValue(row.Kind, out string id) && row.Id == id)
            .ToDictionary(row => row.Kind, row => row.Capacity);

        private void PreserveTarget(Entry entry)
        {
            if (Combined || Target(entry) != entry) return;
            Entry next = Projects.FirstOrDefault(row => row != entry && row.Product == entry.Product);
            if (next != null) next.Rate = entry.Rate;
        }

        internal void SelectOutput(Entry entry, PlannerProcess process, string product)
        {
            PreserveTarget(entry);
            Entry peer = Combined ? null : Projects.FirstOrDefault(row => row != entry && row.Product == product);
            entry.Product = product;
            entry.Rate = peer?.Rate ?? process.SingleHostTarget(product, Capacities());
        }

        internal void Remove(Entry entry)
        {
            PreserveTarget(entry);
            Projects.Remove(entry);
            if (Projects.Count == 0) SameOutput = false;
        }

        internal void Changed()
        {
            _work.Cancel();
            _workGeneration = 0;
            Results = null;
            _changed = Stopwatch.GetTimestamp();
            _needsCalculation = true;
            Status = "Calculation pending";
            Window.RenderResults();
        }

        internal void SearchChanged() => _searchChanged = Stopwatch.GetTimestamp();

        private void RenderUpdate(GameTime time)
        {
            if (_disposed || !IsActive) return;
            if (_epoch != _snapshots.Epoch)
            {
                _epoch = _snapshots.Epoch;
                Catalog = null;
                Refresh(false);
            }
            if (_snapshotGeneration != 0 && _snapshots.TryRead(_snapshotGeneration, out PlannerCatalog catalog, out PlannerSnapshot selection, out string status))
            {
                _snapshotGeneration = 0;
                Catalog = catalog;
                Selection = selection;
                Status = status;
                if (selection == null) InspectedOnly = false;
                else Page = 0;
                if (catalog != null)
                {
                    Rack = catalog.Racks.FirstOrDefault(row => row.Id == Rack && row.Available)?.Id ?? catalog.Racks.LastOrDefault(row => row.Available)?.Id;
                    Shell = catalog.Shells.FirstOrDefault(row => row.Id == Shell && row.Available)?.Id ?? catalog.Shells.FirstOrDefault(row => row.Available)?.Id;
                    foreach (var family in catalog.Transports.GroupBy(row => row.Kind))
                        if (!Transports.TryGetValue(family.Key, out string current) || !family.Any(row => row.Id == current && row.Available))
                        {
                            PlannerTransport best = family.Where(row => row.Available).OrderBy(row => row.Capacity).LastOrDefault();
                            if (best != null) Transports[family.Key] = best.Id;
                            else Transports.Remove(family.Key);
                        }
                    if (Projects.Count == 0 && Selection?.Assignments.Count == 1 && Selection.Constructed
                        && catalog.Processes.TryGetValue(Selection.Host + "|" + Selection.Assignments.Single(), out PlannerProcess assigned)
                        && assigned.Available && assigned.Outputs.Count == 1)
                    {
                        Add(assigned);
                        return;
                    }
                    if (Projects.Count > 0) { _changed = Stopwatch.GetTimestamp(); _needsCalculation = true; }
                }
                Window.Render(this);
            }
            if (_searchChanged != 0 && (Stopwatch.GetTimestamp() - _searchChanged) * 1000.0 / Stopwatch.Frequency >= 150)
            { _searchChanged = 0; Window.RenderCatalogRows(); }
            if (_needsCalculation && Catalog != null && (Stopwatch.GetTimestamp() - _changed) * 1000.0 / Stopwatch.Frequency >= 150)
            {
                _needsCalculation = false;
                try
                {
                    PlannerRequest request = Request();
                    _workGeneration = _work.Start(Catalog, request, Combined);
                    Status = "Calculating";
                }
                catch (ArgumentException error) { Status = error.Message; }
                Window.RenderResults();
            }
            if (_workGeneration != 0 && _work.TryRead(_workGeneration, out IReadOnlyList<PlannerComparison> results))
            {
                _workGeneration = 0;
                Results = results;
                Status = results.All(row => row.Result.Complete) ? "Known costs calculated; external supply remains" : "Incomplete comparison";
                Log.Info("RecursiveIndustry: PLANNER_QUOTE scenarios=" + results.Count + " nodes=" + results.Sum(row => row.Result.ExpandedNodes)
                    + " milliseconds=" + results.Sum(row => row.Result.Milliseconds) + " complete=" + results.All(row => row.Result.Complete) + " commands=0");
                Window.RenderResults();
            }
        }

        private PlannerRequest Request()
        {
            Exact Amount(string text)
            {
                if (!Exact.TryParse(text, out Exact value) || value < 0 || value > 1000000000) throw new ArgumentException("Invalid numeric input");
                return value;
            }
            int Whole(string name)
            {
                Exact value = Amount(Get(Numbers, name));
                if (!value.Denominator.IsOne) throw new ArgumentException("Computing and slots require whole numbers");
                return value.Ceiling();
            }
            Dictionary<string, Exact> Values(Dictionary<string, string> source) => source.ToDictionary(item => item.Key, item => Amount(item.Value));
            var split = SecondModel == null ? null : new PlannerSupplySplit(RecursiveIndustryIds.Products.ModelArchive.Value, Amount(ModelLimit), SecondModel);
            return new PlannerRequest(Projects.Select(entry => new PlannerProject(entry.Key, entry.Product, Amount(Target(entry).Rate))), Sources, Values(Spare),
                Capacities(),
                Whole("installed"), Whole("committed"), Whole("reserve"), Whole("retired"), Whole("temporary"), Whole("slots"),
                Catalog.Racks.FirstOrDefault(row => row.Id == Rack), Catalog.Shells.FirstOrDefault(row => row.Id == Shell), Values(Stock), Values(CapitalRates), split, ShareOutputs);
        }

        public void Dispose()
        {
            _disposed = true;
            _work.Dispose();
            _snapshots.Cancel();
            Context.GameLoop.RenderUpdate.RemoveNonSaveable(this, RenderUpdate);
            Projects.Clear();
            Results = null;
            Catalog = null;
            Selection = null;
        }
    }
}
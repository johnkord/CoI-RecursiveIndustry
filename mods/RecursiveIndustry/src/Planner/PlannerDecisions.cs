using System;
using System.Collections.Generic;
using System.Linq;

namespace RecursiveIndustry.Planner;

internal sealed class PlannerDelta
{
    internal int Workers { get; }
    internal int Computing { get; }
    internal int Area { get; }
    internal Exact PeakKw { get; }
    internal IReadOnlyDictionary<string, Exact> ExtraInputs { get; }
    internal IReadOnlyDictionary<string, Exact> ReleasedInputs { get; }
    internal IReadOnlyDictionary<string, Exact> LostOutputs { get; }
    internal IReadOnlyDictionary<string, Exact> ExtraOutputs { get; }

    private PlannerDelta(PlannerResult before, PlannerResult after)
    {
        Workers = after.Workers - before.Workers;
        Computing = after.PeakComputing - before.PeakComputing;
        Area = after.Area - before.Area;
        PeakKw = after.PeakPower + after.RackPower - before.PeakPower - before.RackPower;
        ExtraInputs = Increase(after.External, before.External);
        ReleasedInputs = Increase(before.External, after.External);
        LostOutputs = Increase(before.Residuals, after.Residuals);
        ExtraOutputs = Increase(after.Residuals, before.Residuals);
    }

    internal static PlannerDelta Between(PlannerComparison before, PlannerComparison after)
    {
        if (before == after || !before.Result.Complete || !after.Result.Complete || before.Projects.Count != 1 || after.Projects.Count != 1)
            return null;
        PlannerProject target = before.Projects[0];
        PlannerProject alternative = after.Projects[0];
        if (target.Product != alternative.Product || target.Rate != alternative.Rate) return null;
        return new PlannerDelta(before.Result, after.Result);
    }

    private static IReadOnlyDictionary<string, Exact> Increase(IReadOnlyDictionary<string, Exact> current,
        IReadOnlyDictionary<string, Exact> previous) => current.Where(pair => pair.Value > PlannerCalculator.Get(previous, pair.Key))
        .ToDictionary(pair => pair.Key, pair => pair.Value - PlannerCalculator.Get(previous, pair.Key), StringComparer.Ordinal);
}

internal sealed class ScienceBudget
{
    internal Exact Interval { get; }
    internal Exact ProgramLines { get; }
    internal Exact ForPrograms { get; }
    internal Exact ForProject { get; }
    internal Exact ForCommons { get; }
    internal Exact ForMetropolis { get; }
    internal Exact CivicRate { get; }
    internal Exact CivicCenters { get; }
    internal Exact Supply { get; }
    internal Exact PairedPackages { get; }
    internal Exact Balance => Supply - ForPrograms - ForProject - ForCommons - ForMetropolis;

    internal ScienceBudget(PlannerProcess project, PlannerProcess programs, PlannerProcess civic,
        string program, string dossier, string package, string stream, Exact civicRate,
        PlannerProcess metropolis, string parcel, Exact parcelRate,
        params (PlannerProcess Process, int Hosts)[] labs)
    {
        Interval = project.Duration;
        Exact batches = project.Inputs[program] / programs.Outputs[program];
        ProgramLines = batches * programs.Duration / Interval;
        ForPrograms = batches * programs.Inputs[dossier];
        ForProject = project.Inputs[dossier];
        Exact perStream = civic.Inputs[dossier] / civic.Outputs[stream];
        ForCommons = civicRate * Interval / 60 * perStream;
        Exact cityBatches = metropolis == null ? 0 : parcelRate / metropolis.Outputs[parcel];
        Exact extraStream = metropolis == null ? 0 : cityBatches * metropolis.Inputs[stream];
        CivicRate = civicRate + extraStream;
        CivicCenters = CivicRate * civic.Duration / (60 * civic.Outputs[stream]);
        ForMetropolis = metropolis == null ? 0 : Interval / 60 * (cityBatches * metropolis.Inputs[dossier] + extraStream * perStream);
        foreach (var lab in labs)
        {
            Exact cycles = lab.Hosts * Interval / lab.Process.Duration;
            Supply += cycles * lab.Process.Outputs[dossier];
            PairedPackages += cycles * PlannerCalculator.Get(lab.Process.Outputs, package);
        }
    }
}
using Mafi.Core.Prototypes;

namespace RecursiveIndustry;

public static partial class RecursiveIndustryIds
{
    public static partial class Contracts
    {
        public static readonly Proto.ID VerifiedProcessLicensing =
            new("Contract_RecursiveIndustry_SulfurForValidatedResearchDossier");
        public static readonly Proto.ID AcceleratorTakeBack =
            new("Contract_RecursiveIndustry_RecyclablesForSpentAccelerator");
        public static readonly Proto.ID HarborSteelRecovery =
            new("Contract_RecursiveIndustry_IronScrapForHarborConsignment");
        public static readonly Proto.ID HarborGridRecovery =
            new("Contract_RecursiveIndustry_CopperScrapForHarborConsignment");
    }
}
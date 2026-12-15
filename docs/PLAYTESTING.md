# Playtesting

## Current Release Candidate

The experimental 0.33.0b playtest targets 0.8.8d. Start a new campaign.
Current release and testing boundaries are in
[Compatibility](COMPATIBILITY.md). Earlier UI evidence does not cover this window.

The supplied author handoff identifies the remaining window/inspection interaction
and complete-log checks. Do not replay unchanged Civic, farm, power, or production
mechanics, or create one session per feature. Then play naturally and report the
goals, choices, and content actually encountered. Independent uncoached testing
uses a later source-commit-bound freeze, not this author workflow.

After exiting normally, preserve the complete log alongside the exact version,
mod list, and any relevant screenshots. Do not publish personal paths or saves.
Independent uncoached feedback is managed separately and is not inferred from
author or public-preview reports.

## Current public playtest

Use the exact GitHub prerelease:

- version: `0.33.0b`;
- release and SHA-256: https://github.com/johnkord/CoI-RecursiveIndustry/releases/tag/v0.33.0b.

Use the attached `RecursiveIndustry-0.33.0b.zip`, not the automatic source archive.

## Install

1. Exit Captain of Industry.
2. Remove or move any older `RecursiveIndustry` folder from
   `%APPDATA%/Captain of Industry/Mods`.
3. Extract the release ZIP into the Mods directory.
4. Confirm the result contains
   `%APPDATA%/Captain of Industry/Mods/RecursiveIndustry/manifest.json`.
5. Start a new single-player campaign with Recursive Industry enabled.

The playtest targets Captain of Industry 0.8.8d and requires Trains expansion 1.0.0 or newer.
Supporter edition is optional. Adding or removing the mod from an existing normal
save is unsupported.

The published source/archive identities and offline gates are preserved. Do not
transfer a predecessor's fresh-world or visual evidence to changed successor code.

Keep older saves with their original playtest version. Even 0.33.0a has a
different Fiber Junction ID and is not a supported migration source.

## Useful feedback

Play naturally. Do not try to manufacture a specific outcome or prove every item
in one session. Useful reports explain:

- what you were trying to accomplish;
- the product, building, research card, or displayed recipe quantities involved;
- what constraint drove your choice;
- what you expected and what happened instead;
- whether the normal UI explained a shortage or stalled state;
- whether a conventional machine remained a credible fallback;
- whether any icon, port, model, or recipe row was confusing; and
- whether ordinary operation required repeated manual intervention.

Also report whether Fiber topology is a meaningful
planning choice, whether Access and Backbone are distinguishable, whether a cut
is diagnosable, and whether Direct production remains understandable and useful
without Fiber. Also report whether Backbone deployment earns its higher power
cost, whether the Assurance Campus reduces repetition without making standard
validators obsolete, and whether the Campus icon is distinct from the Gateway.
For the Refinery Complex, report which product slate you chose, what demand drove
that commitment, whether broad fractionation remained a credible fallback, and
whether the Polymer or Elastomer power premium was understandable from normal UI.

For Circular Agrifood, report whether poultry remains a credible joint Egg and
carcass route, whether synthetic Eggs, Meat, and Trimmings solve distinct
shortages, and whether Companion Animal Care earns its workers, power,
provisions, Waste, and 0.6-Unity reward.

For crashes or registration failures, include:

- exact game and mod versions;
- every enabled mod and DLC;
- reproduction steps; and
- a sanitized log excerpt from `%APPDATA%/Captain of Industry/Logs`.

Use the repository's bug-report template. Remove personal filesystem paths before
posting logs.

## Evidence boundary

Public pre-release feedback is valuable defect discovery. It is not automatically
counted as independent final-candidate evidence because testers may read public
source, issues, and design documentation. The later stable-release gate uses one
frozen archive and separately managed, uncoached campaigns.

Never share personal information, account identifiers, or private saves as part
of a report.

## Sources

- [Current release policy](../data/release-policy.json).
- [Verification boundaries](VERIFICATION.md).
- [Fiber Junctions playtest](https://github.com/johnkord/CoI-RecursiveIndustry/releases/tag/v0.33.0b).

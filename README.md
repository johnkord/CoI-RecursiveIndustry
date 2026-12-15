# Recursive Industry

[![Validate public source](https://github.com/johnkord/CoI-RecursiveIndustry/actions/workflows/validate.yml/badge.svg)](https://github.com/johnkord/CoI-RecursiveIndustry/actions/workflows/validate.yml)

![Recursive Industry: a physical AI economy for the endgame](media/social-preview.png)

**Build intelligence into the factory, then decide where its finite capacity should go.**

Recursive Industry is a Captain of Industry endgame mod about building a physical
AI economy, from accelerator racks and validated models to autonomous industry,
planetary coordination, and frontier-scale megaprojects.

> **0.33.0b: Fiber Junctions** fixes automatic splitting and merging on both Fiber
> tiers. This is an experimental playtest for 0.8.8d with Trains. Start a new
> campaign. The junction ID changed; keep older saves with their original version.
> See [Compatibility](docs/COMPATIBILITY.md).

[Download Recursive Industry 0.33.0b and verify the ZIP checksum](https://github.com/johnkord/CoI-RecursiveIndustry/releases/tag/v0.33.0b)

## Published Features

- Three accelerator-rack generations for vanilla Data Centers.
- Physical Dataset Archives, Model Archives, Validated Control Packages,
  Experiment Programs, Research Dossiers, and Frontier Programs.
- AI Operations offices that turn workers, Computing, and renewable control into
  allocatable Focus.
- Applied Science that keeps physical experiments and validation relevant.
- Independent industrial, mobility, and civic research branches. Rack density is
  optional for applications; source technologies and real commissioning costs remain.
- Smaller mineral/metallurgy, refining/chemistry, and food/utility portfolios.
  Terrestrial nuclear fuel systems no longer require orbital research or Calibration.
- Optional staffed Civic Knowledge: a Model Center supplies a Knowledge Commons
  through dedicated Fiber, creating a population-scaled Unity service without a
  Health or worker-productivity bonus.
- Original world models for all 55 mod-owned buildings, including process-specific
  industrial equipment, three office tiers, farms, services, and orbital receivers.
  The 51 generated models have three detail levels and retain native visual hooks.
- Original Fiber profiles/hardware, six later cargo models, three installed rack
  cabinets, eight autonomous vehicles, eight cargo attachments, and seventeen
  locomotive/tender models. Native controls and gameplay values are retained.
- Autonomous freight, heavy equipment, forestry, and a full locomotive roster
  built on native game behavior.
- A general zero-worker Autonomous Hauler with Tier II tank, flatbed, and dump
  attachments, including native Fuel Station assignment for fuel distribution.
- Planetary coordination, bounded world contracts, orbital science, and
  Dossier-fed orbital power.
- Twenty-seven process-scaled specialist facilities covering materials, refining,
  chemistry, food, utilities, nuclear fuel, and advanced manufacturing.
- Direct, Integrated, and Precision production choices. Precision preserves
  throughput while reducing feedstock by 12.5% at twice the energy per output.
- A Data-only Fiber control plane. Direct production remains Fiber-free, while
  twenty-four cross-stage compositions on eleven owners require live Industrial
  Control Stream from Control Deployment Gateways. Twenty-one are universal
  catalog modes and three remain on earlier specialist facilities. Precision
  efficiency remains Fiber-free and pays through 200% recipe power.
- Federated Deployment for endgame density: Backbone-rate Gateway operation and
  a long-batch Assurance Campus preserve exact Package and Stream yields while
  trading additional power, Computing, capital, and cadence for fewer buildings.
- Five directed refinery slates convert crude into Diesel, Fuel Gas plus
  Hydrogen, deep Hydrogen, Plastic, or Rubber without exporting Heavy, Medium,
  or Light Oil or Naphtha. They retain Sour Water, CO2, Exhaust, Water, and gas
  residuals and require continuous Stream.
- A production-scale Electronics III Direct row on the Robotic Components Fab.
- Stream-controlled raw Electronics III and Lab Equipment II through IV rows,
  while local Electronics, Microchips, staged capital, Precision, and Nexus
  production no longer burn a Package every batch.
- Precision Irrigation and two native in-place farm upgrades: Greenhouse II to
  Sensor-Guided Greenhouse, and Chicken Farm to Monitored Poultry Farm. They
  reduce labor while preserving entity identity, biological state, inputs,
  outputs, schedules, weather, and player controls.
- Four exact Stream-free agrifood rows convert milling and oilseed coproducts
  into formulated Eggs, cultured Meat, mycoprotein Trimmings, or Companion
  Provisions without deleting Oxygen, water, power, or residual obligations.
- An optional staffed Companion Animal Center turns packaged provisions into a
  bounded 0.6-Unity settlement service while returning Waste. It grants no
  Health or worker-productivity bonus.
- Program reinvestment at 32 lifetime Programs, before major orbital and Frontier
  demand. Expansion Projects commission the Construction Nexus; beamed power is optional.
- An optional offline conversion worksheet for equal-output staged/integrated
  planning, supplied headroom, retained suppliers, capital, and temporary cutover load.

The mod deliberately preserves conventional machines, material conservation,
power demand, maintenance, logistics, validation, and selected human work. It is
not a global speed multiplier or a free-resource automation mod.

## 0.33.0b: Fiber Junctions

Start a branch on a flat, straight Fiber run to split supply. End a feeder
there to merge it. Access and Backbone can join, but branches share supply.
For example, two Local Deployment Controllers supply 210 Stream per 60 Time
together. An Access trunk can take 200; a Backbone trunk can carry all 210.
Keep Civic Knowledge and Industrial Control on separate networks.
See [network examples](docs/RECONSTRUCTION.md#the-first-deployment).

### Retained from 0.33.0a: Island Works

Spot a fabrication line by its articulated arms, follow a row of refineries
by the height of their columns, or find the Planetary Center by its gold ring.
Island Works rebuilds [55 buildings](art/RecursiveIndustry/Buildings/gallery.png)
and redraws [105 icons](art/RecursiveIndustry/UiIcons/proofs/all-ui-icons-size-proof.png).
The nine recent sites, twelve symbols and three cargo models below are unchanged.
No building footprint, port or production rule changes in this art revision.

### Retained from 0.32.0b: The Age of Abundance

What will you do with the land, people and materials that automation frees?
Spend one completed Frontier Expansion Project to build a construction Nexus,
an export Harbor, Reclamation Works, Metropolitan Development, a Research
Campus or an orbital optics plant. The six choices are independent. Public
Gardens are available earlier without a Project.

![Nine landmarks, twelve icons and three cargo models, software preview](art/RecursiveIndustry/Abundance/gallery.png)

The Reconstruction Planner compares what each conversion gains and loses,
including co-products another customer might need. Its Great Works view prices
the science shared by industry and town. See [Great Works](docs/GREAT_WORKS.md)
for the projects, their costs and the Harbor Compact.

### Retained from 0.31.0a

Feed crushed Slag from two ore-based steel lines into one integrated concrete
line. Switching to Iron Scrap saves ore and power but stops that Slag supply.
At Alloy and Glass Works, connect live control to cast Titanium Alloy without
an intermediate molten-alloy channel. All three options keep their physical
inputs, delivered outputs and residuals.

The planner now shares simultaneous outputs of the same recipe in a combined
project. It compares Direct rates with their native machines at the selected
transport tiers. The Nexus uses 256 Computing and can deliver twice its former
Surge rate, while one Dossier covers 216 parts in Precision. Optional Industrial
Trials unlocks a staffed Research Foundry prototype that runs twelve physical
trials in two Pilot cycles. See [Balance](docs/BALANCE.md) for costs and
[Reconstruction](docs/RECONSTRUCTION.md) for an example district.

### Retained from 0.30.0a

Keep a customer supplied while rebuilding the plant next door. Open Integration
adds a Robotic Components Fab row with 16 Electronics III and 16 Electronics II
on separate belts. A full outlet can stop both. The planner starts at one
machine's capacity and compares the same product at equal output. It can share
Model demand between two suppliers and show loops in the selected support chain.
See [Reconstruction](docs/RECONSTRUCTION.md) for examples.

Operations Planning separates fleet and maintenance policies from truck research.
Local mining now competes with remote extraction for Focus. Spend 16 of your
first 32 Programs on another project and still have the Program stock for the
Integration Array. Research the Mandate while a Project is being made, and choose
orbital observations when you want Dossiers without further Calibrations.
See [Progression](docs/PROGRESSION.md).

### Earlier releases

The published 0.29.0a added an in-game read-only Reconstruction Planner,
a compact Local Deployment Controller, separate aluminum/alloy and water/chilling
power classes, two slower Economy water-treatment rows, accelerator repair,
and two substantial Co-design purchases. The Array and 625,000-Focus Center
retain their earned advantages. See [Reconstruction](docs/RECONSTRUCTION.md).

The 0.29.0b candidate moved only the four Fiber port LOD-0 mesh/material pairs
onto their prefab roots, as required by the native asset loader. Its clean Build
619 startup passes with both mods enabled. Version 0.29.0c retains that exact DLL
and artwork and raises only the verified game ceiling and version metadata.
The 0.29.0d port uses the new office and recipe APIs and preserves native sound roles.
The selected Reclaimer snapshot and its repair quotes pass in a simulation fixture;
actual mouse inspection and independent acceptance remain open.

## Requirements

- Captain of Industry 0.8.8d. No standalone compatibility ceiling is claimed.
- Trains expansion 1.0.0 or newer.
- Supporter edition 1.1.0 is optional and enables the Captain's locomotive variant.
- Start a new campaign with the mod enabled. Adding or removing it from an
  existing save is unsupported.

## Installation

For the currently published playtest:

1. Close the game, move any older mod folder outside Mods, and download the player ZIP from the
  [0.33.0b GitHub prerelease](https://github.com/johnkord/CoI-RecursiveIndustry/releases/tag/v0.33.0b).
2. Extract it into `%APPDATA%/Captain of Industry/Mods`.
3. Confirm the resulting path is
   `%APPDATA%/Captain of Industry/Mods/RecursiveIndustry/manifest.json`.
4. Enable Recursive Industry when creating a new campaign.

Do not install source-code archives from GitHub's automatic **Source code** links;
use the packaged mod ZIP attached to a release.

## Building from source

Building requires Windows and a lawfully installed copy of Captain of Industry.
Set `COI_ROOT` to the game directory, then run:

```powershell
$env:COI_ROOT = "C:\Program Files (x86)\Steam\steamapps\common\Captain of Industry"
dotnet build mods/RecursiveIndustry/RecursiveIndustry.csproj -c Release -t:Rebuild
python tools/package_mod.py mods/RecursiveIndustry
python tools/audit_release_zip.py
```

Builds do not deploy by default. Install an audited player ZIP with the game
closed. `/p:DeployToModsFolder=true` is an explicit developer opt-in, not the
release installation procedure.

Run the public offline checks with:

```powershell
python tools/validate_public_repo.py
python tools/audit_recursive_industry_control_network.py
python tools/generate_recursive_industry_universal_source.py
python tools/generate_research_tree.py
python -m unittest discover -s tests -p "test_*.py"
```

Inspect the selected support economy or its terrestrial-grid counterfactual with:

```powershell
python tools/simulate_recursive_industry_economy.py
python tools/simulate_recursive_industry_economy.py --power-basis terrestrial
```

The JSON report also includes six Industrial Control topologies, Package density
comparators, the 12-point Gateway sensitivity tournament, and representative
Electronics III supply closure.

Game assemblies are referenced from `COI_ROOT` and must never be committed or
redistributed.

## Documentation

- [Design](docs/DESIGN.md)
- [Progression](docs/PROGRESSION.md)
- [Reconstruction](docs/RECONSTRUCTION.md)
- [Complete research tree](docs/RESEARCH_TREE.md)
- [Conversion worksheet](docs/CONVERSION_WORKSHEET.md)
- [Civic Knowledge](docs/CIVIC_KNOWLEDGE.md)
- [Building artwork](docs/BUILDING_ART.md)
- [Complete world artwork](docs/WORLD_ART.md)
- [Balance](docs/BALANCE.md)
- [Building operating envelopes](docs/OPERATING_ENVELOPES.md)
- [Adaptive Agrifood](docs/AGRIFOOD.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Building and packaging](docs/BUILDING.md)
- [Compatibility](docs/COMPATIBILITY.md)
- [Verification](docs/VERIFICATION.md)
- [Playtesting](docs/PLAYTESTING.md)
- [Roadmap](docs/ROADMAP.md)

## Contributing and support

Use GitHub Issues for reproducible bugs and bounded feature proposals. Read
[CONTRIBUTING.md](CONTRIBUTING.md) before submitting code or assets. Report
security-sensitive issues privately as described in [SECURITY.md](SECURITY.md).

## License and policy

Recursive Industry is available under
[COI-Open Version 1.0](LICENSE). See [NOTICE.md](NOTICE.md) for the required game-code
reference notice and intellectual-property boundary.

The mod includes no game DLLs, unmodified game assets, telemetry, or network
connections. Captain of Industry and related intellectual property belong to MaFi
Games. This project is not endorsed by MaFi Games.

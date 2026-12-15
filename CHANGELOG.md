# Changelog

All notable public changes to Recursive Industry will be documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### 0.33.0b: Fiber Junctions

- Fix automatic splits and merges on existing Access and Backbone Fiber,
  including branches of the other tier. The native placement tool now resolves
  the same four-port junction that Fiber Infrastructure unlocks.
- Show the selected line's actual per-source limit and list Fiber under
  Control Infrastructure in the Reconstruction Planner.
- Supply missing native machine sound bindings for 12 large facilities and
  five individual machines. No new audio assets, recipes or balance changes.
- New campaigns only. The corrected junction uses a different prototype ID;
  do not migrate earlier playtest saves.

### 0.33.0a: Island Works

- Rebuild all 55 earlier buildings. Distinguish production lines by their
  equipment and office tiers by their skylines. Retain signs, crop clearance,
  two animated vents and native lighting. Fit picking bounds to the new meshes.
- Redraw all 105 earlier icons, including all rail and truck variants, policy
  symbols, Fiber, products and racks. Preserve the 0.32.0b additions.
- Keep the same layouts, gameplay and new-campaign requirement. See the
  [building and icon proofs](docs/BUILDING_ART.md).

### 0.32.0b: Great Works artwork

- Repack the twelve icons and nine landmarks after the 0.32.0a standalone
  loader rejected the icon bundle and Foundry prefab. Preserve the original
  serialized type descriptions and ordered, aligned object records.
- Add a strapped export crate, handled care case and public book collection
  for belts and storage. Recipe inputs and outputs use their product icons.
- No changes to production, costs or unlocks. The subsequent 0.8.8d session
  registered all 127 bundles without repeating the earlier asset errors.

### 0.32.0a: The Age of Abundance

- Five new uses of a completed Project alongside the construction Nexus. Six
  parallel research choices; no lifetime or sequential Great Work requirements.
- Manufacture Harbor Consignments for two reputation-based exchanges. Reclaim
  land, supply a city, run joint physical trials or return orbital optics.
- Add staffed preventive care, public learning and gardens. Each has its own
  physical return. The Knowledge Commons and native clinics remain independent.
- Compare lost co-products and supply changes at equal output. Find customers
  and replacements, inspect the Harbor partnership and budget shared Dossiers.
- Nine original landmarks including a separate Foundry, plus twelve new icons.
- Local new-campaign draft on 0.8.8d. No migration or standalone claim.

### 0.31.0a: Industrial Symbiosis

- In Combined project, size joint outputs of the same recipe on the same host
  by the largest required batch rate. Count only unallocated output as surplus.
- Add integrated concrete from crushed Slag, steel from Iron Scrap and finished
  Titanium Alloy from molten metals. The Alloy and Glass Works gains Fiber at H.
- Set the Nexus to 256 Computing. Surge uses 4 MW and delivers 96 Construction
  Parts IV or 120 Vehicle Parts III per 60 Time. Precision spends one Dossier
  per 216 parts. Recovery rates and all construction costs remain unchanged.
- Add optional Industrial Trials research and a staffed Foundry prototype.
  It reuses the Pilot model and the existing Dossier icon.
- Compare Direct throughput with the native row. Enforce material capacity to
  the next tick instead of the next whole second. Integrated billing is unchanged.
- Requires a new campaign on 0.8.8d. No migration or standalone claim.

### 0.30.0a: The Second Island

- Start the planner at one machine's transport-limited rate. Alternatives share
  targets by product; combined projects retain individual rates. Add mixed Model
  supply, named restart loops, separate source and link bounds, and a civic brief.
- Add Open Integration for simultaneous Electronics III and Electronics II on the
  Robotic Components Fab. Its extra outlet leaves existing port assignments intact.
- Split the 216-month road path into Operations Planning (72) and Road Freight
  (144). Separate local Geological Inference from remote Planetary Extraction.
- Keep 32 lifetime Programs for Array research but charge 16 at construction.
  Drop the extra 256-Program research gate. Research the Mandate in parallel
  with a Project; every Nexus still requires one completed Project.
- Add a Dossier-only orbital mission. No new save support or release claim.

### 0.29.0d: 0.8.8d compatibility

- Pilot Science and Offices use native mixed recyclables. The planner does not count variable co-products as fixed output.
- Migrate train graphics and entity sound roles. Retain the original art, costs and IDs.
- Requires game 0.8.8d. The standalone acceptance check is pending; this is not a public release or a migration promise.

### 0.29.0c Verified 0.8.7d Metadata

- Raise the verified game ceiling to 0.8.7d, Build 619, after a user-confirmed
  fresh-world startup and strict log audit with both Recursive Industry and Port
  Planner enabled. No errors or unknown warnings remain.
- Retain the exact tested 0.29.0b DLL and assets. Update only package metadata
  and current guidance; runtime version markers remain unchanged. Do not replay
  the startup check for this metadata-only successor.

### 0.29.0b Build 619 Compatibility

- Target Captain of Industry 0.8.7d, Build 619. Keep the verified manifest
  ceiling at 0.8.7a until the clean fresh-world startup check passes.
- Move the four Fiber port LOD-0 mesh/material pairs onto their prefab roots,
  matching the native asset loader. Preserve geometry, LODs, gameplay, and all
  unrelated bundles. Add root-extraction negative tests and a scoped asset build.
- Preserve the exact published 0.29.0a release and its runtime negative evidence.
  Planner usability polish, balance changes, and save migration are not included.

## [0.29.0a] - 2026-09-28

### Breakthroughs and Opportunity Costs

- Add a read-only in-game reconstruction planner with the full mod Machine
  portfolio, native comparators, exact arithmetic, explicit shared support,
  research/rack choices, and separate cutover cooling and capital.
- Split aluminum from lighter alloy/glass processing, and treatment from chilling.
  Preserve parent capital, Computing, labor, maintenance, and all 231 Direct rows.
- Add a compact 105-Stream Local Deployment Controller and two 30%-power,
  double-duration Economy water-treatment rows on the existing treatment host.
- Add component-and-Package accelerator repair on the Electronics Reclaimer,
  retaining normal manufacture, salvage, recovery, and take-back choices.
- Replace the Co-design tail with two +100-point research-efficiency purchases
  costing 240 and 720 base months, without a Space Research gate.
- Complete three original models/icons and the selected footprint/port updates.
  Final bundles, isolated native UI rendering, and form callbacks pass. Fresh-world
  integrated testing and independent acceptance remain open. Published unchanged
  as an experimental prerelease at the author's request.

## [0.28.0a] - 2026-09-08

- Replace the compulsory Epoch ladder with independent application research.
  Preserve existing IDs and native source technologies; make Rack II/III optional
  for ordinary industry, Civic Knowledge, science, and orbital applications.
- Split mineral/metallurgy, refining/chemistry, food/utilities, heavy/amphibious/
  forestry/planting, and rail technology gates. Separate greenhouse and poultry
  monitoring; Circular Agrifood no longer requires either monitoring branch.
- Move Fiber infrastructure ahead of its separate industrial and civic services.
  Keep both widths together and retain native Direct recipe locks.
- Open the Integration Array at 32 lifetime Programs and replace its Project
  commissioning item with 32 Programs. Preserve its operating recipe and costs.
  Keep the Nexus behind an Expansion Project; make beamed power optional for Frontier.
- Remove terrestrial nuclear research's Space/Calibration gates and its single
  Calibration construction item. Correct Microchip research to 256 Computing.
- Generate native research, ID additions, feature references, and a player table
  from one checked catalog. Add exact unlock ownership and branch-isolation tests.
- Add a bounded offline conversion planner with equal-output comparisons, shared
  support, remaining external inputs, commissioning capital, and cutover Computing.
- Match the game minimum to verified 0.8.7a Build 614 and make builds non-deploying
  by default. Retain all original 0.26 building and 0.27 world artwork unchanged.
- Native data registration and initialization pass with and without Supporter.
  This is not a claim of in-game visual acceptance, migration, or stable publication.

### 0.27.0a Complete World Artwork Candidate

- Complete original Fiber profiles, connected/closed ports, junction, mount,
  vertical connector, and Access/Backbone flow hardware through the native renderer.
- Add six original later cargo models with complete PBR maps and all five LODs,
  and three installed accelerator-rack cabinets with native panel controls.
- Add original models for all eight autonomous vehicles, eight tank/flatbed/dump
  attachments, and seventeen locomotive/tender/nuclear-consist models. Preserve
  native working states, wheel/track/coupler controls, load signs, fill levels,
  headlights, and numbered train signs. Controllers are present only where native
  graphics require them.
- Preserve every gameplay/config value, existing gameplay ID, all 52 building models,
  and all 57 prior bundles. Isolate amphibious graphics in three mod-owned attachment
  IDs without changing eligibility, order, offsets, or empty-load selection.
- Add final-bundle rig/motion checks, composed-load previews, native shader-control
  pixel pairs, real-MaFi graphics policy checks under Unity, and negative-case audits.
- Reconcile the current roadmap. No new optional gameplay, migration promise,
  in-game performance claim, independent result, or public release is implied.

### 0.26.0a Complete Building Artwork Candidate

- Add original models for the remaining 48 buildings, completing all 52 mod-owned
  building prototypes. Give industrial families recognizable equipment and office
  tiers distinct silhouettes; retain the four accepted reconstruction models.
- Add three reducing LODs per new model, root selection colliders, native emission
  materials, product-sign shaders, translucent greenhouse roofing, and native-state
  ventilation animations for poultry and Companion care.
- Fix missing root colliders on the four reconstruction models and the Planetary
  Center's missing native emission material, found in the completed author log.
- Preserve layouts, ports, recipes, operating values, research, Civic behavior,
  biological state, and the legacy icon/product bundles. Correct the Nexus's stale
  description of recurring Packages without changing its recipes.
- Add final-bundle preview rendering, coverage and mutation checks, reproducible
  source assets, and full-model contact sheets. Vehicles, trains, transport art,
  and native Data Center shells remain outside this building-art batch.
- Author feedback accepts the earlier model direction and reports successful Civic
  use. This successor does not claim fresh runtime, persistence, general migration,
  or stable-release evidence from that report.

### 0.25.0a Island Reconstruction Candidate

- Move four terrestrial universal portfolios to Epoch III, keeping native Direct
  recipe locks and deriving equipment/composition prerequisites from native research.
- Keep nuclear operations at Epoch IV with Calibration. Move orbital fabrication
  and Integrated Crew Provisioning to Epoch IV; the latter no longer pulls a
  crewed-station prerequisite into Essential Systems.
- Remove mod-added Space Research requirements from Adaptive and Circular Agrifood.
- Add the optional Civic Knowledge service: a staffed Model Center, separate Data
  stream, and Knowledge Commons giving supplied Unity, not Health or productivity.
- Add four original world models and three civic icons. Preserve legacy bundle
  bytes, all existing process economics and layouts, and the corrected general Hauler.
- Add dependency-aware bundle validation, civic capacity/support models, and
  source checks. This unpublished candidate targets a single integrated author
  test on a new world; it is not a supported migration or stable release.

### 0.24.0a Reconstruction Bridge Candidate

- Bring Industrial Control Networks into Epoch II with ordinary Research Points,
  preserving both Fiber tiers and the three existing early compositions.
- Move Autonomous Capital Fabrication to Epoch II. Remove the additional 8/32
  lifetime-Program research conditions for electronics and capital while retaining
  Robotic Assembly and all construction costs.
- Remove Federated Deployment's Space Research requirement without adding another
  Epoch gate. Bulk assurance and dense Gateway operation retain their exact yields.
- Protect all five universal branches with explicit Epoch V parents so moving
  Industrial Control does not advance the rest of the campaign.
- Add source-bound regression and mutation checks, an exact conversion model,
  and a player reconstruction guide. Recipes, quantities, durations, operating
  envelopes, assets, and the general Hauler repair remain unchanged.
- This is an unpublished new-campaign successor, not a replacement for any
  frozen archive or evidence of runtime, migration, or stable-release readiness.

## [0.23.0b] - 2026-08-27

### Fixed

- Restored the Autonomous Hauler's complete Tier II tank, flatbed, and dump
  attachment set. It no longer declares a countable-only fixed product type, so
  Hydrogen Fuel Stations can select it as an attached distribution vehicle.
- Preserved the 180-capacity Autonomous Dump Hauler and Autonomous Tank Hauler
  as fixed loose/fluid specialists. No pathfinding, capacity, fuel, maintenance,
  worker, policy, or operating-envelope value changed.

### Compatibility

- This is the defect successor to the untested 0.23.0a candidate. Public
  0.22.0c and the 0.23.0a test archive remain unchanged.

## [0.23.0a] - 2026-08-27

### Changed

- Replaced the 19 broad high-power universal facilities with 25 process-scaled
  facilities while preserving 3,392 Computing and 1,024 commissioning Packages.
  Six new stable machine IDs separate fuel smelting, casting and finishing,
  thermal desalination, nuclear reprocessing, nuclear fuel fabrication, and
  robotic component assembly.
- Reduced the universal Direct envelope from 415 MW and 264 workers to 142.5 MW
  and 88 workers. The exact all-owner custom-mode envelope is 328.5 MW before
  the unchanged 14 Rack III support district.
- Replaced minimum-row maintenance inference with explicit physical tiers and
  depot-workload quantities: 203 Maintenance I, 111 Maintenance II, and 168
  Maintenance III per month across the universal portfolio.
- Set all 21 Integrated recipe power values from their simultaneous source-stage
  composition. Precision remains Fiber-free at 200% host power. Reassigned
  electronics, steel, and uranium modes to their coherent split facilities.
- Returned four zero-worker, zero-electricity, maintenance-free steam
  condensation bindings to native Large Cooling Towers.
- Retuned the Control Deployment Gateway, Microchip Complex, Electronics
  Integration, Capital Fabrication, Construction Nexus, and Companion Animal
  Center operating envelopes. The 240 MW Orbital Power Array is unchanged.

### Added

- Added six original compact facility identities to dependency-free
  `uiicons_5287`, taking the bundle from 85 to 91 assets.
- Added exact public regression coverage for facility partitioning, construction
  and Computing conservation, custom-mode ownership, support totals, research
  unlocks, and the unchanged Orbital Array boundary.

### Compatibility

- This is an unpublished new-campaign test candidate. Existing pre-release
  megafacility entities are not a supported migration boundary.
- Public 0.22.0c source, tag, release, and hosted archive remain unchanged.

## [0.22.0c] - 2026-08-22

### Changed

- Raised the exact verified manifest ceiling to Captain of Industry 0.8.7a,
  Build 614, after the reflected API and relevant controlling paths matched
  Build 613.
- Preserved all gameplay, C# source, assets, recipe vectors, and stable IDs from
  0.22.0b. Published as a GitHub prerelease after a clean fresh-world startup
  and strict complete-log audit passed.

## [0.22.0b] - 2026-08-22

### Changed

- Rebuilt the author-reviewed 0.22.0a source after clearing stale incremental
  compiler state. Normalized decompiled IL is identical; gameplay and assets are
  unchanged.
- Bound the public playtest to one clean source commit and reproducible ZIP.
- Classified migration from older placed-machine saves as unsupported and
  degraded-but-loadable after legacy molten-output connections spammed errors.

## [0.22.0a] - 2026-08-22

### Circular Agrifood

- Added four exact, Stream-free authored recipes while preserving the existing
  235 Direct, 21 Integrated, and 10 Precision contracts.
- Added Feed-hydrolysate routes for formulated Eggs, serum-free cultured Meat,
  and mycoprotein Meat Trimmings. They consume Oxygen, water, power, and
  formulation inputs and preserve Carbon Dioxide and Waste Water residuals.
- Added countable Companion Provisions and an attached, staffed Companion Animal
  Center. The optional service consumes 0.02 Provisions and returns 0.004 Waste
  per colonist per month for 0.6 Unity at full satisfaction. It grants no Health
  or worker-productivity bonus.
- Added two original UI identities and expanded dependency-free `uiicons_5287`
  from 83 to 85 assets.
- Kept poultry, composting, organic fertilizer, steam, and burning available as
  progressively lower-value Animal Feed outlets. No gas-fed Feed recipe,
  automatic fallback, synthetic carcass, or direct synthetic Food Pack was added.

### Fixed

- Fixed the 0.21.0b General Manufacturing registration failure by placing its
  final Data input on the proven top edge of the unchanged seven-row shell.
- Fixed the 0.21.0a registration failure in Integrated Electronics III by
  resolving its composition-only Electronics II stage from Assembly V. Recipe
  vectors and the 235 Direct bindings are unchanged. That first correction was
  0.21.0b; 0.21.0c corrected the port layout, and 0.21.0d adds native farm
  upgrades.

### Added

- Added native in-place upgrade links from Greenhouse II to Sensor-Guided
  Greenhouse and from Chicken Farm to Monitored Poultry Farm. Upgrade costs are
  the existing added hardware vectors; entity IDs and biological state remain
  under the native farm entities.
- Added optional Adaptive Agrifood Systems after Autonomous Essential Systems.
  It unlocks Precision Irrigation, a four-worker Sensor-Guided Greenhouse, and a
  four-worker Monitored Poultry Farm.
- Precision Irrigation applies -2% farm water per level for five levels. It does
  not change crop yield, settlement water, rain collection, or groundwater.
- Both farm upgrades use native special-entity families and preserve every
  crop, animal, growth, input, output, maintenance, control, and persistence path.
- Added three custom agrifood identities to dependency-free `uiicons_5287`.

- Added non-storable Industrial Control Stream, Data-only Access Fiber and
  Backbone Fiber, a four-way Fiber Junction, and a Control Deployment Gateway.
- Added Industrial Control Networks after Recursive Epoch V and made it the
  parent of all five universal-industry branches.
- Added optional Federated Deployment with a long-batch Deployment Assurance
  Campus and a 250%-power Backbone deployment row on the existing Gateway.
- Added six original UI identities and expanded dependency-free `uiicons_5287`
  from 74 to 80 assets.
- Added a schema-1 control-network authority, source auditor, negative fixtures,
  topology simulator, and Gateway sensitivity tournament.

### Changed

- Twenty-four cross-stage compositions consume one Industrial Control Stream per
  active second. Twenty-one belong to the universal catalog; raw Electronics II
  and integrated Construction Parts III and Vehicle Parts II remain on their
  earlier specialist facilities. Ten Precision modes remain Fiber-free.
- Removed recurring Package inputs from eighteen ordinary physical-manufacturing
  rows across Electronics III, Microchips, Electronics II, capital fabrication,
  and the Construction Nexus. Packages remain construction capital and recurring
  inputs only where signed deployment, Focus, research, or orbital artifacts are
  actually applied.
- Added Stream-controlled raw Electronics III and Lab Equipment II, III, and IV
  compositions. They cancel their transported lower tiers, preserve exact source
  vectors, run at 200% power, and leave Electronics IV as a practical partially
  integrated endpoint rather than collapsing every advanced domain.
- Backbone deployment converts 2 Packages into 420 Stream/60s, preserving the
  local row's exact 210 Stream-per-Package yield while allowing one Gateway to
  serve seven Backbone consumers.
- Batch Deployment Assurance converts 16 Model Archives, 32 Lab Equipment IV,
  and 32 Electronics III into 128 Packages/720s. It equals four standard
  validators without changing material yield or adding recurring Dossiers.
- Added Directed Diesel, Gas and Hydrogen, Deep Hydrogen, Polymer, and Elastomer
  Integrated refinery slates. All run at 2x crude-feed throughput, consume live
  Stream, cancel transported oil fractions, and retain every final residual.
- Polymer uses 300% recipe power and Elastomer uses 400%; other Integrated rows
  remain at 200%.
- Added Integrated Mechanical Parts from crushed ore through smelting, casting,
  and assembly. It supplies native Maintenance depots without replacing their
  special service behavior.
- Added Integrated Crew Provisioning from Chicken Carcass, Wheat, Medical
  Supplies II, and Plastic. Chicken Farm remains a separate biological boundary.
- Deepened Integrated Electronics IV to produce and cancel Electronics III as
  well as Lens inside the composition.
- Added the registered `Electronics3Assembly` recipe to the Precision Components
  Fab as the 235th Fiber-free Direct binding. The external recipe export names
  the same Assembly V row `Electronics3AssemblyRoboticT2`.
- Corrected facility-wide typed port planning for five logical eight-input
  owners. They retain the seven-row Chemical Plant II shell and place one input
  on an unused right-edge row; recipe vectors and ownership are unchanged.
- Removed redundant 64-Program and 8-Dossier conditions from Federated
  Deployment. Industrial Control Networks is now its sole availability parent;
  the node still costs 480 months of Space Research. Epoch V already requires
  256 lifetime Frontier Programs, so the weaker duplicate gates only blocked
  sandbox and migrated research states.

### Compatibility

- Version 0.20.0a changes eleven facility layouts and twenty-four composition
  recipe inputs. Migration from pre-release saves is not yet supported; start a new
  campaign for this candidate.

## [0.19.0d] - 2026-08-16

### Removed

- Removed the Orbital Power Relay prototype, stable ID, and build-menu entity
  entirely. Orbital power now has one modded building: the 240 MW Array.

### Compatibility

- Pre-release saves containing a placed Orbital Power Relay cannot load this
  version normally. Start a new campaign or remove the Relay before upgrading.

## [0.19.0c] - 2026-08-16

### Changed

- Removed the strictly dominated 30 MW Orbital Power Relay from new-game
  progression. Orbital Breakthrough now unlocks only the 240 MW Array; the Relay
  prototype remains registered solely for old pre-release saves.

### Added

- Public source repository, contributor documentation, and policy-safe packaging.
- Physical accelerator hardware, Dataset and Model Archives, validated control,
  AI Operations, Applied Science, and Recursive Epoch progression.
- Autonomous road, heavy-equipment, and rail variants using native game behavior.
- Planetary coordination, orbital science and power, and two bounded World
  Exchange contracts.
- Nineteen high-power industrial megafacilities with Direct, Integrated, and
  Precision production choices.
- Original product, transported-cargo, building, vehicle, train, and policy art.
- Offline repository validation and deterministic player packaging.

### Known limitations

- No public stable release has been declared yet.
- Enable the mod when creating a new campaign. Adding or removing it from an
  existing save is unsupported.
- Final balance, comprehension, and cross-surface visual judgment remain subject
  to integrated author and independent player testing.
- Custom world-space building models are outside the gameplay-first 1.0 scope.

[0.19.0c]: https://github.com/johnkord/CoI-RecursiveIndustry/releases/tag/v0.19.0c
[0.19.0d]: https://github.com/johnkord/CoI-RecursiveIndustry/releases/tag/v0.19.0d

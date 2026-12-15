Recursive Industry 0.33.0b: Fiber Junctions
===========================================

A Captain of Industry endgame mod about building a physical AI economy, from
accelerator racks and validated models to autonomous industry, planetary
coordination, and frontier-scale megaprojects.

Status
------

Experimental playtest for new campaigns only. Rebuild a district while its customers
stay supplied. The AI Electronics Cell can feed Electronics III back to
Accelerator Works. Hardware training spends Modules; the alternative in
Agentic Hardware and Operations doubles Datasets and Lab Equipment IV instead.
Keep older saves with the version that created them. This update changes the
Fiber Junction's saved prototype ID. It does not migrate placed junctions.

Fiber Junctions
---------------

Research Fiber Infrastructure. Start a branch on a flat straight section of
existing Fiber to split supply, or end a second supply line there to merge.
Follow the flow arrows. Access and Backbone can meet at a four-way junction.
Use a separate network for each Stream. Ordinary pipes cannot connect.

Access carries 200 per 60 Time; Backbone carries 450. Use Backbone from a
Gateway for its full 210 or 420 output. A split shares supply, it does not
copy it. Two 105-rate Local Controllers also need Backbone after the merge
to deliver all 210. A junction does not set priority or guarantee equal flow.

Island Works rebuilds the 55 earlier buildings and redraws 105 icons. Look for
the ring over the Planetary Center, the two settling pools at Water Utility,
and three different AI Operations skylines. The nine Great Works-era sites,
twelve recent icons and three cargo models are retained. Layouts, connections,
production, research and costs are unchanged from 0.32.0b.

Great Works
-----------

Research a destination while the Project Complex runs. Each installation
requires one Expansion Project plus construction goods. None requires another
Great Work. The existing Nexus still makes Construction IV or Vehicle III.

- International Industrial Harbor packs 24 Construction IV, 8 Vehicle III and
  12 Household Goods into 24 Harbor Consignments. Export via a Cargo Depot.
  Settlement 4 returns 6 Iron Scrap at reputation 2 or 4 Copper Scrap at 4 per
  Consignment, before bonuses. Ship capacity and Unity still matter.
- Grand Reclamation Works: 192 Rock plus 192 Compost makes 384 Dirt. Use the
  96 Compost row for 192 Dirt and 96 Gravel. Set real dumping designations.
- Metropolitan Development: 24 Care Parcels, 24 Public Collections, or both
  in 180 Time. One joint line supplies both services for 1,000 people. Plan
  an extra 100 Civic Stream per 60 on top of 200 for a full Commons.
- National Research Campus: 24 trials plus eight validations together. At
  defaults this returns 24 Dossiers and 64 Packages plus mixed Recyclables.
- Orbital Manufacturing Initiative: 64 Lenses and 32 Sapphire Wafers per
  return. Pay for station hardware, Chemical Fuel and 14 MW.
- Public Gardens open earlier through Civic Knowledge Systems. Bring Dirt
  and collect Compost. The later care center and arts hall return Waste and
  Dataset Archives respectively. All three attach to settlements.

The Great Works planner view compares destinations and a repeat Project's
science demand. Check partner refreshes explored reputation, not contract
or shipping status. Use Alternatives to see lost co-products and follow
Find replacement or Find customers to the exact relevant catalog rows.

Industrial Symbiosis
--------------------

- Two integrated ore-based steel lines make enough Slag for one integrated
  concrete line after crushing. Use the 144 Slag Crushed row instead of Gravel.
  The 192 Iron Scrap steel row makes no Slag, so plan a second aggregate source.
- With live control, Alloy and Glass Works can cast 144 finished Titanium Alloy
  from 128 Molten Titanium, 16 Molten Aluminum and 72 Water in 64 Time.
- Industrial Trials opens the optional Industrial Research Foundry. It runs
  twelve trials in two Pilot cycles with 180 staff, 12 MW and 256 Computing.
  Look for the twin vessels and overhead gantry on the Foundry.
- The Nexus now takes 256 Computing. At default durations, 4 MW Surge makes
  96 Construction Parts IV or 120 Vehicle Parts III per 60 Time. Precision
  uses one Dossier per 216 parts over 480 or 384 Time. Recovery stays at
  24 or 30 per 60. Both slower modes use 2 MW.
- Combined project shares co-products of the same recipe and machine by
  default. Add the same Fab row twice for 8 Electronics II and 8 Electronics III
  per 60: one Fab supplies both. Disable sharing for separate lines. Surplus
  still needs a destination. Direct comparisons use the selected port tiers.

Requirements
------------

- Requires Captain of Industry 0.8.8d, Steam build 26535502. Native registration
  and selected-machine simulation checks are distinct from a standalone game test.
  The maximum verified version is not yet declared; a compatibility warning is expected.
- Trains expansion 1.0.0 or newer is required.
- Supporter edition 1.1.0 or newer is optional.
- Enable the mod when creating a new campaign. Adding it to or removing it from
  an existing normal save is unsupported.
- Migration from earlier pre-releases is unsupported. Facility IDs, recipe
  ownership, layouts, and operating values changed; start a new campaign.

Install
-------

1. Exit the game. Move an older RecursiveIndustry folder outside Mods as a backup.
2. Extract the exact player ZIP into %APPDATA%/Captain of Industry/Mods.
3. Confirm the result contains:
   Mods/RecursiveIndustry/manifest.json
   Mods/RecursiveIndustry/RecursiveIndustry.dll
4. Enable Recursive Industry when creating a new campaign. Do not load an old pre-release save.
5. On error, inspect %APPDATA%/Captain of Industry/Logs.

Highlights
----------

- Three accelerator-rack generations for vanilla Data Centers.
- Physical data, models, experiments, validation, and deployment packages.
- Seven Focus policies. Operations Planning opens fleet and maintenance choices
  before road freight. Geological Inference improves local mined yield by 5%
  per level up to 50%; Planetary Extraction affects remote mines only.
- Applied AI Science and physical validation without compulsory Rack III research.
- Independent electronics and lower-capital integration after Systems Integration,
  with no duplicate Program research witnesses. Construction
  still consumes the declared Programs, Packages, and other capital.
- Autonomous freight, heavy equipment, forestry, and locomotives on native game
  behavior.
- Planetary coordination, orbital science and power, and four optional world
  contracts.
- Twenty-seven process-scaled specialist facilities covering the physical economy.
- Independent mineral, metallurgy, refining, chemistry, food, utilities, nuclear,
  and advanced manufacturing research without a blanket Industrial Control gate.
  Terrestrial nuclear processing requires neither Space Research nor Calibration.
  Direct recipe locks remain native; only Integrated operation needs Stream.
- A Civic Model Center supplies a staffed Knowledge Commons over its own Fiber
  service. At full satisfaction the optional service gives 1.2 Unity, no Health
  or productivity. It does not consume Industrial Control Stream.
- 64 distinct building models, including 27 universal facilities.
  Final bundles retain reducing LODs, picking colliders, native emissions,
  recipe signs, and the required native animation hooks.
- Original Fiber hardware, six later cargo products, three installed rack cabinets,
  eight autonomous vehicles, eight load attachments, and seventeen train models.
  Native Data Center shells, shared game infrastructure, standard cargo wagons,
  audio, and generic effects remain intentionally reused.
- Precision Irrigation plus labor-compressed Greenhouse II and Chicken Farm
  families that preserve native weather, fertility, crop schedules, irrigation,
  fertilizer, animal growth, slaughter controls, and co-products.
- Four Stream-free authored agrifood rows convert unavoidable Animal Feed into
  formulated Eggs, cultured Meat, mycoprotein Trimmings, or packaged Companion
  Provisions while retaining Oxygen, water, power, and residual costs.
- An optional staffed Companion Animal Center consumes provisions by population,
  returns Waste, and grants 0.6 Unity at full satisfaction. It grants no Health
  or worker-productivity bonus.
- Data-only Access and Backbone Fiber, a Fiber Junction, and a Control Deployment
  Gateway that supplies live Industrial Control Stream.
- Local Deployment Controller: 105 Stream per Package per 60 Time, 250 kW,
  32 Computing, two workers, and compact capital. Central Gateways retain twice
  its Stream-per-Package yield and stronger large-district density.
- Optional Federated Deployment adds a 420/minute Backbone Gateway row and a
  640-Packages/hour Deployment Assurance Campus without improving material yield.
- Fiber-free local, staged, Direct, Precision, and recovery production. Twenty-eight
  cross-stage compositions on twelve owners consume 60 Industrial Control Stream
  per active minute; Precision pays only through its 200% recipe power cost.
- Integrated Mechanical Parts supplies native Maintenance depots without
  replacing them. Integrated Crew Provisioning starts from Chicken Carcass;
  Chicken Farm remains separate.
- Production-scale Electronics III on the Robotic Components Fab.
- Raw Electronics III and Lab Equipment II through IV compositions, with ordinary
  Electronics, Microchip, capital, and Nexus batches free of recurring Packages.
- Directed refinery slates for Diesel, Fuel Gas and Hydrogen, deep Hydrogen,
  Plastic, and Rubber. They consume Stream, retain pollution and water outputs,
  and avoid Heavy, Medium, Light, and Naphtha output logistics.
- Open Integration adds the Robotic Components Fab row with 16 Electronics III
  and 16 Electronics II. Keep both outlets clear. It needs live control and
  16 Microchips per batch, versus 24 for the 24 Electronics III row.
- The Integration Array opens after 32 lifetime Programs and costs 16 in stock.
  The Project Complex and each Project still cost 64 Programs apiece. Research
  the chosen work during production; each needs one completed Project.
- The mission with 40 Lab Equipment IV and 12 advanced station parts returns
  12 Dossiers alone. The row with 32 Lab Equipment IV and 16 station parts
  also returns a Calibration. Beamed power needs two Calibrations to build.
- The source repository includes an optional offline equal-output conversion
  worksheet. It reads no saves and issues no commands.
- The in-game planner compares actual registered recipes, explicit shared support,
  unlocked racks, typed transport bounds, and steady/cutover capacity. It issues
  no gameplay commands and never infers that shared suppliers can be demolished.
- Start with one host or enter a rate per 60 Time. Alternatives share a target
  for the same product. In Added support, select Model Archives, choose the
  first training row, then a second for the remaining demand. Supplied spare
  is used first. References compares four greenhouse upgrades with a civic service.
- Economy treatment halves throughput at 750 kW; equal output requires twice the
  treatment hosts and Computing. Accelerator repair halves direct replacement
  components but is slower and more power-intensive than new manufacture.
- Co-design has two +100-point research-efficiency purchases at 240 and 720 base
  months, after Physical Validation and without a Space Research gate.

Balance
-------

Integration is not a one-for-one machine upgrade. At default durations, the
staged Electronics II row produces 96 per 60 Time; raw integration produces 48.
Two raw facilities match one full staged facility, while eliminating PCB and
Electronics handoffs only where those suppliers are no longer needed elsewhere.
Shared support can make later conversions much smaller than the first.

The universal portfolio requires 3,392 Computing, 1,024 commissioning Packages,
149.5 MW of Direct process power, and 88 workers. Fourteen Rack III add 21 MW.
Selecting every owner's most expensive custom row raises process power to
341.15 MW. Universal Precision preserves Direct output rate while reducing physical
feedstock by 12.5% and doubling host energy per output.

Access Fiber supports three continuously optimized facilities. Backbone Fiber
supports seven. The complete twelve-owner reference network requires four
local-mode Gateways or two Backbone-mode Gateways. Both consume approximately
205.71 Packages per hour under demand backpressure. Backbone operation uses
5 MW across two Gateways instead of 4 MW across four local Gateways, while
halving Gateway workers and Computing.

The mod preserves conventional machines, material conservation, maintenance,
validation, logistics, and selected human work. It does not place factories,
create free resources, or make external network connections.

Compatibility and support
-------------------------

New campaigns remain the public support baseline. Use a fresh process after
installation. Prior author feedback accepts the model direction and reports
successful Civic Knowledge use; it is not a persistence or stable-release claim.
Three mod-owned amphibious attachment IDs isolate its art from native trucks while
preserving load rules and offsets. This does not establish save-migration support.
The previous startup and interface observations do not verify the revised
planner or progression. Standalone interaction, player feedback and independent
acceptance remain separate from offline arithmetic and registration.

Source and issue tracker:
https://github.com/johnkord/CoI-RecursiveIndustry

The package includes original mod icons and transported-product art. It includes
no game DLLs, executables, or unmodified game assets.

License
-------

Recursive Industry is distributed under COI-Open Version 1.0.

This Mod includes short excerpts or references to Captain of Industry Game Code.
Any such Game Code is © MaFi Games and is used only under the Captain of
Industry Modding Policy.

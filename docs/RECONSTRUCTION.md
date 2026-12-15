# Rebuilding an Industrial District

These examples describe the 0.33.0b playtest at default settings.
For the research path see [Progression](PROGRESSION.md). All quoted rates are
capacity estimates, not measured deliveries to a customer.

## Choose What to Simplify

Electronics and capital fabrication retain staged recipes. Industrial Control
Networks also enables the existing integrated rows. Both machine research and
the composition unlock are needed; construction and recurring control support
are separate commitments.

| Choice | Useful when | What remains |
| --- | --- | --- |
| Staged production | Existing intermediate suppliers also serve other industries. | More handoffs, but no Fiber input on the staged rows. |
| Deep integration | A whole chain can be retired or a new compact district is needed. | Raw-input connections, power, Computing, and live control. |
| Hybrid conversion | Only part of the old district is worth replacing. | Deliberately retained suppliers and a smaller conversion. |

At default durations, the Electronics II row with PCB and Electronics produces
128 every 80 Time, or 96 per 60 Time. The row with Copper, Rubber, Glass, Plastic,
Silicon (Poly), and Stream produces 96 every 120 Time, or 48 per 60 Time. Matching
the first row's full output therefore needs two raw facilities, not one.

Integrated Construction Parts III similarly produces 64 per 80 Time versus the
staged terminal row's 128. Its advantage is removing the lower-part handoffs,
not doubling the terminal machine's output. Native and shared upstream suppliers
must be counted before claiming a smaller total district.

## Keep An Intermediate Customer

Open Integration follows Advanced Manufacturing, Electronics Integration and
Industrial Control Networks. On the Robotic Components Fab compare these rows:

| Per 120 Time, both using 120 Stream | Microchips | Electronics III | Electronics II |
| --- | ---: | ---: | ---: |
| Existing integrated line | 24 | 24 | 0 |
| Open line | 16 | 16 | 16 |

Both use 108 Copper, 12 Glass, 24 Plastic, 24 Silicon (Poly) and 16 Rubber.
The second stops four final assembly operations early. Electronics III stays
on the first outlet; Electronics II leaves below the Fiber input. Both outputs
must clear. Prefer separate plants when the customers run at different rates.

Two open lines can supply the 32 Electronics II a Microchip Complex takes in
120 Time at default settings. Of its 96 Microchips, the Fabs need 32 back.
Seed the loop with chips or Electronics II, keep the other inputs supplied,
and allow for 120 Stream per 60 Time. One Local Controller cannot supply both.

### Two targets, one Fab

In **Combined project**, add the row that makes 16 Electronics III and 16
Electronics II twice, choosing one of each output. With **Share co-products**
enabled, targets of 8 and 8 per 60 Time require one Fab, 128 Computing and 60
Stream. Ask for 8 and 3 instead: it still takes one Fab, with 5 units of the
second product to route elsewhere. Turn sharing off to price independent lines.

Only the same recipe on the same machine type can share a run. Repeated requests
for one product add up. The largest required batch rate determines production.
Other selected suppliers share a run only when explicitly assigned to the same
binding. A co-product is not automatically routed to an unrelated customer.
Alternative scenarios stay independent. A shared run reports total power, not
an arbitrary allocation of energy to each of its products.

## Steel Into Construction

Two integrated ore-based steel lines make 96 Steel and 72 Slag per 60 Time.
Crush the Slag. One integrated concrete row with 144 Slag Crushed instead of
144 Gravel takes all 72 per 60 and returns 96 Concrete Slabs per 60. Both
concrete rows still need Limestone, Sand, Water, Fuel Gas and live control,
and both produce Carbon Dioxide. Switching one steel line to the 192 Iron Scrap
row keeps Steel output but halves the site's Slag. Use stored aggregate, a
separate Gravel line, or a different supply plan. No recipe switches itself.

| Dedicated processes at defaults | 48 Construction Parts IV /60 | 96 Construction Parts IV /60 |
| --- | ---: | ---: |
| Integrated ore steel | 6 | 12 |
| Slag crushing on the Comminution Hub | 1 at 48% | 1 at 96% |
| Integrated slag concrete | 3 | 6 |
| Integrated Construction Parts III | 2 | 4 |
| Construction Nexus, Surge | 1 at 50% | 1 at 100% |
| Industrial Control Stream per 60 | 660 | 1,320 |

The full district needs 22 working controlled installations, not one of each
type. Budget for four Backbone-rate Gateways and four independently supplied
Fiber branches for those consumers (seven per 420 source at most). Three
450-capacity links alone do not increase source output. One full Nexus also
needs 96 Electronics II per 60. These are steady-rate calculations, excluding
power generation, control renewal, upstream mining and external suppliers. The
full district still emits 1,152 Exhaust, 144 low-pressure Steam and 216 Carbon
Dioxide per 60. Provide routes, buffers and independent outlets before retiring
an old supplier.

## The First Deployment

One raw Electronics II facility plus one standard Gateway requires, before racks,
Fiber, and supporting production:

| Construction product | Combined quantity |
| --- | ---: |
| Construction Parts IV | 1600 |
| Electronics IV | 256 |
| Validated Control Packages | 64 |
| Frontier Programs | 8 |
| Validated Research Dossiers | 4 |

At 48 Electronics II per 60 Time, the facility needs 60 Stream per 60 Time.
A standard Gateway converts one Package into 210 Stream every 60 Time, consuming
Packages as demand permits. Continuing supply needs Models, validation inputs,
and Datasets. A reserve of already supplied Computing or Packages is useful;
another district does not automatically require another complete support chain.

| Network | Source capacity | Trunk capacity | Full-rate compositions |
| --- | ---: | ---: | ---: |
| One standard Gateway and Access | 210 | 200 | 3 |
| One standard Gateway and Backbone | 210 | 450 | 3 |
| Two standard Gateways and Backbone | 420 | 450 | 7 |
| One dense Gateway and Backbone | 420 | 450 | 7 |

In 0.33.0b, draw away from a straight, flat Fiber run to split it, or end a
feeder on the run to merge. Both tiers use the same four-way Fiber Junction.
The arrows determine the inputs and outputs. The planner reports per-source
capacity at the selected tiers. An Access link at the single outlet of a
Gateway limits it to 200 even if a Backbone trunk follows. Start with Backbone
to use the full 210 or 420. Keep Civic Knowledge on separate lines.

The 0.29.0a Local Deployment Controller supplies 105 Stream per Package per
60 Time. Its 3-by-3 body, 250 kW, 32 Computing, two workers, and smaller capital
make a first composition easier to commission. It uses twice the Packages per
Stream of a Gateway. Controllers can be pooled; their capacity is not artificially
limited to one consumer. Central supply remains valuable for fewer installations,
staff, and Package demand rather than winning every electricity comparison.

Rates are per 60 simulation Time. A wider link does not increase its source's
output. These are capacity bounds, not guarantees of flow or priority. Both
transport tiers are available with Fiber Infrastructure; Federated Deployment
adds dense supply and bulk assurance, not permission to lay Backbone.

## Make the Conversion Voluntary

Keep the old line supplying the island while staging the new inputs and support,
or convert incrementally if spare land is scarce. Allow for temporary overlapping
power and Computing demand. Recipe changes can require different product
connections, so integration is not an automatic switch or fallback.

Once the new district meets the intended demand, choose what to retain, repurpose,
pause, or dismantle. A shared supplier still serving another factory has not been
made redundant. Spare workers and useful old equipment do not need to be removed
to count the project as a success.

## An Optional Island Renewal Project

Choose a crowded industrial parcel, rebuild its useful production more compactly,
and reuse the land for housing, improved access, another factory, or a landscape
you prefer. A shoreline is one possibility; a plateau or logistics corridor works
just as well. A constrained site can use several small cutovers instead of one
large parallel construction project.

There is no completion counter, demolition reward, or extra pollution-removal
mechanic. The result is the place you have built and the capacity it now supports.
Keeping a historical plant beside its successor is as valid as clearing the site.

## Conversion Worksheet

### In-Game Planner

**Great Works** compares six investments and opens the actual recipes for the
chosen host. Its Dossier budget uses configured rates. Change the Commons
population, trial suppliers, type of Program factory or metropolitan demand.
The inputs describe a hypothetical district, not necessarily your current one.
See [Great Works](GREAT_WORKS.md) for an example and the two Harbor contracts.

**Alternatives** compares complete results with the first matching target.
Read changes in staff, occupied tiles, Computing, peak demand and external
inputs before deciding which supplier to retire. Replacing one 48 Steel per
60 ore line with scrap removes 36 Slag per 60. **Find replacement** lists
producers; **Find customers** lists consumers of an unallocated product.
These are exact product filters. They never promise a connection or change a
recipe. Clear the product filter to restore the full catalog.

One host starts at its transport-limited output, including fractions. Use
**Same output** in the Catalog to find alternatives. Change the first target
for a product to compare all its rows at that rate. **One host** resets the
target to the chosen row. Combined projects keep independent requested quantities
and can share the physical batches that supply them.

For example, at four Modules per 60 Time, two new-production Works and four
repair Reclaimers each need 48 direct staff. The repair row saves half the
replacement components, but needs one Package, four spent boards and a Waste
outlet per 60 Time, and draws 4 MW instead of 1 MW. Four boards in stock fund
one repair batch, not a continuous supply.

In **Added support**, choose Model Archives, a dedicated source and the second
supplier for the remainder. The first rate limit applies once after guaranteed
spare supply, not once per customer. At one Frontier Program per 720 Time,
dedicated validation and terrestrial trials bring Model demand to seven. Cap the
8 Dataset row at `1/4` per 60 and give the rest to the 16 Dataset row. Three
hardware and four adaptation batches plus the Institute consume 96 Datasets,
exactly one Curation Office at defaults. Leave margin for deliveries. These
quotes do not schedule batches or ensure that two competing plants get fed.

**References** includes a voluntary project: four Greenhouse II upgrades free
64 workers. A Civic Model Center and a Commons take 52 before upstream support.
The quote for 1,000 people adds a production target of 200 Civic Stream per 60,
not the Commons or farm construction. Civic and industrial Fiber carry different
products. No service, building or upgrade is ordered by the planner.

### Before Disconnecting The Old Line

Three active compositions demand 180 Stream per 60, within both a standard
Gateway (210) and Access (200). A fourth needs 240. Widening the cable alone
cannot increase the source, and adding a source alone cannot widen the cable.
The per-link and per-source figures are bounds, not a route calculation.

If both Electronics III and Lab Equipment IV rely on controlled production,
running out of Packages may prevent making the next Package. The planner shows
loops in the **selected suppliers**, not an outage diagnosis. Keep an independent
supplier, a Package reserve or inputs for a separate validation batch: one Model,
two Lab Equipment IV and two Electronics III make eight Packages at defaults.
An external supplier is an assumption, not evidence of available stock.

The native Reconstruction Planner has one global entry and an **Inspect current**
action. It reads exact registered recipes, configured values, research state,
and a simulation-synchronized selected-building snapshot. The searchable catalog
covers mod Machine bindings and declared native comparators, with 50
rows per page and up to eight selections. Farms, Offices, services, and generators
are reference-only entries rather than invented Machine recipes.

**Alternatives** are mutually exclusive choices against the same headroom.
**Combined project** purchases shared support once across the selected consumers.
Each selection specifies one output and a rate per 60 simulation Time.
Only explicitly requested outputs are allocated. Surplus still needs a sink.
Different selected recipes require dedicated hosts, even on the same building type.

The Process view separates requested output, transport capacity bounds, peak power,
ideal utilization-based power, and process energy per output. Added support uses
explicitly selected suppliers, unlocked racks, Data Center slots, and typed transport
tiers. Spare supply defaults to zero and means guaranteed supplied capacity, not
momentary idle output. Cycles, missing research, unavailable transports, invalid
numbers, and work limits produce explicit incomplete states, not cheaper totals.

Conversion keeps existing commitments during cutover. Only explicitly declared
retirement reduces steady demand. Construction stock and spare production give
a parallel supply lower bound, excluding delivery, construction, startup, and
temporary storage. External suppliers remain outside known costs; no exact total
island area, retirement recommendation, or payback is implied.

The window sends no gameplay commands and saves no comparison state. Its worker
uses detached exact values with a 25 ms budget and bounded graph expansion.
Save/world changes, edits, close, and disposal invalidate pending generations.
Variable mixed Recyclables remain a physical outlet but have no fixed quote.
The revised window still needs standalone interaction and readability feedback.

### Offline Worksheet

The optional offline planner compares staged and integrated Electronics II,
Construction Parts III, or Vehicle Parts II at the same requested output. It
requires Python 3.12 and this source checkout, not the game or a save export.

```console
python tools/plan_reconstruction.py data/reconstruction-scenario.example.json
python tools/plan_reconstruction.py data/reconstruction-scenario.example.json --json
```

The [example scenario](../data/reconstruction-scenario.example.json) and
[generated worksheet](CONVERSION_WORKSHEET.md) show the supported fields.
`output_per_60` and spare supply rates accept exact fractions such as `1/7`.
Computing fields are integers. `overlap_computing` means additional temporary
load beyond the entered ongoing demand and new facilities; do not count the same
old equipment twice. Optional `construction_stock` and
`spare_construction_rates_per_60` use product keys and produce only a parallel
supply lower bound, not a construction schedule.

This worksheet assumes curation-intensive Model adaptation and Rack III are
available. Its totals include added process/control support, with remaining
external supply listed separately. It does not rank whole-island labor or power,
decide that a shared supplier is redundant, or issue game commands.

## Contributor Comparison

Run `python tools/model_reconstruction_bridge.py` for a deterministic,
source-derived report. It reads configured recipe defaults, counts dedicated
assignments, closes control's Package/Model/Dataset demand, and distinguishes
installed headroom from new racks and temporary cutover capacity.

The report exposes external material inputs and excludes their factories,
maintenance depots, generation, Data Center shells, rack construction, and layout
geometry. It is not a whole-island cost or payback forecast. Its preparation
example is only a lower bound using explicitly supplied spare rates; research,
construction, transport, and startup are additional obligations.

## Selective Breakthroughs (0.29.0a Source)

Aluminum Works keeps the high-power aluminum cell. Alloy and Glass Works handles
the lighter metallurgy portfolio without paying that cell's power class. Water
Reclamation and Process Water Chiller likewise have separate installations.
The splits conserve parent capital, Computing, staffing, and maintenance.

Efficient Water Processing unlocks two Economy treatment rows: native quantities
at 4x, twice the source duration, and 750 kW on the existing treatment host.
Equal output needs twice the buildings and Computing of Direct treatment. It can
win electricity when rack headroom exists and lose at a rack-rounding boundary.
Integrated water recovery stays at 4.5 MW; Precision is 5 MW.

Validated Deployment unlocks repair on the existing Electronics Reclaimer:
4 Spent Accelerators + 2 Microchips + 2 Electronics III + 2 Titanium Alloy +
1 Package produce 4 Accelerator Modules + 2 Waste in 240 Time at 1 MW.
Repair saves replacement components but is slower and uses four times the process
energy per Module of new manufacture. Reusing intact racks, recovering electronics,
and take-back remain alternatives. The Package pays for tested redeployment; it
does not restore recurring Packages to ordinary manufacturing.

## Sources

- [Electronics recipes](../mods/RecursiveIndustry/src/AutonomousElectronicsIntegrationData.cs).
- [Capital recipes](../mods/RecursiveIndustry/src/AutonomousCapitalFabricationData.cs).
- [Gateway](../mods/RecursiveIndustry/src/IndustrialControlGatewayData.cs).
- [Source-derived comparison](../tools/model_reconstruction_bridge.py).
- [Scenario planner](../tools/plan_reconstruction.py).
- [Exact native planner](../mods/RecursiveIndustry/src/Planner/PlannerCalculator.cs)
	and [Fraction oracle](../tools/planner_oracle.py).
- [Progression](PROGRESSION.md) and [control authority](../data/industrial-control-network.json).
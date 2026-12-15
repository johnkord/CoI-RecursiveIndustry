# Compatibility

Version 0.29.0a is the published experimental playtest. **0.33.0a is an unpublished
new-campaign candidate for 0.8.8d (Steam build 26535502).** It inherits the mixed
recyclables, Office, train graphics and sound changes of 0.29.0d. It changes the
research tree, Focus ownership, Fab and Alloy layouts, Nexus and planner. It adds
the Great Works, new service and trade cargo, and a distinct Foundry. Standalone interaction,
strict game-log review and independent acceptance remain separate. No maximum
verified game version is declared ahead of that standalone check.

The 0.32.0a sandbox failed to load the new icon bundle and Foundry prefab.
The 0.32.0b session on Build 633 registered all 127 bundles without either
error and received positive visual feedback. This does not establish rendering
of every asset. The 0.33.0a redesign retains the newer additions but replaces
the earlier models and icons. Its own standalone visual review remains open.

The historical 0.29.0c
metadata-only successor retains the exact startup-tested 0.29.0b DLL and artwork,
including the four corrected Fiber port prefab roots. Gameplay and planner behavior
are unchanged. No old archive, hosted release, or save is rewritten by this work.

The previous 0.8.7d game (Build 619, Steam build 25332973) passed scoped API, native value,
compilation, registration, and planner arithmetic checks. Final assets and isolated
native UI rendering also pass. A 0.29.0a world loaded on this game and produced a
planner quote, but its log contained six Fiber root mesh/material errors. That is
negative evidence, not a clean compatibility pass. The corrected four assets pass
root extraction and LOD checks. The completed 0.29.0b fresh-world session with Port
Planner enabled passes the strict log audit with zero errors and two known vanilla
warnings. Version 0.29.0c therefore declares 0.8.7d as the verified ceiling without
rebuilding. Selected-building planner interaction and independent acceptance remain open.

## Supported environment

| Component | Support |
| --- | --- |
| Verified game ceiling (0.33.0a) | Not yet declared |
| Last standalone artwork observation | 0.32.0b on 0.8.8d, Build 633 |
| Manifest minimum (0.33.0a) | 0.8.8d |
| Trains expansion | Required, 1.0.0 or newer |
| Supporter edition | Optional, 1.1.0 or newer |
| Runtime platform | Windows game build |
| Build target | .NET Framework 4.8, C# 10 |

The maximum verified game version is intentionally bounded. A later game version
may load the mod, but it is unsupported until its API and behavior are reviewed.
Build 614 has the same reflected ids, commands, selected public API, and relevant
controlling paths as Build 613. The 0.22.0b DLL and ZIP also reproduce
byte-for-byte against Build 614, and the author continued a long gameplay review
across the update. Version 0.22.0c raises the exact manifest ceiling to 0.8.7a
without changing gameplay. That hosted release's evidence remains separate from
the 0.29.0a playtest and 0.29.0c compatibility successor. Supporter/no-Supporter
registration results must be bound to each candidate separately.

## Saves

Start 0.33.0a in a new campaign. Do not load earlier playtest saves into it.
The planner's session comparisons are not serialized into the game save.

Enable Recursive Industry when creating a new campaign. Adding it to or removing
it from an existing normal save is unsupported. Stable prototype IDs are treated
as save contracts and should not be renamed casually.

Version 0.28.0a retains existing building, product, research, and vehicle IDs but
changes research ownership and adds application branches. It is new-campaign-only.
Version 0.27.0a introduced three mod-owned amphibious attachment IDs to isolate original
art from native trucks. Eligibility, order, cargo offsets, fill controls, and the
empty-load choice are retained, but existing-save migration is not thereby proven.
Do not overwrite an original save to test a pre-release upgrade.

Version 0.19.0d intentionally removes the pre-release
`RecursiveIndustry_OrbitalPowerRelay` prototype. A pre-release save containing a
placed Relay cannot load normally with 0.19.0d. Remove the Relay while running
0.19.0c before upgrading, or start a new campaign. No stable release save contract
is affected because both versions precede 1.0.

Captain of Industry recovery saves may recover part of a factory after missing or
incompatible mods, but recovery is lossy and is not a substitute for supported mod
migration.

Version 0.20.0a adds Data input capacity to eleven existing facilities and a Stream
input to twenty-four cross-stage composition recipes. Precision, local, staged,
and recovery rows remain Fiber-free.
Until a copy of an affected 0.19.0d save
is tested and classified, migration into 0.20.0a is unsupported. Start a new
campaign for the candidate. Do not add shadow machines solely to preserve a
pre-release save.

Version 0.21.0a failed registration before world creation because Integrated
Electronics III referenced its composition-only Electronics II stage through the
Direct-only source map. Version 0.21.0b resolved that stage, then exposed a second
registration failure: General Manufacturing required fifteen directional ports
on a fourteen-edge shell. Version 0.21.0c keeps the seven-row shell and places the
one remaining Data input on its proven top edge. Neither correction changes recipe
vectors or the 235 Direct bindings.

Version 0.21.0c adds two new stable farm prototype IDs and one Focus/research
branch without replacing or mutating vanilla farms. Existing 0.20.0a worlds are
not a supported migration baseline because 0.20.0a runtime testing remained open.
Start a new campaign for the Adaptive Agrifood candidate. The special farm
families still require fresh registration and save/reload evidence.

Version 0.21.0d links Greenhouse II and Chicken Farm to those stable targets as
native next tiers. Existing placed source entities are not replaced during load;
the link only exposes an unlocked in-place upgrade. Completing an upgrade keeps
the entity ID and same-family saved state. Another mod that already assigns a
next tier to either source is an explicit incompatibility and registration fails
instead of silently overwriting that link.

Version 0.22.0a adds one countable product, one settlement need, one attached
settlement module, four recipe IDs, and one research node. It does not alter
existing product kinds, farm save fields, Direct recipe identities, Fiber, or
custom serialization. Because no 0.21.x build is a supported migration baseline,
start a new campaign for the Circular Agrifood candidate. Runtime registration
and fresh-process service persistence remain open until the integrated session.

Version 0.22.0b changes no gameplay. It is the clean source-reproducible build
of the author-reviewed 0.22.0a implementation. Normalized decompiled IL is
identical. The same new-campaign-only compatibility boundary applies.

Version 0.22.0c is a compatibility-metadata successor. It changes the manifest
version and exact verified game ceiling only; all gameplay, assets, recipe
vectors, and stable IDs remain those of 0.22.0b.

## Mod interactions

Recursive Industry adds content and uses standard entity families. It does not
patch global methods. Conflicts remain possible when another mod:

- uses the same prototype IDs;
- occupies the same research-tree coordinates;
- mutates the same vanilla prototypes or global properties; or
- changes assumptions of the required Trains expansion.

Report the complete mod list and game log with compatibility issues.

## Network and filesystem behavior

The mod makes no network connections. Runtime behavior does not intentionally
access arbitrary files. The build deploys normal player files to Captain of
Industry's `%APPDATA%` Mods directory only when deployment is explicitly enabled.

## Sources

- [Release support policy](../data/release-policy.json).
- [Mod manifest](../mods/RecursiveIndustry/manifest.json).
- [Research catalog](../data/research-tree.json).

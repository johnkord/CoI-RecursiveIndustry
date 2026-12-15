# Complete Building Artwork

**0.33.0a: Island Works** replaces the 55 earlier buildings and 105 earlier
symbols. The [nine landmarks, twelve icons and three cargo models](../art/RecursiveIndustry/Abundance/gallery.png)
from 0.32.0b stay intact. The published 0.29.0a download predates both art passes.

- [55 decoded models with their matching icons](../art/RecursiveIndustry/Buildings/gallery.png)
- [105 symbols at 24, 32 and 48 px on light and dark backgrounds](../art/RecursiveIndustry/UiIcons/proofs/all-ui-icons-size-proof.png)
- [Grayscale comparison](../art/RecursiveIndustry/UiIcons/proofs/all-ui-icons-grayscale-proof.png)

These are software proofs, not game captures. The model sheet uses the nearest
detail level, flat previews of recipe panels, stationary fan blades and no
native crops. Shaders, shadows, native recipe textures and motion need the game.

## Coverage

| Building group | Models |
| --- | ---: |
| Universal process facilities | 27 |
| Other production, research, control, and Civic machines | 19 |
| AI Operations offices and Planetary Center | 4 |
| Native-family farms | 2 |
| Settlement services | 2 |
| Orbital Power Array | 1 |
| Foundry, five new Great Works and three civic sites | 9 |

The 51 standard models have three detail levels each. The four Reconstruction
landmarks retain their individual material slots. The 55 prefab bundles update
only their picking bounds and, where present, LOD bounds. The four shared
bundles keep their cabinet names, object IDs, materials, animation controllers,
signs, vent meshes, greenhouse glazing and texture addresses. New full-rectangle
sprites replace tight outlines cut for the old artwork. No game assets are inputs.

The 0.32.0a Unity player rejected the icon bundle and could not resolve the
signed Foundry. The 0.32.0b writer restores the original template type records,
signed ID order, 16-byte object alignment and streamed textures. A no-change
round trip must reproduce each source serialized file byte for byte. The new
instance-specific cargo has five readable meshes per product and its own
albedo plus shared normals and smooth-metal. See [the cargo generator](../tools/abundance_cargo.py).

Process equipment distinguishes furnaces, casting, electrolysis, distillation,
fermentation, water treatment, cleanrooms, fabrication, and research. Office
tiers increase in height and mass. Greenhouse roofing stays translucent so the
native crop renderer can remain visible.

Vehicles, trains, Fiber, transport pieces and rack products have new UI symbols
but unchanged 3D assets. Vanilla Data Center shells are not mod-owned buildings.

## Runtime Contracts

Farm graphics retain native origins, crop positions,
sprinkler declarations, and biological behavior. Poultry and Companion ventilation
use the native looping animation state; the mod adds no simulation controller.

The four earlier models gain root picking colliders and compatible native
emission materials. The completed author's log exposed those integration defects
despite positive visual and Civic feedback. That feedback is inherited only for
what was reported, not treated as a clean-log, persistence, or stable-release pass.

The selected 51 generated models require three strictly reducing LODs and at most three renderers per
visible level. Each has a root collider and native emission hook. Machines that
already had a recipe sign retain its renderer and product-texture shader inputs.
Geometry bounds, final bundle contents, shader properties, and native animation
motion are checked offline. Triangle budgets are not an in-game FPS claim.

## Build And Inspect

Use Python 3.12 with the [pinned authoring packages](../art/RecursiveIndustry/Abundance/requirements.txt)
in a separate environment. Regular validation and gameplay do not require them.
From the public checkout these commands verify without writing or deploying:

```powershell
python tools/build_island_art.py
python tools/build_abundance_assets.py
python tools/generate_building_model_paths.py
python tools/audit_building_models.py
python tools/validate_public_repo.py
```

For a new art candidate, edit [architecture](../tools/island_architecture.py),
[factory equipment](../tools/island_industry.py) or [symbols](../tools/island_icons.py).
Run `python tools/build_island_art.py --write`, inspect both sheets and the gallery,
then run the checks above. This uses the tracked mod-owned cabinets as templates
and regenerates the changed buffers, bounds, images, previews and manifest hashes.
Recover damaged templates from the matching source archive. The historical Unity
and PowerShell builders, old contact sheets and Unity import manifests describe
the earlier scaffolds only. Running them over current output would restore the
old designs. Never replace a frozen archive.

Ordinary in-game visual feedback remains the author boundary. There is no new
Civic mechanic to replay and no requirement to repeat every production chain.
This candidate is not a new public migration or stable-release claim.

## Sources

- [Exact building catalog](../data/building-models.json).
- [Original generator and asset receipt](../art/RecursiveIndustry/Buildings/README.md).
- [Coverage and negative-case guard](../tools/audit_building_models.py).
- [Native farm clone declarations](../mods/RecursiveIndustry/src/AdaptiveAgrifoodData.cs).
- [Civic service declarations](../mods/RecursiveIndustry/src/CivicKnowledgeData.cs).
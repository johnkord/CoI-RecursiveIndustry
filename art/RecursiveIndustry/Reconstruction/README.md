# Reconstruction Assets

Island Works replaces the original four models and three icons in this family.
The family contains an electronics integration hall, Civic Model Center, Knowledge
Commons, and Planetary Coordination Center. Their declared bounds preserve the
corresponding gameplay footprints; no ports or collision layouts were enlarged.

The [editor generator](Editor/ReconstructionAssets.cs) created the original
scaffolds and materials. [IndustrialSurface.shader](IndustrialSurface.shader)
is the original surface shader. `UnitySource/` preserves generated source assets
and import GUIDs for repeatable editor builds. No extracted game meshes, materials,
textures, shaders, or DLLs are included.

For the active generator and proof sheets see [Building Artwork](../../../docs/BUILDING_ART.md).
Keep the four prefab bundles and shared reconstruction dependency. The previous
editor script emits the retired designs.

Previews are rendered offline and checked for nonblank pixels. They establish
asset appearance, mesh presence, and declared bounds, not in-game placement,
lighting, construction previews, or performance. Those observations belong to
the integrated candidate test.

## Sources

- Original generator and shader above.
- [Generated asset manifest](asset-manifest.json).
- Unity 6000.0.66f1 editor APIs and MaFi's standard asset-bundle builder.
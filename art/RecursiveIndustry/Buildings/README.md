# Original Building Family

Island Works supplies 51 three-level models here. The other four earlier
landmarks are in [Reconstruction](../Reconstruction/README.md).
No game meshes, textures, prefabs, or game DLLs are redistributed here.

The [catalog](../../../data/building-models.json) owns exact assignments and
envelopes. [Island Works](../../../tools/build_island_art.py) compiles the
current geometry. [AllBuildingAssets](Editor/AllBuildingAssets.cs) and
`UnitySource` preserve the earlier template and native hooks only.

[asset-manifest.json](asset-manifest.json) binds geometry signatures, render and
triangle counts, retained animation evidence, final previews and 52 bundles.
The [current gallery](gallery.png) replaces the historical contact sheets.

Build instructions and review sheets are in [Building Artwork](../../../docs/BUILDING_ART.md).

## Sources

- Original authored geometry and shaders in this directory.
- [Native graphics declarations](../../../mods/RecursiveIndustry/src/AdaptiveAgrifoodData.cs).
- [Verified inventory guard](../../../tools/audit_building_models.py).
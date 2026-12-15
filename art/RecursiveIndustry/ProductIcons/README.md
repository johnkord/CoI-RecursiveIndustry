# Foundation product icons

This directory contains the eight Island Works Foundation icons. Use the
[current symbol generator](../../../tools/island_icons.py) and
[art build instructions](../../../docs/BUILDING_ART.md). The Unity manifests
record the original templates, not the regenerated pixel data.

- `masters/`: high-resolution source images.
- `exports/`: reviewed 512x512 RGBA images imported into Unity.
- `asset-manifest.json`: file hashes, runtime paths, and bundle identity.

The active set uses flat symbols designed to remain legible at 24 and 32 pixels.
The runtime bundle is `producticons_84e1` and contains no dependencies.

| Product | Export |
| --- | --- |
| Accelerator Module | `accelerator_module.png` |
| Accelerator Rack I | `accelerator_rack_i.png` |
| Frontier Rack II | `frontier_rack_ii.png` |
| Recursive Rack III | `recursive_rack_iii.png` |
| Dataset Archive | `dataset_archive.png` |
| Model Archive | `model_archive.png` |
| Validated Control Package | `validated_control_package.png` |
| Spent Accelerator | `spent_accelerator.png` |

These files are covered by the repository's COI-Open license and may only be used
within the Captain of Industry ecosystem under that license and the official
Modding Policy.

# Building and Packaging

## Prerequisites

- Windows.
- A lawfully installed Captain of Industry 0.8.7a Build 614.
- The Trains expansion installed.
- A .NET SDK capable of targeting .NET Framework 4.8.
- Python 3.12 or newer for repository tools.

Set `COI_ROOT` to the game directory:

```powershell
$env:COI_ROOT = "C:\Program Files (x86)\Steam\steamapps\common\Captain of Industry"
```

The project resolves assemblies from:

```text
%COI_ROOT%/Captain of Industry_Data/Managed
%COI_ROOT%/DLCs/Mafi.TrainsDlc
```

Never copy those assemblies into this repository.

## Offline validation

```powershell
python tools/audit_recursive_industry_control_network.py
python tools/validate_public_repo.py
python tools/generate_recursive_industry_universal_source.py
python tools/generate_research_tree.py
python -m unittest discover -s tests -p "test_*.py"
```

This check requires no game installation and runs in public CI.

For changes to the earlier buildings and icons, use the optional authoring
environment in [Building Artwork](BUILDING_ART.md). The historical PowerShell
icon generators do not produce the current symbols.

```powershell
python tools/build_island_art.py --write
python tools/build_island_art.py
python tools/build_abundance_assets.py
python tools/validate_public_repo.py
```

## Compile

```powershell
dotnet build mods/RecursiveIndustry/RecursiveIndustry.csproj -c Release -t:Rebuild
```

Builds do not deploy by default. For developer-only direct deployment to
`%APPDATA%/Captain of Industry/Mods/RecursiveIndustry`, explicitly opt in:

```powershell
dotnet build mods/RecursiveIndustry/RecursiveIndustry.csproj -c Release `
  /p:DeployToModsFolder=true
```

All game references use `Private=false` so proprietary assemblies are not copied
to the output. The project maps its checkout directory to a stable virtual
compiler path, preventing absolute clone locations from changing deterministic
DLL and PDB identities.

## Package

The packager runs the public source/artifact validator and refuses to create an
archive while selected bundles or their exact receipts are incomplete. Do not
bypass that gate by copying a development DLL over the published installation.
The 0.29.0a author-test archive must also match its supplied source snapshot and
two-location deterministic build/package receipt.

```powershell
python tools/package_mod.py mods/RecursiveIndustry
python tools/audit_release_zip.py
```

The deterministic package is written under `dist/` and contains one
`RecursiveIndustry/` root. Release packages contain:

- `manifest.json`;
- `config.json`;
- `readme.txt`;
- `changelog.txt`;
- `RecursiveIndustry.dll`; and
- the complete verified bundle inventory and its generated manifest, including
  dependency-before-root declarations. Published 0.28.0a has 113 bundles and
  119 player files; derive successor counts from its completed bundle manifest.

PDB files are excluded unless packaging explicitly requests symbols. Game and
engine DLL names are rejected.

## Clean-install check

Before publishing, extract the candidate ZIP into an empty temporary Mods folder
and confirm there is exactly one `RecursiveIndustry/` directory. Test the exact
archive on a fresh world, exit normally, and inspect the complete game log.

A source, manifest, readme, DLL, config, or bundle change produces a new archive
identity and requires a new version. Never overwrite an archive already used for
testing or distribution. The packager leaves an identical existing ZIP untouched
and refuses to replace it with different bytes. Conflicting root/build DLLs are
also rejected; build from a clean source checkout before packaging.

## Reconstruction Assets and Policies

Original reconstruction models, shader, icons, and import metadata are under
`art/RecursiveIndustry/Reconstruction`. With the external Unity project configured:

```powershell
./tools/build_reconstruction_assets.ps1
dotnet build tests/Reconstruction.Policy/Reconstruction.Policy.csproj -c Release
./tests/Reconstruction.Policy/bin/Release/Reconstruction.Policy.exe
python tools/model_civic_knowledge.py --population 1000
```

The policy fixtures link the production prerequisite algorithm, exact planner, and
snapshot coordinator to small native-data/event stand-ins. They do not run the game.
The asset builder creates original geometry,
renders nonblank previews, and verifies final prefab dependencies. In-game
rendering remains separate from these offline fixtures. Earlier Civic use was
reported successful; do not replay that mechanic solely for a research/art change.
The release research graph also has a private actual-MaFi registration probe
covering both Supporter configurations without loading a world or save.

## Sources

- [Public validation tool](../tools/validate_public_repo.py).
- [Asset build tool](../tools/build_reconstruction_assets.ps1).
- [Build project](../mods/RecursiveIndustry/RecursiveIndustry.csproj).

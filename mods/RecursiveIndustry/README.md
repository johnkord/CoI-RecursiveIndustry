# Recursive Industry mod source

This directory is the build and packaging root for Recursive Industry.

**0.33.0b: Fiber Junctions** is an experimental playtest for new campaigns.
The corrected Fiber Junction ID is not a migration path for previous saves.

## Requirements

- Captain of Industry 0.8.8d Build 633.
- Trains expansion 1.0.0 or newer.
- Optional Supporter edition 1.1.0 or newer.
- Windows, .NET SDK capable of targeting .NET Framework 4.8, and `COI_ROOT` set
  to the installed game directory.

## Build

From the repository root:

```powershell
dotnet build mods/RecursiveIndustry/RecursiveIndustry.csproj -c Release
```

The project references game and DLC assemblies through `COI_ROOT` with
`Private=false`; they are never copied into the player package.

Builds do not deploy to the Mods folder by default. Install only the audited package.

Package the mod with:

```powershell
python tools/package_mod.py mods/RecursiveIndustry
```

See the repository [README](../../README.md) and [building guide](../../docs/BUILDING.md)
for the complete public workflow.

# msdial

`msdial` packages the official [MS-DIAL](https://github.com/systemsomicslab/MsdialWorkbench)
Linux console release for TAFFISH.

Package identity:

- name: `msdial`
- command: `taf-msdial`
- kind: `tool`
- version: `5.5.260323-r1`
- container: `ghcr.io/taffish/msdial:5.5.260323-r1`
- native platform: `linux/amd64`
- TAFFISH app license: Apache-2.0
- upstream assembly license: CC-BY-4.0
- upstream source license: LGPL-3.0

## What This App Packages

The image uses the checksum-pinned official
`MSDIAL.console.v5.5.260323-linux-net8.zip` asset. It contains the self-contained
.NET 8 `MSDIALCUI` executable and its upstream managed/native runtime payload.
No host .NET installation is needed.

The thin TAFFISH entry point runs `MSDIALCUI` by default. The lowercase
`msdial` command is an image-level alias for the same upstream executable, and
automatic command mode remains available.

## Scope

The packaged CUI dispatches these upstream analysis modes:

- `gcms`: GC-MS processing;
- `lcms`: LC-MS processing;
- `lcimms`: LC-ion-mobility-MS processing;
- `dims`: direct-infusion MS processing;
- `imms`: ion-mobility-MS processing;
- `msn`: MSP molecular-spectrum networking, including file-to-file mapping.

The normal processing modes accept an input location, output location, and an
MS-DIAL method file. Optional flags can save an `.mdproject`, restrict a target
m/z, choose molecular-network ion mode, overwrite pair files, or emit all
network edges. The exact meaningful parameters depend on the selected mode and
method file.

This app does not bundle spectral libraries, lipid libraries, retention-index
libraries, reference databases, production method files, or user datasets.
Those scientific resources must be supplied explicitly.

The upstream workbench repository also contains the sibling MS-FINDER and
MRMPROBS products. They are not commands or modules of the official MS-DIAL
Linux console asset and are not included in this `msdial` app.

## Container Contents

- `MSDIALCUI`: the official Linux console executable;
- `msdial`: lowercase alias to `MSDIALCUI`;
- `msdial-smoke`: package validation helper with independent `identity`,
  `core`, and `errors` checks;
- self-contained .NET 8 runtime and the upstream MS-DIAL assemblies;
- Debian ICU, OpenSSL, zlib, C++ runtime, and CA certificates;
- pinned upstream README, LGPL text, third-party notices, and provenance.

The image removes only payloads that cannot contribute to normal Linux CUI
execution: Windows `libinchi.dll`, generated NCDK XML API documentation, the
.NET crash-dump and trace helpers, and debugger-interface libraries. The
managed analysis assemblies and runtime data are retained.

## Installation

```sh
taf install msdial
```

The installed command is `taf-msdial`.

## Usage

Display the upstream CUI banner and usage summary:

```sh
taf-msdial
taf-msdial -- --help
```

MS-DIAL CUI does not implement a conventional `--version` option. Running it
without a complete analysis argument set prints the versioned usage banner.
`taf-msdial --version` reports the TAFFISH package identity.

A typical analysis has three preparation steps:

1. put supported raw/input files in a host-visible input directory;
2. prepare an upstream-compatible colon-delimited MS-DIAL method file and any
   libraries it references;
3. create or choose a host-visible output directory.

Then select the analysis mode after the explicit upstream executable. For
example:

```sh
mkdir -p results
taf-msdial MSDIALCUI lcms -i data -o results -m method.txt
```

Add `-p` when an `.mdproject` is required for later use in the Windows GUI:

```sh
taf-msdial MSDIALCUI lcms -i data -o results -m method.txt -p
```

Run molecular networking on an MSP file:

```sh
taf-msdial MSDIALCUI msn \
  -i spectra.msp \
  -o network.edge \
  -m msn-method.txt \
  -ionmode Positive
```

For `msn`, `-i` may also be a directory of MSP files. Directory mode writes
pair files below `-o`; add `-overwrite true` to replace existing pair files or
`-a` to request the all-edge export path. File mode treats `-o` as the output
edge file. Add `-t target.msp` for input-to-target mapping.

## Command Mode

The default command is `MSDIALCUI`, but automatic command mode treats the first
non-option word as an executable name. Since `lcms`, `gcms`, and the other
analysis modes are arguments to `MSDIALCUI`, not standalone executables, always
name the packaged executable before a mode:

```sh
taf-msdial MSDIALCUI lcms -i data -o results -m method.txt
taf-msdial msdial msn -i spectra.msp -o network.edge -m msn-method.txt
```

Do not use `taf-msdial lcms ...` or `taf-msdial -- lcms ...`; those forms may
ask automatic command mode to execute a nonexistent `lcms` program. Use
`taf-msdial -- --help` only to pass an option-leading argument to the default
executable. Current upstream help text is incomplete: its banner names only a
subset of the implemented modes, and its invalid-mode message contains stale
mode names. The six modes listed in this README come from the selected release's
actual dispatcher.

Current TAFFISH automatic command mode reconstructs the container command as a
shell command line. Prefer paths without whitespace. When a path contains
spaces, pass literal inner single quotes so the boundary survives reconstruction:

```sh
taf-msdial MSDIALCUI msn \
  -i "'input file.msp'" \
  -o "'network output.edge'" \
  -m "'network method.txt'" \
  -ionmode Positive
```

Ordinary shell quoting without those embedded quote characters is insufficient
in the current command-mode implementation. The generated-wrapper regression
covers the literal-quote form.

## Inputs

| Input | Meaning | Notes |
| --- | --- | --- |
| `-i PATH` | input directory or, for `msn`, MSP file/directory | keep it below a path visible to the backend |
| `-m FILE` | MS-DIAL processing method | colon-delimited settings; referenced libraries must also be visible |
| `-t FILE` | target MSP for `msn` mapping | optional and only meaningful for `msn` |
| external libraries | MSP/text/lipid/RI resources selected by the method | not bundled |

The official Linux asset contains `RawDataHandler-Vendor-UnSupported`. Its
open/source-distributable raw-data path supports ABF, CDF/netCDF, and mzML as
documented by upstream. Proprietary vendor formats supported by the separate
official Windows distribution are not provided by this Linux CUI asset.

## Output Notes

For `gcms`, `lcms`, `lcimms`, `dims`, and `imms`, `-o` is an output directory.
Depending on the mode and method, MS-DIAL can write peak/deconvolution files,
tabular exports, MSP, alignment results, mzTab, logs, and an optional
`.mdproject`. Existing-file behavior is controlled by upstream processing and
method semantics; use a dedicated output directory for each run.

For single-file `msn`, `-o` is an edge table. Directory networking writes one
or more `.pairs` files. Validate scientific parameters and downstream graph
interpretation on representative data; the packaged smoke only establishes a
small deterministic MSP similarity edge.

## Resources, Databases, and Platform

This release is native only on `linux/amd64`. The official Linux asset embeds
x86-64 CoreCLR and native SQLite components, so `linux/arm64` is intentionally
not declared. The TAFFISH entry embeds `--platform linux/amd64` for Docker and
Podman, allowing their configured emulation on an arm64 host; that is emulation,
not native arm64 support. Apptainer and HPC sites must provide an x86-64 node or
an explicitly supported emulation route.

Large chromatography projects may need substantial CPU, RAM, scratch space,
and storage. Method-file thread counts and input size determine the practical
requirements. Core CUI analysis is local; any optional workflow involving
remote services or manually downloaded libraries requires the user to arrange
network and resource provenance separately.

## GUI Boundary

MS-DIAL does have an official GUI, and it was explicitly evaluated under the
TAFFISH GUI rules. The selected source tag defines `MsdialGuiApp` as a Windows
WPF application targeting .NET Framework `net472`, `net48`, and `net481`; the
official GUI release asset is Windows `net48`. Upstream supplies a separate
Linux asset only for `MSDIALCUI` and documents desktop building with Visual
Studio on Windows.

There is no official Linux GUI binary or supported Wine/noVNC route to package
faithfully. Running the 611 MB Windows WPF distribution under Wine would add a
large, fragile compatibility layer and would not establish upstream-equivalent
GUI behavior. Consequently this release intentionally contains no GUI helper,
browser port, noVNC session, or GUI lifecycle. Use the official Windows GUI for
interactive work; `-p` can create a project file for that handoff. A future GUI
app would require a separately validated Windows-compatible execution design.

## Hidden Dependencies and Boundaries

- The self-contained .NET runtime still needs glibc, ICU, OpenSSL, zlib, and the
  C++ runtime supplied in the image.
- Method files may name external MSP, text, lipid, RI, or other databases; the
  image cannot infer or download them.
- The Linux raw-data handler is the vendor-unsupported build; proprietary raw
  formats are outside this image's supported surface.
- `MSDIALCUI` catches many upstream exceptions and its `void Main` does not
  reliably propagate processing failure as a nonzero process exit. Inspect logs
  and required output files instead of trusting exit status alone.
- Upstream usage/error text has known drift from its implemented dispatcher.
- No automatic database download or update command is added by TAFFISH.

## Troubleshooting

- If inputs are reported missing, confirm that `-i`, `-m`, all library paths,
  and `-o` resolve beneath a directory visible to the selected backend.
- If a proprietary vendor raw file cannot be opened, convert it with a licensed
  vendor-supported workflow to mzML, CDF/netCDF, or ABF before using this image.
- If a run prints an exception but returns status 0, treat the exception or a
  missing/empty required output as failure; this is upstream exit-code behavior.
- If Docker or Podman on arm64 cannot start the image, enable its amd64
  emulation or use a native x86-64 machine.

## Testing

The independent smoke cases cover:

- executable presence, the exact version banner, pinned source commit, release
  checksum, and vendor-unsupported raw handler identity;
- a real offline two-spectrum MSP molecular-network calculation and edge-table
  assertion;
- a separate invalid-analysis diagnostic path.

These checks validate packaging and a deterministic core path. They do not
replace method validation, proprietary-format testing, GUI validation, or
scientific acceptance on production datasets.

## License and Citation

TAFFISH app packaging is Apache-2.0. Upstream states that distributed MS-DIAL
assemblies are CC-BY-4.0 and that source code is LGPL-3.0; the complete upstream
LGPL text and third-party notices are retained in the image. Review those
notices for redistribution and citation obligations.

Upstream citation guidance includes:

> Tsugawa H, Ikeda K, Takahashi M, et al. A lipidome atlas in MS-DIAL 4.
> Nature Biotechnology 38, 1159-1163 (2020).

DOI: [10.1038/s41587-020-0531-2](https://doi.org/10.1038/s41587-020-0531-2)

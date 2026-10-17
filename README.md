# msdial

MS-DIAL 5.5.260817-r1 for TAFFISH, built from the stable official source.

- Command: `taf-msdial`; kind: `tool`.
- Packaging: Apache-2.0; upstream source: LGPL-3.0.
- Upstream: https://github.com/systemsomicslab/MsdialWorkbench
- Native platform: `linux/amd64`. No native `linux/arm64` image is claimed.

## What This App Packages

The official Linux console project, built as self-contained .NET 8 with upstream's
`Release vendor unsupported` configuration. It retains the upstream analysis
algorithms and source-distributable raw reader. It does not reimplement MS-DIAL.

The pinned stable tag is `MSDIAL-v5.5.260817`, commit
`4432a58e605153bd82b469a30c6f14dd5e25e3f1`. Source archive SHA256:
`16bc0d9c2973b3e2ceb39ba1934e605785f69658db7cacb88d4ca5e869141da9`.
The newer `5.5.260820` tag is not this candidate; it was marked prerelease when
this release was prepared.

Two narrowly scoped CLI corrections are carried in
`docker/msdial-cli-input.patch`: the MSN input validator uses its actual string
option type, and a successful legacy MSN call is mapped to process status zero.
The unmodified validator aborted with an invalid cast; legacy success returned
one. Exceptions remain failures. Only `MainProcess.cs` command plumbing is
patched; molecular networking and other analysis implementations are unchanged.
The exact original source, patch, build recipe and resolved dependency metadata
are included in the image.

## Scope

Available console commands include `gcms`, `lcms`, `lcimms`, `dims`, `imms`,
`msn`, `eic`, `imagegen` and `capabilities`. The public reader configuration
supports mzML, CDF/netCDF and ABF according to upstream; this release's raw-data
functional fixture is synthetic mzML. Not every format, instrument or analysis
mode has been scientifically validated.

The official GUI was checked separately: it is a Windows WPF desktop project,
not a Linux/browser application hidden behind an optional dependency. Use the
official Windows application for interactive project viewing. No GUI server,
browser port, GPU service, noVNC or substitute report is added here. `imagegen`
exports imaging data; it does not start a graphical interface. MS-FINDER and
MRMPROBS are distinct upstream products, not missing console entry points.

Proprietary vendor raw readers are excluded by the upstream source-distributable
build configuration. Convert proprietary acquisition data to a supported open
format using an appropriate, separately licensed tool.

## Container Contents

- `MSDIALCUI` and `msdial`: the same upstream console.
- `msdial-resources`: explicit, fixed-member spectral/lipid library management.
- `msdial-smoke`: small independent offline packaging probes.
- Self-contained .NET 8.0.32, SQLite native x64 library, managed dependencies,
  built-in isotope/chemical data, Python 3 and ordinary shell utilities.
- `/opt/msdial/share/source`: original source archive, LGPL and third-party
  notices, patch, Dockerfile and NuGet source mapping.
- `/opt/msdial/share/notices`: resolved NuGet inventory, package metadata,
  bundled licenses/notices and .NET runtime notices.
- `/opt/msdial/share/provenance`: upstream identity and Debian package list.

The SDK, compiler, NuGet cache, build source tree, Windows native libraries,
debugger auxiliaries and development XML are not retained in the runtime stage.
The compressed original source is intentionally retained for source availability,
not treated as disposable cache.

## Usage

After this candidate has been published and indexed, install the wrapper with
`taf update` followed by `taf install taf-msdial`. Until then it is a local
release candidate, not a claim that the public index already serves this version.

```sh
taf-msdial -- --help
taf-msdial -- --version
taf-msdial MSDIALCUI lcms --help

mkdir -p analysis/input analysis/results
cp raw-data/*.mzML analysis/input/
taf-msdial MSDIALCUI lcms -i analysis/input -o analysis/results -m method.txt -p

taf-msdial MSDIALCUI msn -i spectra.msp -o network.edge -m msn-method.txt
taf-msdial MSDIALCUI eic raw -i sample.mzML -o eic.csv --target 200 --target 0.01
```

For EIC, an m/z and tolerance are a pair of repeated `--target` options.
The upstream parser does not interpret `--target 200 0.01` equivalently.
Consult subcommand help before using other exports.

## Command Mode

Use `taf-msdial MSDIALCUI subcommand ...`: a bare `taf-msdial lcms ...` can be
interpreted as the executable `lcms`. The wrapper's `--help`, `--version` and
`--compile` describe TAFFISH; `-- --help` and `-- --version` reach MS-DIAL.

For a single argument containing spaces, retain literal inner quotes:
`-o "'network with spaces.edge'"`. Keep shell syntax separate from scientific
parameters. Resource auto-bind roots have additional restrictions below.

## Inputs and Outputs

| Input | Meaning | Boundary |
| --- | --- | --- |
| Raw-data directory | Samples for the selected analysis mode | Use a dedicated writable copy; upstream writes intermediates beside input files |
| Method file | Colon-delimited MS-DIAL settings | Scientific thresholds and library choice remain explicit |
| MSP | Spectra for molecular networking or annotation | Reference choice and scores are study-specific |
| LBM2 | Optional lipid library | Select explicitly through the method |
| Project | MS-DIAL project/export input | Treat serialized project files as trusted local input |

LC-MS writes peak tables (`.mdpeak`), spectra (`.mdmsp`) and, with `-p`,
a project (`.mdproject`); analysis intermediates such as `.pai2` occur beside
raw input copies. MSN writes edge tables; EIC writes CSV/JSON as selected by its
subcommand. Existing-output behavior follows upstream options, not a universal
wrapper `--force`. Keep original raw files immutable and archive the method,
resource identity and logs alongside results.

## Resources, Databases, and Platform

### Fixed member families

The catalog `zenodo-10951913-11399747` contains 57 explicitly selectable members:
52 MSP files from Zenodo record 10951913 and five LBM2 files from record 11399747.
Catalog SHA256:
`d809e3b3dabc54ae94a16cc728be5e5d0e6667b1e87221240b711e23a9ad87a2`.
Individual files range from kilobytes to roughly 585 MB; `list` and `--dry-run`
show exact size, immutable record URL, member ID, official MD5 and CC-BY-4.0
attribution. The official MD5 is an upstream integrity identifier, not a claim
of cryptographic authenticity. Installation also records a local SHA256.

A member is the independently verifiable/reusable unit. No library is selected
by scientific inference, no whole-family download is the default, and ordinary
analysis does not download libraries. Raw samples, user-generated libraries
and method settings remain project inputs. Small built-in resources remain
inside the image.

```sh
taf-msdial msdial-resources list
taf-msdial msdial-resources install --member msp/MSMS-Pos-MassBank --dry-run
LIB="$HOME/.local/share/taffish/databases/msdial/zenodo-10951913-11399747"
mkdir -p "$LIB"
TAFFISH_MSDIAL_LIBRARY_INSTALL_ROOT="$LIB" taf-msdial msdial-resources install \
  --root /library-install --member msp/MSMS-Pos-MassBank
taf-msdial msdial-resources verify --member msp/MSMS-Pos-MassBank
taf-msdial msdial-resources path --member msp/MSMS-Pos-MassBank
```

Use the returned container path as `Msp file path:` or `Lbm file path:` in the
method. Installing a member does not automatically activate it. Offline install
adds `--source-dir DIR` containing the exact original filename; its full size
and official checksum are still checked.

### Personal and administrator-once installation

Discovery order is explicit `TAFFISH_MSDIAL_LIBRARY_PATH`, then:

1. `${XDG_DATA_HOME:-$HOME/.local/share}/taffish/databases/msdial/zenodo-10951913-11399747`
2. `/usr/local/share/taffish/databases/msdial/zenodo-10951913-11399747`
3. `/opt/taffish/databases/msdial/zenodo-10951913-11399747`

An administrator may set `LIB` to a system path and run the same explicit
installation command once, under an account authorized to create it. Directories
must be traversable/readable by intended users (normally 0755), resource and
receipt files readable (0644). Download cache and staging are private 0700;
ordinary users neither need nor should receive write access. Set appropriate
parent-directory access for the site's users; this app does not run sudo,
change host accounts or install system packages.
New public directories are created as 0755 even under umask 077; existing roots
and ancestors are never chmodded. The administrator must provision an existing
shared root and its parents with appropriate traversal permissions before use.

Normal discovery binds the prepared root read-only to
`/opt/taffish/databases/msdial`; the explicit install variable instead mounts
a writable root at `/library-install`. Ordinary users can verify/reuse a
shared installation without running installation again.

Valid root symlinks are resolved to the physical directory before mounting.
Internal resource symlinks (including receipts and payloads) are rejected.
An empty override, broken symlink or incomplete higher-priority selected root
fails closed; it does not silently fall back. Set
`TAFFISH_MSDIAL_LIBRARY_AUTO_MOUNT=0` to disable discovery. Auto-bound root paths
must avoid whitespace, comma, colon and glob characters. Other analysis paths
can use the quoted-argument form above. Manual binds are the fallback.

### Recovery and integrity

Each root has an exact `ROOT.json`; each installed member has its original file,
`MANIFEST.json` and SHA256 `READY` receipt. Installation uses an exclusive lock,
a private download cache, size/checksum verification and a private staging
directory, then atomically publishes only a new member.

Re-run the same command after an interruption. Existing zero-byte and valid
prefix partials can resume; an incompatible prefix, corrupt completed cache,
invalid existing member, symlink or hard-linked partial fails explicitly.
Inspect damaged state or choose a new private cache/root. There is intentionally
no overwrite/force mode: complete old members are never renamed or deleted
during another member's installation. INT/TERM clean the current staging
directory and preserve resumable partials. Uncatchable termination or power loss
can leave private staging debris; inspect it rather than recursively deleting
a shared root. A completed installation is fully verified and reused.

Before an invocation using automatic discovery, the wrapper runs the image's
`msdial-resources verify-root` in a separate read-only resource mount. This
strictly parses JSON (including rejecting duplicate keys/trailing garbage),
checks catalog/member identity and exact public inventory, and validates every
installed member's size, MD5, SHA256 and READY receipt. Invalid roots stop before
the requested command. This needs no host Python, but adds a container launch
and full library reads; large libraries can take time to hash. Wrapper metadata
options (`--help`, `--version`, `--compile`) do not launch this check. Explicit
installation bypasses discovery to allow recovery of incomplete roots. Manual
binding with discovery disabled is an explicit opt-out; run `verify-root` after
copying/repairing that root and before analysis.

Before downloading or staging a new member, free-space preflight accounts for
the remaining download plus one complete staging copy. On a shared filesystem
these are added; separate cache/root filesystems are checked individually. Each
requires a further 64 KiB metadata allowance plus a 16 MiB free-space reserve
(adjustable with `--reserve-bytes`). Verified cache bytes and existing partial
bytes are not counted twice. Offline source files and old installed members
also occupy space, although they already reduce the measured free space.
An insufficient-space error leaves old resources untouched; free space or use
another private cache/root and rerun. This is a preflight estimate, not a quota
reservation: concurrent writers and filesystem quotas can still cause ENOSPC;
failed staging is cleaned and download partials remain resumable.

### Backend usage and manual fallback

The same analysis and install commands work with these selectors:

```sh
TAFFISH_CONTAINER_BACKEND=docker taf-msdial -- --version
TAFFISH_CONTAINER_BACKEND=podman taf-msdial -- --version
TAFFISH_CONTAINER_BACKEND=apptainer taf-msdial -- --version
```

Docker/Podman user identity and intrinsic amd64 selection, plus resource binds
for all three backends, are encoded in the app. Optional site-policy variables
below are only for manual binding, not mandatory routine flags:

```sh
# LIB is an absolute, prepared root; MEMBER is an exact ID from list.
export TAFFISH_MSDIAL_LIBRARY_AUTO_MOUNT=0
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="--volume=$LIB:/opt/taffish/databases/msdial:ro" \
  taf-msdial msdial-resources verify --member "$MEMBER"
TAFFISH_CONTAINER_BACKEND=podman \
TAFFISH_PODMAN_RUN_ARGS="--volume=$LIB:/opt/taffish/databases/msdial:ro" \
  taf-msdial msdial-resources verify --member "$MEMBER"
TAFFISH_CONTAINER_BACKEND=apptainer \
TAFFISH_APPTAINER_RUN_ARGS="--bind=$LIB:/opt/taffish/databases/msdial:ro" \
  taf-msdial msdial-resources verify --member "$MEMBER"
unset TAFFISH_MSDIAL_LIBRARY_AUTO_MOUNT
```

For roots requiring runtime-specific escaping, follow the installed engine's
bind syntax or use a copy at a safe physical path; the simple examples above assume
safe absolute paths. Do not expose installation credentials through run args.

| Capability | Docker | Podman | Apptainer |
| --- | --- | --- | --- |
| Linux amd64 console | Native | Native, rootless supported | Native x86-64 SIF |
| Resource install/reuse | Explicit RW install, normal RO reuse | Same | Same |
| ARM host execution | Requires configured amd64 emulation | Requires configured amd64 emulation | Unsupported here; use an x86-64 Linux host |
| Windows WPF GUI | Not included; use official Windows GUI | Same | Same |

The upstream SQLite.Core package currently supplies a Linux x64 native library,
not Linux ARM64. A successful .NET ARM compilation alone would not prove runtime
support; no native ARM image is declared. Build-time tests are small identity,
help and tiny MSP checks, not timing-sensitive full analysis or GUI tests.

## Boundaries and Troubleshooting

- The source mapping deliberately selects the RawDataHandler archive bundled
  with the fixed upstream commit. It does not silently upgrade the reader.
- Upstream NuGet dependencies include old MessagePack and related packages with
  restore-time vulnerability warnings. They are preserved rather than upgraded
  without compatibility evidence. Use trusted local projects/inputs; this is not
  a public upload service or a security certification.
- Fixed source SHA256 and base digests do not guarantee permanent rebuildability:
  APT, NuGet, registries and source hosting can change availability/resolution.
  Dockerfile comments identify these risks. A changed/withdrawn artifact requires
  investigation and a newly validated immutable successor, not disabling hashes.
- A missing proprietary reader is an intentional build boundary, not a reason
  to download vendor DLLs automatically.
- Permission errors beside raw files: copy samples into a writable analysis
  directory; `-o` alone does not redirect every intermediate file.
- MSN missing input must return a normal error, not an invalid-cast abort.
- Resource root invalid: inspect it, verify the intended member, choose an
  explicit valid root, or disable discovery for a manual bind.

## Testing

Manifest smoke independently checks command existence, runtime identity,
capabilities, a two-record MSP edge, synthetic two-sample LC-MS output, a
61-row EIC and error/resource-plan paths. No real research dataset is used.

Release validation covers native amd64 root-context build; fresh, offline exact
manifest probes in Docker and Podman (normal and read-only root), and a real
read-only Apptainer SIF derived from the same candidate OCI. Real wrappers
separately check persistent outputs, argument quoting, resource install/binds,
idempotence, interrupted recovery and preservation of old members.

Representative **complete** official members (6,702 and 51,393 bytes) exercise
the common fixed-member installer. Full 585-MB LBM2 and all 57 catalog members
are not downloaded/analytically validated; listing them is not a claim that
every scientific library/method combination passed. GUI checks are N/A for the
Linux console with the documented Windows boundary, not a hidden failed GUI.

See `release.md` and the maintainer evidence receipt for exact current
validation status; a build or documentation change alone is not publication.
This packaging smoke does not establish scientific accuracy on production data.

## License and Citation

TAFFISH packaging is Apache-2.0. Upstream source is LGPL-3.0; the original
source, patch and rebuild instructions are supplied with the image. Dependency
libraries keep their own terms. Upstream's distributed binaries and public
ASCII libraries have separate CC-BY-4.0 guidance; library records/receipts retain
attribution and license metadata. Do not infer one license for every component.

Official licensing: https://systemsomicslab.github.io/compms/license/main.html

Cite the applicable MS-DIAL publication and library sources, including Tsugawa
et al., “A lipidome atlas in MS-DIAL 4”, Nature Biotechnology 38, 1159–1163
(2020), DOI: https://doi.org/10.1038/s41587-020-0531-2, as appropriate to your use.

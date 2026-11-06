# msdial

MS-DIAL 5.5.261105-r1 for TAFFISH. Command: `taf-msdial` (tool); native platform: `linux/amd64`.

## What This App Packages

An offline-capable Linux console for MS-DIAL, using the [official stable release](https://github.com/systemsomicslab/MsdialWorkbench/releases/tag/MSDIAL-v5.5.261105). Its scientific libraries, original native apphost, SQLite and vendor-unsupported raw reader (1.3.9725.142) come directly from the official Linux ZIP. Their SHA256 inventory is included. Only the command dispatcher, `MSDIALCUI.dll`, is rebuilt from the matching source with the existing MSN command-line correction: validate the string input path and return zero on successful legacy calls. Unmodified upstream aborts on a valid MSP before reading it. Failure is not converted to success. No analysis algorithm or version string is patched.

## Scope

The console provides `gcms`, `lcms`, `lcimms`, `dims`, `imms`, `msn`, `eic`, `rtcorrection`, `normalize`, `imagegen` and `template`. The former `capabilities` command was removed upstream; use `--help` and the relevant method template. Version output now has two lines: release version and source commit. The shipped public reader is intended for mzML, CDF/netCDF and ABF; proprietary readers are not bundled. Synthetic mzML/MSP regression does not validate every instrument or format.

The [Windows WPF desktop application](https://github.com/systemsomicslab/MsdialWorkbench/releases/tag/MSDIAL-v5.5.261105) is separate. [MS-DIAL Interactive](https://github.com/systemsomicslab/msdial-interactive-app) is a separate workflow service that calls the console, not a component the console starts. Neither is installed; no Web server, port, MCP service, GPU or substitute GUI is needed. `imagegen` exports data.

## Container Contents

- `MSDIALCUI` and `msdial`: the same upstream console with the corrected dispatcher.
- `msdial-resources`: explicit installation, verification and path lookup for pinned libraries.
- Microsoft .NET 8.0.33 (shared framework), Python 3, built-in MS-DIAL resources and small offline smoke fixtures. No SDK or package cache is installed in the final stage.
- Fixed source commit `b0305d327c9b77816496c8bcc2bfdb7f259f6b97`. Source archive SHA256: `ff2e37b81a4e8158380b29379cc16534fee3f213679e9bbf1ccd2cc82f8a497b`. Official Linux ZIP SHA256: `ff677bf9ff5d2193f46422b0edaaa7ed00a68c139adc9d94fdbaaf0c44e4b011`.
- `/opt/msdial/share/source` contains source, dispatcher patch, build script, NuGet configuration and Dockerfile. `share/provenance` contains original framework manifests, original/patched dispatcher hashes, individual unchanged release file hashes, dependency and system provenance. The upstream license and third-party notice ship at `/opt/msdial`; supplemental texts and exact NuGet identities are under `share/notices`.
- Compilation runs offline against the official assemblies rather than the older reader bundled inside the source tag. Original Common.dll supplies the release date and commit; no build clock is forged. The official ZIP's .NET 8.0.31 runtime is replaced by the pinned 8.0.33 framework, not layered on top of it.

## Usage

After publication and indexing, run `taf update` and `taf install taf-msdial`.

```sh
taf-msdial -- --version
taf-msdial -- --help
mkdir -p analysis/input analysis/results
cp raw-data/*.mzML analysis/input/
taf-msdial MSDIALCUI template lcms -o analysis/method.txt
# Review the generated defaults; choose the right mode, settings and libraries.
taf-msdial MSDIALCUI lcms -i analysis/input -o analysis/results -m analysis/method.txt -p
taf-msdial MSDIALCUI msn -i spectra.msp -o network.edge -m msn-method.txt
taf-msdial MSDIALCUI eic raw -i sample.mzML -o eic.csv --target 200 --target 0.01
```

`template` writes to stdout unless given an output file and refuses to replace it unless `--force` is explicit. Other commands have their own overwrite policies. For EIC, supply each target m/z and tolerance as two separate `--target` flags.

## Command Mode

Specify the executable before subcommands (`taf-msdial MSDIALCUI lcms ...`, not `taf-msdial lcms ...`). Wrapper `--help`, `--version` and `--compile` are distinct from `-- --help` / `-- --version` for MS-DIAL. Preserve literal inner quotes for one argument with spaces: `taf-msdial MSDIALCUI template lcms -o "'method with spaces.txt'"`.

## Inputs and Outputs

Use writable copies: peak/spectrum tables are written in the results directory, intermediates beside the raw input and a key audit beside the method. With `-p`, retain both the project and associated data/files. `normalize` needs an **aligned** saved `.mddata` and a standards table; it exports separate raw and normalized matrices. `rtcorrection` takes a raw-data directory and anchor text library and exports a trace CSV. The console also accepts user-provided predicted MSPs; classify them explicitly with `library_kind` in the annotator settings. They are project inputs, not a downloaded model or a substitute for acquired observations.

The `Exclude mass list` method key applies in modes whose peak spotting supports it (not DIMS). For example, `Exclude mass list: 200 0.05` excludes m/z 200 with that tolerance. Reanalysis can change results even when settings are unchanged: this release revises peak selection by annotation priority, restores library precedence and re-estimates adducts on identification-only reruns. Record the version/commit, method and library identities with your results.

For predicted spectra, set `MSP annotator settings file path:` in the method to your annotator TSV. In its `msp_file_path` column, paths can be relative to that TSV; enter `predicted` explicitly in `library_kind` (not just in the filename). On a matched synthetic two-sample example, the exported QA rows marked only “In-silico matched” for the predicted library (annotation code 450), versus only “Reference matched” for the same spectra declared acquired. An unknown kind falls back to acquired with a warning: check spelling and the run log.

## Resources, Databases, and Platform

### Fixed member families

The catalog `zenodo-10951913-11399747` contains 57 explicitly selectable members:
52 MSP files from Zenodo record 10951913 and five LBM2 files from record 11399747.
Catalog SHA256:
`d809e3b3dabc54ae94a16cc728be5e5d0e6667b1e87221240b711e23a9ad87a2`.
Individual files range from kilobytes to roughly 585 MB; `list` shows member IDs, sizes and licenses; `install --dry-run` also shows the immutable URL, checksum and attribution. The official MD5 is an upstream integrity identifier, not a claim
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
directory, then publishes only a new member using Linux atomic no-replace. Cleanup addresses only recorded entries through pinned directory handles.

Re-run the same command after an interruption. Existing zero-byte and valid
prefix partials can resume; an incompatible prefix, corrupt completed cache,
invalid existing member, symlink or hard-linked partial fails explicitly.
Inspect damaged state or choose a new private cache/root. There is intentionally
no overwrite/force mode: complete old members are never renamed or deleted
during another member's installation. INT/TERM clean the current staging
directory and preserve resumable partials. Uncatchable termination or power loss
can leave private staging debris; inspect it rather than recursively deleting
a shared root. The installer checks every already-published member before adding or reusing one. A damaged sibling blocks installation as well as lookup. After inspection, restore the exact original bytes or prepare a separate root. No previous member is replaced.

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
| Host requirement | x86-64 Linux or configured amd64 emulation | Same | x86-64 Linux |
| Windows WPF GUI | Not included; use official Windows GUI | Same | Same |

The upstream SQLite.Core package currently supplies a Linux x64 native library,
not Linux ARM64. A successful .NET ARM compilation alone would not prove runtime
support; no native ARM image is declared. Build-time tests are small identity,
help and tiny MSP checks, not timing-sensitive full analysis or GUI tests.

## Boundaries and Troubleshooting

If an explicit online library install on a rootless Podman site fails **before the helper starts** with `pasta ... Couldn't open network namespace`, test the site's supported network configuration. Where installed, `TAFFISH_PODMAN_RUN_ARGS='--network=slirp4netns'` worked for that one online install without changing the default. An offline `--source-dir` install needs no network. Neither case requires host networking, additional privileges, or writable normal-use library mounts.

Use trusted local inputs, especially serialized projects. MS-DIAL retains upstream dependency versions (including MessagePack 1.7.3.7); do not expose this CLI as a public upload service. No format-conversion license, instrument coverage or production scientific accuracy is implied. Base digests and asset hashes fix identity but do not guarantee permanent hosting or Debian mirror availability; the Dockerfile describes these drift boundaries.

## Testing

The manifest runs independent offline checks for the console identity, two-record network, LC-MS peaks, EIC, exclusion list/template behavior, error propagation and resource planning. The supported platform is Linux amd64; the distributed SQLite library is x86-64, so an ARM host using amd64 emulation is not a native ARM build. The validation procedure separately exercises read-only roots, an actual SIF, the generated wrapper, outputs with spaces and administrator-once/ordinary-user library reuse. Representative complete library members are 6,702 and 51,393 bytes; not all 57 members or production instruments are downloaded or scientifically validated.

Native `linux/amd64` Docker image size: 311,717,937 bytes (297.3 MiB; previous image 303,076,172 bytes). The executable, scientific libraries, notices and redistributable source under `/opt/msdial` occupy about 78 MiB. This is installed image size, not network transfer size. No SDK, NuGet cache, Web service or production spectral library is installed in the runtime image.

## License and Citation

TAFFISH packaging: Apache-2.0. MS-DIAL source: LGPL-3.0; its authors designate their distributed assemblies and ASCII libraries CC-BY-4.0. The CLI is a modified build, not the unmodified authors' binary. Third-party software retains its own terms. See the [upstream license and attribution](https://systemsomicslab.github.io/compms/license/main.html), the original notices, and the fixed Zenodo record for each public member.

Cite the applicable MS-DIAL publication and dataset creators. Tsugawa et al., *A lipidome atlas in MS-DIAL 4*, Nature Biotechnology (2020), [DOI: 10.1038/s41587-020-0531-2](https://doi.org/10.1038/s41587-020-0531-2).

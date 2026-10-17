msdial 5.5.260817-r1

MS-DIAL console for open-format mass-spectrometry data and MSP networking.

Quick start:
  taf-msdial -- --help
  taf-msdial -- --version
  taf-msdial MSDIALCUI lcms --help
  Always name MSDIALCUI before a subcommand.

Process LC-MS data:
  mkdir -p analysis/input analysis/results
  cp raw-data/*.mzML analysis/input/
  taf-msdial MSDIALCUI lcms -i analysis/input -o analysis/results -m method.txt -p
  Work on copies: upstream writes intermediate files beside the raw inputs.
  -p also saves an .mdproject for the separate official Windows GUI.

Other analysis modes:
  gcms, lcimms, dims, imms: use -i INPUT -o OUTPUT -m METHOD.
  Method files are colon-delimited MS-DIAL settings, not shell options.
  Set library paths in the method explicitly; no scientific library is selected
  or downloaded automatically.

MSP molecular networking:
  taf-msdial MSDIALCUI msn -i spectra.msp -o network.edge -m msn-method.txt
  Add -t reference.msp for target mapping, or -ionmode Negative.
  A directory input writes pair files; --overwrite controls replacement.
  Outputs and scientific thresholds must be checked for your own data.

Extract a chromatogram:
  taf-msdial MSDIALCUI eic raw -i sample.mzML -o eic.csv --target 200 --target 0.01
  Each target is an m/z and tolerance pair, supplied as repeated --target flags.
  taf-msdial MSDIALCUI eic project -i results/project.mdproject -o eic.json
  See MSDIALCUI eic rtcorrection --help for RT-correction audit export.
  imagegen exports imaging data from a supported project, not a browser UI.

List and install one fixed public library:
  taf-msdial msdial-resources list
  taf-msdial msdial-resources install --member msp/MSMS-Pos-MassBank --dry-run
  LIB="$HOME/.local/share/taffish/databases/msdial/zenodo-10951913-11399747"
  mkdir -p "$LIB"
  TAFFISH_MSDIAL_LIBRARY_INSTALL_ROOT="$LIB" taf-msdial msdial-resources install \
    --root /library-install --member msp/MSMS-Pos-MassBank
  Repeat the same command after interruption; a verified installation is reused.
  For offline installation add --source-dir DIR containing the original filename.
  A corrupt existing member is never overwritten; use a new root after inspection.
  Allow space for cache + staging; insufficient-space errors are safe to retry.

Use a prepared library:
  taf-msdial msdial-resources verify --member msp/MSMS-Pos-MassBank
  taf-msdial msdial-resources path --member msp/MSMS-Pos-MassBank
  Put the returned container path in "Msp file path:" in your method.
  LBM2 members use "Lbm file path:". Choose a member appropriate to your method.
  Personal and administrator-prepared standard roots are discovered read-only.
  TAFFISH_MSDIAL_LIBRARY_PATH selects an explicit prepared root.
  TAFFISH_MSDIAL_LIBRARY_AUTO_MOUNT=0 disables discovery for manual binds.
  An incomplete higher-priority root fails explicitly; it does not silently fall back.
  Valid root aliases resolve before mounting; internal symlinks are rejected.
  Discovery fully verifies installed members; large libraries take time to hash.

Choose a backend (same analysis/install commands):
  Docker:    TAFFISH_CONTAINER_BACKEND=docker taf-msdial -- --version
  Podman:    TAFFISH_CONTAINER_BACKEND=podman taf-msdial -- --version
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer taf-msdial -- --version
  The library install variable adds a writable bind; normal discovery is read-only.
  Administrators can prepare /usr/local/share/taffish/databases/msdial/
  zenodo-10951913-11399747 once and grant ordinary users directory traversal/read.
  Installation permissions and explicit backend bind examples are in the README.

Paths and formats:
  For an argument with spaces use literal inner quotes, e.g. -i "'my input.msp'".
  Auto-mounted library roots must not contain whitespace, comma, colon or glob
  characters; choose a safe root or use a manual backend bind.
  The source-distributable reader supports mzML, CDF/netCDF and ABF per upstream.
  Proprietary vendor readers are excluded. Convert to an open format first.

Platform and output:
  Native linux/amd64 only. Docker/Podman encode amd64 selection on ARM hosts;
  this uses configured emulation, not native ARM support. Apptainer needs x86-64.
  The Windows WPF GUI is separate; no browser service or GUI port is started.
  LC-MS outputs include peak/MSP tables and optional projects; EIC writes CSV/JSON.
  Keep raw inputs, method files, library identity and outputs together.

More help:
  https://github.com/taffish/msdial
  taf-msdial --help       This installed-app help.
  taf-msdial --version    TAFFISH wrapper identity.
  taf-msdial --compile    Generated wrapper shell.
  taf-msdial -- --help    Upstream help.

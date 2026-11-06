msdial 5.5.261105-r1

MS-DIAL Linux console: analyze open-format mass-spectrometry data.

Quick start:
  taf-msdial -- --version
  taf-msdial -- --help
  taf-msdial MSDIALCUI lcms --help
  Put MSDIALCUI before a subcommand; wrapper --help is this page.

Generate a method and run LC-MS:
  mkdir -p analysis/input analysis/results
  cp raw-data/*.mzML analysis/input/
  taf-msdial MSDIALCUI template lcms -o analysis/method.txt
  Edit the method for your acquisition, then run:
  taf-msdial MSDIALCUI lcms -i analysis/input -o analysis/results -m analysis/method.txt -p
  Work on writable copies. The console writes intermediates next to samples
  and a .keys.json audit beside the method. -p also saves the project/data.
  template accepts gcms, lcms, dims, imms and lcimms. Add --ionmode Negative
  when appropriate; use --force only to intentionally replace a method file.

Molecular networks and chromatograms:
  taf-msdial MSDIALCUI msn -i spectra.msp -o network.edge -m msn-method.txt
  Add -t reference.msp for target mapping; use msn --help for directory inputs.
  taf-msdial MSDIALCUI eic raw -i sample.mzML -o eic.csv --target 200 --target 0.01
  Supply an m/z and tolerance as two --target flags, not two values after one.
  taf-msdial MSDIALCUI rtcorrection -i analysis/input --library anchors.txt -o audit.csv
  For normalization, use the saved aligned .mddata and a standards table:
  taf-msdial MSDIALCUI normalize -i aligned.mddata -s standards.tsv -o normalized
  imagegen exports imaging data; it does not start a GUI.

Choose an optional spectral library:
  taf-msdial msdial-resources list
  taf-msdial msdial-resources install --member msp/MSMS-Pos-MetaboBASE --dry-run
  LIB="$HOME/.local/share/taffish/databases/msdial/zenodo-10951913-11399747"
  mkdir -p "$LIB"
  TAFFISH_MSDIAL_LIBRARY_INSTALL_ROOT="$LIB" taf-msdial msdial-resources install \
    --root /library-install --member msp/MSMS-Pos-MetaboBASE
  Only an explicit install fetches that member. For offline installation add
  --source-dir DIR containing the exact original file. Repeat after interruption.
  Do not erase an existing library to retry; inspect checksum or space errors.

Use a prepared library:
  taf-msdial msdial-resources verify-root
  taf-msdial msdial-resources path --member msp/MSMS-Pos-MetaboBASE
  Set "Msp file path:" (or "Lbm file path:") in the method to the printed path.
  Installing a member does not select it for analysis. Prepared libraries are
  checked in full and mounted read-only. Only the install mount is writable.
  An administrator can install once under /usr/local/share/taffish/databases/
  msdial/zenodo-10951913-11399747 for all users with read/traverse permissions.
  TAFFISH_MSDIAL_LIBRARY_PATH selects an existing prepared root.
  TAFFISH_MSDIAL_LIBRARY_AUTO_MOUNT=0 disables discovery for manual binds.
  A damaged selected root stops the command. Repair it or select a valid root.

Select a backend (the same analysis and install commands apply):
  TAFFISH_CONTAINER_BACKEND=docker taf-msdial -- --version
  TAFFISH_CONTAINER_BACKEND=podman taf-msdial -- --version
  TAFFISH_CONTAINER_BACKEND=apptainer taf-msdial -- --version
  Linux x86-64; Docker/Podman on ARM need working amd64 emulation.
  Manual read-only binds and system installation examples are in the README.

Paths and formats:
  Preserve literal inner quotes for one argument containing spaces, for example:
  taf-msdial MSDIALCUI template lcms -o "'method with spaces.txt'"
  Auto-bind roots cannot contain whitespace, comma, colon or glob characters.
  Use open formats such as mzML; no proprietary vendor readers are installed.
  For desktop project viewing use the upstream Windows GUI separately.

More help:
  taf-msdial --help          Installed wrapper help.
  taf-msdial --version       Wrapper release.
  taf-msdial --compile       Generated wrapper shell.
  taf-msdial -- --help       Upstream console commands.
  https://github.com/taffish/msdial

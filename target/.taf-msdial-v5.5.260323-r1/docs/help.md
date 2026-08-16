msdial 5.5.260323-r1

Official MS-DIAL Linux console for metabolomics and lipidomics processing.

Usage:
  taf-msdial
  taf-msdial -- --help
  taf-msdial MSDIALCUI MODE -i INPUT -o OUTPUT -m METHOD [OPTIONS]

Before an analysis:
  1. Put supported files in a directory visible to the container backend.
  2. Prepare an MS-DIAL colon-delimited method file.
  3. Make every library path referenced by that method visible as well.
  4. Choose a dedicated output directory, or an edge file for single-file msn.

Modes:
  gcms      GC-MS processing.
  lcms      LC-MS processing.
  lcimms    LC-ion-mobility-MS processing.
  dims      Direct-infusion MS processing.
  imms      Ion-mobility-MS processing.
  msn       MSP molecular-spectrum networking or target mapping.

Required analysis arguments:
  -i PATH   Input directory; msn also accepts an MSP file.
  -o PATH   Output directory; single-file msn uses an output edge file.
  -m FILE   MS-DIAL processing method file.

Optional arguments:
  -p                    Save an .mdproject for later use in MS-DIAL GUI.
  -target MZ            Restrict supported processing modes to a target m/z.
  -t TARGET.msp         Map an msn input MSP file to a target MSP file.
  -ionmode MODE         Positive or Negative for msn; default Positive.
  -overwrite BOOL       Replace existing msn pair files in directory mode.
  -a                    Use the all-edge msn directory export path.

Typical LC-MS run:
  mkdir -p results
  taf-msdial MSDIALCUI lcms -i data -o results -m method.txt

Save a project for the official Windows GUI:
  taf-msdial MSDIALCUI lcms -i data -o results -m method.txt -p

Single-file molecular networking:
  taf-msdial MSDIALCUI msn -i spectra.msp -o network.edge \
    -m msn-method.txt -ionmode Positive

MSP target mapping:
  taf-msdial MSDIALCUI msn -i query.msp -t target.msp -o mapped.edge \
    -m msn-method.txt -ionmode Negative

Inputs and outputs:
  Open raw-data support in this Linux asset is ABF, CDF/netCDF, and mzML.
  Method files may reference user-supplied MSP, text, lipid, or RI libraries.
  Normal modes write result files below -o; exact files depend on the method.
  Single-file msn writes an edge table; directory msn writes .pairs files.

Identity and help:
  taf-msdial                 Print the upstream versioned usage banner.
  taf-msdial -- --help       Print the same upstream usage banner.
  taf-msdial --version       Print the TAFFISH package version.
  MS-DIAL CUI has no conventional upstream --version option.
  Always name MSDIALCUI before a mode; bare lcms/msn is treated as an executable.

Paths with spaces:
  Use literal inner quotes, for example -i "'input file.msp'".
  Ordinary shell quoting alone is insufficient in current command mode.

Platform and GUI boundary:
  Native platform: linux/amd64. Docker/Podman may emulate amd64 on arm64 hosts.
  The official GUI is a Windows-only WPF/.NET Framework application and is not
  included. This app has no GUI helper or browser port. Use -p when a project
  must be opened later in the official Windows GUI.

Important boundaries:
  Proprietary vendor raw handlers, databases, libraries, and methods are not
  bundled. Convert proprietary raw data to an open supported format first.
  Upstream may print an exception yet return status 0; verify logs and required
  output files rather than relying only on the process exit code.
  The upstream help text lists only part of the implemented mode set.

Detailed documentation:
  https://github.com/taffish/msdial
  https://systemsomicslab.github.io/compms/msdial/main.html

Wrapper options:
  taf-msdial --help       Show this installed-app help.
  taf-msdial --version    Show the TAFFISH wrapper version.
  taf-msdial --compile    Print generated shell code.
  taf-msdial -- --help    Pass an option-leading argument to MSDIALCUI.

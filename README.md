# spin-console
A work-in-progress sequence generator and lock-in amplifier built on the Red Pitaya platform. Aims to support pulsed ODMR and ESR measurements.

## Documentation
The [documentation](https://bmespintro.github.io/spin-console/) has instructions for setting up a board, the schema of the HTTP API, and a reference of the Python code. It also explains [how to work on the code and the documentation itself](https://bmespintro.github.io/spin-console/latest/instructions/development.html). Its source is in `docs/`.

## TODO list
A list of development tasks still to be done, in no particular order:
 * `/api/status` endpoint with every relevant info. Gateware version (expose as a register), spin-console version, temperature, etc.
 * Add an API endpoint to read `/sys/class/fpga_manager/fpga0/state`. Tie it into the `/api/status` endpoint.
 * Add an FPGA method and API endpoint to read `/sys/class/fpga_manager/fpga0/state`. Tie it into the `/api/status` endpoint.
 * Add bitstream loading methods. Idea: use `rmoverlay.sh` (if available) to remove the preloaded gateware, then `fpgautil -b /path/top/bitstream.bin`. Use subprocess?
 * Retrieve bitstreams from GitHub releases. Idea: get the latest one with the requested major version (hardcoded, updated along with the register map when the interface changes). By default, it could download it if it doesn't exist, with the `--update` flag it could check for a new release.

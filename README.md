# spin-console
A work-in-progress sequence generator and lock-in amplifier built on the Red Pitaya platform. Aims to support pulsed ODMR and ESR measurements.

## TODO list
A list of development tasks still to be done, in no particular order:
 * Add an FPGA method and API endpoint to read `/sys/class/fpga_manager/fpga0/state`. Might have to go under the debug router.
 * Make the `_read`, `_write`, `_read_arr`, and `_write_arr` methods public, since the endpoint now uses them
 * Set up sphinx for documenting the python code.
 * Add bitstream loading methods. Idea: use `rmoverlay.sh` (if available) to remove the preloaded gateware, then `fpgautil -b /path/top/bitstream.bin`. Use subprocess?
 * Figure out a way to load the appropriate bitstream for the FPGA model. `monitor -f` (RPOS specific) or `/sys/devices/soc0/soc_id` (0x2 on Gen 1, 0x7 on Gen 2 Z7020).
 * Retrieve bitstreams from GitHub releases. Idea: get the latest one with the major version matching that of spin-console. By default, it could download it if it doesn't exist, with the `--update` flag it could check for a new release.


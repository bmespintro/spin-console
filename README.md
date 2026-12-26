# spin-console
A work-in-progress sequence generator and lock-in amplifier built on the Red Pitaya platform. Aims to support pulsed ODMR and ESR measurements.

## TODO list
A list of development tasks still to be done, in no particular order:
 * Add an FPGA method and API endpoint to read `/sys/class/fpga_manager/fpga0/state`. Might have to go under the debug router.
 * Make the `_read`, `_write`, `_read_arr`, and `_write_arr` methods public, since the endpoint now uses them
 * Set up sphinx for documenting the python code.
 * Add bitstream loading methods. Idea: use `fpgautil -b /path/top/bitstream.bin` with subprocess.
 * Figure out a way to load the appropriate bitstream for the FPGA model. Maybe `monitor -f`? That's specific to Red Pitaya OS. Didn't find anything relevant in `/sys/class/fpga_manager/fpga0/state`.


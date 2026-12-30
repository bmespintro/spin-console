# Gateware setup

The board starts with Red Pitaya's stock gateware. Ours has to be loaded again after every restart. The driver doesn't do this on its own yet, so for now it is a manual step.

## Get the bitstream

A bitstream is the file that contains the gateware. There are no releases to download yet, so you have to [build it yourself](https://github.com/bmespintro/spin-console-gateware#building) with Vivado. There is one file for each supported board:

| Board | Bitstream |
| --- | --- |
| STEMlab 125-14 | `spin-console-z7010.bin` |
| STEMlab 125-14 PRO Z7020 Gen 2 | `spin-console-z7020.bin` |

## Load it onto the board

```{warning}
Our gateware doesn't drive the outputs OUT1 and OUT2 yet. While it is loaded, they can have any voltage up to ±1 V, or ±2 V on the Gen 2 board without a 50 Ω load. Disconnect everything that this could damage.
```

Stop the driver and close all Red Pitaya web apps first. If a program accesses the FPGA while the bitstream is loading, the board can freeze.

Then run this in the folder of the gateware repository, on the computer where you built it:

```bash
make load HOST=rp-xxxxxx.local              # first generation
make load HOST=rp-xxxxxx.local CHIP=z7020   # PRO Z7020 Gen 2
```

If it worked, this prints `FPGA state: operating`, and LED 7 on the board blinks about once per second.

### Without the gateware repository

If you only have the bitstream, copy it to the board:

```bash
scp spin-console-z7010.bin root@rp-xxxxxx.local:
```

Then log in to the board as root and load it. The first line removes the Linux drivers of the stock gateware, which could otherwise freeze the board later:

```bash
/opt/redpitaya/sbin/rmoverlay.sh
/opt/redpitaya/bin/fpgautil -b /root/spin-console-z7010.bin
cat /sys/class/fpga_manager/fpga0/state
```

The last line has to print `operating`. Don't skip it, because `fpgautil` doesn't always report an error if loading fails.

## Go back to the stock gateware

Restart the board.

# Supported hardware

| Board | FPGA | Status |
| --- | --- | --- |
| Red Pitaya STEMlab 125-14 (first generation) | Zynq 7010 | used for development |
| Red Pitaya STEMlab 125-14 PRO Z7020 Gen 2 | Zynq 7020 | gateware can be built, but was not tested on the board yet |

## Operating system

The boards need Red Pitaya OS 3.00 or newer. It includes Python 3.12, the oldest version that the driver supports.

While the official target is Red Pitaya OS 3.00 for now, the driver aims to support any generic Linux system.

## Connections

So far, the gateware uses eight digital outputs, the pins DIO0_N to DIO7_N on the extension connector E1.
They use 3.3 V logic and can deliver up to 8 mA each.
That is not enough for a 50 Ω load, which needs a line driver in between.

The fast analog inputs and outputs are not used yet.

## Cooling

The Red Pitaya boards can run a little hot. In our testing,
the Gen 1 board with the aluminum case worked well even under warmer ambient conditions.
The PRO Z7020 Gen 2 in an acrylic case overheated multiple times,
but the addition of a fan resolved the issue and added about 30 K of thermal headroom.

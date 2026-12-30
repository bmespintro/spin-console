# spin-console

spin-console turns a [Red Pitaya](https://redpitaya.com/) board into a sequence generator and lock-in amplifier for pulsed ODMR and ESR measurements. It is a work in progress and can't play sequences yet.

It consists of two parts:

- The **driver** is written in Python and runs on the board's CPU. It controls the gateware, and the measurement computer controls the driver through an HTTP API. These pages describe the driver, version {sub-ref}`release`.
- The **gateware** runs in the board's FPGA and takes care of everything that needs exact timing. It has [its own documentation](https://bmespintro.github.io/spin-console-gateware/).

## Contents

- [Instructions](instructions/index.md): how to set up a board and work on the code
- [API schema](api.md): all requests that the driver understands
- [Python driver](driver/index.md): the classes and functions of the driver

```{toctree}
:hidden:

instructions/index
api
driver/index
```

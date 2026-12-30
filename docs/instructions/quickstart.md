# Quickstart

This page shows how to start the driver on a board and send it a first request. You need a [supported board](hardware.md) that is connected to your network by Ethernet. Its address is `rp-xxxxxx.local`, where `xxxxxx` stands for the last six digits of the MAC address on the Ethernet connector.

## Start the driver

Log in to the board as root (the default password is `root`):

```bash
ssh root@rp-xxxxxx.local
```

The driver needs [uv](https://docs.astral.sh/uv/), which installs its dependencies and runs it. If the board doesn't have it yet, [install it](https://docs.astral.sh/uv/getting-started/installation/) first. Then get the code and start the driver:

```bash
git clone https://github.com/bmespintro/spin-console.git
cd spin-console
uv run --locked spin-console
```

The first start takes longer, because uv downloads the dependencies and compiles a small C library. The driver is ready when it prints `Uvicorn running on http://0.0.0.0:8000`. Press Ctrl+C to stop it.

```{warning}
The API has no password. Anyone who can reach the board over the network can control it.
```

## Send a request

While the driver runs, ask it for the DNA of the FPGA, a number that identifies the chip. You can do this from any computer in the same network:

```bash
curl http://rp-xxxxxx.local:8000/api/dna
```

The answer looks like this:

```json
{"dna":"0x0123456789abcde"}
```

This also works with Red Pitaya's stock gateware, which the board loads when it starts.

You can also open `http://rp-xxxxxx.local:8000/docs` in a browser. This page lists all requests and has a form to send each of them. The [API schema](../api.md) is the same list without the forms.

## Next steps

- [Load our gateware](gateware.md) into the FPGA.
- `uv run --locked spin-console --help` lists all options. With `--debug`, for example, you can read and write FPGA registers through the API.
- To update the driver, stop it, run `git pull` and start it again.

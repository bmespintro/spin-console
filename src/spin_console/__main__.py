import argparse
import uvicorn

from spin_console.fpga import FPGA
from spin_console.server import app


def main():
    """
    Main entrypoint.
    """
    # Set up argument parser
    parser = argparse.ArgumentParser(
        prog="spin-console",
        description="Driver and network server for the spin-console device",
        add_help=True,
        allow_abbrev=True,
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        type=str,
        help="Address for the API server to listen on. 0.0.0.0 means all interfaces.",
    )
    parser.add_argument(
        "--port",
        default=8000,
        type=int,
        help="Port for the API server.",
    )
    parser.add_argument(
        "--debug-mem-interface",
        type=str,
        help="Override the communications interface. For debugging only.",
        dest="mem",
    )
    args = parser.parse_args()

    app.state.fpga = FPGA(args.mem) if args.mem else FPGA()
    uvicorn.run(
        app,
        host=args.host,
        port=args.port,
    )


if __name__ == "__main__":
    main()

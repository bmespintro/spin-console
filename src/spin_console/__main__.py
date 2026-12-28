import argparse
from importlib.metadata import version

import uvicorn

from spin_console import debug
from spin_console.fpga import FPGA
from spin_console.server import app


def main():
    """
    Main entrypoint.
    """
    # Set up argument parser
    parser = argparse.ArgumentParser(
        prog="spin-console",
        description="Driver and network server for the spin-console device.",
        epilog="For API usage instructions, check the /docs endpoint in a browser once the server is up.",
        add_help=True,
        allow_abbrev=True,
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"%(prog)s {version('spin-console')}",
        # help="Print spin-console version and exit.",
    )
    parser.add_argument(
        "-i",
        "--host",
        default="0.0.0.0",
        type=str,
        help="Address for the API server to listen on. 0.0.0.0 means all interfaces.",
    )
    parser.add_argument(
        "-p",
        "--port",
        default=8000,
        type=int,
        help="Port for the API server.",
    )
    parser.add_argument(
        "-d",
        "--debug",
        action="store_true",
        help="Enable debug API endpoints under /debug. Allows arbitary register access, proceed with caution.",
    )
    parser.add_argument(
        "-m",
        "--mem",
        type=str,
        help="Override the communications interface for debugging. Allows for redirecting FPGA register operations to a file.",
    )
    args = parser.parse_args()

    app.state.fpga = FPGA(args.mem) if args.mem is not None else FPGA()

    # Enable the debug router if requested
    if args.debug:
        app.include_router(debug.router)

    uvicorn.run(
        app,
        host=args.host,
        port=args.port,
    )


if __name__ == "__main__":
    main()

from importlib.metadata import version

from fastapi import FastAPI, Request

app = FastAPI(title="spin-console", version=version("spin-console"))


@app.get("/api/dna")
def get_dna(request: Request):
    """
    Return the FPGA DNA, an almost-unique 57-bit number.
    """
    dna = request.app.state.fpga.get_dna()
    return {"dna": f"{dna:#017x}"}

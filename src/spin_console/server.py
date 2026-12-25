from fastapi import FastAPI, Request

app = FastAPI(title="spin-console")


@app.get("/api/dna")
def get_dna(request: Request):
    """
    Return the FPGA DNA, a unique 57-bit number.
    """
    dna = request.app.state.fpga.get_dna()
    return {"dna": f"{dna:#017x}"}

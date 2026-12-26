from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(title="DAST Header Demo")


@app.get("/")
def demo_response():
    return JSONResponse({"status": "ok"})
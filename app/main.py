import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="Ya Da API")

app.mount(
    "/css", StaticFiles(directory=BASE_DIR / "css"), name="css"
)
app.mount(
    "/js", StaticFiles(directory=BASE_DIR / "js"), name="js"
)
app.mount(
    "/assets", StaticFiles(directory=BASE_DIR / "assets"), name="assets"
)


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/health")
def health():
    commit = os.getenv("RENDER_GIT_COMMIT") or os.getenv(
        "APP_COMMIT_SHA", "local"
    )

    return {"status": "ok", "commit": commit}
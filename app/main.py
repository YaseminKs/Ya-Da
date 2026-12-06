import os

from fastapi import FastAPI

app = FastAPI(title="Ya Da API")


@app.get("/health")
def health():
    commit = os.getenv("RENDER_GIT_COMMIT") or os.getenv(
        "APP_COMMIT_SHA", "local"
    )

    return {"status": "ok", "commit": commit}
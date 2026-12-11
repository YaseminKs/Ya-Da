import os
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import init_db
from app.auth import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Ya Da API",
    lifespan=lifespan
)

app.include_router(auth_router)


@app.get("/health")
def health():
    commit = os.getenv("RENDER_GIT_COMMIT") or os.getenv(
        "APP_COMMIT_SHA", "local"
    )
    return {"status": "ok", "commit": commit}
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    errors = [
        {
            "type": error["type"],
            "loc": error["loc"],
            "msg": error["msg"]
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={"detail": errors}
    )
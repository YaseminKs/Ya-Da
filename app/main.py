import os
from contextlib import asynccontextmanager
from pathlib import Path
from app.cart import router as cart_router
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
BASE_DIR = Path(__file__).resolve().parent.parent

from app.db import init_db
from app.auth import router as auth_router
from app.products import router as products_router
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Ya Da API",
    lifespan=lifespan
)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

app.include_router(auth_router)
app.include_router(products_router)
app.include_router(cart_router)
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
@app.get("/index.html", include_in_schema=False)
def home():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/products.html")
def products_page():
    return FileResponse(BASE_DIR / "products.html")


@app.get("/login.html")
def login_page():
    return FileResponse(BASE_DIR / "login.html")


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
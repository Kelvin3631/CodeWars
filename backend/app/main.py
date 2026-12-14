import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import Base, engine
from app.routers import auth, courses, exercises, languages, lessons, progress, runtimes, users

logger = logging.getLogger("codewars")
settings = get_settings()

app = FastAPI(title="Code Wars API", version="0.1.0", docs_url="/api/docs", openapi_url="/api/openapi.json")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,  # explicit origins only, never "*"
    allow_credentials=False,  # JWT travels in the Authorization header, not cookies
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})  # no internals leaked


for r in (auth, users, languages, courses, lessons, exercises, progress, runtimes):
    app.include_router(r.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


# Dev convenience only; production schema is managed by Alembic migrations.
if settings.app_env == "development":
    from app import models as _models  # noqa: F401
    Base.metadata.create_all(bind=engine)

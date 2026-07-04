from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import settings
from app.services.memory import registry, PUBLIC_USER


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Warm the shared/public memory partition before serving. Per-user
    # partitions are created lazily on first authenticated request.
    await registry.get(PUBLIC_USER)
    yield


app = FastAPI(title="Engram", version="0.1.0", lifespan=lifespan)

# Explicit allowlist only — never "*", in any mode. The browser reaches this
# API through the frontend's own server-side proxy (which forwards a Clerk
# Bearer token), so no credentialed cross-origin requests are expected; keeping
# credentials off avoids the spec-invalid wildcard+credentials combination.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(router, prefix="/api")

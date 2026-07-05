import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

from app.config import settings
from app import model as model_module
from app import worker
from app.routes import tts, speakers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: load model, then start worker
    model_module.load(
        hf_model_id=settings.hf_model_id,
        wav_model_path=settings.wav_model_path,
        wav_config_path=settings.wav_config_path,
    )
    worker.start()
    yield
    # Shutdown: stop worker gracefully
    worker.stop()


app = FastAPI(
    title="YarnGPT TTS API",
    description="Nigerian-accented English (+ Hausa / Igbo / Yoruba) text-to-speech.",
    version="1.0.0",
    lifespan=lifespan,
)


# ---------------------------------------------------------------------------
# Optional API key middleware
# ---------------------------------------------------------------------------
@app.middleware("http")
async def api_key_guard(request: Request, call_next):
    if settings.api_key:
        # Always allow health check without auth
        if request.url.path != "/v1/health":
            auth = request.headers.get("Authorization", "")
            if auth != f"Bearer {settings.api_key}":
                return JSONResponse(status_code=401, content={"detail": "Unauthorized"})
    return await call_next(request)


# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(tts.router)
app.include_router(speakers.router)


@app.get("/", include_in_schema=False)
async def root():
    return {"message": "YarnGPT TTS API — see /docs"}

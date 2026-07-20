import uuid
import logging
from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import Response

from app.schemas import TTSRequest, JobSubmittedResponse, JobStatusResponse
from app.store import job_store
from app import worker
from app.auth import verify_api_key

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/v1", dependencies=[Depends(verify_api_key)])

MAX_QUEUE_DEPTH = 50

# Valid speakers per language — mirrors AudioTokenizerV2 internals
_SPEAKERS = {
    "english": [
        "idera", "emma", "onye", "jude", "osagie", "tayo",
        "zainab", "joke", "regina", "remi", "umar", "chinenye", "saheed",
    ],
    "yoruba": ["yoruba_male1", "yoruba_male2", "yoruba_male3", "yoruba_female1", "yoruba_female2"],
    "hausa":  ["hausa_male1", "hausa_male2", "hausa_female1", "hausa_female2"],
    "igbo":   ["igbo_female1", "igbo_female2", "igbo_male2"],
}


@router.post("/tts", response_model=JobSubmittedResponse, status_code=202)
async def submit_tts(request: Request, body: TTSRequest):
    # Validate speaker if provided
    if body.speaker is not None:
        valid = _SPEAKERS.get(body.lang, [])
        if body.speaker not in valid:
            raise HTTPException(
                status_code=422,
                detail=f"Speaker '{body.speaker}' is not valid for lang='{body.lang}'. "
                       f"Valid options: {valid}",
            )

    if worker.queue_depth() >= MAX_QUEUE_DEPTH:
        raise HTTPException(
            status_code=503,
            detail="Server is busy. Try again shortly.",
        )

    job_id = str(uuid.uuid4())
    job_store.create(job_id)
    worker.enqueue(job_id, body)
    logger.info("Queued job %s", job_id)
    return JobSubmittedResponse(job_id=job_id)


@router.get("/tts/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str, request: Request):
    job = job_store.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")

    audio_url = None
    if job.status == "completed":
        base = str(request.base_url).rstrip("/")
        audio_url = f"{base}/v1/audio/{job_id}"

    return JobStatusResponse(
        job_id=job.job_id,
        status=job.status,
        audio_url=audio_url,
        error=job.error,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


@router.get("/audio/{job_id}")
async def get_audio(job_id: str):
    job = job_store.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")
    if job.status != "completed":
        raise HTTPException(
            status_code=409,
            detail=f"Audio not ready. Current status: {job.status}",
        )

    audio = job_store.pop_audio(job_id)
    if audio is None:
        raise HTTPException(status_code=410, detail="Audio has been evicted.")

    return Response(
        content=audio,
        media_type="audio/wav",
        headers={"Content-Disposition": f'attachment; filename="{job_id}.wav"'},
    )

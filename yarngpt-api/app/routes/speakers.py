from fastapi import APIRouter, Depends
from app.schemas import SpeakersResponse, HealthResponse
from app import model as model_module
from app import worker
from app.auth import verify_api_key

router = APIRouter(prefix="/v1")

SPEAKERS = SpeakersResponse(
    english=[
        "idera", "emma", "onye", "jude", "osagie", "tayo",
        "zainab", "joke", "regina", "remi", "umar", "chinenye", "saheed",
    ],
    yoruba=["yoruba_male1", "yoruba_male2", "yoruba_male3", "yoruba_female1", "yoruba_female2"],
    hausa=["hausa_male1", "hausa_male2", "hausa_female1", "hausa_female2"],
    igbo=["igbo_female1", "igbo_female2", "igbo_male2"],
)


@router.get("/speakers", response_model=SpeakersResponse, dependencies=[Depends(verify_api_key)])
async def list_speakers():
    return SPEAKERS


@router.get("/health", response_model=HealthResponse)
async def health():
    loaded = model_module.is_loaded()
    return HealthResponse(
        status="ok" if loaded else "loading",
        model_loaded=loaded,
        queue_depth=worker.queue_depth(),
    )

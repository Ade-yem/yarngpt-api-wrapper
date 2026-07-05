import sys
import logging
from pathlib import Path
from transformers import AutoModelForCausalLM

logger = logging.getLogger(__name__)

# Resolve audiotokenizer.py — two layouts are supported:
#   Local dev:  <repo>/yarngpt-api/app/model.py  → <repo>/yarngpt/ (parents[2]/yarngpt)
#   Docker:     /app/app/model.py                → /app/yarngpt/   (parents[1]/yarngpt)
# We try both and add whichever actually contains audiotokenizer.py.
def _add_yarngpt_to_path() -> None:
    candidates = [
        Path(__file__).resolve().parents[1] / "yarngpt",  # Docker layout
        Path(__file__).resolve().parents[2] / "yarngpt",  # local dev layout
    ]
    for candidate in candidates:
        if (candidate / "audiotokenizer.py").exists():
            if str(candidate) not in sys.path:
                sys.path.insert(0, str(candidate))
            return
    raise RuntimeError(
        f"Could not find audiotokenizer.py. Tried: {candidates}"
    )

_add_yarngpt_to_path()

from audiotokenizer import AudioTokenizerV2  # noqa: E402

_tokenizer: AudioTokenizerV2 | None = None
_model = None
_loaded: bool = False


def load(hf_model_id: str, wav_model_path: str, wav_config_path: str) -> None:
    global _tokenizer, _model, _loaded
    logger.info("Loading AudioTokenizerV2 …")
    _tokenizer = AudioTokenizerV2(hf_model_id, wav_model_path, wav_config_path)
    logger.info("Loading language model %s …", hf_model_id)
    _model = AutoModelForCausalLM.from_pretrained(
        hf_model_id, torch_dtype="auto"
    ).to(_tokenizer.device)
    _loaded = True
    logger.info("Model ready on %s", _tokenizer.device)


def get_tokenizer() -> AudioTokenizerV2:
    if _tokenizer is None:
        raise RuntimeError("Model not loaded yet.")
    return _tokenizer


def get_model():
    if _model is None:
        raise RuntimeError("Model not loaded yet.")
    return _model


def is_loaded() -> bool:
    return _loaded

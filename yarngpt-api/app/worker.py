import queue
import logging
import threading
from app.audio import tensor_to_wav
from app.store import job_store
from app.schemas import TTSRequest

logger = logging.getLogger(__name__)

# Unbounded queue — guarded upstream by MAX_QUEUE_DEPTH in routes
_job_queue: queue.Queue = queue.Queue()
_stop_event = threading.Event()


def enqueue(job_id: str, request: TTSRequest) -> None:
    _job_queue.put((job_id, request))


def queue_depth() -> int:
    return _job_queue.qsize()


def _run() -> None:
    # Import here so the worker thread resolves the singleton after model.load()
    from app import model as model_module

    logger.info("Inference worker started.")
    while not _stop_event.is_set():
        try:
            job_id, req = _job_queue.get(timeout=1.0)
        except queue.Empty:
            continue

        logger.info("Processing job %s (lang=%s speaker=%s)", job_id, req.lang, req.speaker)
        job_store.set_processing(job_id)
        try:
            tokenizer = model_module.get_tokenizer()
            model = model_module.get_model()

            prompt = tokenizer.create_prompt(req.text, lang=req.lang, speaker_name=req.speaker)
            input_ids = tokenizer.tokenize_prompt(prompt)

            output = model.generate(
                input_ids=input_ids,
                temperature=req.temperature,
                repetition_penalty=req.repetition_penalty,
                max_length=req.max_length,
            )

            codes = tokenizer.get_codes(output)
            audio_tensor = tokenizer.get_audio(codes)
            wav_bytes = tensor_to_wav(audio_tensor)

            job_store.set_completed(job_id, wav_bytes)
            logger.info("Job %s completed (%d bytes)", job_id, len(wav_bytes))
        except Exception as exc:
            logger.exception("Job %s failed: %s", job_id, exc)
            job_store.set_failed(job_id, str(exc))
        finally:
            _job_queue.task_done()

    logger.info("Inference worker stopped.")


def start() -> threading.Thread:
    _stop_event.clear()
    t = threading.Thread(target=_run, name="inference-worker", daemon=True)
    t.start()
    return t


def stop() -> None:
    _stop_event.set()

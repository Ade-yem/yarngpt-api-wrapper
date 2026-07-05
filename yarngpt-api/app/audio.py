import io
import torch
import torchaudio


def tensor_to_wav(audio_tensor: torch.Tensor, sample_rate: int = 24000) -> bytes:
    """Convert a (1, N) audio tensor to raw WAV bytes."""
    if audio_tensor.ndim == 1:
        audio_tensor = audio_tensor.unsqueeze(0)
    buf = io.BytesIO()
    torchaudio.save(buf, audio_tensor.cpu(), sample_rate=sample_rate, format="wav")
    buf.seek(0)
    return buf.read()

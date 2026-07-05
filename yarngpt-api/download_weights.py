"""
Run once on the host to pre-download WavTokenizer weights into ./models/
before starting the API server or building the Docker image.

Usage:
    python download_weights.py
"""
import os
import sys
from pathlib import Path

try:
    import requests
    from tqdm import tqdm
except ImportError:
    print("Run: pip install requests tqdm")
    sys.exit(1)

DEST = Path("models")
DEST.mkdir(exist_ok=True)

FILES = {
    "wavtokenizer_mediumdata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml": (
        "https://huggingface.co/novateur/WavTokenizer-medium-speech-75token"
        "/resolve/main/wavtokenizer_mediumdata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml"
    ),
    "wavtokenizer_large_speech_320_24k.ckpt": (
        "https://huggingface.co/novateur/WavTokenizer-large-speech-75token"
        "/resolve/main/wavtokenizer_large_speech_320_24k.ckpt"
    ),
}


def download(url: str, dest: Path) -> None:
    if dest.exists():
        print(f"  already exists, skipping: {dest}")
        return
    print(f"  downloading {dest.name} …")
    resp = requests.get(url, stream=True)
    resp.raise_for_status()
    total = int(resp.headers.get("content-length", 0))
    with open(dest, "wb") as f, tqdm(total=total, unit="B", unit_scale=True) as bar:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
            bar.update(len(chunk))
    print(f"  saved: {dest}")


if __name__ == "__main__":
    for name, url in FILES.items():
        download(url, DEST / name)
    print("\nDone. Set WAV_MODEL_PATH and WAV_CONFIG_PATH to point at", DEST.resolve())

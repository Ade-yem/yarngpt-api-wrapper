# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

YarnGPT is a Nigerian-accented English text-to-speech model built on pure language modeling. It uses SmolLM2-360M as the base model and WavTokenizer for audio encoding/decoding.

HuggingFace model: `saheedniyi/YarnGPT2`

## Setup

```bash
pip install -r requirements.txt
# WavTokenizer weights must be downloaded separately (not in pip):
wget https://huggingface.co/novateur/WavTokenizer-medium-speech-75token/resolve/main/wavtokenizer_mediumdata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml
# Download wavtokenizer_large_speech_320_24k.ckpt from HuggingFace (novateur/WavTokenizer-large-speech-75token)
```

## Architecture

The repo has two separate usable surfaces:

**Root-level (notebook / research use):**
- `audiotokenizer.py` — core module with three tokenizer classes
- `default_speakers/` — JSON speaker profiles for English voices (idera, emma, onye, jude, osagie, tayo, zainab, joke, regina, remi, umar, chinenye, saheed)
- `default_speakers_local/` — JSON speaker profiles for Hausa/Igbo/Yoruba voices
- `notebooks/` — training and data preparation notebooks

**`python-wrapper/` (pip-installable package):**
- `yarngpt/core.py` — high-level `generate_speech()` and `load_model_and_tokenizer()` wrapping the root `AudioTokenizer`
- `pyproject.toml` — package definition for `yarngpt` v0.1.5
- Auto-downloads WavTokenizer weights to `~/.yarngpt/models/` on first use

## Tokenizer Class Hierarchy

All classes live in `audiotokenizer.py`:

- `AudioTokenizer` — base class; English-only, 12 preset voices, no language token in prompt
- `AudioTokenizerForLocal(AudioTokenizer)` — adds Hausa/Igbo/Yoruba support with uroman romanization and `<|lang|>` token in prompt
- `AudioTokenizerV2(AudioTokenizer)` — current main class combining English + local languages, plus ASR capability (`create_asr_prompt` / `get_asr_results`)

## Inference Pipeline

```python
audio_tokenizer = AudioTokenizerV2(tokenizer_path, wav_model_path, wav_config_path)
model = AutoModelForCausalLM.from_pretrained(tokenizer_path, torch_dtype="auto").to(audio_tokenizer.device)

prompt = audio_tokenizer.create_prompt(text, lang="english", speaker_name="idera")
input_ids = audio_tokenizer.tokenize_prompt(prompt)
output = model.generate(input_ids=input_ids, temperature=0.1, repetition_penalty=1.1, max_length=4000)
codes = audio_tokenizer.get_codes(output)
audio = audio_tokenizer.get_audio(codes)  # returns tensor, 24kHz
```

## Speaker JSON Format

Each speaker JSON has `text` (transcript string) and `words` (list of `{word, duration, codes}` dicts). The speaker's audio tokens are prepended to the prompt as a reference for voice cloning.

## Key Notes

- `AudioTokenizerV2.replace_tokens()` has a bug: it's missing `self` as the first parameter (defined as a plain function inside the class).
- Local language generation benefits from `num_beams=5`; English works better without beam search.
- Output audio is always 24kHz mono.
- `changed_tokens` in `AudioTokenizerV2` maps out-of-range token IDs to valid replacements — relevant when adding new audio tokens to the vocabulary.

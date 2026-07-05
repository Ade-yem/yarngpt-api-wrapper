FROM python:3.11-slim

WORKDIR /app

# System deps for torchaudio and audio processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsndfile1 \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (layer-cached unless requirements change)
COPY yarngpt-api/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the yarngpt core library (audiotokenizer + speaker profiles)
COPY yarngpt/audiotokenizer.py ./yarngpt/audiotokenizer.py
COPY yarngpt/default_speakers/ ./yarngpt/default_speakers/
COPY yarngpt/default_speakers_local/ ./yarngpt/default_speakers_local/

# Copy the API application
COPY yarngpt-api/app/ ./app/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

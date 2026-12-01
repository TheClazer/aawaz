FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 AAWAZ_DB=/data/aawaz.db HF_HOME=/models
COPY backend/requirements.txt backend/requirements-speech.txt backend/
ARG WITH_SPEECH=true
RUN pip install --no-cache-dir -r backend/requirements.txt \
 && if [ "$WITH_SPEECH" = "true" ]; then pip install --no-cache-dir -r backend/requirements-speech.txt; fi
# Download the speech model while building, so the first recording never waits on a download.
ARG WHISPER_MODEL=small
ENV AAWAZ_WHISPER_MODEL=${WHISPER_MODEL}
RUN if [ "$WITH_SPEECH" = "true" ]; then python -c "from faster_whisper import WhisperModel; WhisperModel('${WHISPER_MODEL}', device='cpu', compute_type='int8')"; fi
COPY backend backend
COPY frontend/dist frontend/dist
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health')"
CMD ["python", "-m", "uvicorn", "app.main:app", "--app-dir", "backend", "--host", "0.0.0.0", "--port", "8000"]

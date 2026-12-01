FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 AAWAZ_DB=/data/aawaz.db HF_HOME=/models
COPY backend/requirements.txt backend/requirements-speech.txt backend/
ARG WITH_SPEECH=true
RUN pip install --no-cache-dir -r backend/requirements.txt \
 && if [ "$WITH_SPEECH" = "true" ]; then pip install --no-cache-dir -r backend/requirements-speech.txt; fi
COPY backend backend
COPY frontend/dist frontend/dist
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--app-dir", "backend", "--host", "0.0.0.0", "--port", "8000"]

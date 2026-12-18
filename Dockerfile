FROM node:22-bookworm-slim AS frontend-build
WORKDIR /build
COPY frontend/package*.json ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
# Default image is deliberately lightweight; enable live extras only for private testing.
ARG INSTALL_LIVE=false
COPY requirements*.txt ./
RUN if [ "$INSTALL_LIVE" = "true" ]; then pip install --no-cache-dir -r requirements.txt; else pip install --no-cache-dir -r requirements-demo.txt; fi
COPY api ./api
COPY agent ./agent
COPY ingestion ./ingestion
COPY rules ./rules
COPY --from=frontend-build /build/dist ./frontend/dist
RUN useradd --create-home appuser && mkdir -p /app/data && chown -R appuser:appuser /app/data
USER appuser
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

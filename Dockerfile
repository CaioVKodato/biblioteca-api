# Imagem base do Docker Hub espelhada no ECR Public (evita limite de pulls do Docker Hub no CodeBuild)
FROM public.ecr.aws/docker/library/python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/CaioVKodato/biblioteca-api" \
      org.opencontainers.image.description="API REST de Biblioteca - TP1 Gerência de Configuração"

ARG APP_VERSION=dev
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_PATH=/data/biblioteca.db \
    APP_VERSION=${APP_VERSION}

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY wsgi.py .

RUN mkdir -p /data && useradd --create-home appuser && chown -R appuser /data /app
USER appuser

EXPOSE 5000
VOLUME ["/data"]

HEALTHCHECK --interval=30s --timeout=3s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "wsgi:app"]

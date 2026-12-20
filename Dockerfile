FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOST=0.0.0.0 \
    PORT=4173 \
    TINGDIAN_DATA_DIR=/app/data

WORKDIR /app

RUN addgroup --system app \
    && adduser --system --ingroup app --uid 10001 app

COPY --chown=app:app . .

RUN pip install --no-cache-dir -r requirements.txt

RUN mkdir -p /app/data/uploads /app/data/papers /app/data/library \
    && chown -R app:app /app/data

USER app

EXPOSE 4173

HEALTHCHECK --interval=30s --timeout=5s --start-period=8s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:4173/api/health', timeout=3)"

CMD ["python", "server.py"]

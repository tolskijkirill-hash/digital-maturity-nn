FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080 \
    DATABASE_PATH=/data/app.db
WORKDIR /app
COPY digital_maturity_mvp_railway.zip /tmp/source.zip
COPY pg_patch.py /tmp/pg_patch.py
COPY inn_precheck_patch.py /tmp/inn_precheck_patch.py
RUN apt-get update \
    && apt-get install -y --no-install-recommends unzip fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/* \
    && unzip -q /tmp/source.zip -d /tmp/source \
    && cp -a /tmp/source/digital_maturity_mvp/. /app/ \
    && python /tmp/pg_patch.py \
    && python /tmp/inn_precheck_patch.py \
    && rm -rf /tmp/source /tmp/source.zip /tmp/pg_patch.py /tmp/inn_precheck_patch.py \
    && pip install --no-cache-dir -r requirements.txt \
    && mkdir -p /data
EXPOSE 8080
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}"]


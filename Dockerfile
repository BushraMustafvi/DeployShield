FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system appgroup && \
    useradd --system --gid appgroup appuser

ARG SERVICE

COPY --chown=appuser:appgroup services/${SERVICE}/ /app/

COPY services/common/telemetry.py /app/telemetry.py
USER appuser

EXPOSE 8000

ENTRYPOINT ["python", "-m", "uvicorn"]
CMD ["main:app", "--host", "0.0.0.0", "--port", "8000"]

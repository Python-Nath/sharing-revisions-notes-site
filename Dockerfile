FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --no-create-home app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN mkdir -p instance uploads && chown -R app:app instance uploads matiere

USER app
EXPOSE 8000
CMD ["gunicorn", "--preload", "--workers", "2", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "app:app"]

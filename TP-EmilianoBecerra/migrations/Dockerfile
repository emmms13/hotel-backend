# Dockerfile
FROM python:3.11-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Exponer el puerto interno que usará Gunicorn
EXPOSE 5050

CMD ["gunicorn", "--config", "gunicorn_conf.py", "app:app"]
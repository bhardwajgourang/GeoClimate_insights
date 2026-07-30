# backend/Dockerfile
FROM python:3.11-slim

# Create app directory
WORKDIR /app

# Copy requirements and install
COPY backend/app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy app code
COPY backend/app /app/app

# Copy entrypoint (optional)
ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

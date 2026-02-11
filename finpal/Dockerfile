FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# System deps (optional)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your repo
COPY . .

# Hugging Face expects something listening on 7860
EXPOSE 7860

# Start FastAPI app (module:variable)
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]

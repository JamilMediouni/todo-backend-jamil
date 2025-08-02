FROM python:3.11-slim

# Installer les dépendances système nécessaires
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements/base.txt /app/base.txt

# Installer les dépendances Python
RUN pip install --no-cache-dir -r base.txt

COPY . /app

EXPOSE 8001

CMD ["uvicorn", "todo_backend.main:app", "--host", "0.0.0.0", "--port", "8001"]

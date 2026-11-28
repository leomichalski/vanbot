FROM python:3.10-slim

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    gnome-screenshot \
    python3-tk \
    dbus-x11 \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Instalar pacotes Python
RUN pip install --no-cache-dir \
    easyocr \
    numpy \
    openai \
    google-generativeai \
    pillow

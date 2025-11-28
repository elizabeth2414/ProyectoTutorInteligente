# Usar Python 3.11 como base
FROM python:3.11-slim

# Establecer directorio de trabajo
WORKDIR /app

# Variables de entorno
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Instalar dependencias del sistema necesarias para audio y procesamiento
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    make \
    libpq-dev \
    ffmpeg \
    libsndfile1 \
    portaudio19-dev \
    python3-dev \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Crear directorios necesarios
RUN mkdir -p /app/uploads/audios \
             /app/ai_models/vosk \
             /app/logs

# Copiar código de la aplicación
COPY . .

# Descargar modelo Vosk español (si no existe)
RUN if [ ! -d "/app/ai_models/vosk/vosk-model-es-0.42" ]; then \
        echo "Descargando modelo Vosk español..." && \
        cd /app/ai_models/vosk && \
        wget https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip && \
        unzip vosk-model-small-es-0.42.zip && \
        mv vosk-model-small-es-0.42 vosk-model-es-0.42 && \
        rm vosk-model-small-es-0.42.zip; \
    fi

# Exponer puerto
EXPOSE 8000

# Comando para iniciar la aplicación
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
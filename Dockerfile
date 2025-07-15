# Use Python base image for testing (change to nvidia/cuda for GPU support)
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3-opencv \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgtk-3-dev \
    libgl1-mesa-glx \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN python -m pip install --upgrade pip

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY zones.json .

# Create data directories
RUN mkdir -p data/input data/output models

# Set environment variables
ENV PYTHONPATH="/app/src"
ENV OPENCV_FFMPEG_CAPTURE_OPTIONS="rtsp_transport;tcp"

# Configurar permissões para acesso a dispositivos de vídeo
RUN groupadd -g 1000 video || true
RUN usermod -a -G video root || true

# Expose port for potential web interface
EXPOSE 8000

# Default command - versão interativa para teste
CMD ["python", "-c", "print('PharmaView Docker container is running!'); print('Para executar a aplicação, use:'); print('docker exec -it pharmaview-app python src/yolo_pharmacy_re_id_entry_exit.py'); import time; time.sleep(3600)"]

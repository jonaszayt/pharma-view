# 🚀 Guia de Deploy - PharmaView

## Opções de Deploy

### 1. Deploy Local (Desenvolvimento)

#### Pré-requisitos
- Python 3.9+
- CUDA 11.8+ (para GPU)
- Git

#### Passos
```bash
# Clone do repositório
git clone https://github.com/jonas13fer/pharma-view.git
cd pharma-view

# Execute o script de setup
chmod +x scripts/setup.sh
./scripts/setup.sh

# Configure suas variáveis
cp .env.example .env
# Edite o .env com suas configurações

# Execute a aplicação
python src/yolo_pharmacy_re_id_entry_exit.py
```

### 2. Deploy com Docker

#### Pré-requisitos
- Docker 20.10+
- Docker Compose 2.0+
- NVIDIA Container Toolkit (para GPU)

#### Setup NVIDIA Container Toolkit
```bash
# Ubuntu/Debian
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

#### Build e Execução
```bash
# Build da imagem
docker-compose build

# Execução em background
docker-compose up -d

# Visualizar logs
docker-compose logs -f pharmaview

# Parar serviços
docker-compose down
```

### 3. Deploy em Produção

#### Cloud Providers

##### AWS EC2 com GPU
```bash
# Instância recomendada: p3.2xlarge ou g4dn.xlarge
# AMI: Deep Learning AMI (Ubuntu)

# User Data Script
#!/bin/bash
apt-get update
apt-get install -y docker.io docker-compose
usermod -aG docker ubuntu

# Clone e setup
cd /home/ubuntu
git clone https://github.com/jonas13fer/pharma-view.git
cd pharma-view
docker-compose up -d
```

##### Google Cloud Platform
```bash
# VM com GPU
gcloud compute instances create pharmaview-instance \
    --machine-type=n1-standard-4 \
    --accelerator=count=1,type=nvidia-tesla-t4 \
    --image-family=pytorch-latest-gpu \
    --image-project=deeplearning-platform-release \
    --maintenance-policy=TERMINATE
```

##### Azure
```bash
# VM Size: Standard_NC6s_v3
az vm create \
    --resource-group pharmaview-rg \
    --name pharmaview-vm \
    --image UbuntuLTS \
    --size Standard_NC6s_v3 \
    --generate-ssh-keys
```

## Configurações de Produção

### 1. Variáveis de Ambiente
```bash
# .env para produção
APP_NAME=PharmaView
APP_VERSION=1.0.0
NODE_ENV=production

# Stream configuration
RTSP_URL=rtsp://user:pass@camera-ip:554/stream
RTSP_TIMEOUT=30

# Performance tuning
REID_BATCH_SIZE=16
YOLO_CONFIDENCE=0.6
GPU_MEMORY_FRACTION=0.8

# Logging
LOG_LEVEL=INFO
LOG_FILE=/app/logs/pharmaview.log

# Monitoring
PROMETHEUS_PORT=9090
GRAFANA_PORT=3000
```

### 2. Docker Compose para Produção
```yaml
version: '3.8'

services:
  pharmaview:
    build: .
    restart: always
    runtime: nvidia
    environment:
      - NVIDIA_VISIBLE_DEVICES=all
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    networks:
      - pharmaview-network
    healthcheck:
      test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:8000/health')"]
      interval: 30s
      timeout: 10s
      retries: 3

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - pharmaview
    networks:
      - pharmaview-network

  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    networks:
      - pharmaview-network

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin123
    networks:
      - pharmaview-network

networks:
  pharmaview-network:
    driver: bridge
```

### 3. Monitoramento e Logs

#### Prometheus Metrics
```python
# Adicionar ao código principal
from prometheus_client import Counter, Histogram, start_http_server

PROCESSED_FRAMES = Counter('frames_processed_total', 'Total processed frames')
DETECTION_TIME = Histogram('detection_duration_seconds', 'Time spent on detection')
PEOPLE_COUNT = Counter('people_detected_total', 'Total people detected')

# Iniciar servidor de métricas
start_http_server(8000)
```

#### Logging Configuration
```python
import logging
import logging.handlers

# Setup logging
log_formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# File handler with rotation
file_handler = logging.handlers.RotatingFileHandler(
    '/app/logs/pharmaview.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
file_handler.setFormatter(log_formatter)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(log_formatter)

# Configure logger
logger = logging.getLogger('pharmaview')
logger.setLevel(logging.INFO)
logger.addHandler(file_handler)
logger.addHandler(console_handler)
```

## Segurança

### 1. Configurações de Rede
```bash
# Firewall rules
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw allow 554/tcp   # RTSP
ufw enable
```

### 2. SSL/TLS
```nginx
# nginx.conf
server {
    listen 443 ssl;
    server_name pharmaview.example.com;
    
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    
    location / {
        proxy_pass http://pharmaview:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 3. Secrets Management
```bash
# Use Docker secrets em produção
echo "rtsp://user:pass@camera" | docker secret create rtsp_url -
```

## Backup e Recovery

### 1. Backup de Dados
```bash
# Script de backup diário
#!/bin/bash
DATE=$(date +%Y%m%d)
tar -czf /backup/pharmaview-data-$DATE.tar.gz /app/data
aws s3 cp /backup/pharmaview-data-$DATE.tar.gz s3://pharmaview-backups/
```

### 2. Recovery
```bash
# Restauração de backup
tar -xzf pharmaview-data-20250715.tar.gz -C /app/
docker-compose restart
```

## Troubleshooting

### Problemas Comuns

#### 1. GPU não detectada
```bash
# Verificar drivers NVIDIA
nvidia-smi

# Verificar container toolkit
docker run --rm --gpus all nvidia/cuda:11.8-base nvidia-smi
```

#### 2. Stream RTSP falhando
```bash
# Testar conexão
ffmpeg -i rtsp://user:pass@camera -t 10 test.mp4

# Verificar configuração
echo $OPENCV_FFMPEG_CAPTURE_OPTIONS
```

#### 3. Performance baixa
```bash
# Monitorar recursos
htop
nvidia-smi -l 1
iotop
```

## Manutenção

### 1. Updates
```bash
# Atualizar imagem
docker-compose pull
docker-compose up -d

# Backup antes de updates
./backup.sh
```

### 2. Limpeza
```bash
# Remover containers antigos
docker system prune -a

# Limpar logs antigos
find /app/logs -name "*.log" -mtime +30 -delete
```

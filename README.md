# � PharmaView - Sistema de Análise de Farmácia com Visão Computacional

Sistema avançado de análise de comportamento de clientes em farmácias usando **YOLO**, **Re-identificação** e **Rastreamento de Tempo de Permanência** em tempo real.

## 🚀 Funcionalidades

- **Detecção de Pessoas**: YOLOv8 para detecção precisa de pessoas
- **Re-identificação**: Sistema otimizado com GPU para identificar clientes únicos
- **Análise de Zonas**: Monitoramento de áreas específicas da farmácia
- **Tempo de Permanência**: Rastreamento de entrada/saída e tempo em cada zona
- **Streaming RTSP**: Suporte a câmeras IP em tempo real
- **Exportação de Dados**: Logs de eventos em formato CSV

## 🏗️ Estrutura do Projeto

```
pharma-view/
├── README.md                 # Documentação principal
├── LICENSE                   # Licença do projeto
├── .gitignore               # Arquivos a serem ignorados pelo Git
├── requirements.txt         # Dependências Python
├── Dockerfile              # Configuração Docker
├── docker-compose.yml      # Orquestração de serviços
├── .env.example            # Exemplo de variáveis de ambiente
├── zones.json              # Configuração de zonas de interesse
├── .github/                # Workflows do GitHub Actions
│   └── workflows/
│       ├── ci.yml          # Integração contínua
│       └── deploy.yml      # Deploy automático
├── src/                    # Código fonte principal
│   └── yolo_pharmacy_re_id_entry_exit.py  # Aplicação principal
├── models/                 # Modelos pré-treinados
│   ├── yolov8n.pt         # Modelo YOLO
│   └── osnet_x0_25_msmt17.onnx  # Modelo Re-ID
├── data/                   # Dados e resultados
│   ├── input/             # Vídeos de entrada
│   └── output/            # Logs CSV e resultados
└── docs/                   # Documentação adicional
```

## 🛠️ Tecnologias Utilizadas

**Core:**
- **Python 3.9+** - Linguagem principal
- **YOLOv8 (Ultralytics)** - Detecção e rastreamento de pessoas
- **OpenCV** - Processamento de vídeo e imagens
- **ONNX Runtime** - Inferência otimizada para Re-ID
- **PyTorch** - Framework de deep learning
- **NumPy** - Computação numérica

**Re-identificação:**
- **OSNet** - Modelo de re-identificação de pessoas
- **CUDA** - Aceleração GPU para inferência em lote

**Dados:**
- **CSV** - Exportação de logs de eventos
- **JSON** - Configuração de zonas

## 📋 Pré-requisitos

- Python 3.9+
- CUDA-compatible GPU (recomendado para melhor performance)
- Câmera IP com streaming RTSP ou arquivos de vídeo local

## 🚀 Instalação e Configuração

### 1. Dependências Python

```bash
pip install ultralytics opencv-python numpy torch onnxruntime-gpu
```

### 2. Modelos Necessários

- **YOLOv8**: Baixado automaticamente pela biblioteca Ultralytics
- **Re-ID Model**: `osnet_x0_25_msmt17.onnx` (deve ser colocado no diretório raiz)

### 3. Configuração de Zonas

Crie um arquivo `zones.json` para definir as áreas de interesse:

```json
{
  "zones": [
    {
      "id": "entrada",
      "points": [[100, 200], [300, 200], [300, 400], [100, 400]]
    },
    {
      "id": "medicamentos",
      "points": [[400, 300], [600, 300], [600, 500], [400, 500]]
    }
  ]
}
```

## 🚀 Início Rápido

### 1. Setup Automático
```bash
# Clone o repositório
git clone https://github.com/jonas13fer/pharma-view.git
cd pharma-view

# Execute o script de configuração
./scripts/setup.sh

# Baixe os modelos necessários
./scripts/download_models.sh
```

### 2. Configuração
```bash
# Copie e edite as configurações
cp .env.example .env
nano .env

# Configure suas zonas
nano zones.json
```

### 3. Execução
```bash
# Método 1: Python direto
python src/yolo_pharmacy_re_id_entry_exit.py

# Método 2: Docker
docker-compose up --build
```

## 📁 Estrutura Final do Projeto

```
pharma-view/
├── 📄 README.md                   # Este arquivo
├── 📄 LICENSE                     # Licença MIT
├── 📄 requirements.txt            # Dependências Python
├── 📄 Dockerfile                  # Container Docker
├── 📄 docker-compose.yml          # Orquestração Docker
├── 📄 .env.example               # Exemplo de configuração
├── 📄 zones.json                 # Configuração de zonas
├── 📁 .github/workflows/         # CI/CD GitHub Actions
├── 📁 src/                       # Código fonte
│   └── 📄 yolo_pharmacy_re_id_entry_exit.py
├── 📁 data/                      # Dados de entrada/saída
├── 📁 models/                    # Modelos ML
├── 📁 docs/                      # Documentação
├── 📁 tests/                     # Testes automatizados
└── 📁 scripts/                   # Scripts utilitários
```

## 🎯 Como Usar

### Execução Básica

```bash
python src/yolo_pharmacy_re_id_entry_exit.py
```

### Configuração de Stream

Edite as variáveis no arquivo principal:

```python
# Para câmera RTSP
stream_url = "rtsp://usuario:senha@ip:porta/cam/realmonitor?channel=3&subtype=0"

# Para arquivo local
stream_url = "path/to/your/video.mp4"

# Arquivo de configuração de zonas
zones_file = "zones.json"
```

### Parâmetros Ajustáveis

- **Confiança YOLO**: `conf=0.5` (linha de detecção)
- **Threshold Re-ID**: `similarity_threshold=0.85`
- **Timeout Gallery**: `gallery_timeout=120` segundos

## 📊 Saídas do Sistema

### 1. Visualização em Tempo Real
- Bounding boxes ao redor das pessoas detectadas
- IDs únicos para cada pessoa
- Zonas desenhadas na tela
- Pontos centrais de rastreamento

### 2. Log de Eventos (CSV)
Arquivo `dwell_events.csv` com estrutura:

| master_id | zone_id | event_type | timestamp |
|-----------|---------|------------|-----------|
| 1 | entrada | entry | 2025-07-15T14:30:00Z |
| 1 | entrada | exit | 2025-07-15T14:32:15Z |
| 1 | medicamentos | entry | 2025-07-15T14:32:16Z |

## 🔧 Componentes do Sistema

### 1. **ReIDHandler**
- Gerencia re-identificação de pessoas
- Otimizado para processamento em lote com GPU
- Mantém galeria de embeddings para reconhecimento

### 2. **ZoneManager**
- Carrega configuração de zonas do JSON
- Detecta quando pessoas entram/saem das zonas
- Desenha zonas na visualização

### 3. **DwellTracker**
- Registra eventos de entrada/saída
- Calcula tempo de permanência
- Exporta dados para análise posterior

## ⚡ Otimizações

- **GPU Acceleration**: CUDA para Re-ID inference
- **Batch Processing**: Múltiplas detecções processadas simultaneamente
- **Memory Management**: Gallery timeout para liberar memória
- **TCP Transport**: Configuração otimizada para streams RTSP

## 🐳 Docker

### Execução com Docker Compose

```bash
# Build e execução
docker-compose up --build

# Em background
docker-compose up -d

# Visualizar logs
docker-compose logs -f pharmaview

# Parar
docker-compose down
```

### Build manual

```bash
# Build da imagem
docker build -t pharmaview .

# Execução com GPU
docker run --gpus all -v $(pwd)/data:/app/data pharmaview
```

## 📈 Análise de Performance

- **FPS**: Depende da resolução e hardware
- **Latência**: ~50-100ms por frame (com GPU)
- **Precisão Re-ID**: >85% similaridade padrão
- **Memória**: ~2-4GB VRAM (dependendo do batch size)

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🚨 Controles

- **'q'**: Sair da aplicação
- **ESC**: Fechar visualização

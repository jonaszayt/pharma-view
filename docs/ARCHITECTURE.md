# 🏗️ Arquitetura do Sistema PharmaView

## Visão Geral

O PharmaView é um sistema de análise de comportamento em tempo real que utiliza técnicas avançadas de visão computacional para monitorar e analisar o movimento de clientes em farmácias.

## Componentes Principais

### 1. Pipeline de Processamento

```
Entrada → YOLO Detection → Re-ID → Zone Analysis → Event Logging
   ↓           ↓             ↓          ↓            ↓
Stream      Bounding      Person     Zone Entry/  CSV Export
RTSP/File    Boxes        Tracking   Exit Events
```

### 2. Módulos do Sistema

#### **Detection Module (YOLO)**
- **Responsabilidade**: Detectar pessoas nos frames
- **Tecnologia**: YOLOv8n da Ultralytics
- **Saída**: Bounding boxes e coordenadas
- **Performance**: ~30-60 FPS (dependendo do hardware)

#### **Re-identification Module**
- **Responsabilidade**: Manter identidade consistente das pessoas
- **Tecnologia**: OSNet com ONNX Runtime
- **Otimizações**: 
  - Processamento em lote (batch inference)
  - GPU acceleration (CUDA)
  - Gallery management com timeout
- **Similaridade**: Threshold configurável (padrão: 85%)

#### **Zone Management**
- **Responsabilidade**: Definir e monitorar áreas de interesse
- **Configuração**: JSON com polígonos
- **Funcionalidades**:
  - Point-in-polygon testing
  - Visualização em tempo real
  - Múltiplas zonas simultâneas

#### **Event Tracking**
- **Responsabilidade**: Registrar entrada/saída de zonas
- **Dados coletados**:
  - ID da pessoa
  - Zona
  - Tipo de evento (entry/exit)
  - Timestamp
- **Formato de saída**: CSV

## Fluxo de Dados

### 1. Inicialização
```python
# Carregamento dos modelos
model = YOLO("yolov8n.pt")
reid_handler = ReIDHandler("osnet_x0_25_msmt17.onnx")
zone_manager = ZoneManager("zones.json")
dwell_tracker = DwellTracker()
```

### 2. Loop Principal
```python
for frame in video_stream:
    # 1. Detecção YOLO
    results = model.track(frame, persist=True)
    
    # 2. Re-identificação
    master_id_map = reid_handler.update(frame, tracker_ids, boxes)
    
    # 3. Análise de zonas
    for person in detected_people:
        zone = zone_manager.check_point_in_zones(person.center)
        dwell_tracker.update(person.master_id, zone)
    
    # 4. Visualização
    draw_annotations(frame)
```

## Estrutura de Classes

### ReIDHandler
```python
class ReIDHandler:
    def __init__(self, model_path, similarity_threshold, gallery_timeout)
    def _preprocess_batch(self, person_crops)
    def _get_embeddings_batch(self, person_crops)
    def _cosine_similarity(self, emb1, emb2)
    def update(self, frame, track_ids, boxes)
```

### ZoneManager
```python
class ZoneManager:
    def __init__(self, json_path)
    def _load_zones_from_json(self, json_path)
    def check_point_in_zones(self, cx, cy)
    def draw_zones(self, frame)
```

### DwellTracker
```python
class DwellTracker:
    def __init__(self)
    def update(self, oid, current_zone_id)
    def save_event_log_to_csv(self, output_path)
```

## Otimizações Implementadas

### 1. Performance
- **Batch Processing**: Re-ID processa múltiplas detecções simultaneamente
- **GPU Acceleration**: CUDA para inferência mais rápida
- **Memory Management**: Gallery timeout evita vazamentos de memória

### 2. Estabilidade
- **Error Handling**: Tratamento de falhas de conexão RTSP
- **Graceful Shutdown**: Finalização limpa com export de dados
- **Timeout Management**: Liberação automática de recursos

### 3. Escalabilidade
- **Modular Design**: Componentes independentes e reutilizáveis
- **Configuration-driven**: Parâmetros ajustáveis via arquivo
- **Docker Support**: Containerização para deploy

## Considerações Técnicas

### Hardware Recomendado
- **CPU**: Intel i5/AMD Ryzen 5 ou superior
- **GPU**: NVIDIA GTX 1060 / RTX 3060 ou superior (4GB+ VRAM)
- **RAM**: 8GB+ (16GB recomendado)
- **Storage**: SSD para melhor I/O

### Limitações Conhecidas
- **Oclusão**: Dificuldade em cenários com muita sobreposição
- **Iluminação**: Performance reduzida em condições de baixa luz
- **Resolução**: Melhor performance com resoluções 720p-1080p

### Futuras Melhorias
- **Database Integration**: PostgreSQL para dados históricos
- **Web Dashboard**: Interface web para monitoramento
- **Analytics Module**: Estatísticas e relatórios avançados
- **Multi-camera Support**: Sincronização entre múltiplas câmeras

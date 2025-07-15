# Diretório para modelos pré-treinados

## Modelos necessários:

1. **YOLOv8**: `yolov8n.pt`
   - Baixado automaticamente pela biblioteca Ultralytics na primeira execução

2. **Re-ID Model**: `osnet_x0_25_msmt17.onnx`
   - Baixe de: https://github.com/KaiyangZhou/deep-person-reid
   - Coloque na raiz do projeto (não neste diretório)

## Estrutura:
```
models/
├── README.md           # Este arquivo
├── yolov8n.pt         # Modelo YOLO (baixado automaticamente)
└── custom/            # Modelos customizados (futuro)
```

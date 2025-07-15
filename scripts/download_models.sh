#!/bin/bash

echo "⬇️  Script de Download de Modelos - PharmaView"
echo "=============================================="

# Criar diretório de modelos se não existir
mkdir -p models

# YOLOv8 será baixado automaticamente pela Ultralytics
echo "✅ YOLOv8 será baixado automaticamente na primeira execução"

# Download do modelo Re-ID (OSNet)
echo "📥 Baixando modelo Re-ID OSNet..."

# Verificar se wget está disponível
if command -v wget &> /dev/null; then
    DOWNLOAD_CMD="wget"
elif command -v curl &> /dev/null; then
    DOWNLOAD_CMD="curl -O"
else
    echo "❌ wget ou curl necessário para download"
    exit 1
fi

# URLs dos modelos (exemplo - ajustar conforme necessário)
OSNET_URL="https://github.com/KaiyangZhou/deep-person-reid/releases/download/v1.0.0/osnet_x0_25_msmt17.onnx"

# Verificar se modelo já existe
if [ ! -f "osnet_x0_25_msmt17.onnx" ]; then
    echo "📥 Baixando OSNet..."
    
    # Tentar download (ajustar URL conforme disponibilidade)
    if [ "$DOWNLOAD_CMD" = "wget" ]; then
        wget -O osnet_x0_25_msmt17.onnx "$OSNET_URL" 2>/dev/null
    else
        curl -L -o osnet_x0_25_msmt17.onnx "$OSNET_URL" 2>/dev/null
    fi
    
    # Verificar se download foi bem-sucedido
    if [ -f "osnet_x0_25_msmt17.onnx" ] && [ -s "osnet_x0_25_msmt17.onnx" ]; then
        echo "✅ Modelo OSNet baixado com sucesso!"
    else
        echo "❌ Falha no download automático do modelo OSNet"
        echo ""
        echo "📋 Download manual necessário:"
        echo "1. Acesse: https://github.com/KaiyangZhou/deep-person-reid"
        echo "2. Baixe o modelo: osnet_x0_25_msmt17.onnx"
        echo "3. Coloque na raiz do projeto: $(pwd)/osnet_x0_25_msmt17.onnx"
        echo ""
        echo "🔗 Alternativas:"
        echo "- TorchReID: https://github.com/KaiyangZhou/deep-person-reid"
        echo "- Model Zoo: https://kaiyangzhou.github.io/deep-person-reid/MODEL_ZOO"
        rm -f osnet_x0_25_msmt17.onnx  # Remove arquivo vazio se houver
    fi
else
    echo "✅ Modelo OSNet já existe"
fi

# Verificar tamanho dos arquivos
echo ""
echo "📊 Status dos modelos:"
echo "======================"

if [ -f "osnet_x0_25_msmt17.onnx" ]; then
    size=$(du -h osnet_x0_25_msmt17.onnx | cut -f1)
    echo "✅ osnet_x0_25_msmt17.onnx: $size"
else
    echo "❌ osnet_x0_25_msmt17.onnx: Não encontrado"
fi

if [ -f "models/yolov8n.pt" ]; then
    size=$(du -h models/yolov8n.pt | cut -f1)
    echo "✅ yolov8n.pt: $size"
else
    echo "⏳ yolov8n.pt: Será baixado na primeira execução"
fi

echo ""
echo "🎉 Setup de modelos concluído!"

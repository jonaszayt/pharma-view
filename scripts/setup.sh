#!/bin/bash

echo "🏪 PharmaView - Setup Script"
echo "=============================="

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 não encontrado. Por favor, instale Python 3.9+"
    exit 1
fi

# Verificar versão do Python
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "✅ Python $python_version encontrado"

# Criar ambiente virtual se não existir
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
fi

# Ativar ambiente virtual
echo "🔧 Ativando ambiente virtual..."
source venv/bin/activate

# Atualizar pip
echo "⬆️  Atualizando pip..."
pip install --upgrade pip

# Instalar dependências
echo "📋 Instalando dependências..."
pip install -r requirements.txt

# Verificar se CUDA está disponível
echo "🔍 Verificando suporte CUDA..."
python3 -c "import torch; print('✅ CUDA disponível:', torch.cuda.is_available())"

# Criar diretórios necessários
echo "📁 Criando diretórios..."
mkdir -p data/input
mkdir -p data/output
mkdir -p models

# Baixar modelo Re-ID se não existir
if [ ! -f "osnet_x0_25_msmt17.onnx" ]; then
    echo "⬇️  Baixando modelo Re-ID..."
    echo "❗ ATENÇÃO: Você precisa baixar manualmente o modelo osnet_x0_25_msmt17.onnx"
    echo "   Link: https://github.com/KaiyangZhou/deep-person-reid"
fi

# Copiar arquivo de exemplo de configuração
if [ ! -f ".env" ]; then
    echo "⚙️  Criando arquivo de configuração..."
    cp .env.example .env
    echo "✅ Arquivo .env criado. Edite-o com suas configurações."
fi

echo ""
echo "🎉 Setup concluído!"
echo ""
echo "📋 Próximos passos:"
echo "1. Edite o arquivo .env com suas configurações"
echo "2. Baixe o modelo Re-ID: osnet_x0_25_msmt17.onnx"
echo "3. Configure suas zonas no arquivo zones.json"
echo "4. Execute: python src/yolo_pharmacy_re_id_entry_exit.py"
echo ""
echo "🐳 Para usar Docker:"
echo "   docker-compose up --build"

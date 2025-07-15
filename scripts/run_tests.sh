#!/bin/bash

echo "🧪 Executando testes do PharmaView"
echo "=================================="

# Ativar ambiente virtual se existir
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Ambiente virtual ativado"
fi

# Verificar se pytest está instalado
if ! command -v pytest &> /dev/null; then
    echo "📦 Instalando pytest..."
    pip install pytest pytest-cov
fi

# Executar testes
echo "🏃 Executando testes..."
pytest tests/ -v --tb=short

# Executar testes com cobertura
echo "📊 Executando testes com cobertura..."
pytest tests/ --cov=src/ --cov-report=html --cov-report=term

echo "✅ Testes concluídos!"
echo "📄 Relatório de cobertura: htmlcov/index.html"

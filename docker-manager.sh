#!/bin/bash

echo "🐳 PharmaView Docker Manager"
echo "============================="

# Função para mostrar ajuda
show_help() {
    echo "Uso: $0 [comando]"
    echo ""
    echo "Comandos disponíveis:"
    echo "  build       - Constroi a imagem Docker"
    echo "  run         - Executa o container"
    echo "  run-camera  - Executa o container com acesso à câmera"
    echo "  test        - Executa testes básicos"
    echo "  test-camera - Testa acesso à câmera"
    echo "  shell       - Abre shell interativo no container"
    echo "  stop        - Para o container"
    echo "  clean       - Remove container e imagem"
    echo "  logs        - Mostra logs do container"
    echo "  help        - Mostra esta ajuda"
    echo ""
    echo "Exemplos:"
    echo "  $0 build        # Constroi a imagem"
    echo "  $0 run-camera   # Executa com câmera"
    echo "  $0 test-camera  # Testa câmera"
}

# Verificar se Docker está rodando
check_docker() {
    if ! sudo docker info > /dev/null 2>&1; then
        echo "❌ Docker não está rodando ou não há permissão"
        echo "   Tente: sudo systemctl start docker"
        exit 1
    fi
}

# Construir imagem
build_image() {
    echo "🔨 Construindo imagem PharmaView..."
    sudo docker build -t pharmaview .
    
    if [ $? -eq 0 ]; then
        echo "✅ Imagem construída com sucesso!"
    else
        echo "❌ Falha na construção da imagem"
        exit 1
    fi
}

# Executar container
run_container() {
    echo "🚀 Executando container PharmaView..."
    
    # Para container se já estiver rodando
    sudo docker stop pharmaview-app 2>/dev/null
    sudo docker rm pharmaview-app 2>/dev/null
    
    # Executar novo container
    sudo docker run -d \
        --name pharmaview-app \
        -v $(pwd)/data:/app/data \
        -v $(pwd)/zones.json:/app/zones.json \
        pharmaview
    
    if [ $? -eq 0 ]; then
        echo "✅ Container iniciado com sucesso!"
        echo "📋 Nome: pharmaview-app"
        echo "🔍 Status: $(sudo docker ps --filter name=pharmaview-app --format "table {{.Status}}")"
    else
        echo "❌ Falha ao iniciar container"
        exit 1
    fi
}

# Executar container com acesso à câmera
run_container_camera() {
    echo "🚀 Executando container PharmaView com acesso à câmera..."
    
    # Para container se já estiver rodando
    sudo docker stop pharmaview-app 2>/dev/null
    sudo docker rm pharmaview-app 2>/dev/null
    
    # Verificar se dispositivos de câmera existem
    if [ ! -e /dev/video0 ]; then
        echo "⚠️  Dispositivo /dev/video0 não encontrado"
        echo "   Verifique se a câmera está conectada"
        read -p "   Continuar mesmo assim? (y/N): " choice
        if [[ ! "$choice" =~ ^[Yy]$ ]]; then
            echo "❌ Operação cancelada"
            exit 1
        fi
    fi
    
    # Executar container com acesso à câmera
    sudo docker run -d \
        --name pharmaview-app \
        --device=/dev/video0:/dev/video0 \
        --device=/dev/video1:/dev/video1 \
        --privileged \
        -e DISPLAY=$DISPLAY \
        -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
        -v $(pwd)/data:/app/data \
        -v $(pwd)/zones.json:/app/zones.json \
        pharmaview
    
    if [ $? -eq 0 ]; then
        echo "✅ Container com câmera iniciado com sucesso!"
        echo "📋 Nome: pharmaview-app"
        echo "🎥 Dispositivos: /dev/video0, /dev/video1"
        echo "🔍 Status: $(sudo docker ps --filter name=pharmaview-app --format "table {{.Status}}")"
        echo ""
        echo "💡 Para testar a câmera:"
        echo "   $0 test-camera"
    else
        echo "❌ Falha ao iniciar container com câmera"
        exit 1
    fi
}

# Executar testes
run_tests() {
    echo "🧪 Executando testes no container..."
    
    # Verificar se container está rodando
    if ! sudo docker ps | grep -q pharmaview-app; then
        echo "⚠️  Container não está rodando. Iniciando..."
        run_container
        sleep 3
    fi
    
    echo "📋 Teste de ambiente:"
    sudo docker exec pharmaview-app python src/test_environment.py
    
    echo ""
    echo "📋 Teste simples:"
    sudo docker exec pharmaview-app python src/simple_test.py
}

# Testar acesso à câmera
test_camera() {
    echo "🎥 Testando acesso à câmera..."
    
    # Verificar se container está rodando
    if ! sudo docker ps | grep -q pharmaview-app; then
        echo "❌ Container não está rodando"
        echo "   Execute primeiro: $0 run-camera"
        exit 1
    fi
    
    echo "🔍 Executando teste de câmera..."
    sudo docker exec -it pharmaview-app python src/test_camera.py
}

# Shell interativo
open_shell() {
    echo "🔧 Abrindo shell no container..."
    
    if ! sudo docker ps | grep -q pharmaview-app; then
        echo "⚠️  Container não está rodando. Iniciando..."
        run_container
        sleep 3
    fi
    
    sudo docker exec -it pharmaview-app /bin/bash
}

# Parar container
stop_container() {
    echo "⏹️  Parando container..."
    sudo docker stop pharmaview-app
    sudo docker rm pharmaview-app
    echo "✅ Container parado"
}

# Limpeza
clean_all() {
    echo "🧹 Limpando containers e imagens..."
    sudo docker stop pharmaview-app 2>/dev/null
    sudo docker rm pharmaview-app 2>/dev/null
    sudo docker rmi pharmaview 2>/dev/null
    echo "✅ Limpeza concluída"
}

# Mostrar logs
show_logs() {
    echo "📄 Logs do container:"
    sudo docker logs pharmaview-app
}

# Verificar Docker
check_docker

# Processar comando
case "${1:-help}" in
    build)
        build_image
        ;;
    run)
        run_container
        ;;
    run-camera)
        run_container_camera
        ;;
    test)
        run_tests
        ;;
    test-camera)
        test_camera
        ;;
    shell)
        open_shell
        ;;
    stop)
        stop_container
        ;;
    clean)
        clean_all
        ;;
    logs)
        show_logs
        ;;
    help|*)
        show_help
        ;;
esac

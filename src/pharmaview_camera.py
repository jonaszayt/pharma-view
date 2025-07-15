#!/usr/bin/env python3
"""
Versão adaptada do PharmaView para uso com câmera local
Detecta automaticamente câmera disponível ou usa configuração RTSP
"""
import os
import cv2
import json
import time
import sys

# Importar módulo principal
sys.path.append('/app/src')
from yolo_pharmacy_re_id_entry_exit import run_analysis

def detect_camera():
    """Detecta câmera local disponível"""
    print("🔍 Detectando câmera local...")
    
    # Testar câmeras USB (índices 0-3)
    for i in range(4):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                height, width = frame.shape[:2]
                print(f"✅ Câmera {i} detectada! Resolução: {width}x{height}")
                cap.release()
                return i
        cap.release()
    
    print("❌ Nenhuma câmera local encontrada")
    return None

def get_stream_source():
    """Determina a fonte de vídeo a ser usada"""
    
    # Verificar variável de ambiente
    stream_env = os.getenv('STREAM_SOURCE')
    if stream_env:
        print(f"📡 Usando fonte configurada: {stream_env}")
        return stream_env
    
    # Detectar câmera local
    camera_index = detect_camera()
    if camera_index is not None:
        response = input(f"🎥 Usar câmera local {camera_index}? (Y/n): ").lower()
        if response in ['', 'y', 'yes', 's', 'sim']:
            return camera_index
    
    # Usar RTSP padrão
    print("📡 Usando stream RTSP padrão...")
    return (
        "rtsp://eduardo:Farmacia@123"
        "@crzloja0102.ddns-intelbras.com.br:554/"
        "cam/realmonitor?channel=3&subtype=0"
    )

def main():
    """Função principal"""
    print("🏥 PharmaView - Análise Inteligente de Farmácia")
    print("=" * 50)
    
    # Configurações
    zones_file = "/app/zones.json"
    
    # Verificar se arquivo de zonas existe
    if not os.path.exists(zones_file):
        print(f"❌ Arquivo de zonas não encontrado: {zones_file}")
        return
    
    # Determinar fonte de vídeo
    stream_source = get_stream_source()
    print(f"🎯 Fonte de vídeo: {stream_source}")
    
    try:
        # Executar análise
        run_analysis(stream_source, zones_file)
    except KeyboardInterrupt:
        print("\n⏹️  Análise interrompida pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro durante análise: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

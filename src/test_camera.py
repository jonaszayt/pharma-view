#!/usr/bin/env python3
"""
Script de teste para verificar acesso à câmera no Docker
"""
import cv2
import os
import sys

def test_camera_access():
    """Testa diferentes formas de acesso à câmera"""
    print("🔍 Testando acesso à câmera...")
    
    # Teste 1: Câmera USB (índices 0-3)
    print("\n1. Testando câmeras USB...")
    for i in range(4):
        print(f"   Tentando câmera {i}...")
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                height, width = frame.shape[:2]
                print(f"   ✅ Câmera {i} funcionando! Resolução: {width}x{height}")
                cap.release()
                return i
            else:
                print(f"   ❌ Câmera {i} abriu mas não conseguiu ler frame")
        else:
            print(f"   ❌ Câmera {i} não disponível")
        cap.release()
    
    # Teste 2: V4L2 (Video4Linux2)
    print("\n2. Testando V4L2...")
    for i in range(4):
        device_path = f"/dev/video{i}"
        if os.path.exists(device_path):
            print(f"   Dispositivo encontrado: {device_path}")
            cap = cv2.VideoCapture(i, cv2.CAP_V4L2)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    height, width = frame.shape[:2]
                    print(f"   ✅ V4L2 {device_path} funcionando! Resolução: {width}x{height}")
                    cap.release()
                    return f"v4l2:{i}"
            cap.release()
    
    print("\n❌ Nenhuma câmera encontrada!")
    return None

def list_video_devices():
    """Lista dispositivos de vídeo disponíveis"""
    print("\n📹 Dispositivos de vídeo disponíveis:")
    
    # Listar dispositivos /dev/video*
    video_devices = []
    for i in range(10):
        device_path = f"/dev/video{i}"
        if os.path.exists(device_path):
            video_devices.append(device_path)
            print(f"   {device_path}")
    
    if not video_devices:
        print("   Nenhum dispositivo /dev/video* encontrado")
    
    return video_devices

def test_rtsp_stream():
    """Testa stream RTSP (exemplo)"""
    print("\n📡 Testando capacidade RTSP...")
    
    # Stream de teste público (se disponível)
    test_streams = [
        "rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mov"
    ]
    
    for stream in test_streams:
        print(f"   Testando: {stream}")
        cap = cv2.VideoCapture(stream, cv2.CAP_FFMPEG)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print("   ✅ RTSP funcionando!")
                cap.release()
                return True
        cap.release()
    
    print("   ℹ️  RTSP não testado (sem streams públicos disponíveis)")
    return False

def main():
    """Função principal de teste"""
    print("🐋 PharmaView - Teste de Câmera no Docker")
    print("=" * 50)
    
    # Informações do sistema
    print(f"Python: {sys.version}")
    print(f"OpenCV: {cv2.__version__}")
    print(f"Usuário: {os.getenv('USER', 'desconhecido')}")
    
    # Listar dispositivos
    list_video_devices()
    
    # Testar acesso
    camera_index = test_camera_access()
    
    # Testar RTSP
    test_rtsp_stream()
    
    if camera_index is not None:
        print(f"\n✅ Sucesso! Use a câmera: {camera_index}")
        print("\nPara usar na aplicação principal, modifique:")
        print("   stream_url = 0  # ou o índice encontrado")
    else:
        print("\n❌ Nenhuma câmera funcional encontrada")
        print("\nVerifique:")
        print("   - Câmera conectada?")
        print("   - Permissões de acesso?")
        print("   - Docker com --device /dev/video0?")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Script de teste para verificar se o ambiente Docker está funcionando
"""

import sys
import os

def test_environment():
    """Testa o ambiente e dependências"""
    print("🧪 Testando ambiente PharmaView...")
    print("=" * 50)
    
    # Teste 1: Python
    print(f"✅ Python: {sys.version}")
    
    # Teste 2: Importações básicas
    try:
        import numpy as np
        print(f"✅ NumPy: {np.__version__}")
    except ImportError as e:
        print(f"❌ NumPy: {e}")
        return False
    
    try:
        import cv2
        print(f"✅ OpenCV: {cv2.__version__}")
    except ImportError as e:
        print(f"❌ OpenCV: {e}")
        return False
    
    try:
        import torch
        print(f"✅ PyTorch: {torch.__version__}")
        print(f"   CUDA disponível: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"   GPU: {torch.cuda.get_device_name()}")
    except ImportError as e:
        print(f"❌ PyTorch: {e}")
        return False
    
    try:
        from ultralytics import YOLO
        print("✅ Ultralytics YOLO: Disponível")
    except ImportError as e:
        print(f"❌ Ultralytics: {e}")
        return False
    
    try:
        import onnxruntime
        print(f"✅ ONNX Runtime: {onnxruntime.__version__}")
        providers = onnxruntime.get_available_providers()
        print(f"   Providers: {', '.join(providers)}")
    except ImportError as e:
        print(f"❌ ONNX Runtime: {e}")
        return False
    
    # Teste 3: Arquivos de configuração
    print("\n📁 Verificando arquivos...")
    
    files_to_check = [
        'zones.json',
        'src/yolo_pharmacy_re_id_entry_exit.py'
    ]
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            print(f"✅ {file_path}: Encontrado")
        else:
            print(f"❌ {file_path}: Não encontrado")
    
    # Teste 4: Diretórios
    dirs_to_check = ['data', 'data/input', 'data/output', 'models']
    
    for dir_path in dirs_to_check:
        if os.path.exists(dir_path):
            print(f"✅ {dir_path}/: Encontrado")
        else:
            print(f"❌ {dir_path}/: Não encontrado")
    
    print("\n🎉 Teste de ambiente concluído!")
    return True

if __name__ == "__main__":
    test_environment()

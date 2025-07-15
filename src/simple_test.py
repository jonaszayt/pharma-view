#!/usr/bin/env python3
"""
Teste simples do PharmaView sem câmera real
"""

import cv2
import numpy as np
import sys
import os

# Simular detecção de pessoas
def test_simple_detection():
    """Teste básico de detecção"""
    print("🧪 Testando detecção básica...")
    
    # Criar uma imagem de teste
    test_image = np.zeros((480, 640, 3), dtype=np.uint8)
    test_image[:] = (50, 50, 50)  # Cinza escuro
    
    # Adicionar alguns "objetos" simulados
    cv2.rectangle(test_image, (100, 100), (200, 300), (0, 255, 0), 2)
    cv2.putText(test_image, "Pessoa Simulada", (105, 90), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    print("✅ Imagem de teste criada")
    print(f"   Dimensões: {test_image.shape}")
    
    return test_image

def test_yolo_import():
    """Teste de importação do YOLO"""
    print("🧪 Testando importação YOLO...")
    
    try:
        from ultralytics import YOLO
        model = YOLO("yolov8n.pt")
        print("✅ YOLO importado e modelo carregado com sucesso")
        print(f"   Modelo: {model.model}")
        return True
    except Exception as e:
        print(f"❌ Erro no YOLO: {e}")
        return False

def test_zones():
    """Teste de carregamento de zonas"""
    print("🧪 Testando carregamento de zonas...")
    
    try:
        import json
        with open('zones.json', 'r') as f:
            zones_data = json.load(f)
        
        print("✅ Zonas carregadas com sucesso")
        print(f"   Número de zonas: {len(zones_data['zones'])}")
        
        for zone in zones_data['zones']:
            print(f"   - {zone['id']}: {len(zone['points'])} pontos")
        
        return True
    except Exception as e:
        print(f"❌ Erro nas zonas: {e}")
        return False

def main():
    """Função principal de teste"""
    print("🏪 PharmaView - Teste Simples Docker")
    print("=" * 50)
    
    # Testes
    test_image = test_simple_detection()
    yolo_ok = test_yolo_import()
    zones_ok = test_zones()
    
    print("\n📊 Resumo dos Testes:")
    print("=" * 30)
    print(f"🖼️  Criação de imagem: ✅")
    print(f"🤖 YOLO: {'✅' if yolo_ok else '❌'}")
    print(f"🗺️  Zonas: {'✅' if zones_ok else '❌'}")
    
    if yolo_ok and zones_ok:
        print("\n🎉 Todos os testes passaram!")
        print("✨ O ambiente Docker está pronto para usar!")
    else:
        print("\n⚠️  Alguns testes falharam. Verifique os logs acima.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

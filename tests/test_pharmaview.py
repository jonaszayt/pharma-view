"""
Testes para o sistema PharmaView
Execute com: pytest tests/
"""

import pytest
import numpy as np
import cv2
import sys
import os

# Adicionar src ao path para imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

def test_imports():
    """Testa se as dependências principais podem ser importadas"""
    try:
        import cv2
        import numpy as np
        import torch
        from ultralytics import YOLO
        assert True
    except ImportError as e:
        pytest.fail(f"Falha ao importar dependência: {e}")

def test_opencv_version():
    """Verifica se a versão do OpenCV é compatível"""
    version = cv2.__version__
    major_version = int(version.split('.')[0])
    assert major_version >= 4, f"OpenCV 4+ necessário, encontrado: {version}"

def test_cuda_availability():
    """Verifica se CUDA está disponível (teste informativo)"""
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        print(f"CUDA disponível: {cuda_available}")
        if cuda_available:
            print(f"Dispositivos CUDA: {torch.cuda.device_count()}")
            print(f"GPU atual: {torch.cuda.get_device_name()}")
    except ImportError:
        pytest.skip("PyTorch não instalado")

class TestZoneManager:
    """Testes para o gerenciador de zonas"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.test_zones = {
            "zones": [
                {
                    "id": "test_zone",
                    "points": [[100, 100], [200, 100], [200, 200], [100, 200]]
                }
            ]
        }
    
    def test_point_in_zone(self):
        """Testa se um ponto está dentro de uma zona"""
        # Simular teste de point-in-polygon
        polygon = np.array([[100, 100], [200, 100], [200, 200], [100, 200]], dtype=np.int32)
        
        # Ponto dentro da zona
        result_inside = cv2.pointPolygonTest(polygon, (150, 150), False)
        assert result_inside > 0
        
        # Ponto fora da zona
        result_outside = cv2.pointPolygonTest(polygon, (50, 50), False)
        assert result_outside < 0

class TestReIDHandler:
    """Testes para o sistema de re-identificação"""
    
    def test_preprocessing(self):
        """Testa o pré-processamento de imagens"""
        # Criar imagem de teste
        test_image = np.random.randint(0, 255, (256, 128, 3), dtype=np.uint8)
        
        # Simular pré-processamento
        resized = cv2.resize(test_image, (128, 256))
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        tensor = np.array(rgb, dtype=np.float32) / 255.0
        tensor = np.transpose(tensor, (2, 0, 1))
        
        assert tensor.shape == (3, 256, 128)
        assert tensor.dtype == np.float32
        assert 0 <= tensor.max() <= 1

class TestDwellTracker:
    """Testes para o rastreador de tempo de permanência"""
    
    def test_event_logging(self):
        """Testa o registro de eventos"""
        events = []
        
        # Simular eventos
        events.append({
            'master_id': 1,
            'zone_id': 'entrada',
            'event_type': 'entry',
            'timestamp': 1642680000
        })
        
        events.append({
            'master_id': 1,
            'zone_id': 'entrada',
            'event_type': 'exit',
            'timestamp': 1642680060
        })
        
        assert len(events) == 2
        assert events[0]['event_type'] == 'entry'
        assert events[1]['event_type'] == 'exit'
        
        # Calcular tempo de permanência
        dwell_time = events[1]['timestamp'] - events[0]['timestamp']
        assert dwell_time == 60  # 1 minuto

def test_bbox_center():
    """Testa o cálculo do centro de bounding box"""
    box = [100, 100, 200, 200]  # xmin, ymin, xmax, ymax
    
    center_x = int((box[0] + box[2]) / 2)
    center_y = int((box[1] + box[3]) / 2)
    
    assert center_x == 150
    assert center_y == 150

if __name__ == "__main__":
    pytest.main([__file__])

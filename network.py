from dataclasses import dataclass
from enum import Enum
import random
import time
from typing import List

class TrafficType(Enum):
    """Definir los tipos de tráfico"""
    WEB = "web"
    VIDEO = "video"
    AUDIO = "audio"
    TEXT = "text"
    ATTACK = "attack"
    PRINT = "print"

@dataclass
class Packet:
    """Definir los campos del paquete"""
    src: str
    dst: str
    traffic_type: TrafficType
    size: int 
    timestamp: float
    protocol: str

class Host:
    def __init__(self, host_id: str, ip: str, role: str = "normal") -> None:
        """Inicializar atributos del host"""
        self.id: str = host_id
        self.ip: str = ip
        self.role: str = role
        self.traffic_count: int = 0
        self.last_reset: float = time.time()

    def send_packet(self, dst: str, traffic_type: TrafficType, protocol: str) -> Packet:
        """Crear y retornar un nuevo paquete"""
        # Tamaño varía según el tipo de tráfico
        size_ranges = {
            TrafficType.WEB: (500, 1500),
            TrafficType.VIDEO: (1000, 1500),
            TrafficType.AUDIO: (300, 800),
            TrafficType.TEXT: (100, 500),
            TrafficType.ATTACK: (64, 128),  # Paquetes pequeños para flooding
            TrafficType.PRINT: (800, 1500)
        }
        
        min_size, max_size = size_ranges.get(traffic_type, (100, 1500))
        packet_size = random.randint(min_size, max_size)
        
        packet = Packet(
            src=self.ip,
            dst=dst,
            traffic_type=traffic_type,
            size=packet_size,
            timestamp=time.time(),
            protocol=protocol
        )
        return packet

class Router:
    def __init__(self, router_id: str) -> None:
        """Inicializar router con ID, conexiones y estado de congestión"""
        self.id: str = router_id
        self.connections: List[str] = []
        self.congested: bool = False
        self.packet_queue: List[Packet] = []
        self.max_queue_size: int = 100

    def process_packet(self, packet: Packet) -> bool:
        """Simular procesamiento de paquete"""
        if self.congested or len(self.packet_queue) >= self.max_queue_size:
            return False  # Paquete descartado debido a congestión
        
        self.packet_queue.append(packet)
        # Simular procesamiento
        time.sleep(0.001)  # 1ms de delay
        self.packet_queue.pop(0)
        
        return True
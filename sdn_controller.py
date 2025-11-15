import time
from typing import Dict, Set, List, TYPE_CHECKING

if TYPE_CHECKING:
    from network import Host, Router, Packet

class SimpleSDNController:
    def __init__(self) -> None:
        self.hosts: Dict[str, 'Host'] = {}
        self.routers: Dict[str, 'Router'] = {}
        self.blocked_hosts: Set[str] = set()
        self.traffic_history: List['Packet'] = []
        self.attack_threshold: int = 80  # Paquetes/segundo

    def add_host(self, host: 'Host') -> None:
        """Agregar host a la red"""
        self.hosts[host.id] = host

    def add_router(self, router: 'Router') -> None:
        """Agregar router a la red"""
        self.routers[router.id] = router

    def detect_attack(self) -> None:
        """Implementar detección de ataques por tasa de paquetes"""
        current_time = time.time()
        for host_id, host in self.hosts.items():
            # Verificar si ha pasado 1 segundo desde el último reset
            if current_time - host.last_reset >= 1.0:
                # Calcular tasa de paquetes por segundo
                packets_per_second = host.traffic_count / (current_time - host.last_reset)
                
                if packets_per_second > self.attack_threshold:
                    print(f"⚠️  ATAQUE DETECTADO desde {host.id} ({host.ip}): {packets_per_second:.2f} paquetes/segundo")
                    self.blocked_hosts.add(host_id)
                
                # Resetear contador
                host.traffic_count = 0
                host.last_reset = current_time

    def route_packet(self, packet: 'Packet') -> Dict[str, any]:
        """Decidir ruta y detectar ataques"""
        # Agregar a historial
        self.traffic_history.append(packet)
        
        # Encontrar host fuente e incrementar contador
        src_host_id = None
        for host_id, host in self.hosts.items():
            if host.ip == packet.src:
                src_host_id = host_id
                host.traffic_count += 1
                break
        
        # Verificar si el host fuente está bloqueado
        if src_host_id in self.blocked_hosts:
            # print(f"🚫 Paquete BLOQUEADO de {packet.src} (host bloqueado)")
            return {"allowed": False, "reason": "host_blocked"}
        
        # Aplicar detección de ataques
        self.detect_attack()
        
        # Retornar decisión de enrutamiento
        return {"allowed": True, "route": "default"}
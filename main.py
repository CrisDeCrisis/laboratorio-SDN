from sdn_controller import SimpleSDNController
from network import Host, Router, TrafficType, Packet
from analyze import TrafficAnalyzer
import threading
import time
import random

class NetworkSimulator:

    def __init__(self) -> None:
        self.controller: SimpleSDNController = SimpleSDNController()
        self.analyzer: TrafficAnalyzer = TrafficAnalyzer(self.controller)
        self.setup_network()

    def setup_network(self) -> None:
        """Configurar 6 hosts y 2 routers - H4 como servidor web, H5 como impresora"""
        # Crear hosts
        hosts = [
            Host("H1", "192.168.1.1", role="normal"),
            Host("H2", "192.168.1.2", role="normal"),
            Host("H3", "192.168.1.3", role="normal"),
            Host("H4", "192.168.1.4", role="web_server"),
            Host("H5", "192.168.1.5", role="printer"),
            Host("H6", "192.168.1.6", role="normal")
        ]
        
        # Crear routers
        routers = [
            Router("R1"),
            Router("R2")
        ]
        
        # Agregar hosts al controlador
        for host in hosts:
            self.controller.add_host(host)
        
        # Agregar routers al controlador
        for router in routers:
            self.controller.add_router(router)
        
        print("🌐 Red configurada:")
        print(f"   - 6 hosts: H1-H6")
        print(f"   - H4: Servidor Web (192.168.1.4)")
        print(f"   - H5: Impresora (192.168.1.5)")
        print(f"   - 2 routers: R1, R2\n")

    def generate_normal_traffic(self) -> None:
        """Generar tráfico normal entre hosts"""
        start_time = time.time()
        
        while time.time() - start_time < 10:  # Solo 10 segundos
            # Seleccionar host aleatorio (excepto servidor y printer)
            normal_hosts = ["H1", "H2", "H3", "H6"]
            src_host_id = random.choice(normal_hosts)
            src_host = self.controller.hosts[src_host_id]
            
            # Generar diferentes tipos de tráfico
            traffic_scenarios = [
                # Navegación web a H4 (servidor web)
                ("192.168.1.4", TrafficType.WEB, "HTTP"),
                # Imprimir a H5
                ("192.168.1.5", TrafficType.PRINT, "TCP"),
                # Video streaming
                (f"192.168.1.{random.randint(1, 6)}", TrafficType.VIDEO, "UDP"),
                # Audio/VoIP
                (f"192.168.1.{random.randint(1, 6)}", TrafficType.AUDIO, "UDP"),
                # Mensajes de texto
                (f"192.168.1.{random.randint(1, 6)}", TrafficType.TEXT, "TCP")
            ]
            
            dst, traffic_type, protocol = random.choice(traffic_scenarios)
            packet = src_host.send_packet(dst, traffic_type, protocol)
            
            # Enviar paquete al controlador
            result = self.controller.route_packet(packet)
            
            if result["allowed"]:
                # Simular procesamiento por router
                router = random.choice(list(self.controller.routers.values()))
                router.process_packet(packet)
            
            # Esperar entre 0.1 y 0.5 segundos (tráfico normal)
            time.sleep(random.uniform(0.1, 0.5))
            
    def generate_attack_traffic(self) -> None:
        """Generar tráfico de ataque aleatorio"""
        time.sleep(3)  # Esperar 3 segundos antes de comenzar ataques
        
        start_time = time.time()
        
        while time.time() - start_time < 7:  # Solo 7 segundos (total 10 con el delay inicial)
            # Seleccionar un host atacante aleatorio
            attacker_id = random.choice(["H1", "H2", "H3", "H6"])
            attacker = self.controller.hosts[attacker_id]
            
            # Seleccionar víctima (generalmente el servidor web)
            victim_ip = random.choice(["192.168.1.4", "192.168.1.5"])
            
            print(f"\n💥 Iniciando ataque desde {attacker_id} hacia {victim_ip}")
            
            # Generar ráfaga de paquetes de ataque (DDoS simulation)
            attack_duration = random.uniform(2, 3)  # Ataque durante 2-3 segundos
            attack_start = time.time()
            
            while time.time() - attack_start < attack_duration and time.time() - start_time < 7:
                packet = attacker.send_packet(
                    victim_ip,
                    TrafficType.ATTACK,
                    random.choice(["TCP", "UDP", "ICMP"])
                )
                self.controller.route_packet(packet)
                
                # Enviar paquetes muy rápido (flooding)
                time.sleep(0.005)  # 5ms entre paquetes = ~200 paquetes/segundo
            
            # Esperar antes del siguiente ataque (si hay tiempo)
            if time.time() - start_time < 7:
                time.sleep(random.uniform(1, 2))
    
    def run_simulation(self, duration: int = 10) -> None:
        """Ejecutar simulación con múltiples hilos"""
        print("="*60)
        print("🚀 INICIANDO SIMULACIÓN SDN")
        print("="*60)
        
        # Crear hilos para tráfico normal y ataques
        normal_thread = threading.Thread(target=self.generate_normal_traffic)
        attack_thread = threading.Thread(target=self.generate_attack_traffic)
        
        # Iniciar hilos
        normal_thread.start()
        attack_thread.start()
        
        print(f"\n⏱️  Simulación ejecutándose por {duration} segundos...\n")
        
        # Esperar a que ambos hilos terminen
        normal_thread.join()
        attack_thread.join()
        
        print("\n" + "="*60)
        print("✅ SIMULACIÓN COMPLETADA")
        print("="*60)
        
        # Mostrar estadísticas
        total_packets = len(self.controller.traffic_history)
        blocked_hosts = len(self.controller.blocked_hosts)
        
        print(f"\n📊 ESTADÍSTICAS:")
        print(f"   - Total de paquetes procesados: {total_packets}")
        print(f"   - Hosts bloqueados: {blocked_hosts}")
        if self.controller.blocked_hosts:
            print(f"   - Lista de bloqueados: {', '.join(self.controller.blocked_hosts)}")
        
        # Análisis de tráfico por tipo
        traffic_by_type = {}
        for packet in self.controller.traffic_history:
            t_type = packet.traffic_type.value
            traffic_by_type[t_type] = traffic_by_type.get(t_type, 0) + 1
        
        print(f"\n   Tráfico por tipo:")
        for t_type, count in sorted(traffic_by_type.items()):
            percentage = (count / total_packets) * 100
            print(f"      - {t_type.upper()}: {count} paquetes ({percentage:.1f}%)")
        
        # Mostrar análisis gráfico
        print("\n📈 Generando análisis visual...")
        self.analyzer.show_all_analytics()

if __name__ == "__main__":
    simulator = NetworkSimulator()
    simulator.run_simulation(duration=10)
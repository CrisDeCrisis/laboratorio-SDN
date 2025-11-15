import matplotlib.pyplot as plt
import numpy as np
from scipy.fft import rfft, rfftfreq
from typing import TYPE_CHECKING
from matplotlib.figure import Figure

if TYPE_CHECKING:
    from sdn_controller import SimpleSDNController

class TrafficAnalyzer:
    def __init__(self, controller: 'SimpleSDNController') -> None:
        self.controller = controller
    
    def plot_traffic_over_time(self) -> Figure:
        """Graficar tráfico normal vs ataques en el tiempo"""
        if not self.controller.traffic_history:
            print("No hay datos de tráfico para graficar")
            return
        
        # Separar tráfico normal y de ataque
        normal_traffic = []
        attack_traffic = []
        
        for packet in self.controller.traffic_history:
            time_point = packet.timestamp - self.controller.traffic_history[0].timestamp
            if packet.traffic_type.value == "attack":
                attack_traffic.append(time_point)
            else:
                normal_traffic.append(time_point)
        
        # Crear histograma de tráfico
        plt.figure(figsize=(12, 6))
        
        bins = np.linspace(0, max(normal_traffic + attack_traffic) if (normal_traffic + attack_traffic) else 1, 50)
        
        plt.hist(normal_traffic, bins=bins, alpha=0.7, label='Tráfico Normal', color='green')
        plt.hist(attack_traffic, bins=bins, alpha=0.7, label='Tráfico de Ataque', color='red')
        
        plt.xlabel('Tiempo (segundos)')
        plt.ylabel('Número de Paquetes')
        plt.title('Tráfico de Red: Normal vs Ataques')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        return plt
    
    def plot_blocked_hosts(self) -> Figure:
        """Mostrar hosts bloqueados en gráfica de barras"""
        # Contar paquetes por host
        host_packet_count = {}
        for host_id, host in self.controller.hosts.items():
            count = sum(1 for p in self.controller.traffic_history if p.src == host.ip)
            host_packet_count[host_id] = count
        
        # Separar hosts bloqueados y normales
        blocked = []
        blocked_counts = []
        normal = []
        normal_counts = []
        
        for host_id, count in host_packet_count.items():
            if host_id in self.controller.blocked_hosts:
                blocked.append(host_id)
                blocked_counts.append(count)
            else:
                normal.append(host_id)
                normal_counts.append(count)
        
        # Crear gráfico de barras
        plt.figure(figsize=(10, 6))
        
        x_pos = np.arange(len(host_packet_count))
        all_hosts = normal + blocked
        all_counts = normal_counts + blocked_counts
        colors = ['green'] * len(normal) + ['red'] * len(blocked)
        
        plt.bar(x_pos, all_counts, color=colors, alpha=0.7)
        plt.xticks(x_pos, all_hosts)
        plt.xlabel('Host ID')
        plt.ylabel('Paquetes Enviados')
        plt.title('Tráfico por Host (Rojo = Bloqueado)')
        plt.grid(True, alpha=0.3, axis='y')
        
        # Línea de umbral de ataque
        plt.axhline(y=self.controller.attack_threshold, color='orange', 
                   linestyle='--', label=f'Umbral de Ataque ({self.controller.attack_threshold} pps)')
        plt.legend()
        
        return plt
    
    def simulate_fourier_analysis(self) -> Figure:
        """Simular análisis de Fourier para tráfico normal y de ataque"""
        # Crear señales sintéticas
        duration = 10  # segundos
        sampling_rate = 1000  # Hz
        t = np.linspace(0, duration, duration * sampling_rate)
        
        # Señal de tráfico normal: mezcla de frecuencias bajas (patrones regulares)
        normal_signal = (
            np.sin(2 * np.pi * 1 * t) +      # 1 Hz - navegación web
            0.5 * np.sin(2 * np.pi * 3 * t) + # 3 Hz - streaming
            0.3 * np.sin(2 * np.pi * 5 * t) + # 5 Hz - otras aplicaciones
            0.2 * np.random.randn(len(t))     # Ruido aleatorio
        )
        
        # Señal de ataque: alta frecuencia (flooding rápido)
        attack_signal = (
            5 * np.sin(2 * np.pi * 50 * t) +    # 50 Hz - ráfagas rápidas
            3 * np.sin(2 * np.pi * 100 * t) +   # 100 Hz - paquetes muy rápidos
            2 * np.sin(2 * np.pi * 150 * t) +   # 150 Hz - flooding intenso
            0.5 * np.random.randn(len(t))       # Ruido
        )
        
        # Aplicar FFT usando scipy (más eficiente y con funciones avanzadas)
        # rfft es más eficiente para señales reales (descarta parte simétrica)
        normal_fft = rfft(normal_signal)
        attack_fft = rfft(attack_signal)
        
        # Frecuencias correspondientes usando scipy
        freqs = rfftfreq(len(t), 1/sampling_rate)
        
        # Magnitudes (ya solo tenemos frecuencias positivas con rfft)
        normal_magnitude = np.abs(normal_fft)
        attack_magnitude = np.abs(attack_fft)
        
        # Aplicar filtro de ventana Hamming para reducir ruido espectral
        window = np.hamming(len(normal_signal))
        normal_windowed = normal_signal * window
        attack_windowed = attack_signal * window
        
        # FFT con ventana aplicada
        normal_fft_windowed = rfft(normal_windowed)
        attack_fft_windowed = rfft(attack_windowed)
        
        # Crear subplots
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Señal de tráfico normal en el tiempo
        axes[0, 0].plot(t[:1000], normal_signal[:1000], color='green', linewidth=0.5, alpha=0.7, label='Original')
        axes[0, 0].plot(t[:1000], normal_windowed[:1000], color='darkgreen', linewidth=0.8, label='Con ventana Hamming')
        axes[0, 0].set_title('Tráfico Normal - Dominio del Tiempo')
        axes[0, 0].set_xlabel('Tiempo (s)')
        axes[0, 0].set_ylabel('Amplitud')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # Espectro de frecuencia de tráfico normal (comparación)
        axes[0, 1].plot(freqs[:200], normal_magnitude[:200], color='green', alpha=0.5, label='Sin ventana')
        axes[0, 1].plot(freqs[:200], np.abs(normal_fft_windowed[:200]), color='darkgreen', linewidth=1.5, label='Con ventana Hamming')
        axes[0, 1].set_title('Tráfico Normal - Análisis de Fourier (scipy.fft)')
        axes[0, 1].set_xlabel('Frecuencia (Hz)')
        axes[0, 1].set_ylabel('Magnitud')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        # Señal de ataque en el tiempo
        axes[1, 0].plot(t[:1000], attack_signal[:1000], color='red', linewidth=0.5, alpha=0.7, label='Original')
        axes[1, 0].plot(t[:1000], attack_windowed[:1000], color='darkred', linewidth=0.8, label='Con ventana Hamming')
        axes[1, 0].set_title('Tráfico de Ataque - Dominio del Tiempo')
        axes[1, 0].set_xlabel('Tiempo (s)')
        axes[1, 0].set_ylabel('Amplitud')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        # Espectro de frecuencia de ataque (comparación)
        axes[1, 1].plot(freqs[:200], attack_magnitude[:200], color='red', alpha=0.5, label='Sin ventana')
        axes[1, 1].plot(freqs[:200], np.abs(attack_fft_windowed[:200]), color='darkred', linewidth=1.5, label='Con ventana Hamming')
        axes[1, 1].set_title('Tráfico de Ataque - Análisis de Fourier (scipy.fft)')
        axes[1, 1].set_xlabel('Frecuencia (Hz)')
        axes[1, 1].set_ylabel('Magnitud')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        
        # Añadir anotación explicativa
        fig.text(0.5, 0.02, 
                'La FFT (scipy.fft) revela patrones de frecuencia: Tráfico normal tiene frecuencias bajas (1-5 Hz),\n'
                'mientras que ataques DDoS muestran frecuencias altas (50-150 Hz) indicando flooding rápido.\n'
                'La ventana Hamming reduce fugas espectrales y mejora la precisión del análisis.',
                ha='center', fontsize=9, style='italic', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))
        
        plt.tight_layout(rect=[0, 0.05, 1, 1])
        
        return plt
    
    def show_all_analytics(self) -> None:
        """Mostrar todas las gráficas en un dashboard"""
        print("\n📊 Generando análisis visual completo...\n")
        
        # Generar todas las gráficas
        self.plot_traffic_over_time()
        plt.savefig('./reportes/traffic_over_time.png', dpi=150, bbox_inches='tight')
        print("✅ Gráfica 1: Tráfico en el tiempo guardada como 'traffic_over_time.png'")
        
        self.plot_blocked_hosts()
        plt.savefig('./reportes/blocked_hosts.png', dpi=150, bbox_inches='tight')
        print("✅ Gráfica 2: Hosts bloqueados guardada como 'blocked_hosts.png'")
        
        self.simulate_fourier_analysis()
        plt.savefig('./reportes/fourier_analysis.png', dpi=150, bbox_inches='tight')
        print("✅ Gráfica 3: Análisis de Fourier guardado como 'fourier_analysis.png'")
        
        # Mostrar todas las gráficas
        plt.show()
        
        print("\n✨ Análisis visual completado\n")
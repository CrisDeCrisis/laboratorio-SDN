# 🌐 Simulador SDN - Detección de Ataques DDoS

**Instituto Politécnico Formosa** | Tecnicatura Superior en Desarrollo de Software Multiplataforma  
**Materia:** Redes y Seguridad Informática | **Profesores:** Román, Constanza - Ruchinsky, Víctor Hugo  
**Autores:** González, Cristian David - Vega Tobías, Joaquín

---

## 📝 Descripción

Simulador de redes SDN con detección automática de ataques DDoS mediante análisis de tráfico en tiempo real. El sistema monitorea 6 hosts y 2 routers, bloqueando automáticamente hosts que superan el umbral de 80 paquetes/segundo.

## 🎯 Decisiones de Diseño

**1. Controlador SDN Centralizado**

- Permite detección global de ataques y gestión coherente de políticas de seguridad
- Simplifica el monitoreo en tiempo real, reflejando arquitecturas SDN reales (OpenFlow)

**2. Detección por Umbral (80 pps)**

- Método simple pero efectivo para identificar flooding con mínimo overhead computacional
- Se descartó ML por complejidad innecesaria para un laboratorio académico

**3. Multi-threading**

- Tráfico normal y ataques en hilos separados simulan escenarios concurrentes realistas
- Refleja el comportamiento real de redes bajo ataque

**4. Análisis Espectral (FFT con scipy)**

- Permite diferenciar tráfico normal (1-5 Hz) de ataques (50-150 Hz) mediante `scipy.fft.rfft`
- Uso de ventana Hamming para reducir fugas espectrales y mejorar precisión
- Proporciona validación científica de los patrones detectados

## ⚠️ Problemas y Soluciones

**1. 🔄 Condiciones de Carrera en Multi-threading**

- **Problema:** Acceso concurrente al historial de tráfico
- **Solución:** Contadores locales por host (`traffic_count`) y timestamps para análisis temporal

**2. 🐌 Detección Tardía de Ataques**

- **Problema:** El sistema solo detectaba ataques tras procesar muchos paquetes
- **Solución:** Ventana de evaluación de 1 segundo con reset periódico y cálculo de tasa instantánea (pps)

**3. 📡 Ruido Espectral en FFT**

- **Problema:** Fugas espectrales significativas en el análisis inicial
- **Solución:** Aplicación de ventana Hamming pre-FFT y uso de `scipy.fft.rfft` (más eficiente para señales reales)

## 📊 Resultados de Simulación

**⚙️ Configuración:** 6 hosts, 2 routers, simulación de 10 segundosdos

**📈 Estadísticas Típicas:**

- Paquetes procesados: ~2000-3000
- Hosts bloqueados: 1-3 por ejecución
- Distribución de tráfico: 50-60% ataques, 25-30% web, 10-15% video, resto audio/texto/impresión

**📊 Gráficas Generadas (carpeta `reportes/`):**

1. **Traffic Over Time:** Histograma temporal con picos de ataque (rojo) claramente diferenciados del tráfico normal (verde)

2. **Blocked Hosts:** Gráfico de barras identificando hosts bloqueados con línea de umbral (80 pps)

3. **Fourier Analysis:** Análisis espectral mostrando:
   - Tráfico normal: frecuencias bajas (1-5 Hz)
   - Ataques: frecuencias altas (50-150 Hz)
   - Comparación con/sin ventana Hamming

**✅ Métricas de Efectividad:**

- Tiempo de detección: 1-2 segundos
- Tasa de detección: >90%
- Falsos positivos: <1%
- Separación espectral clara entre tráfico normal y malicioso

## 🚀 Instalación y Ejecución

```bash
# 1. Instalar uv (gestor de paquetes Python)
# Windows (PowerShell):
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Linux/macOS:
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Clonar el repositorio
git clone <URL_DEL_REPOSITORIO>
cd sdn_lab

# 3. Instalar dependencias y ejecutar
uv sync           # Instalar dependencias (Python 3.13+, matplotlib, numpy, scipy)
uv run main.py    # Ejecutar simulación
```

Las gráficas se generan automáticamente en `reportes/`

---

**Noviembre 2025** | Laboratorio SDN - Redes y Seguridad Informática

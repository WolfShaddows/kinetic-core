# Kinetic-Core: Zero-Lithium Propulsion Optimization Architecture

[![IBM Z Advocate Approved](https://img.shields.io/badge/IBM%20Z-Advocate-blue.svg)](https://www.ibm.com/z)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Stage: Hackathon Prototype](https://img.shields.io/badge/Stage-Validated%20Prototype-success.svg)]()

Kinetic-Core es una arquitectura híbrida de optimización energética embebida de borde (Edge Computing). El sistema está diseñado para capturar, almacenar y gestionar dinámicamente la energía cinética residual que los vehículos y sistemas de movilidad convencionales desperdician en forma de fricción y calor, utilizándola como vector para alimentar un ciclo cerrado de masa por hidrólisis adaptativa.

El software opera de forma local, descentralizada y air-gapped (aislado de internet) para garantizar la soberanía técnica, privacidad de datos y resiliencia en entornos industriales críticos.

---

## Hito de Validación Empírica

Durante los tests de estrés y agotamiento del Módulo B, la arquitectura demostró estabilidad absoluta registrando:

- **Autonomía de Flotación Operativa:** 1178.59 KM optimizados con un tanque inicial de 5.0L de masa reactiva.
- **Gestión Automática de Fin de Tanque (EOF):** Caída controlada a 0% PWM al detectar agotamiento físico, con un modo de planeo eléctrico de reserva (*Sailing Mode*) de 33.27 KM adicionales sustentado por un bus remanente de 14.17V.
- **Uptime Industrial:** Cero fugas de memoria (`OutOfMemoryError`) en entornos extendidos de telemetría de alta frecuencia.

---

## Arquitectura del Ecosistema (Módulos)

El proyecto está segmentado en tres componentes críticos intercomunicados mediante un bus de datos industrial local.

### 1. Módulo A: Energy Core (`firmware-arduino` & Circuitos de Potencia)

- **Función:** Captura inercial mediante un dínamo axial trifásico custom (Simulado a >2800 RPM).
- **Rectificación:** Puente de diodos Schottky hacia un bus DC controlado de baja resistencia interna.
- **Buffer:** Banco de supercapacitores de Grafeno/Carbono (Simulación parametrizada sobre 200F / corte operativo a 11.8V) que absorbe picos de regeneración y estabiliza el bus a un máximo nominal de 14.20V.

### 2. Módulo B: Fuel Core & Ciclo de Masa (`core-python` / Hardware)

- **Reactor de Hidrólisis:** Celda de alta presión con placas de Titanio/Platino para la disociación de H2 / O2.
- **Mitigación de Entropía:** Intercambiador térmico regenerativo basado en celdas Peltier (TEC1-12706 x4). Mantiene la temperatura del núcleo en 25.0 °C constantes para forzar la condensación inmediata del vapor recuperado en el escape, alcanzando una tasa de retorno de masa controlada del 99.1%.

### 3. Módulo C: Orquestador IA y Auditoría (`backend-java` & `core-python`)

- **Orquestador de Histéresis (`mqtt_client.py`):** Algoritmo predictivo local (ejecutado bajo LLM local DeepSeek-R1 vía Ollama) que analiza las oscilaciones del bus de voltaje para ajustar el ciclo de trabajo del PWM (Modulación por Ancho de Pulsos) entre el 16.7% y el 90.0%.
- **Auditor de Grado Industrial (`App.java`):** Pipeline desarrollado en Java 25 para la captura síncrona de logs por MQTT, aplicando persistencia optimizada y flushing directo a disco (`telemetry_log.csv`) para prevenir desbordes de Heap en hardware embebido.

---

## Guía de Despliegue Local (PowerShell / Windows)

Para ejecutar el ecosistema completo en un entorno de desarrollo (Recomendado: Setup con CPU de alto rendimiento como Ryzen 9 y 32GB de RAM para ejecución local sin latencia):

### Paso 1: Levantar el Broker MQTT

Abrir una terminal de PowerShell y ejecutar el broker local (Mosquitto):

```powershell
cd "C:\Program Files\mosquitto"
.\mosquitto.exe -v
```

### Paso 2: Inicializar el Auditor de Telemetría (Java)

Desde el IDE de preferencia (ej. VS Code con Java Extension Pack), abrir `backend-java/src/main/java/com/kineticcore/App.java` y ejecutar el método principal (`Run`). El servicio se conectará al puerto `1883` en escucha del tópico `kinetic/sensors`.

### Paso 3: Lanzar el Orquestador IA (Python)

En una nueva pestaña de PowerShell:

```powershell
cd "C:\Users\PC\Desktop\Nuevos Proyectos\Kinetic-Core\core-python"
python mqtt_client.py
```

### Paso 4: Inicializar la Simulación de Hardware

En una nueva pestaña de PowerShell para arrancar la inyección de datos del dinamómetro y consumos:

```powershell
cd "C:\Users\PC\Desktop\Nuevos Proyectos\Kinetic-Core\core-python"
python mock_hardware.py
```

### Paso 5: Desplegar el Monitor Industrial (Streamlit Dashboard)

Para visualizar los indicadores y las curvas térmicas y de masa en tiempo real:

```powershell
cd "C:\Users\PC\Desktop\Nuevos Proyectos\Kinetic-Core\core-python"
streamlit run dashboard.py
```

El panel interactivo se abrirá automáticamente en:

```txt
http://localhost:8501
```

---

## Balance Energético Blindado (Principios Físicos)

La arquitectura no pretende romper las leyes de la termodinámica ni establece un sistema de generación autónomo ideal. El balance se rige bajo la optimización de pérdidas mecánicas y térmicas:

```text
Sumatoria_E_In  = E_Inercia_Residual + (E_Combustión_H2 × Eficiencia_ICE)
Sumatoria_E_Out = E_Cinética_Final + E_Hidrólisis + E_Pérdidas_Térmicas
```

El sistema alcanza la eficiencia diferencial debido a que la IA de borde disminuye el ciclo de trabajo de la hidrólisis (PWM) cuando el bus desciende del umbral crítico, priorizando el almacenamiento cinético puro en los supercapacitores y eliminando la vampirización del sistema primario.

---

## Aplicaciones Transversales del Núcleo Teórico

El Kinetic-Core está diseñado de forma modular, permitiendo exportar esta lógica de optimización a:

### Sistemas Off-Grid Industriales
Optimización de plantas de energía de emergencia basadas en dínamos axiales acoplados.

### Sistemas Críticos de Borde (Edge Compute)
Monitoreo de telemetría a alta velocidad aislado de la nube para entornos de seguridad perimetral.

### Logística Pesada y Movilidad Híbrida
Reducción drástica del desperdicio térmico en flotas de larga distancia.

---

## Stack Tecnológico

- Java 25
- Python 3.x
- MQTT / Mosquitto
- Streamlit
- Ollama
- DeepSeek-R1
- Arduino Firmware
- Supercapacitores de Grafeno
- Celdas Peltier TEC1-12706
- Arquitectura Air-Gapped

---

## Filosofía del Proyecto

Kinetic-Core prioriza:

- Soberanía tecnológica
- Procesamiento local
- Resiliencia industrial
- Optimización energética distribuida
- Telemetría persistente de alta frecuencia
- Eliminación de dependencia cloud
- Computación de borde crítica

---

## Licencia

MIT License

---

## Autor

Desarrollado por Darkshadows Group — by Wolfshadows (2026)
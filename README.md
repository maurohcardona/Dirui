# 🔬 Sistema de Gestión de Hemogramas - BCC3600

Sistema completo para recibir, procesar y visualizar resultados de hemogramas del analizador hematológico BCC3600 a través de comunicación socket usando protocolo ASTM.

## 📋 Características

- ✅ Servidor Socket TCP para comunicación con analizador BCC3600
- ✅ Parser completo de protocolo ASTM (ENQ, ACK, STX, ETX, EOT)
- ✅ Extracción automática de 21+ parámetros hematológicos
- ✅ Interfaz web en tiempo real con WebSockets
- ✅ Visualización categorizada (Leucocitos, Eritrocitos, Plaquetas)
- ✅ Detección automática de valores anormales (H/L)
- ✅ Historial de hemogramas
- ✅ Estadísticas en tiempo real

## 🏗️ Arquitectura

```
┌─────────────────┐
│  Analizador     │
│  BCC3600        │
│  (Puerto Serie) │
└────────┬────────┘
         │ ASTM Protocol
         ▼
┌─────────────────┐
│ hematology_     │  Puerto 5000
│ server.py       │◄─────────────┐
│ (Socket TCP)    │              │
└────────┬────────┘              │
         │                       │
         ▼                       │
┌─────────────────┐              │
│ hemogram_       │              │
│ parser.py       │              │
│ (Extractor)     │              │
└────────┬────────┘              │
         │                       │
         ▼                       │
┌─────────────────┐              │
│ web_interface.py│  Puerto 8080 │
│ (Flask + SocketIO)              │
└────────┬────────┘              │
         │                       │
         ▼                       │
┌─────────────────┐              │
│ Navegador Web   │──────────────┘
│ (Cliente)       │
└─────────────────┘
```

## 📦 Instalación

### 1. Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### 2. Clonar o Descargar el Proyecto

```bash
cd c:\Users\mauro\OneDrive\Documentos\diruii
```

### 3. Instalar Dependencias

```bash
pip install -r requirements.txt
```

## 🚀 Uso

### Modo 1: Interfaz Web Completa (Recomendado)

Ejecuta el servidor con interfaz web:

```bash
python web_interface.py
```

Esto iniciará:
- **Servidor ASTM** en puerto `5000` (para el analizador)
- **Interfaz Web** en puerto `8080` (para visualización)

Abre tu navegador en: **http://localhost:8080**

### Modo 2: Solo Servidor Socket (Sin Interfaz)

Si solo necesitas el servidor sin interfaz web:

```bash
python hematology_server.py
```

Los resultados se mostrarán en la consola.

## 🔌 Configuración del Analizador

### Configurar el analizador BCC3600 para enviar datos:

1. **IP del Servidor**: Dirección IP de la PC donde corre el servidor
2. **Puerto**: `5000`
3. **Protocolo**: ASTM
4. **Modo**: Bidireccional

> **Nota**: Si el analizador usa puerto serie (COM), necesitarás un conversor Serie-a-TCP como:
> - **ser2net** (Linux)
> - **Virtual Serial Port Emulator** (Windows)
> - **socat** (multiplataforma)

### Ejemplo con ser2net (Linux/Mac):

```bash
# Instalar ser2net
sudo apt-get install ser2net

# Configurar en /etc/ser2net.conf:
5000:raw:0:/dev/ttyUSB0:115200 8DATABITS NONE 1STOPBIT

# Iniciar servicio
sudo systemctl start ser2net
```

## 📊 Parámetros Detectados

El sistema extrae automáticamente los siguientes parámetros:

### Leucocitos (Serie Blanca)
- **WBC**: Leucocitos totales
- **NEUT#**: Neutrófilos absolutos
- **LYM#**: Linfocitos absolutos
- **MXD#**: Células mixtas absolutas
- **NEUT%**: Neutrófilos porcentaje
- **LYM%**: Linfocitos porcentaje
- **MXD%**: Células mixtas porcentaje

### Eritrocitos (Serie Roja)
- **RBC**: Eritrocitos
- **HGB**: Hemoglobina
- **HCT**: Hematocrito
- **MCV**: Volumen corpuscular medio
- **MCH**: Hemoglobina corpuscular media
- **MCHC**: Concentración HB corpuscular media
- **RDW_CV**: Amplitud distribución eritrocitaria CV
- **RDW_SD**: Amplitud distribución eritrocitaria SD

### Plaquetas
- **PLT**: Plaquetas
- **MPV**: Volumen plaquetario medio
- **PDW**: Amplitud distribución plaquetaria
- **PCT**: Plaquetocrito
- **P_LCR**: Ratio células grandes plaquetarias
- **P_LCC**: Conteo células grandes plaquetarias

## 🌐 API REST

El sistema expone endpoints REST para integración:

### GET `/api/hemograms`
Obtiene todos los hemogramas del historial

```bash
curl http://localhost:8080/api/hemograms
```

### GET `/api/hemograms/<sample_id>`
Obtiene un hemograma específico por ID de muestra

```bash
curl http://localhost:8080/api/hemograms/31001602
```

### GET `/api/status`
Obtiene el estado del servidor

```bash
curl http://localhost:8080/api/status
```

Respuesta:
```json
{
  "server_running": true,
  "total_hemograms": 5,
  "last_hemogram": { ... }
}
```

## 🔧 Estructura de Archivos

```
diruii/
├── astm_protocol.py        # Parser del protocolo ASTM
├── hemogram_parser.py      # Extractor de valores hematológicos
├── hematology_server.py    # Servidor Socket TCP
├── web_interface.py        # Servidor Web Flask + SocketIO
├── requirements.txt        # Dependencias Python
├── README.md              # Esta documentación
└── templates/
    └── index.html         # Interfaz web HTML/CSS/JS
```

## 🐛 Solución de Problemas

### Error: "Address already in use"
El puerto ya está en uso. Cambia el puerto en el código o mata el proceso:

```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill -9
```

### No se reciben datos del analizador
1. Verifica la configuración IP/Puerto del analizador
2. Asegúrate que no hay firewall bloqueando el puerto 5000
3. Verifica que el cable de red esté conectado
4. Revisa logs del servidor para ver intentos de conexión

### La interfaz web no carga
1. Verifica que Flask esté instalado: `pip install flask`
2. Asegúrate que el puerto 8080 no esté en uso
3. Revisa la consola por errores de Python

## 📝 Ejemplo de Salida

```
🔬 SISTEMA DE GESTIÓN DE HEMOGRAMAS
============================================================
📡 Servidor ASTM: 0.0.0.0:5000
🌐 Interfaz Web: http://localhost:8080
============================================================

🔬 Servidor hematológico iniciado en 0.0.0.0:5000
⏳ Esperando conexión del analizador BCC3600...
✅ Analizador conectado desde 192.168.1.100:52341

[18:36:10] 📥 Receive: <ENQ>
[18:36:10] 📤 Send: <ACK>
[18:36:10] 📥 Receive: <STX>1H|\^&|||BCC3600...
[18:36:10] 📤 Send: <ACK>

✨ Hemograma completo recibido - ID: 31001602
   Parámetros: 21 | Anormales: 1
```

## 🔐 Seguridad

**IMPORTANTE**: Este sistema está diseñado para uso en redes locales de laboratorio.

Para uso en producción:
- Implementa autenticación de usuarios
- Usa HTTPS/TLS para comunicación web
- Implementa validación de origen de datos
- Considera encriptación de datos sensibles
- Implementa logs de auditoría

## 📄 Licencia

Este proyecto es de código abierto para uso educativo y profesional.

## 👤 Autor

Desarrollado para integración con analizador hematológico BCC3600.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📧 Soporte

Para preguntas o problemas, por favor abre un issue en el repositorio.

---

**Nota**: Este software se proporciona "tal cual" sin garantías. Siempre valida los resultados con personal médico calificado.

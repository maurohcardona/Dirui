"""
Monitor de TODOS los puertos COM para detectar actividad
"""
import serial as pyserial
import serial.tools.list_ports
import threading
import time

def monitor_port(port_name, baudrate=115200):
    """Monitorea un puerto específico"""
    try:
        ser = pyserial.Serial(
            port=port_name,
            baudrate=baudrate,
            timeout=0.5
        )
        
        print(f"✅ {port_name} abierto")
        
        while True:
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                timestamp = time.strftime("%H:%M:%S")
                
                # Mostrar en formato legible
                hex_data = ' '.join([f'{b:02X}' for b in data[:20]])
                text_data = data[:50].decode('latin-1', errors='ignore')
                
                print(f"\n{'='*60}")
                print(f"🎯 ¡DATOS EN {port_name}! [{timestamp}]")
                print(f"{'='*60}")
                print(f"📦 Bytes: {len(data)}")
                print(f"🔢 HEX: {hex_data}")
                print(f"📝 Texto: {text_data}")
                print(f"{'='*60}\n")
                
            time.sleep(0.05)
            
    except Exception as e:
        pass  # Ignorar puertos que no se puedan abrir

print("\n" + "="*60)
print("🔍 MONITOR DE TODOS LOS PUERTOS COM")
print("="*60)
print("\n📡 Detectando puertos disponibles...\n")

# Obtener puertos disponibles
ports = serial.tools.list_ports.comports()
ports_to_monitor = []

for port in ports:
    # Solo monitorear puertos Prolific o puertos numéricos bajos
    if 'Prolific' in port.description or 'USB' in port.description.upper() or port.device in ['COM8', 'COM9', 'COM10']:
        ports_to_monitor.append(port.device)
        print(f"🎯 Monitoreando: {port.device} - {port.description}")

if not ports_to_monitor:
    print("❌ No hay puertos USB-Serial disponibles")
    print("\n💡 Asegúrate de que el adaptador USB esté conectado")
    exit(1)

print("\n" + "="*60)
print("⏳ ESPERANDO TRANSMISIÓN DEL ANALIZADOR...")
print("   Envía una muestra AHORA")
print("   Presiona Ctrl+C para salir")
print("="*60 + "\n")

# Probar primero con 115200 baudios
print("🔊 Escuchando en 115200 baudios...\n")

threads = []
for port_name in ports_to_monitor:
    thread = threading.Thread(target=monitor_port, args=(port_name, 115200), daemon=True)
    thread.start()
    threads.append(thread)

try:
    # Mantener el programa corriendo
    while True:
        time.sleep(1)
        print(".", end="", flush=True)
        
except KeyboardInterrupt:
    print("\n\n👋 Deteniendo monitor...")

print("\n" + "="*60 + "\n")

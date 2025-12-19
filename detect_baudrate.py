"""
Auto-detectar velocidad de baudios del analizador
"""
import serial as pyserial
import time

PORT = 'COM8'
COMMON_BAUDS = [9600, 19200, 38400, 57600, 115200]

print("\n" + "="*60)
print("🔍 AUTO-DETECCIÓN DE VELOCIDAD DE BAUDIOS")
print("="*60)
print(f"\n📡 Puerto: {PORT}")
print("🔄 Probando velocidades comunes...\n")

for baudrate in COMMON_BAUDS:
    print(f"⚡ Probando {baudrate} baudios... ", end="", flush=True)
    
    try:
        ser = pyserial.Serial(
            port=PORT,
            baudrate=baudrate,
            bytesize=pyserial.EIGHTBITS,
            parity=pyserial.PARITY_NONE,
            stopbits=pyserial.STOPBITS_ONE,
            timeout=2
        )
        
        # Esperar un poco para ver si hay datos
        time.sleep(1)
        
        if ser.in_waiting > 0:
            data = ser.read(ser.in_waiting)
            print(f"✅ ¡DATOS DETECTADOS! ({len(data)} bytes)")
            print(f"\n🎯 Velocidad correcta: {baudrate} baudios")
            print(f"📦 Datos: {data[:50]}...")
            ser.close()
            break
        else:
            print("❌ Sin datos")
        
        ser.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

print("\n" + "="*60)
print("\n💡 INSTRUCCIONES:")
print("   1. Envía una muestra desde el analizador AHORA")
print("   2. Mientras el script está corriendo")
print("   3. El script detectará la velocidad correcta")
print("\n⏳ Esperando transmisión del analizador (30 seg)...")
print("="*60 + "\n")

# Segunda pasada: escuchar activamente
detected = False
for baudrate in COMMON_BAUDS:
    if detected:
        break
        
    print(f"🔊 Escuchando en {baudrate} baudios...")
    
    try:
        ser = pyserial.Serial(
            port=PORT,
            baudrate=baudrate,
            bytesize=pyserial.EIGHTBITS,
            parity=pyserial.PARITY_NONE,
            stopbits=pyserial.STOPBITS_ONE,
            timeout=0.5
        )
        
        # Escuchar por 6 segundos en cada velocidad
        start = time.time()
        while time.time() - start < 6:
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                print(f"\n✅ ¡DETECTADO en {baudrate} baudios!")
                print(f"📦 Recibidos {len(data)} bytes")
                
                # Mostrar primeros caracteres
                preview = data[:100].decode('latin-1', errors='ignore')
                preview = preview.replace('\x05', '<ENQ>').replace('\x06', '<ACK>')
                preview = preview.replace('\x02', '<STX>').replace('\x03', '<ETX>')
                print(f"📄 Vista previa: {preview}")
                
                detected = True
                break
            
            time.sleep(0.1)
            print(".", end="", flush=True)
        
        print()
        ser.close()
        
    except Exception as e:
        print(f"❌ Error en {baudrate}: {e}")

if detected:
    print("\n" + "="*60)
    print(f"🎯 CONFIGURACIÓN DETECTADA: {baudrate} baudios")
    print("="*60 + "\n")
else:
    print("\n" + "="*60)
    print("❌ No se detectó transmisión")
    print("\n💡 Verifica:")
    print("   1. Que el analizador esté configurado para enviar por RS232")
    print("   2. Que el cable esté bien conectado")
    print("   3. Que envíes una muestra mientras corre este script")
    print("="*60 + "\n")

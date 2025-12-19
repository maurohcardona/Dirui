"""
Script simple para probar comunicación directa con el analizador
"""
import serial as pyserial
import time

PORT = 'COM8'
BAUDRATE = 115200

print(f"\n🔬 Probando comunicación directa con {PORT}")
print("="*60)

try:
    # Abrir puerto
    ser = pyserial.Serial(
        port=PORT,
        baudrate=BAUDRATE,
        bytesize=pyserial.EIGHTBITS,
        parity=pyserial.PARITY_NONE,
        stopbits=pyserial.STOPBITS_ONE,
        timeout=1,
        xonxoff=False,
        rtscts=False
    )
    
    print(f"✅ Puerto {PORT} abierto correctamente")
    print(f"📊 Configuración: {BAUDRATE} 8N1")
    print(f"🔌 DTR: {ser.dtr}, RTS: {ser.rts}")
    print("\n⏳ Esperando datos del analizador...")
    print("   (Presiona Ctrl+C para salir)\n")
    
    buffer = b''
    last_data_time = time.time()
    
    while True:
        try:
            # Ver si hay datos disponibles
            waiting = ser.in_waiting
            
            if waiting > 0:
                data = ser.read(waiting)
                buffer += data
                last_data_time = time.time()
                
                # Mostrar datos recibidos
                timestamp = time.strftime("%H:%M:%S")
                formatted = data.decode('latin-1', errors='ignore')
                
                # Reemplazar caracteres de control
                formatted = formatted.replace('\x05', '<ENQ>')
                formatted = formatted.replace('\x06', '<ACK>')
                formatted = formatted.replace('\x02', '<STX>')
                formatted = formatted.replace('\x03', '<ETX>')
                formatted = formatted.replace('\x17', '<ETB>')
                formatted = formatted.replace('\x04', '<EOT>')
                formatted = formatted.replace('\x0D', '<CR>')
                formatted = formatted.replace('\x0A', '<LF>')
                
                print(f"[{timestamp}] 📥 Recibido ({waiting} bytes): {formatted}")
                
                # Enviar ACK automáticamente
                if b'\x05' in data:  # ENQ
                    ser.write(b'\x06')  # ACK
                    print(f"[{timestamp}] 📤 Enviado: <ACK>")
                elif b'\x02' in data:  # STX
                    ser.write(b'\x06')  # ACK
                    print(f"[{timestamp}] 📤 Enviado: <ACK>")
            
            # Mostrar punto cada segundo si no hay datos
            if time.time() - last_data_time > 5:
                print(".", end="", flush=True)
                last_data_time = time.time()
            
            time.sleep(0.01)
            
        except KeyboardInterrupt:
            print("\n\n👋 Cerrando...")
            break
    
    ser.close()
    print("✅ Puerto cerrado")
    
except pyserial.SerialException as e:
    print(f"\n❌ Error: {e}")
    print("\n💡 Verifica que:")
    print("   1. El puerto COM8 no esté siendo usado por otro programa")
    print("   2. Los drivers del adaptador USB-Serial estén instalados")
    print("   3. El cable esté bien conectado")
    
except Exception as e:
    print(f"\n❌ Error inesperado: {e}")

print("\n" + "="*60 + "\n")

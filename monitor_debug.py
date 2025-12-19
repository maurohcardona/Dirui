"""
Monitor de debugging completo - Muestra TODA la actividad del puerto
"""
import serial as pyserial
import time

print("\n" + "="*70)
print("🔬 MONITOR DEBUG - Mostrando TODA la actividad del puerto")
print("="*70 + "\n")

try:
    ser = pyserial.Serial(
        port='COM8',
        baudrate=115200,
        bytesize=pyserial.EIGHTBITS,
        parity=pyserial.PARITY_NONE,
        stopbits=pyserial.STOPBITS_ONE,
        timeout=0.1,
        xonxoff=False,
        rtscts=False
    )
    
    print(f"✅ Puerto COM8 abierto")
    print(f"📊 Configuración: 115200 8N1")
    print(f"🔌 RTS: {ser.rts} | DTR: {ser.dtr}")
    print(f"🔌 CTS: {ser.cts} | DSR: {ser.dsr} | RI: {ser.ri} | CD: {ser.cd}")
    
    # Activar señales de control
    ser.dtr = True
    ser.rts = True
    time.sleep(0.1)
    
    print(f"🔌 Después de activar DTR/RTS:")
    print(f"🔌 RTS: {ser.rts} | DTR: {ser.dtr}")
    print(f"🔌 CTS: {ser.cts} | DSR: {ser.dsr}")
    
    print(f"\n⏳ Esperando datos...")
    print(f"   1. Envía una muestra desde el analizador")
    print(f"   2. Presiona el botón SEND/TRANSMIT si existe")
    print(f"   3. Verifica que el cable esté en el puerto HOST del analizador\n")
    
    last_cts = ser.cts
    last_dsr = ser.dsr
    byte_count = 0
    
    while True:
        # Verificar cambios en señales de control
        if ser.cts != last_cts:
            print(f"⚡ CTS cambió: {last_cts} → {ser.cts}")
            last_cts = ser.cts
            
        if ser.dsr != last_dsr:
            print(f"⚡ DSR cambió: {last_dsr} → {ser.dsr}")
            last_dsr = ser.dsr
        
        # Verificar bytes en buffer
        waiting = ser.in_waiting
        if waiting > 0:
            print(f"\n🎯 ¡{waiting} bytes detectados!")
            data = ser.read(waiting)
            byte_count += len(data)
            
            # Mostrar en HEX
            hex_str = ' '.join([f'{b:02X}' for b in data])
            print(f"📦 HEX: {hex_str}")
            
            # Mostrar como texto
            text = data.decode('latin-1', errors='ignore')
            print(f"📝 Texto: {repr(text)}")
            
            # Mostrar caracteres de control
            formatted = ""
            for b in data:
                if b == 0x05:
                    formatted += "<ENQ>"
                    # Responder con ACK
                    ser.write(b'\x06')
                    print(f"📤 Enviado: <ACK>")
                elif b == 0x06:
                    formatted += "<ACK>"
                elif b == 0x02:
                    formatted += "<STX>"
                elif b == 0x03:
                    formatted += "<ETX>"
                elif b == 0x17:
                    formatted += "<ETB>"
                elif b == 0x04:
                    formatted += "<EOT>"
                elif b == 0x0D:
                    formatted += "<CR>"
                elif b == 0x0A:
                    formatted += "<LF>"
                elif 32 <= b < 127:
                    formatted += chr(b)
                else:
                    formatted += f"[{b:02X}]"
            
            print(f"🔤 Formateado: {formatted}")
            print(f"📊 Total bytes recibidos: {byte_count}\n")
        
        time.sleep(0.05)
        print(".", end="", flush=True)
        
except KeyboardInterrupt:
    print("\n\n👋 Deteniendo...")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    
finally:
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("🔌 Puerto cerrado\n")

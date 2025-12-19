"""
Prueba diferentes combinaciones de DTR/RTS para comunicación serial
"""
import serial as pyserial
import time

configurations = [
    {"dtr": True, "rts": True, "name": "DTR=ON, RTS=ON"},
    {"dtr": True, "rts": False, "name": "DTR=ON, RTS=OFF"},
    {"dtr": False, "rts": True, "name": "DTR=OFF, RTS=ON"},
    {"dtr": False, "rts": False, "name": "DTR=OFF, RTS=OFF"},
]

print("\n" + "="*70)
print("🔧 PROBANDO DIFERENTES CONFIGURACIONES DTR/RTS")
print("="*70 + "\n")

for i, config in enumerate(configurations, 1):
    print(f"\n{'='*70}")
    print(f"Prueba {i}/4: {config['name']}")
    print(f"{'='*70}")
    
    try:
        ser = pyserial.Serial(
            port='COM8',
            baudrate=115200,
            bytesize=pyserial.EIGHTBITS,
            parity=pyserial.PARITY_NONE,
            stopbits=pyserial.STOPBITS_ONE,
            timeout=0.5,
            xonxoff=False,
            rtscts=False,
            dsrdtr=False
        )
        
        # Configurar DTR/RTS
        ser.dtr = config['dtr']
        ser.rts = config['rts']
        time.sleep(0.2)
        
        print(f"✅ Puerto abierto")
        print(f"📊 DTR={ser.dtr} RTS={ser.rts} CTS={ser.cts} DSR={ser.dsr}")
        print(f"\n⏳ Esperando 5 segundos por datos...")
        print(f"   🔬 ENVÍA UNA MUESTRA AHORA\n")
        
        # Esperar 5 segundos
        for sec in range(5):
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                print(f"\n🎯 ¡DATOS RECIBIDOS! {len(data)} bytes")
                hex_str = ' '.join([f'{b:02X}' for b in data[:50]])
                print(f"📦 HEX: {hex_str}")
                
                # Si recibe ENQ, responder con ACK
                if b'\x05' in data:
                    print(f"📥 Recibido: <ENQ>")
                    ser.write(b'\x06')
                    print(f"📤 Enviado: <ACK>")
                    
                    # Leer más datos
                    time.sleep(0.5)
                    if ser.in_waiting > 0:
                        more_data = ser.read(ser.in_waiting)
                        print(f"📦 Más datos: {len(more_data)} bytes")
                
                print(f"\n✅ ¡ESTA CONFIGURACIÓN FUNCIONA!")
                print(f"   Use: DTR={config['dtr']}, RTS={config['rts']}")
                ser.close()
                exit(0)
            
            time.sleep(1)
            print(f"   {sec+1}/5...", end=" ")
        
        print(f"\n❌ No se recibieron datos con esta configuración")
        ser.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    if i < len(configurations):
        print("\n⏳ Esperando 2 segundos antes de la siguiente prueba...")
        time.sleep(2)

print("\n" + "="*70)
print("❌ Ninguna configuración funcionó")
print("="*70)
print("\n💡 Posibles soluciones:")
print("   1. Verifica los drivers del adaptador Prolific")
print("   2. Prueba desinstalar y reinstalar el driver")
print("   3. Descarga el driver oficial de Prolific")
print("   4. Intenta un adaptador USB-Serial diferente (FTDI)")
print("="*70 + "\n")

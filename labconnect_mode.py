"""
Simula exactamente cómo LabConnect abre el puerto serial
Basado en los parámetros vistos en el log
"""
import serial
import time
import sys

print("\n" + "="*70)
print("🔬 MODO COMPATIBLE LABCONNECT")
print("="*70)
print("Configuración exacta:")
print("  Puerto: COM8")
print("  Baudios: 9600")
print("  Data Bits: 8")
print("  Stop Bits: 1")
print("  Parity: 0 (NONE)")
print("  Flow Control: 0 (NONE)")
print("="*70 + "\n")

try:
    # Abrir puerto exactamente como LabConnect
    port = serial.Serial()
    port.port = 'COM8'
    port.baudrate = 9600
    port.bytesize = serial.EIGHTBITS
    port.parity = serial.PARITY_NONE
    port.stopbits = serial.STOPBITS_ONE
    port.timeout = 1
    port.xonxoff = False  # Flow Control = 0
    port.rtscts = False   # Flow Control = 0
    port.dsrdtr = False   # Flow Control = 0
    
    port.open()
    
    print(f"✅ Puerto abierto: {port.is_open}")
    print(f"📊 Parámetros:")
    print(f"   Baudrate: {port.baudrate}")
    print(f"   Bytesize: {port.bytesize}")
    print(f"   Parity: {port.parity}")
    print(f"   Stopbits: {port.stopbits}")
    print(f"   Timeout: {port.timeout}")
    print(f"   XON/XOFF: {port.xonxoff}")
    print(f"   RTS/CTS: {port.rtscts}")
    print(f"   DSR/DTR: {port.dsrdtr}")
    print()
    
    # Limpiar buffers
    port.reset_input_buffer()
    port.reset_output_buffer()
    
    print("⏳ Esperando datos del analizador...")
    print("   🔬 ENVÍA UNA MUESTRA AHORA")
    print("   Presiona Ctrl+C para salir\n")
    
    message_count = 0
    
    while True:
        if port.in_waiting > 0:
            # Leer byte por byte
            byte = port.read(1)
            
            if byte == b'\x05':  # ENQ
                print(f"Receive: <ENQ>")
                port.write(b'\x06')  # ACK
                print(f"Send   : <ACK>")
                message_count += 1
                
            elif byte == b'\x02':  # STX
                print(f"Receive: <STX>")
                # Leer hasta ETX o ETB
                message = byte
                while True:
                    b = port.read(1)
                    if not b:
                        break
                    message += b
                    
                    if b == b'\x03' or b == b'\x17':  # ETX o ETB
                        # Leer checksum y CRLF
                        checksum = port.read(2)
                        message += checksum
                        crlf = port.read(2)
                        if crlf == b'\x0D\x0A':
                            message += crlf
                        break
                
                # Mostrar mensaje
                text = message.decode('latin-1', errors='ignore')
                clean = text.replace('\x02','').replace('\x03','').replace('\x17','').replace('\x0D','').replace('\x0A','')
                print(f"Receive: {clean}")
                
                # Responder ACK
                port.write(b'\x06')
                print(f"Send   : <ACK>")
                
            elif byte == b'\x04':  # EOT
                print(f"Receive: <EOT>")
                port.write(b'\x06')
                print(f"Send   : <ACK>")
                print(f"\n✅ Transmisión #{message_count} completada\n")
                
        time.sleep(0.01)
        
except KeyboardInterrupt:
    print("\n\n👋 Cerrando...")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    
finally:
    if 'port' in locals() and port.is_open:
        port.close()
        print("🔌 Puerto cerrado\n")

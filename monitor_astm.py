"""
Monitor con respuesta ASTM automática - Responde a ENQ con ACK
"""
import serial as pyserial
import time

# Caracteres de control ASTM
ENQ = b'\x05'  # Enquiry
ACK = b'\x06'  # Acknowledge
STX = b'\x02'  # Start of Text
ETX = b'\x03'  # End of Text
ETB = b'\x17'  # End of Transmission Block
EOT = b'\x04'  # End of Transmission
CR = b'\x0D'   # Carriage Return
LF = b'\x0A'   # Line Feed

def format_message(data):
    """Formatea bytes para mostrar caracteres de control"""
    result = ""
    for byte in data:
        b = bytes([byte])
        if b == ENQ:
            result += "<ENQ>"
        elif b == ACK:
            result += "<ACK>"
        elif b == STX:
            result += "<STX>"
        elif b == ETX:
            result += "<ETX>"
        elif b == ETB:
            result += "<ETB>"
        elif b == EOT:
            result += "<EOT>"
        elif b == CR:
            result += "<CR>"
        elif b == LF:
            result += "<LF>"
        elif 32 <= byte < 127:  # Caracteres imprimibles
            result += chr(byte)
        else:
            result += f"<{byte:02X}>"
    return result

print("\n" + "="*70)
print("🔬 MONITOR ASTM - Puerto COM8 @ 115200 baudios")
print("="*70)
print("📡 Este monitor responde automáticamente al protocolo ASTM:")
print("   • Recibe <ENQ> → Envía <ACK>")
print("   • Recibe datos → Envía <ACK>")
print("   • Recibe <EOT> → Envía <ACK>")
print("="*70 + "\n")

try:
    # Abrir puerto COM8 con la configuración exacta de LabConnect
    ser = pyserial.Serial(
        port='COM8',
        baudrate=115200,
        bytesize=pyserial.EIGHTBITS,
        parity=pyserial.PARITY_NONE,
        stopbits=pyserial.STOPBITS_ONE,
        timeout=0.5,
        xonxoff=False,
        rtscts=False
    )
    
    print(f"✅ Puerto COM8 abierto correctamente")
    print(f"⏳ Esperando datos del analizador BCC3600...")
    print(f"   Presiona Ctrl+C para salir\n")
    
    message_count = 0
    
    while True:
        if ser.in_waiting > 0:
            # Leer un byte a la vez para procesamiento inmediato
            data = ser.read(1)
            timestamp = time.strftime("%H:%M:%S")
            
            # Mostrar lo recibido
            print(f"[{timestamp}] 📥 Receive: {format_message(data)}", end="")
            
            # Responder según el protocolo ASTM
            if data == ENQ:
                # Responder inmediatamente con ACK
                ser.write(ACK)
                print(f"\n[{timestamp}] 📤 Send   : <ACK>")
                message_count += 1
                
            elif data == EOT:
                # Fin de transmisión
                print(f"\n[{timestamp}] 📤 Send   : <ACK>")
                ser.write(ACK)
                print(f"\n{'='*70}")
                print(f"✅ Transmisión #{message_count} completada")
                print(f"{'='*70}\n")
                
            elif data == STX:
                # Inicio de mensaje - leer hasta ETX o ETB
                print("")
                message = data
                
                while True:
                    byte = ser.read(1)
                    if not byte:
                        break
                    
                    message += byte
                    print(format_message(byte), end="")
                    
                    if byte == ETX or byte == ETB:
                        # Leer checksum (2 bytes)
                        checksum = ser.read(2)
                        message += checksum
                        print(format_message(checksum), end="")
                        
                        # Leer CR LF si existen
                        crlf = ser.read(2)
                        if crlf == CR + LF:
                            message += crlf
                            print(format_message(crlf), end="")
                        elif crlf:
                            # Devolver al buffer si no es CRLF
                            ser.reset_input_buffer()
                        
                        # Responder con ACK
                        print(f"\n[{timestamp}] 📤 Send   : <ACK>")
                        ser.write(ACK)
                        break
                
                # Mostrar el mensaje decodificado
                try:
                    text = message.decode('latin-1', errors='ignore')
                    text_clean = text.replace('\x02', '').replace('\x03', '').replace('\x17', '').replace('\x0D', '').replace('\x0A', '')
                    if text_clean:
                        print(f"    📝 Texto: {text_clean}")
                except:
                    pass
                
                print()
        else:
            # Pequeña pausa para no saturar CPU
            time.sleep(0.01)
            
except KeyboardInterrupt:
    print("\n\n👋 Cerrando monitor...")
    
except pyserial.SerialException as e:
    print(f"\n❌ Error: {e}")
    print("\n💡 Verifica que:")
    print("   1. El puerto COM8 esté disponible")
    print("   2. No haya otra aplicación usando el puerto")
    print("   3. El adaptador USB esté conectado")
    
except Exception as e:
    print(f"\n❌ Error inesperado: {e}")
    
finally:
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("🔌 Puerto cerrado\n")

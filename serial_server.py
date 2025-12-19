"""
Servidor Serial para recibir datos del analizador hematológico BCC3600 por RS232
"""
import serial as pyserial
import threading
import queue
from datetime import datetime
from astm_protocol import ASTMProtocol
from hemogram_parser import HemogramParser


class SerialHematologyServer:
    """Servidor Serial para comunicación con analizador hematológico por RS232"""
    
    def __init__(self, port='COM8', baudrate=115200, timeout=1):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial_connection = None
        self.is_running = False
        self.hemogram_queue = queue.Queue()
        self.parser = HemogramParser()
        
    def start(self):
        """Inicia el servidor serial"""
        try:
            # Configuración del puerto serie según los logs del analizador
            self.serial_connection = pyserial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=pyserial.EIGHTBITS,      # 8 bits de datos
                parity=pyserial.PARITY_NONE,      # Sin paridad
                stopbits=pyserial.STOPBITS_ONE,   # 1 bit de parada
                timeout=self.timeout,
                xonxoff=False,                  # Sin control de flujo XON/XOFF
                rtscts=False                    # Sin control de flujo RTS/CTS
            )
            
            self.is_running = True
            
            print("\n" + "="*60)
            print("🔬 SERVIDOR SERIAL INICIADO")
            print("="*60)
            print(f"📡 Puerto: {self.port}")
            print(f"⚡ Baudios: {self.baudrate}")
            print(f"📊 Config: 8N1 (8 bits, sin paridad, 1 bit parada)")
            print(f"🔌 Estado: {'✅ CONECTADO' if self.serial_connection.is_open else '❌ ERROR'}")
            print("="*60)
            print("⏳ Esperando datos del analizador BCC3600...\n")
            
            # Thread para leer datos
            read_thread = threading.Thread(target=self._read_serial_data, daemon=True)
            read_thread.start()
            
        except pyserial.SerialException as e:
            print(f"\n❌ Error abriendo puerto {self.port}: {e}")
            print("\n💡 Verifica que:")
            print(f"   - El puerto {self.port} exista y esté disponible")
            print("   - No haya otra aplicación usando el puerto")
            print("   - Los drivers del adaptador USB-Serial estén instalados")
            print("\n🔍 Puertos disponibles:")
            import serial.tools.list_ports
            for port in pyserial.tools.list_ports.comports():
                print(f"   - {port.device}: {port.description}")
            self.is_running = False
    
    def _read_serial_data(self):
        """Lee datos del puerto serial"""
        import time
        buffer = b''
        print("📖 Thread de lectura iniciado...")
        last_result_time = time.time()
        TIMEOUT = 3.0  # segundos sin datos para forzar hemograma
        while self.is_running:
            try:
                if self.serial_connection and self.serial_connection.in_waiting > 0:
                    # Leer datos disponibles
                    data = self.serial_connection.read(self.serial_connection.in_waiting)
                    buffer += data
                    print(f"📦 Recibidos {len(data)} bytes en buffer")
                    # Procesar mensajes en el buffer
                    messages = self._extract_messages(buffer)
                    for message_data in messages:
                        # Parsear mensaje
                        message = ASTMProtocol.parse_message(message_data)
                        if message:
                            timestamp = datetime.now().strftime("%H:%M:%S")
                            print(f"[{timestamp}] 📥 Receive: {self._format_message(message_data)}")
                            # Crear respuesta
                            response = ASTMProtocol.create_response(message if message in ["ENQ", "EOT"] else "data")
                            if response:
                                self.serial_connection.write(response)
                                print(f"[{timestamp}] 📤 Send: {self._format_message(response)}")
                            # Procesar mensaje si contiene datos
                            if message not in ["ENQ", "ACK", "EOT"]:
                                result = self.parser.process_message(message)
                                last_result_time = time.time()
                                if result and result['type'] == 'complete':
                                    # Hemograma completo recibido
                                    summary = self.parser.get_hemogram_summary()
                                    self.hemogram_queue.put(summary)
                                    print(f"\n✨ Hemograma completo recibido - ID: {summary.get('sample_id')}")
                                    print(f"   Parámetros: {len(summary.get('parameters', {}))} | Anormales: {summary.get('abnormal_count', 0)}\n")
                    # Limpiar buffer procesado
                    buffer = b''
                else:
                    # Timeout: si han pasado TIMEOUT segundos desde el último resultado y hay datos acumulados
                    if self.parser.current_sample.get('results') and (time.time() - last_result_time > TIMEOUT):
                        # Forzar sample_id si no existe
                        if not self.parser.current_sample.get('sample_id'):
                            self.parser.current_sample['sample_id'] = str(int(time.time()))
                        summary = self.parser.get_hemogram_summary()
                        if summary and summary.get('parameters'):
                            self.hemogram_queue.put(summary)
                            print(f"\n⏰ Timeout: Hemograma forzado - ID: {summary.get('sample_id')}")
                            print(f"   Parámetros: {len(summary.get('parameters', {}))} | Anormales: {summary.get('abnormal_count', 0)}\n")
                        # Limpiar muestra actual para evitar duplicados
                        self.parser.current_sample = {}
                        last_result_time = time.time()
                    time.sleep(0.01)
            except pyserial.SerialException as e:
                print(f"\n❌ Error leyendo puerto serial: {e}")
                self.is_running = False
                break
            except Exception as e:
                print(f"\n❌ Error procesando datos: {e}")
    
    def _extract_messages(self, buffer: bytes) -> list:
        """Extrae mensajes individuales del buffer"""
        messages = []
        
        # Buscar ENQ
        if ASTMProtocol.ENQ in buffer:
            messages.append(ASTMProtocol.ENQ)
            buffer = buffer.replace(ASTMProtocol.ENQ, b'', 1)
        
        # Buscar bloques STX...ETX/ETB
        while ASTMProtocol.STX in buffer:
            start = buffer.find(ASTMProtocol.STX)
            
            # Buscar fin del bloque
            end_etx = buffer.find(ASTMProtocol.ETX, start)
            end_etb = buffer.find(ASTMProtocol.ETB, start)
            
            end = -1
            if end_etx != -1 and end_etb != -1:
                end = min(end_etx, end_etb) + 1
            elif end_etx != -1:
                end = end_etx + 1
            elif end_etb != -1:
                end = end_etb + 1
            
            if end != -1:
                # Incluir hasta LF si existe
                if end + 2 < len(buffer) and buffer[end:end+2] == ASTMProtocol.CR + ASTMProtocol.LF:
                    end += 2
                
                messages.append(buffer[start:end])
                buffer = buffer[end:]
            else:
                break
        
        # Buscar EOT
        if ASTMProtocol.EOT in buffer:
            messages.append(ASTMProtocol.EOT)
        
        return messages
    
    def _format_message(self, data: bytes) -> str:
        """Formatea un mensaje para mostrar en consola"""
        formatted = data.decode('latin-1', errors='ignore')
        
        # Reemplazar caracteres de control por sus nombres
        replacements = {
            '\x05': '<ENQ>',
            '\x06': '<ACK>',
            '\x02': '<STX>',
            '\x03': '<ETX>',
            '\x17': '<ETB>',
            '\x04': '<EOT>',
            '\x0D': '<CR>',
            '\x0A': '<LF>'
        }
        
        for char, name in replacements.items():
            formatted = formatted.replace(char, name)
        
        return formatted
    
    def get_latest_hemogram(self):
        """Obtiene el último hemograma de la cola"""
        try:
            return self.hemogram_queue.get_nowait()
        except queue.Empty:
            return None
    
    def get_all_hemograms(self):
        """Obtiene todos los hemogramas pendientes"""
        hemograms = []
        while not self.hemogram_queue.empty():
            try:
                hemograms.append(self.hemogram_queue.get_nowait())
            except queue.Empty:
                break
        return hemograms
    
    def stop(self):
        """Detiene el servidor"""
        self.is_running = False
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
        print("\n🛑 Servidor serial detenido")


if __name__ == "__main__":
    # Servidor standalone para pruebas
    print("\n💡 Para cambiar el puerto COM, edita el parámetro 'port=' abajo")
    print("💡 Ejecuta 'python detect_ports.py' para ver puertos disponibles\n")
    
    # CONFIGURACIÓN: Cambia el puerto según tu sistema
    server = SerialHematologyServer(port='COM8', baudrate=115200)
    server.start()
    
    try:
        # Mantener el servidor corriendo
        while True:
            # Mostrar hemogramas recibidos
            hemogram = server.get_latest_hemogram()
            if hemogram:
                print("\n" + "="*60)
                print(f"HEMOGRAMA - ID: {hemogram.get('sample_id')}")
                print("="*60)
                for code, param in hemogram.get('parameters', {}).items():
                    flag = f" [{param['flags']}]" if param['flags'] else ""
                    print(f"{param['name']:40} {param['value']:>8} {param['units']:12} ({param['ref_range']}){flag}")
                print("="*60 + "\n")
            
            import time
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n👋 Cerrando servidor...")
        server.stop()

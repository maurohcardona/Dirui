"""
Servidor Socket para recibir datos del analizador hematológico BCC3600
"""
import socket
import threading
import queue
from datetime import datetime
from astm_protocol import ASTMProtocol
from hemogram_parser import HemogramParser


class HematologyServer:
    """Servidor TCP/Socket para comunicación con analizador hematológico"""
    
    def __init__(self, host='0.0.0.0', port=5000):
        self.host = host
        self.port = port
        self.server_socket = None
        self.is_running = False
        self.hemogram_queue = queue.Queue()
        self.parser = HemogramParser()
        self.clients = []
        
    def start(self):
        """Inicia el servidor socket"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.is_running = True
            
            print(f"🔬 Servidor hematológico iniciado en {self.host}:{self.port}")
            print(f"⏳ Esperando conexión del analizador BCC3600...")
            
            # Thread para aceptar conexiones
            accept_thread = threading.Thread(target=self._accept_connections, daemon=True)
            accept_thread.start()
            
        except Exception as e:
            print(f"❌ Error al iniciar servidor: {e}")
            self.is_running = False
    
    def _accept_connections(self):
        """Acepta conexiones entrantes"""
        while self.is_running:
            try:
                client_socket, address = self.server_socket.accept()
                print(f"✅ Analizador conectado desde {address}")
                
                # Thread para manejar cada cliente
                client_thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_socket, address),
                    daemon=True
                )
                client_thread.start()
                
            except Exception as e:
                if self.is_running:
                    print(f"❌ Error aceptando conexión: {e}")
    
    def _handle_client(self, client_socket, address):
        """Maneja la comunicación con un cliente conectado"""
        buffer = b''
        
        try:
            while self.is_running:
                # Recibir datos
                data = client_socket.recv(4096)
                
                if not data:
                    print(f"🔌 Conexión cerrada por {address}")
                    break
                
                buffer += data
                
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
                            client_socket.send(response)
                            print(f"[{timestamp}] 📤 Send: {self._format_message(response)}")
                        
                        # Procesar mensaje si contiene datos
                        if message not in ["ENQ", "ACK", "EOT"]:
                            result = self.parser.process_message(message)
                            
                            if result and result['type'] == 'complete':
                                # Hemograma completo recibido
                                summary = self.parser.get_hemogram_summary()
                                self.hemogram_queue.put(summary)
                                print(f"\n✨ Hemograma completo recibido - ID: {summary.get('sample_id')}")
                                print(f"   Parámetros: {len(summary.get('parameters', {}))} | Anormales: {summary.get('abnormal_count', 0)}\n")
                
                # Limpiar buffer procesado
                buffer = b''
                
        except Exception as e:
            print(f"❌ Error manejando cliente {address}: {e}")
        finally:
            client_socket.close()
            print(f"🔌 Conexión cerrada con {address}")
    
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
        if self.server_socket:
            self.server_socket.close()
        print("🛑 Servidor detenido")


if __name__ == "__main__":
    # Servidor standalone para pruebas
    server = HematologyServer(host='0.0.0.0', port=5000)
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

"""
Script de prueba para simular el envío de datos del analizador BCC3600
Útil para testing sin tener el analizador físico conectado
"""
import socket
import time


class BCC3600Simulator:
    """Simula el envío de datos desde el analizador BCC3600"""
    
    # Caracteres de control ASTM
    ENQ = b'\x05'
    ACK = b'\x06'
    STX = b'\x02'
    ETX = b'\x03'
    ETB = b'\x17'
    EOT = b'\x04'
    CR = b'\x0D'
    LF = b'\x0A'
    
    def __init__(self, host='localhost', port=5000):
        self.host = host
        self.port = port
        self.socket = None
    
    def connect(self):
        """Conecta al servidor"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((self.host, self.port))
        print(f"✅ Conectado a {self.host}:{self.port}")
    
    def send_message(self, message):
        """Envía un mensaje y espera respuesta"""
        self.socket.send(message)
        print(f"📤 Enviado: {self._format(message)}")
        
        # Esperar respuesta
        response = self.socket.recv(1024)
        if response:
            print(f"📥 Recibido: {self._format(response)}")
        
        time.sleep(0.1)
    
    def _format(self, data):
        """Formatea mensaje para mostrar"""
        s = data.decode('latin-1', errors='ignore')
        replacements = {
            '\x05': '<ENQ>', '\x06': '<ACK>', '\x02': '<STX>',
            '\x03': '<ETX>', '\x17': '<ETB>', '\x04': '<EOT>',
            '\x0D': '<CR>', '\x0A': '<LF>'
        }
        for char, name in replacements.items():
            s = s.replace(char, name)
        return s
    
    def send_hemogram(self, sample_id="TEST001"):
        """Envía un hemograma completo de prueba"""
        print(f"\n🔬 Enviando hemograma de prueba: {sample_id}\n")
        
        # 1. ENQ
        self.send_message(self.ENQ)
        
        # 2. Header
        msg = self.STX + b'1H|\\^&|||BCC3600|||||HOST||P|1|20251212120000' + self.CR + self.ETX + b'AA' + self.CR + self.LF
        self.send_message(msg)
        
        # 3. Patient
        msg = self.STX + b'2P|1|||||||||||||^Y||||||||||||||||||||' + self.CR + self.ETX + b'BB' + self.CR + self.LF
        self.send_message(msg)
        
        # 4. Order
        order_msg = f'3O|1|{sample_id}^|||R||20251212115000|||||||20251212115500|WB|||0||||20251212120000||||||||'
        msg = self.STX + order_msg.encode() + self.CR + self.ETX + b'CC' + self.CR + self.LF
        self.send_message(msg)
        
        # 5-25. Resultados
        results = [
            '4R|1|^^^WBC|7.50|10*9/L|4-10|||O|||||',
            '5R|2|^^^LYM#|2.10|10*9/L|0.6-3.5|||O|||||',
            '6R|3|^^^MXD#|0.70|10*9/L|0.1-0.9|||O|||||',
            '7R|4|^^^NEUT#|4.70|10*9/L|1.3-6.7|||O|||||',
            '0R|5|^^^LYM%|28.0|%|14-53|||O|||||',
            '1R|6|^^^MXD%|9.3|%|3-16|||O|||||',
            '2R|7|^^^NEUT%|62.7|%|30-90|||O|||||',
            '3R|8|^^^RBC|4.80|10*12/L|3.5-5.5|||O|||||',
            '4R|9|^^^HGB|14.2|g/dL|11-16|||O|||||',
            '5R|10|^^^MCV|88.5|fL|80-100|||O|||||',
            '6R|11|^^^MCH|29.6|pg|27-34|||O|||||',
            '7R|12|^^^MCHC|334|g/L|320-360|||O|||||',
            '0R|13|^^^RDW_CV|13.2|%|11-16|||O|||||',
            '1R|14|^^^RDW_SD|42.1|fL|35-56|||O|||||',
            '2R|15|^^^HCT|42.5|%|35-50|||O|||||',
            '3R|16|^^^PLT|245|10*9/L|100-300|||O|||||',
            '4R|17|^^^MPV|9.8|fL|7-13|||O|||||',
            '5R|18|^^^PDW|15.5|fL|15-18|||O|||||',
            '6R|19|^^^PCT|0.240|%|0.1-0.28|||O|||||',
            '7R|20|^^^P_LCR|22.5|%|13-43|||O|||||',
            '0R|21|^^^P_LCC|58|10*9/L|13-129|||O|||||',
        ]
        
        for i, result in enumerate(results, start=4):
            checksum = format(sum(result.encode()) % 256, '02X')
            msg = self.STX + result.encode() + self.CR + self.ETX + checksum.encode() + self.CR + self.LF
            self.send_message(msg)
        
        # Terminator
        msg = self.STX + b'4L|1|N' + self.CR + self.ETX + b'DD' + self.CR + self.LF
        self.send_message(msg)
        
        # EOT
        self.send_message(self.EOT)
        
        print(f"\n✅ Hemograma {sample_id} enviado completamente\n")
    
    def send_abnormal_hemogram(self, sample_id="TEST002"):
        """Envía un hemograma con valores anormales"""
        print(f"\n🔬 Enviando hemograma con valores ANORMALES: {sample_id}\n")
        
        self.send_message(self.ENQ)
        
        # Header
        msg = self.STX + b'1H|\\^&|||BCC3600|||||HOST||P|1|20251212120500' + self.CR + self.ETX + b'AA' + self.CR + self.LF
        self.send_message(msg)
        
        # Patient
        msg = self.STX + b'2P|1|||||||||||||^Y||||||||||||||||||||' + self.CR + self.ETX + b'BB' + self.CR + self.LF
        self.send_message(msg)
        
        # Order
        order_msg = f'3O|1|{sample_id}^|||R||20251212120000|||||||20251212120400|WB|||0||||20251212120500||||||||'
        msg = self.STX + order_msg.encode() + self.CR + self.ETX + b'CC' + self.CR + self.LF
        self.send_message(msg)
        
        # Resultados con valores H (High) y L (Low)
        results = [
            '4R|1|^^^WBC|15.30|10*9/L|4-10|H||O|||||',  # Alto
            '5R|2|^^^LYM#|0.50|10*9/L|0.6-3.5|L||O|||||',  # Bajo
            '6R|3|^^^MXD#|0.80|10*9/L|0.1-0.9|||O|||||',
            '7R|4|^^^NEUT#|14.00|10*9/L|1.3-6.7|H||O|||||',  # Alto
            '0R|5|^^^LYM%|3.3|%|14-53|L||O|||||',  # Bajo
            '1R|6|^^^MXD%|5.2|%|3-16|||O|||||',
            '2R|7|^^^NEUT%|91.5|%|30-90|H||O|||||',  # Alto
            '3R|8|^^^RBC|3.20|10*12/L|3.5-5.5|L||O|||||',  # Bajo
            '4R|9|^^^HGB|9.8|g/dL|11-16|L||O|||||',  # Bajo
            '5R|10|^^^MCV|85.0|fL|80-100|||O|||||',
            '6R|11|^^^MCH|28.5|pg|27-34|||O|||||',
            '7R|12|^^^MCHC|325|g/L|320-360|||O|||||',
            '0R|13|^^^RDW_CV|18.5|%|11-16|H||O|||||',  # Alto
            '1R|14|^^^RDW_SD|58.0|fL|35-56|H||O|||||',  # Alto
            '2R|15|^^^HCT|32.0|%|35-50|L||O|||||',  # Bajo
            '3R|16|^^^PLT|95|10*9/L|100-300|L||O|||||',  # Bajo
            '4R|17|^^^MPV|10.2|fL|7-13|||O|||||',
            '5R|18|^^^PDW|16.8|fL|15-18|||O|||||',
            '6R|19|^^^PCT|0.095|%|0.1-0.28|L||O|||||',  # Bajo
            '7R|20|^^^P_LCR|28.0|%|13-43|||O|||||',
            '0R|21|^^^P_LCC|27|10*9/L|13-129|||O|||||',
        ]
        
        for result in results:
            checksum = format(sum(result.encode()) % 256, '02X')
            msg = self.STX + result.encode() + self.CR + self.ETX + checksum.encode() + self.CR + self.LF
            self.send_message(msg)
        
        # Terminator
        msg = self.STX + b'4L|1|N' + self.CR + self.ETX + b'DD' + self.CR + self.LF
        self.send_message(msg)
        
        # EOT
        self.send_message(self.EOT)
        
        print(f"\n✅ Hemograma anormal {sample_id} enviado completamente\n")
    
    def close(self):
        """Cierra la conexión"""
        if self.socket:
            self.socket.close()
            print("🔌 Conexión cerrada")


def main():
    """Función principal para testing"""
    print("\n" + "="*60)
    print("🧪 SIMULADOR DE ANALIZADOR BCC3600")
    print("="*60 + "\n")
    
    simulator = BCC3600Simulator(host='localhost', port=5000)
    
    try:
        simulator.connect()
        
        print("\n1️⃣  Enviando hemograma NORMAL...")
        time.sleep(1)
        simulator.send_hemogram(sample_id="TEST001")
        
        time.sleep(3)
        
        print("\n2️⃣  Enviando hemograma ANORMAL...")
        time.sleep(1)
        simulator.send_abnormal_hemogram(sample_id="TEST002")
        
        time.sleep(3)
        
        print("\n3️⃣  Enviando otro hemograma NORMAL...")
        time.sleep(1)
        simulator.send_hemogram(sample_id="TEST003")
        
        print("\n" + "="*60)
        print("✅ Simulación completada")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Asegúrate de que el servidor esté ejecutándose:")
        print("   python web_interface.py")
        print("   o")
        print("   python hematology_server.py\n")
    
    finally:
        simulator.close()


if __name__ == "__main__":
    main()

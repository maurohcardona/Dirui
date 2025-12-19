"""
Parser de protocolo ASTM para analizador hematológico BCC3600
"""
import re
from typing import Dict, List, Optional


class ASTMProtocol:
    """Maneja el protocolo ASTM para comunicación con analizador hematológico"""
    
    # Caracteres de control
    ENQ = b'\x05'  # Enquiry
    ACK = b'\x06'  # Acknowledge
    NAK = b'\x15'  # Negative Acknowledge
    STX = b'\x02'  # Start of Text
    ETX = b'\x03'  # End of Text
    ETB = b'\x17'  # End of Transmission Block
    EOT = b'\x04'  # End of Transmission
    CR = b'\x0D'   # Carriage Return
    LF = b'\x0A'   # Line Feed
    
    @staticmethod
    def parse_message(data: bytes) -> Optional[str]:
        """
        Parsea un mensaje ASTM y retorna el contenido sin caracteres de control
        """
        if not data:
            return None
            
        # Remover caracteres de control
        message = data.decode('latin-1', errors='ignore')
        
        # Detectar tipo de mensaje
        if ASTMProtocol.ENQ in data:
            return "ENQ"
        elif ASTMProtocol.ACK in data:
            return "ACK"
        elif ASTMProtocol.EOT in data:
            return "EOT"
        elif ASTMProtocol.STX in data:
            # Extraer contenido entre STX y ETX/ETB
            content = message.replace('\x02', '').replace('\x03', '').replace('\x17', '')
            content = content.replace('\r', '').replace('\n', '')
            return content
            
        return message
    
    @staticmethod
    def extract_fields(message: str) -> List[str]:
        """
        Extrae los campos de un mensaje ASTM delimitados por |
        """
        if not message:
            return []
        
        # Remover checksum si existe (últimos 2 caracteres después del último |)
        parts = message.split('|')
        
        # Limpiar el último campo que puede contener el checksum
        if parts:
            last_field = parts[-1]
            # El checksum son 2 caracteres hexadecimales al final
            if len(last_field) > 2:
                parts[-1] = last_field[:-2]
        
        return [field.strip() for field in parts]
    
    @staticmethod
    def get_record_type(fields: List[str]) -> Optional[str]:
        """
        Identifica el tipo de registro ASTM
        H = Header, P = Patient, O = Order, R = Result, L = Terminator
        """
        if not fields or len(fields) < 2:
            return None
        
        # El primer campo después del número de secuencia indica el tipo
        record_indicator = fields[0] if fields else ""
        
        if 'H' in record_indicator:
            return 'Header'
        elif 'P' in record_indicator:
            return 'Patient'
        elif 'O' in record_indicator:
            return 'Order'
        elif 'R' in record_indicator:
            return 'Result'
        elif 'L' in record_indicator:
            return 'Terminator'
        
        return None
    
    @staticmethod
    def create_response(message_type: str) -> bytes:
        """
        Crea una respuesta apropiada según el tipo de mensaje recibido
        """
        if message_type == "ENQ":
            return ASTMProtocol.ACK
        elif message_type in ["STX", "data"]:
            return ASTMProtocol.ACK
        elif message_type == "EOT":
            return b''  # No responder a EOT
        else:
            return ASTMProtocol.ACK

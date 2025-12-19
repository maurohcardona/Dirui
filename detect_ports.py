"""
Script para detectar puertos COM disponibles
"""
import serial.tools.list_ports

def list_serial_ports():
    """Lista todos los puertos serie disponibles"""
    ports = serial.tools.list_ports.comports()
    
    print("\n" + "="*60)
    print("🔌 PUERTOS SERIE DISPONIBLES")
    print("="*60)
    
    if not ports:
        print("\n❌ No se encontraron puertos COM disponibles")
        print("\n💡 Asegúrate de que:")
        print("   - El cable USB esté conectado")
        print("   - Los drivers del adaptador RS232-USB estén instalados")
        return
    
    for i, port in enumerate(ports, 1):
        print(f"\n{i}. Puerto: {port.device}")
        print(f"   Descripción: {port.description}")
        print(f"   Fabricante: {port.manufacturer or 'N/A'}")
        print(f"   VID:PID: {port.vid}:{port.pid}" if port.vid else "   VID:PID: N/A")
    
    print("\n" + "="*60)
    print(f"\nTotal de puertos encontrados: {len(ports)}")
    print("\n💡 Usa el nombre del puerto (ej: COM3, COM8) en el servidor serie")
    print("="*60 + "\n")
    
    return ports

if __name__ == "__main__":
    list_serial_ports()

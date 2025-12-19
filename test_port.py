"""
Script para verificar si un puerto COM está en uso
"""
import serial as pyserial
import sys

def test_port(port_name):
    """Intenta abrir un puerto para ver si está disponible"""
    print(f"\n🔍 Probando puerto {port_name}...")
    
    try:
        ser = pyserial.Serial(
            port=port_name,
            baudrate=115200,
            bytesize=pyserial.EIGHTBITS,
            parity=pyserial.PARITY_NONE,
            stopbits=pyserial.STOPBITS_ONE,
            timeout=1
        )
        
        print(f"✅ Puerto {port_name} está DISPONIBLE")
        print(f"   - Baudrate: {ser.baudrate}")
        print(f"   - Bytes en buffer: {ser.in_waiting}")
        
        ser.close()
        return True
        
    except pyserial.SerialException as e:
        print(f"❌ Puerto {port_name} NO está disponible")
        print(f"   Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🔌 VERIFICADOR DE PUERTOS COM")
    print("="*60)
    
    # Probar los puertos más comunes
    ports_to_test = ['COM8', 'COM9']
    
    if len(sys.argv) > 1:
        ports_to_test = sys.argv[1:]
    
    results = {}
    for port in ports_to_test:
        results[port] = test_port(port)
    
    print("\n" + "="*60)
    print("📊 RESUMEN")
    print("="*60)
    
    available = [p for p, status in results.items() if status]
    unavailable = [p for p, status in results.items() if not status]
    
    if available:
        print(f"\n✅ Puertos disponibles: {', '.join(available)}")
    if unavailable:
        print(f"\n❌ Puertos ocupados: {', '.join(unavailable)}")
        print("\n💡 Para liberar un puerto ocupado:")
        print("   1. Cierra el programa que lo está usando")
        print("   2. O desconecta y vuelve a conectar el cable USB")
    
    print("\n" + "="*60 + "\n")

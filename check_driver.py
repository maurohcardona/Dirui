"""
Verifica información del adaptador USB-Serial y su driver
"""
import serial.tools.list_ports

print("\n" + "="*70)
print("🔍 INFORMACIÓN DEL ADAPTADOR USB-SERIAL")
print("="*70 + "\n")

ports = serial.tools.list_ports.comports()

for port in ports:
    if 'Prolific' in port.description or port.device == 'COM8':
        print(f"Puerto: {port.device}")
        print(f"Descripción: {port.description}")
        print(f"Fabricante: {port.manufacturer}")
        print(f"VID:PID: {port.vid}:{port.pid}")
        print(f"Serial Number: {port.serial_number}")
        print(f"Location: {port.location}")
        print(f"HWID: {port.hwid}")
        
        # VID 1659 = Prolific falso/clonado
        # VID 067B = Prolific genuino
        if port.vid == 0x1659:
            print("\n⚠️  PROBLEMA DETECTADO:")
            print("    Este es un adaptador Prolific CLONADO (VID:1659)")
            print("    Los drivers oficiales de Prolific NO funcionan con clones")
            print("\n📋 SOLUCIONES:")
            print("    1. Instala un driver antiguo de Prolific (v3.3.2.105)")
            print("       Descarga: https://www.ifamilysoftware.com/Prolific_PL-2303_Driver_Download.html")
            print("    2. O consigue un adaptador FTDI genuino (más confiable)")
        elif port.vid == 0x067B:
            print("\n✅ Adaptador Prolific GENUINO detectado")
            print("   Usa el driver oficial más reciente")

print("\n" + "="*70)
print("💡 Para actualizar el driver:")
print("   1. Administrador de dispositivos")
print("   2. Puertos (COM y LPT) → Prolific USB-to-Serial")
print("   3. Click derecho → Actualizar driver")
print("   4. Buscar software de controlador en el equipo")
print("   5. Elegir de una lista... → Mostrar todo el hardware")
print("="*70 + "\n")

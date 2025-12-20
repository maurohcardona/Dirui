"""
Interfaz Web para visualización de hemogramas en tiempo real
Versión con servidor SERIAL (RS232/USB)
"""
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import threading
from serial_server import SerialHematologyServer

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hematology-serial-2025'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Servidor de hematología SERIAL
# CONFIGURACIÓN: Cambia el puerto COM según tu sistema
hematology_server = SerialHematologyServer(port='COM8', baudrate=115200)
hemograms_history = []


def monitor_hemograms():
    """Monitorea nuevos hemogramas y los envía a los clientes web"""
    while True:
        hemogram = hematology_server.get_latest_hemogram()
        if hemogram:
            hemograms_history.insert(0, hemogram)
            if len(hemograms_history) > 50:  # Mantener últimos 50
                hemograms_history.pop()
            
            # Enviar a todos los clientes conectados
            socketio.emit('new_hemogram', hemogram, namespace='/')
        
        import time
        time.sleep(0.5)


@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')


@app.route('/api/hemograms')
def get_hemograms():
    """API REST para obtener historial de hemogramas"""
    return jsonify(hemograms_history)


@app.route('/api/hemograms/<sample_id>')
def get_hemogram_by_id(sample_id):
    """API REST para obtener un hemograma específico"""
    for hemogram in hemograms_history:
        if hemogram.get('sample_id') == sample_id:
            return jsonify(hemogram)
    return jsonify({'error': 'Hemograma no encontrado'}), 404


@app.route('/api/status')
def get_status():
    """API REST para obtener estado del servidor"""
    return jsonify({
        'server_running': hematology_server.is_running,
        'port': hematology_server.port,
        'baudrate': hematology_server.baudrate,
        'total_hemograms': len(hemograms_history),
        'last_hemogram': hemograms_history[0] if hemograms_history else None
    })


@socketio.on('connect')
def handle_connect():
    """Maneja nuevas conexiones WebSocket"""
    print('🌐 Cliente web conectado')
    emit('connection_response', {'status': 'connected'})


@socketio.on('disconnect')
def handle_disconnect():
    """Maneja desconexiones WebSocket"""
    print('🌐 Cliente web desconectado')


@socketio.on('request_history')
def handle_request_history():
    """Envía el historial de hemogramas al cliente"""
    emit('hemograms_history', hemograms_history)


if __name__ == '__main__':
    # Iniciar servidor serial
    hematology_server.start()
    
    # Thread para monitorear hemogramas
    monitor_thread = threading.Thread(target=monitor_hemograms, daemon=True)
    monitor_thread.start()
    
    print("\n" + "="*60)
    print("🔬 SISTEMA DE GESTIÓN DE HEMOGRAMAS - PUERTO SERIE")
    print("="*60)
    print(f"📡 Puerto Serial: {hematology_server.port} @ {hematology_server.baudrate} baudios")
    print(f"🌐 Interfaz Web: http://localhost:8080")
    print("="*60)
    print("\n💡 Para cambiar el puerto COM, edita la línea:")
    print(f"   hematology_server = SerialHematologyServer(port='COM8', ...)")
    print("="*60 + "\n")
    
    # Iniciar servidor web
    socketio.run(app, host='0.0.0.0', port=8080, debug=False)

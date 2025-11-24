import os
import datetime
from flask import Flask, jsonify, send_from_directory, render_template

# --- Configuración ---
# Directorio donde se guardan los videos (dentro del contenedor)
VIDEO_DIRECTORY = "/data"

app = Flask(__name__, template_folder='.')
app.config['VIDEO_DIR'] = VIDEO_DIRECTORY

@app.route('/')
def index():
    """Sirve la página principal index.html."""
    return render_template('index.html')

@app.route('/videos')
def get_videos():
    """Escanea el directorio de videos y devuelve una lista JSON."""
    videos = []
    video_dir = app.config['VIDEO_DIR']
    
    # Verifica si el directorio existe
    if not os.path.exists(video_dir):
        return jsonify(videos) # Devuelve lista vacía

    # Escanea la carpeta /data en busca de videos
    for filename in os.listdir(video_dir):
        if filename.startswith("timelapse_") and filename.endswith(".mp4"):
            filepath = os.path.join(video_dir, filename)
            
            # --- INICIO DE LA CORRECCIÓN ---
            # Obtenemos las estadísticas del archivo para la fecha de modificación
            try:
                stats = os.stat(filepath)
                mtime = stats.st_mtime # Obtiene la fecha de modificación
                date_str = datetime.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
            except Exception:
                date_str = "Fecha desconocida"
            # --- FIN DE LA CORRECCIÓN ---

            videos.append({
                "filename": filename,
                "date": date_str,
                "path": f"/video/{filename}" # La URL del video
            })
    
    # Ordena los videos por fecha, del más nuevo al más viejo
    videos.sort(key=lambda x: x['date'], reverse=True)
    return jsonify(videos) # Devuelve la lista como datos JSON

@app.route('/video/<path:filename>')
def serve_video(filename):
    """Sirve un archivo de video individual."""
    return send_from_directory(app.config['VIDEO_DIR'], filename)

if __name__ == '__main__':
    print("Servidor de Time-Lapse iniciado en puerto 5000.")
    print("Accesible en http://[IP_DE_TU_PI]:5000")
    # host='0.0.0.0' es crucial para ser visible fuera del contenedor
    app.run(debug=False, host='0.0.0.0', port=5000)

import os
import time
import datetime
import subprocess

# --- Configuración para ESTABILIDAD ---
INTERVALO_SEGUNDOS = 1 # Intervalo entre fotos
TOTAL_FOTOS = 100          # Total de fotos
RESOLUCION = "640x480"      # ¡RESOLUCION BAJA! (Máxima estabilidad en Pi Zero 2 W)
IMAGEN_DIR = "/data/timelapse_images"
VIDEO_DIR = "/data"
MIN_FILE_SIZE_MB = 0.5      # Tamaño mínimo para considerar el video válido (0.5 MB)

# Asegurarse de que el directorio de imágenes exista
if not os.path.exists(IMAGEN_DIR):
    os.makedirs(IMAGEN_DIR)

print(f">>> Iniciando Captura ({TOTAL_FOTOS} fotos en {RESOLUCION})... <<<")

# --- Bucle de Captura ---
for i in range(TOTAL_FOTOS):
    filename = f"{IMAGEN_DIR}/image_{i:04d}.jpg"
    try:
        # Captura usando fswebcam
        subprocess.run(
            ["fswebcam", "-r", RESOLUCION, "--no-banner", "--skip", "2", filename],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        print(f"Capturada {i+1}/{TOTAL_FOTOS}")
    except subprocess.CalledProcessError:
        print(f"❌ Error capturando foto {i+1}")
    
    time.sleep(INTERVALO_SEGUNDOS)

print(">>> Compilando video (proceso intensivo)... <<<")

timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
video_filename_base = f"timelapse_{timestamp}.mp4"
full_path = f"{VIDEO_DIR}/{video_filename_base}"

# --- Comando FFmpeg Optimizado ---
# -preset ultrafast: Clave para que la Pi Zero no se cuelgue
# -pix_fmt yuv420p: Clave para que se vea en el navegador
ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-r", "24",
    "-i", f"{IMAGEN_DIR}/image_%04d.jpg",
    "-vcodec", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    full_path
]

try:
    subprocess.run(ffmpeg_cmd, check=True)
    
    # Verificación de tamaño
    file_size_bytes = os.path.getsize(full_path)
    file_size_mb = file_size_bytes / (1024 * 1024)
    
    if file_size_mb >= MIN_FILE_SIZE_MB:
        print(">>> ¡Video generado y validado! Limpiando... <<<")
        subprocess.run(["rm", "-r", IMAGEN_DIR])
    else:
        print(f"❌ Error: El video es demasiado pequeño ({file_size_mb:.2f} MB).")

except subprocess.CalledProcessError as e:
    print(f"❌ Error Crítico durante la compilación de FFmpeg: {e}")
except Exception as e:
    print(f"❌ Error inesperado: {e}")

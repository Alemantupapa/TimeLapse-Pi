# 1. Imagen base
FROM python:3.10-slim-bullseye
# 2. Establecer el directorio de trabajo
WORKDIR /app
# 3. Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    fswebcam \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*
# 4. Copiar e instalar dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# 5. Copiar todos los archivos del proyecto
COPY . .
# 6. Crear el directorio de datos
RUN mkdir /data
# 7. Exponer el puerto
EXPOSE 5000
# 8. Comando por defecto
CMD ["python3", "app.py"]


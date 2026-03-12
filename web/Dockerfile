# 0. Sistema operativo base "congelado"
FROM httpd:2.4-bookworm

# 1. Instalar dependencias del sistema y limpiar caché de apt 
# en la misma capa para reducir el peso de la imagen
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    apache2-dev \
    && rm -rf /var/lib/apt/lists/*

# 2. Establecer el directorio de trabajo (home/ de Apache + nombre-del-proyecto)
WORKDIR /usr/local/apache2/aus-2025-sistemas-operativos/web

# 3. Copiar SOLO requirements e instalar (Aprovecha la caché de Docker
# para que no se vuelvan a instalar dependencias al modificar código)
COPY requirements.txt .
RUN pip3 install --break-system-packages -r requirements.txt

# 4. Copiar el código fuente del proyecto
COPY app/ ./app

# 5. Buscar y agregar a la config de Apache:
# - Módulo mod_wsgi.so compilado (el nombre varía según la arquitectura de la máquina y la versión de Python)
# - La configuración específica de nuestra app

RUN ACTUAL_SO=$(find /usr -type f -name "mod_wsgi*.so" 2>/dev/null | head -n 1) && \
    echo "LoadModule wsgi_module $ACTUAL_SO" > /usr/local/apache2/conf/extra/mod_wsgi.conf

COPY config/apache-flask.conf /usr/local/apache2/conf/extra/flask.conf

RUN echo "Include conf/extra/mod_wsgi.conf" >> /usr/local/apache2/conf/httpd.conf && \
    echo "Include conf/extra/flask.conf" >> /usr/local/apache2/conf/httpd.conf

# 6. Otorgar permisos al usuario de Apache sobre todo el proyecto
RUN chown -R daemon:daemon ./app

# 7. Exponer puerto por defecto http
EXPOSE 80

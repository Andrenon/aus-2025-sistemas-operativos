# Sistema de Biblioteca: Docker & Docker Compose
================================================


## Información General del Proyecto
-----------------------------------
Propósito: Desarrollar y desplegar una aplicación web utilizando Docker y Docker Compose
Universidad: UNR-IPS-AUS
Asignatura: Sistemas Operativos


## Descripción
--------------
Se desarrolla una webapp que estará compuesta por dos servicios principales en contenedores aislados:
1. **Servidor Web y de Aplicación:** Una imagen personalizada a partir de un Dockerfile basada en Apache HTTP Server, configurada con el módulo `mod_wsgi` para procesar la lógica de negocio escrita en Python (Flask).
2. **Base de Datos Persistente:** Una instancia basada en la imagen oficial de MongoDB.

El despliegue, las redes y los volúmenes son gestionados a través de Docker Compose.
La aplicación expone una interfaz sencilla que permite realizar operaciones CRUD (alta, baja, modificación y consulta) sobre un conjunto de datos relacionados con libros.

Campos del Libro

| Campo     | Tipo    | Validación       |
| --------- | ------- | ---------------- |
| id        | string  | Único, requerido |
| titulo    | string  | Requerido        |
| paginas   | integer | Requerido, > 0   |
| editorial | string  | Requerido        |
| isbn      | string  | Requerido        |
| costo_usd | float   | Requerido, >= 0  |


## Instrucciones rápidas
------------------------
1. Clonar el repositorio:
    `git clone https://github.com/Andrenon/aus-2025-sistemas-operativos`
    `cd aus-2025-sistemas-operativos`
2. Construir y levantar los contenedores:
    `docker compose up --build -d`
3. Verificar que los contenedores están corriendo:
    `docker compose ps`
4. Acceder a la aplicación:
    Abrir http://localhost:8080 en el navegador
5. Verificar persistencia:
    `docker compose down`
    `docker compose up -d`
    _Al recrear los contenedores, los datos persisten gracias al mapeo del volumen mongo-data en el sistema de archivos del Host_
6. Cerrar aplicación y eliminar volumen:
    `docker compose down -v`


## Esquema de los contenedores
------------------------------
 ┌─────────────────────────────────────────────────────────────────┐
 │                         Host                                    │
 │   http://localhost:8080 ────────┐                               │
 │   ┌─────────────────────────────v───────────────────────────┐   │
 │   │                Red: network-tp                          │   │
 │   │  ┌──────────────────────┐     ┌──────────────────────┐  │   │
 │   │  │  Contenedor: web     │     │ Contenedor: mongodb  │  │   │
 │   │  │  Apache + mod_wsgi   │────>│  MongoDB             │  │   │
 │   │  │  + Flask + PyMongo   │     │  (imagen oficial)    │  │   │
 │   │  │  Puerto: 80          │     │  Puerto: 27017       │  │   │
 │   │  └──────────────────────┘     └──────────┬───────────┘  │   │
 │   └──────────────────────────────────────────┼──────────────┘   │
 │                                 ┌────────────v────────────┐     │
 │                                 │  Volumen: mongo-data    │     │
 │                                 │  (persistencia)         │     │
 │                                 └─────────────────────────┘     │
 └─────────────────────────────────────────────────────────────────┘


## Estructura de archivos
-------------------------
aus-2025-sistemas-operativos/
├─── docker-compose.yml
├─── README.md
└─── web/
     ├─── app
     |    ├─── static/
     |    |    └─── styles.css
     |    ├─── templates/
     |    |    ├─── crear.html
     |    |    ├─── editar.html
     |    |    ├─── index.html
     |    |    └─── layout.html
     |    ├─── app.py
     |    ├─── app.wsgi
     |    └─── helpers.py
     ├─── config/
     |    └─── apache-flask.conf
     ├─── Dockerfile
     └─── requirements.txt


## Rutas implementadas
----------------------
  ┌────────┬────────────────┬───────────────────────────────┐
  │ Método │      Ruta      │            Función            │
  ├────────┼────────────────┼───────────────────────────────┤
  │ GET    │ /              │ Lista todos los libros        │
  ├────────┼────────────────┼───────────────────────────────┤
  │ GET    │ /crear         │ Muestra formulario de alta    │
  ├────────┼────────────────┼───────────────────────────────┤
  │ POST   │ /crear         │ Procesa alta, valida ID único │
  ├────────┼────────────────┼───────────────────────────────┤
  │ GET    │ /editar/<id>   │ Muestra formulario con datos  │
  ├────────┼────────────────┼───────────────────────────────┤
  │ POST   │ /editar/<id>   │ Procesa modificación          │
  ├────────┼────────────────┼───────────────────────────────┤
  │ POST   │ /eliminar/<id> │ Elimina libro                 │
  └────────┴────────────────┴───────────────────────────────┘


## Flujo de Comunicacion
------------------------

1. **Usuario** accede a http://localhost:8080
                    │
2. Docker redirige petición **HTTP** al contenedor web (puerto 80 definido en Docker Compose)
                    │
3. **Apache** recibe petición HTTP, cuya ruta solicitada es "/", 
lee sus reglas y encuentra "WSGIScriptAlias / /var/www/app/app.wsgi"
                    │
4. **mod_wsgi** invoca app.wsgi (mod_wsgi es el puente entre Apache y Python/Flask)
                    │
5. app.wsgi carga app.py (Flask: Gestiona rutas (URLs), solicitudes (POST, GET) y respuestas)
                    │
6. **Flask** procesa la ruta solicitada, que sigue siendo "/"
                    │
7. PyMongo consulta MongoDB (contenedor mongodb:27017)
                    │
8. **MongoDB** responde con datos  (El volumen es gestionado por Docker y se almacena en el host)
                    │
9. Flask renderiza template HTML
                    │
10. Apache devuelve respuesta al usuario

### Flujo: Listar Libros "/"

    Usuario                   Apache/Flask                  MongoDB
        │                           │                           │
        │──GET /───────────────────>│                           │
        │                           │──find()──────────────────>│
        │                           │<──[documentos]────────────│
        │<──render index.html───────│                           │

### Flujo: Crear Libro "/crear"

    Usuario                   Apache/Flask                  MongoDB
        │                           │                           │
        │──GET /crear──────────────>│                           │
        │<──HTML formulario─────────│                           │
        │                           │                           │
        │──POST /crear (datos)─────>│                           │
        │                           │ validar datos             │
        │                           │──find_one(id)────────────>│
        │                           │<──null (no existe)────────│
        │                           │──insert_one()────────────>│
        │                           │<──OK──────────────────────│
        │<──redirect /──────────────│                           │

### Flujo: Editar Libro "/editar/<id>"

    Usuario                   Apache/Flask                  MongoDB
        │                           │                           │
        │──GET /editar/123─────────>│                           │
        │                           │──find_one({id:123})──────>│
        │                           │<──[documento]─────────────│
        │<──HTML con datos previos──│                           │
        │                           │                           │
        │─POST /editar/123 (datos)─>│                           │
        │                           │ validar datos             │
        │                           │─si ID cambió: find_one()─>│
        │                           │<──null (ID disponible)────│
        │                           │──update_one($set)────────>│
        │                           │<──OK──────────────────────│
        │<──redirect /──────────────│                           │

### Flujo: Eliminar "/eliminar/<id>"

    Usuario                   Apache/Flask                  MongoDB
        │                           │                           │
        │──POST /eliminar/123──────>│                           │
        │                           │──delete_one({id:123})────>│
        │                           │<──{deleted_count: 1}──────│
        │<──redirect /──────────────│                           │


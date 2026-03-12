import os
from flask import Flask, flash, render_template, request, redirect
from pymongo import MongoClient

from helpers import validar_datos_libro

# Configurar aplicación
app = Flask(__name__)

# Conexión a MongoDB: variables de entorno linux
mongo_host = os.environ.get('MONGO_HOST', 'mongodb')
mongo_port = os.environ.get('MONGO_PORT', '27017')
mongo_user = os.environ.get('MONGO_USER', 'aus')
mongo_pass = os.environ.get('MONGO_PASS', 'aus2025')
mongo_db = os.environ.get('MONGO_DB', 'biblioteca')

mongo_uri = f"mongodb://{mongo_user}:{mongo_pass}@{mongo_host}:{mongo_port}/"
client = MongoClient(mongo_uri)
db = client[mongo_db]
# En PyMongo, escribir db.libros es lo mismo que db.get_collection('libros')
libros = db.libros

# Métodos CRUD (De camelCase a snake_case):
# Mongo Shell: insertOne(), updateOne(), findOne(), deleteOne()
# PyMongo: insert_one(), update_one(), find_one(), delete_one()


@app.route('/', methods=['GET'])
def index():
    # Se capturan posibles alertas desde la URL (ej: /?mensaje=Libro+creado&tipo_alerta=success)
    mensaje = request.args.get('mensaje')
    tipo_alerta = request.args.get('tipo_alerta', 'info')  # alert-info por defecto

    # Read (Consulta) de CRUD
    lista_libros = list(libros.find())
    return render_template('index.html', libros=lista_libros, mensaje=mensaje, tipo_alerta=tipo_alerta)


@app.route('/crear', methods=['GET', 'POST'])
def crear():
    if request.method == 'POST':
        nuevo_libro, errores = validar_datos_libro(request.form)

        # Validación ID Único en Base de Datos (lógica de negocio)
        if libros.find_one({'id': nuevo_libro['id']}):
            errores.append(f"Ya existe un libro con ID '{nuevo_libro['id']}'.")

        # Si hay errores, renderiza de nuevo el formulario inyectando la alerta y los datos previos
        if errores:
            mensaje_error = " | ".join(errores) # Une todos los errores en un solo string
            return render_template('crear.html', 
                                   mensaje=mensaje_error, tipo_alerta='danger',
                                   libro=nuevo_libro)

        # Si todo está bien, crea el libro
        libros.insert_one(nuevo_libro)

        # Redirección con parámetros URL para la alerta de éxito
        return redirect('/?mensaje=Libro+creado+exitosamente&tipo_alerta=success')

    return render_template('crear.html')


@app.route('/editar/<id_libro>', methods=['GET', 'POST'])
def editar(id_libro):
    # Se verifica si el libro existe en la BD (si se edita la ruta)
    libro_original = libros.find_one({'id': id_libro})
    if not libro_original:
        return redirect('/?mensaje=Libro+no+encontrado&tipo_alerta=danger')

    if request.method == 'POST':

        nuevo_libro, errores = validar_datos_libro(request.form)

        # Validación ID Único en Base de Datos (lógica de negocio)
        if (id_libro != nuevo_libro['id']):
            if libros.find_one({'id': nuevo_libro['id']}):
                errores.append(f"Ya existe un libro con ID '{nuevo_libro['id']}'.")

        if errores:
            mensaje_error = " | ".join(errores) # Une todos los errores en un solo string
            return render_template('editar.html', 
                                   mensaje=mensaje_error, tipo_alerta='danger',
                                   id_original=id_libro,
                                   libro=nuevo_libro)

        # Update (Modificación) de CRUD
        libros.update_one(
            {'id': id_libro},
            {'$set': nuevo_libro}
        )
        return redirect('/?mensaje=Libro+actualizado+exitosamente&tipo_alerta=success')

    return render_template('editar.html', id_original=id_libro, libro=libro_original)


@app.route('/eliminar/<id_libro>', methods=['POST'])
def eliminar(id_libro):
    # Delete (Baja) de CRUD
    resultado = libros.delete_one({'id': id_libro})
    if resultado.deleted_count > 0:
        return redirect('/?mensaje=Libro+eliminado+exitosamente&tipo_alerta=success')
    else:
        return redirect('/?mensaje=Libro+no+encontrado&tipo_alerta=danger')



def validar_datos_libro(formulario):
    # Extraer y limpiar espacios
    id_libro = formulario.get('id', '').strip()
    titulo = formulario.get('titulo', '').strip()
    paginas = formulario.get('paginas', '').strip()
    editorial = formulario.get('editorial', '').strip()
    isbn = formulario.get('isbn', '').strip()
    costo_usd = formulario.get('costo_usd', '').strip()

    # Se crea el diccionario
    datos_limpios = {
        'id': id_libro,
        'titulo': titulo,
        'paginas': paginas, # Por ahora es string
        'editorial': editorial,
        'isbn': isbn,
        'costo_usd': costo_usd # Por ahora es string
    }

    errores = []

    if not all([id_libro, titulo, paginas, editorial, isbn, costo_usd]):
        errores.append("Todos los campos son requeridos.")
        return datos_limpios, errores # Para no borrar lo que el usuario escribió
 
    try:
        datos_limpios['paginas'] = int(paginas)
        if datos_limpios['paginas'] <= 0:
            errores.append("La cantidad de páginas debe ser mayor a 0.")
    except ValueError:
        errores.append("Páginas inválidas.")
    try:
        datos_limpios['costo_usd'] = float(costo_usd)
        if datos_limpios['costo_usd'] < 0:
            errores.append("El costo no puede ser negativo.")
    except ValueError:
        errores.append("Costo inválido.")

    # Si todo es correcto (o hubo errores específicos), devuelve la tupla
    return datos_limpios, errores


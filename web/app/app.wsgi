# Agrega la carpeta de la webapp a la lista de directorios donde Python busca librerías.
# Cuando se ejecuta el código localmente con python app.py esto es automático
# Cuando es Apache desde su root quien está llamando a Python,
# por medio de from app import app, lo agregamos manualmente

import sys
sys.path.insert(0, '/usr/local/apache2/aus-2025-sistemas-operativos/web/app')


# Importa el objeto Flask (llamado app en app.py) y lo renombra a application
# El módulo mod_wsgi de Apache busca una variable llamada exactamente application para poder ejecutarla.

from app import app as application

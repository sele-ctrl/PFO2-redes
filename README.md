
API  hecha con Flask que maneja usuarios y tareas con BASIC AUTH

**primero instalar**
- Python 3
- Flask, Werkzeug, Requests
-pip install flask werkzeug requests

**para correr el servidor y cliente**
python server.py
API en `http://127.0.0.1:5000`
python cliente.py

**Probar con el navegador**
ABRIR `http://127.0.0.1:5000/tareas` y te va a pedir usuario/contraseña.


**endpoint**

- `/registro` - Crea usuarios
- `/login` - Verifica si tu usuario/contraseña esta correcto
- `/tareas` - Te muestra una página de bienvenida si o si previamente logueado 


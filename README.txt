
===========================================================
PROYECTO: Gestor de Tareas Web con Flask (Optimizado para PC y Móvil)
===========================================================

Descripción:
Aplicación web funcional tipo To-Do List construida con Python (Flask) 
que permite la gestión completa de tareas y listas, y está diseñada 
para visualizarse correctamente tanto en navegador de escritorio como en móvil.

===========================================================
CARACTERÍSTICAS PRINCIPALES
===========================================================

1. Gestión de Tareas:
   - Agregar, editar, completar y eliminar tareas.
   - Añadir subtareas a cada tarea, marcarlas individualmente o en conjunto.
   - Marcar tareas como "Favoritas" con un toque.
   - Añadir descripciones, fechas propuestas y fechas límite.

2. Organización y Vistas:
   - Crear, renombrar y eliminar listas personalizadas.
   - Vista especializada para "Mis tareas" y tareas "Favoritas".
   - Arrastrar y soltar (Drag and Drop) para reordenar las tareas libremente (soporte táctil en móvil).
   - Opciones de ordenamiento: por fecha límite, alfabético (A-Z, Z-A) y orden personalizado.
   - Sección plegable para las tareas completadas.

3. Persistencia de Datos:
   - Se utiliza un archivo "tareas.json" local como base de datos ligera.
   - Se actualiza en tiempo real sin requerir una base de datos pesada.

4. Interfaz de Usuario:
   - Diseño moderno, limpio y completamente "Responsive" (se adapta a pantallas de celular).
   - Ventanas emergentes (Modales) estilizadas para evitar cambios bruscos de página.
   - Diálogos de confirmación personalizados y seguros.

===========================================================
INSTRUCCIONES DE EJECUCIÓN (LOCAL)
===========================================================

Requisitos:
- Python 3.7 o superior instalado.

Opción A (Recomendada en Windows):
----------------------------------
1. Abre una terminal (PowerShell o CMD) en la carpeta del proyecto.
2. Ejecuta el script de inicio automático:
   
   .\start.ps1

   (Este script crea el entorno virtual automáticamente si no existe, instala 
    las dependencias y abre el navegador en http://localhost:5000)

Opción B (Manual):
------------------
1. Abre la terminal en la carpeta del proyecto.
2. Instalar dependencias:
   
   pip install -r requirements.txt
   (o simplemente: pip install flask)

3. Ejecutar la app:
   
   python app.py

4. Abre tu navegador web en: http://localhost:5000

===========================================================
ACCESO DESDE EL CELULAR (RED LOCAL)
===========================================================
Para probar la aplicación en tu celular sin usar herramientas externas,
solo necesitas que tu computadora y tu celular estén conectados a la 
MISMA red Wi-Fi.

Pasos:
1. Asegúrate de que la aplicación Flask está corriendo (pasos anteriores).
   (La app corre por defecto en host '0.0.0.0', lo que permite acceso externo).
2. Descubre la dirección IP de tu computadora:
   - Abre la terminal (CMD o PowerShell) y escribe: ipconfig
   - Busca el número que dice "Dirección IPv4" (Ejemplo: 192.168.1.15).
3. En tu celular, abre el navegador (Chrome, Safari, etc.).
4. Escribe la Dirección IP seguida de los dos puntos y el puerto 5000:
   
   http://192.168.1.15:5000
   (Sustituye 192.168.1.15 por la IP real de tu PC)

¡Listo! Ya puedes probar la app con vista móvil nativa directamente en tu dispositivo.

===========================================================
ESTRUCTURA DEL PROYECTO
===========================================================
/app.py            -> Lógica principal del servidor y rutas (Python/Flask)
/tareas.json       -> Archivo de base de datos (se genera automáticamente)
/start.ps1         -> Script de arranque fácil para Windows
/requirements.txt  -> Dependencias de Python (Flask)
/DOCUMENTACION.txt -> Documentación técnica y académica del algoritmo
/templates/        -> Archivos HTML (index.html, task_detail.html)
/static/           -> Hoja de estilos (style.css)

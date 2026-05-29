from flask import Flask, render_template, request, redirect, url_for, flash
import json
import os
from datetime import datetime

# Rutas principales del proyecto
CARPETA_PROYECTO = os.path.dirname(__file__)
ARCHIVO_DATOS = os.path.join(CARPETA_PROYECTO, 'tareas.json')

app = Flask(__name__)
# Clave necesaria para usar flash messages en Flask
app.secret_key = 'clave_secreta_para_sesiones'

def cargar_datos():
    # Intento leer el JSON, si algo falla o no existe, devuelvo la estructura básica
    try:
        if no_existe_archivo(ARCHIVO_DATOS):
            por_defecto = {'listas': [], 'tareas': []}
            guardar_datos_en_archivo(por_defecto)
            return por_defecto
        
        archivo = open(ARCHIVO_DATOS, 'r', encoding='utf-8')
        texto = archivo.read()
        archivo.close()
        
        datos = json.loads(texto)
        
        # Validaciones por si el json viene medio vacío
        if 'listas' not in datos:
            datos['listas'] = []
        if 'tareas' not in datos:
            datos['tareas'] = []
            
        # Saco la lista 'Inbox' por si quedó guardada de versiones anteriores
        listas_limpias = []
        for l in datos['listas']:
            if l != 'Inbox':
                listas_limpias.append(l)
        datos['listas'] = listas_limpias
        
        # Le doy formato correcto a cada tarea por si vienen de una versión vieja
        id_actual = 1
        for tarea in datos['tareas']:
            # Cambio de claves en inglés a español
            if 'order' in tarea:
                tarea['orden'] = tarea['order']
                del tarea['order']
            if 'orden' not in tarea:
                tarea['orden'] = tarea.get('id', id_actual)
                
            if 'descripcion' not in tarea:
                tarea['descripcion'] = ''
            if 'favorito' not in tarea:
                tarea['favorito'] = False
                
            if 'due' in tarea:
                tarea['fecha_limite'] = tarea['due']
                del tarea['due']
            if 'fecha_limite' in tarea:
                if tarea['fecha_limite'] == '':
                    tarea['fecha_limite'] = None
            else:
                tarea['fecha_limite'] = None

            if 'completed_at' in tarea:
                tarea['fecha_completado'] = tarea['completed_at']
                del tarea['completed_at']
            if 'fecha_completado' not in tarea:
                tarea['fecha_completado'] = None

            if 'subtasks' in tarea:
                tarea['subtareas'] = tarea['subtasks']
                del tarea['subtasks']
            if 'subtareas' not in tarea:
                tarea['subtareas'] = []

            # Limpio la lista si estaba en Inbox
            if 'lista' in tarea:
                if tarea['lista'] == 'Inbox':
                    tarea['lista'] = ''
            id_actual = id_actual + 1
            
        return datos
    except Exception as e:
        print('Ocurrió un error al cargar los datos:', str(e))
        return {'listas': [], 'tareas': []}

def no_existe_archivo(ruta):
    return not os.path.exists(ruta)

def guardar_datos_en_archivo(datos):
    # Guardo con indentación para que el JSON sea legible si lo abro con un editor
    archivo = open(ARCHIVO_DATOS, 'w', encoding='utf-8')
    texto = json.dumps(datos, ensure_ascii=False, indent=2)
    archivo.write(texto)
    archivo.close()

def guardar_datos(datos):
    # Wrapper con try-except para no romper la app si hay error de permisos
    try:
        guardar_datos_en_archivo(datos)
        return True
    except Exception as e:
        print('Error guardando datos:', str(e))
        return False

def obtener_tarea_por_id(id_tarea, datos=None):
    if datos == None:
        datos = cargar_datos()
    
    # Busco la tarea manualmene iterando la lista
    indice = 0
    cantidad_tareas = len(datos['tareas'])
    
    while indice < cantidad_tareas:
        tarea_actual = datos['tareas'][indice]
        if tarea_actual['id'] == id_tarea:
            return tarea_actual
        indice = indice + 1
        
    return None

def alternar_completada(id_tarea):
    # Cambia el estado de una tarea entre completada y no completada
    datos = cargar_datos()
    hubo_cambios = False
    
    for tarea in datos['tareas']:
        if tarea['id'] == id_tarea:
            if tarea['completada'] == True:
                tarea['completada'] = False
                tarea['fecha_completado'] = None
            else:
                tarea['completada'] = True
                # Guardo la fecha exacta en la que se terminó
                tarea['fecha_completado'] = str(datetime.now())
            
            # Sincronizo el estado con sus subtareas
            if 'subtareas' in tarea:
                for subtarea in tarea['subtareas']:
                    subtarea['completada'] = tarea['completada']
                    
            hubo_cambios = True
            break
            
    if hubo_cambios == True:
        return guardar_datos(datos)
    return False

def formato_fecha_espanol(fecha_iso):
    # Convierto fechas feas ISO a algo más legible como "28 de may"
    if fecha_iso == None or fecha_iso == '':
        return ''
    try:
        partes = str(fecha_iso).split('T')[0].split('-')
        anio = int(partes[0])
        mes = int(partes[1])
        dia = int(partes[2])
        
        meses = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
        nombre_mes = meses[mes - 1]
        
        return str(dia) + " de " + nombre_mes
    except Exception:
        return str(fecha_iso)

def agregar_nueva_tarea(titulo, lista='', fecha_limite=None, propuesta=None, favorito=False, descripcion=''):
    if titulo == None:
        titulo = ''
    if descripcion == None:
        descripcion = ''
        
    titulo = titulo.strip()
    descripcion = descripcion.strip()
    
    if titulo == '':
        return False, 'El título de la tarea no puede estar vacío.'
        
    datos = cargar_datos()
    
    # Calculo el próximo ID y orden revisando cuál es el máximo actual
    max_id = 0
    max_orden = 0
    for t in datos['tareas']:
        if 'id' in t:
            if t['id'] > max_id:
                max_id = t['id']
        if 'orden' in t:
            if t['orden'] > max_orden:
                max_orden = t['orden']
                
    nuevo_id = max_id + 1
    nuevo_orden = max_orden + 1
    
    if favorito == True or favorito == 'True' or favorito == 'on':
        es_favorito = True
    else:
        es_favorito = False
        
    nueva_tarea = {
        'id': nuevo_id,
        'orden': nuevo_orden,
        'titulo': titulo,
        'descripcion': descripcion,
        'lista': lista,
        'completada': False,
        'creada': str(datetime.now()),
        'fecha_limite': fecha_limite,
        'propuesta': propuesta,
        'favorito': es_favorito,
        'fecha_completado': None,
        'subtareas': []
    }
    
    datos['tareas'].append(nueva_tarea)
    
    if guardar_datos(datos):
        return True, None
    else:
        return False, 'No se pudo guardar la tarea.'

def alternar_favorito(id_tarea):
    datos = cargar_datos()
    cambio = False
    
    for tarea in datos['tareas']:
        if tarea['id'] == id_tarea:
            # Lógica simple para switchear favorito
            if tarea['favorito'] == True:
                tarea['favorito'] = False
            else:
                tarea['favorito'] = True
            cambio = True
            break
            
    if cambio:
        return guardar_datos(datos)
    else:
        return False

def borrar_tarea_logica(id_tarea):
    # Reconstruyo el array de tareas sin incluir la que quiero borrar
    datos = cargar_datos()
    nuevas_tareas = []
    
    for tarea in datos['tareas']:
        if tarea['id'] != id_tarea:
            nuevas_tareas.append(tarea)
            
    # Si la longitud no cambió, significa que no encontré el ID
    if len(nuevas_tareas) == len(datos['tareas']):
        return False
        
    datos['tareas'] = nuevas_tareas
    return guardar_datos(datos)

# ----- RUTAS FLASK -----

@app.route('/tarea/<int:id_tarea>')
def tarea_detalle(id_tarea):
    # Renderiza la vista detallada de la tarea
    datos = cargar_datos()
    tarea = obtener_tarea_por_id(id_tarea, datos)
    if tarea == None:
        flash('Tarea no encontrada')
        return redirect(url_for('inicio'))
        
    listas = datos['listas']
    return render_template('task_detail.html', task=tarea, listas=listas)

@app.route('/tarea/<int:id_tarea>/editar', methods=['POST'])
def editar_tarea(id_tarea):
    # Endpoint para guardar los cambios hechos en task_detail
    datos = cargar_datos()
    tarea = obtener_tarea_por_id(id_tarea, datos)
    if tarea == None:
        flash('Tarea no encontrada')
        return redirect(url_for('inicio'))
        
    titulo = request.form.get('titulo')
    if titulo == None:
        titulo = ''
    titulo = titulo.strip()
    
    descripcion = request.form.get('descripcion')
    if descripcion == None:
        descripcion = ''
    descripcion = descripcion.strip()
    
    lista = request.form.get('lista')
    if lista == None:
        lista = 'Mis tareas'
        
    if lista == 'Mis tareas' or lista == 'Favoritas':
        lista = ''
        
    fecha_limite = request.form.get('fecha_limite')
    if fecha_limite == '':
        fecha_limite = None
        
    propuesta = request.form.get('propuesta')
    if propuesta == '':
        propuesta = None
        
    if titulo != '':
        tarea['titulo'] = titulo
        
    tarea['descripcion'] = descripcion
    tarea['lista'] = lista
    tarea['fecha_limite'] = fecha_limite
    tarea['propuesta'] = propuesta
    
    guardar_datos(datos)
    return redirect(url_for('tarea_detalle', id_tarea=id_tarea))

@app.route('/tarea/<int:id_tarea>/subtarea/agregar', methods=['POST'])
def agregar_subtarea(id_tarea):
    datos = cargar_datos()
    tarea = obtener_tarea_por_id(id_tarea, datos)
    if tarea == None:
        flash('Tarea no encontrada')
        return redirect(url_for('inicio'))
        
    titulo_sub = request.form.get('subtitulo')
    if titulo_sub == None:
        titulo_sub = ''
    titulo_sub = titulo_sub.strip()
    
    if titulo_sub == '':
        return redirect(url_for('tarea_detalle', id_tarea=id_tarea))
        
    if 'subtareas' not in tarea:
        tarea['subtareas'] = []
        
    # Calculo el ID de la subtarea
    subtareas = tarea['subtareas']
    max_sid = 0
    for s in subtareas:
        if 'id' in s:
            if s['id'] > max_sid:
                max_sid = s['id']
                
    nuevo_sid = max_sid + 1
    nueva_sub = {'id': nuevo_sid, 'titulo': titulo_sub, 'completada': False}
    
    subtareas.append(nueva_sub)
    tarea['subtareas'] = subtareas
    
    guardar_datos(datos)
    return redirect(url_for('tarea_detalle', id_tarea=id_tarea))

@app.route('/tarea/<int:id_tarea>/subtarea/<int:id_subtarea>/cambiar', methods=['POST'])
def alternar_subtarea(id_tarea, id_subtarea):
    datos = cargar_datos()
    tarea = obtener_tarea_por_id(id_tarea, datos)
    if tarea == None:
        flash('Tarea no encontrada')
        return redirect(url_for('inicio'))
        
    if 'subtareas' in tarea:
        for s in tarea['subtareas']:
            if s['id'] == id_subtarea:
                if s['completada'] == True:
                    s['completada'] = False
                else:
                    s['completada'] = True
                break
                
    guardar_datos(datos)
    return redirect(url_for('tarea_detalle', id_tarea=id_tarea))

@app.route('/tarea/<int:id_tarea>/subtarea/<int:id_subtarea>/borrar', methods=['POST'])
def borrar_subtarea(id_tarea, id_subtarea):
    datos = cargar_datos()
    tarea = obtener_tarea_por_id(id_tarea, datos)
    if tarea == None:
        flash('Tarea no encontrada')
        return redirect(url_for('inicio'))
        
    nuevas_subtareas = []
    if 'subtareas' in tarea:
        for s in tarea['subtareas']:
            if s['id'] != id_subtarea:
                nuevas_subtareas.append(s)
                
    tarea['subtareas'] = nuevas_subtareas
    guardar_datos(datos)
    return redirect(url_for('tarea_detalle', id_tarea=id_tarea))

def agregar_lista_logica(nombre):
    if nombre == None:
        nombre = ''
    nombre = nombre.strip()
    
    if nombre == '' or nombre == 'Mis tareas' or nombre == 'Favoritas':
        return False, 'Nombre de lista inválido.'
        
    datos = cargar_datos()
    
    # Verifico que no haya repetidos
    existe = False
    for l in datos['listas']:
        if l.lower() == nombre.lower():
            existe = True
            break
            
    if existe == True:
        return False, 'Ya existe una lista con ese nombre.'
        
    datos['listas'].append(nombre)
    if guardar_datos(datos):
        return True, None
    else:
        return False, 'Error al guardar los datos.'

def renombrar_lista_logica(nombre_viejo, nombre_nuevo):
    if nombre_viejo == None:
        nombre_viejo = ''
    if nombre_nuevo == None:
        nombre_nuevo = ''
        
    nombre_viejo = nombre_viejo.strip()
    nombre_nuevo = nombre_nuevo.strip()
    
    if nombre_viejo == '' or nombre_nuevo == '' or nombre_viejo == nombre_nuevo:
        return False
        
    datos = cargar_datos()
    
    existe_viejo = False
    existe_nuevo = False
    for l in datos['listas']:
        if l == nombre_viejo:
            existe_viejo = True
        if l == nombre_nuevo:
            existe_nuevo = True
            
    # Si la lista original no existe o el nombre nuevo ya está ocupado, no hago nada
    if existe_viejo == False or existe_nuevo == True:
        return False
        
    nuevas_listas = []
    for l in datos['listas']:
        if l == nombre_viejo:
            nuevas_listas.append(nombre_nuevo)
        else:
            nuevas_listas.append(l)
    datos['listas'] = nuevas_listas
    
    # También tengo que actualizar el nombre de la lista en las tareas hijas
    for t in datos['tareas']:
        if 'lista' in t:
            if t['lista'] == nombre_viejo:
                t['lista'] = nombre_nuevo
                
    return guardar_datos(datos)

def borrar_lista_logica(nombre):
    if nombre == None:
        nombre = ''
    nombre = nombre.strip()
    
    if nombre == '' or nombre == 'Favoritas' or nombre == 'Mis tareas':
        return False
        
    datos = cargar_datos()
    
    existe = False
    for l in datos['listas']:
        if l == nombre:
            existe = True
            break
            
    if existe == False:
        return False
        
    nuevas_listas = []
    for l in datos['listas']:
        if l != nombre:
            nuevas_listas.append(l)
    datos['listas'] = nuevas_listas
    
    # Elimino las tareas asociadas a esta lista (borrado en cascada)
    nuevas_tareas = []
    for t in datos['tareas']:
        if 'lista' in t:
            if t['lista'] != nombre:
                nuevas_tareas.append(t)
        else:
            nuevas_tareas.append(t)
            
    datos['tareas'] = nuevas_tareas
    return guardar_datos(datos)

def limpiar_completadas_logica(nombre):
    # Borra todas las tareas que ya estén completadas dentro de una lista específica
    datos = cargar_datos()
    nuevas_tareas = []
    
    for t in datos['tareas']:
        if nombre == 'Mis tareas' or nombre == 'Favoritas' or nombre == None or nombre == '':
            if t['completada'] == False:
                nuevas_tareas.append(t)
        else:
            if t['lista'] == nombre and t['completada'] == True:
                pass # Se descarta
            else:
                nuevas_tareas.append(t)
                
    datos['tareas'] = nuevas_tareas
    return guardar_datos(datos)

def ordenar_arreglo_tareas(arreglo_tareas, tipo_orden):
    # Uso un Bubble Sort para ordenar (para cumplir con los reqs del proyecto final)
    n = len(arreglo_tareas)
    
    for i in range(n):
        for j in range(0, n-i-1):
            tarea1 = arreglo_tareas[j]
            tarea2 = arreglo_tareas[j+1]
            intercambiar = False
            
            if tipo_orden == 'titulo_az':
                titulo1 = str(tarea1.get('titulo', '')).lower()
                titulo2 = str(tarea2.get('titulo', '')).lower()
                if titulo1 > titulo2:
                    intercambiar = True
                    
            elif tipo_orden == 'titulo_za':
                titulo1 = str(tarea1.get('titulo', '')).lower()
                titulo2 = str(tarea2.get('titulo', '')).lower()
                if titulo1 < titulo2:
                    intercambiar = True
                    
            elif tipo_orden == 'fecha' or tipo_orden == 'fecha_limite':
                # Si no hay fecha, las mando al final de la lista
                fecha1 = tarea1.get('fecha_limite')
                if fecha1 == None or fecha1 == '':
                    fecha1 = '9999-12-31T23:59'
                    
                fecha2 = tarea2.get('fecha_limite')
                if fecha2 == None or fecha2 == '':
                    fecha2 = '9999-12-31T23:59'
                    
                if fecha1 > fecha2:
                    intercambiar = True
                    
            elif tipo_orden == 'miorden':
                # Ordenamiento por defecto (ID)
                id1 = tarea1.get('id', 0)
                id2 = tarea2.get('id', 0)
                if id1 > id2:
                    intercambiar = True
            
            if intercambiar == True:
                temp = arreglo_tareas[j]
                arreglo_tareas[j] = arreglo_tareas[j+1]
                arreglo_tareas[j+1] = temp
                
    return arreglo_tareas

@app.route('/')
def inicio():
    # Carga la página principal index.html y filtra las tareas según la lista seleccionada
    datos = cargar_datos()
    listas = datos['listas']
    
    seleccionado = request.args.get('lista')
    if seleccionado == None or seleccionado == '':
        seleccionado = 'Mis tareas'
        
    tareas_filtradas = []
    
    # Filtro las tareas según la pestaña activa
    if seleccionado == 'Favoritas':
        for t in datos['tareas']:
            if t['favorito'] == True:
                tareas_filtradas.append(t)
                
    elif seleccionado == 'Mis tareas':
        for t in datos['tareas']:
            if 'lista' not in t or t['lista'] == '' or t['lista'] == None:
                tareas_filtradas.append(t)
                
    elif seleccionado == 'Completadas':
        for t in datos['tareas']:
            if t['completada'] == True:
                tareas_filtradas.append(t)
                
    else:
        for t in datos['tareas']:
            if 'lista' in t and t['lista'] == seleccionado:
                tareas_filtradas.append(t)
                
    # Aplico el algoritmo de ordenamiento que programé arriba
    tipo_orden = request.args.get('sort')
    if tipo_orden == None or tipo_orden == '':
        tipo_orden = 'miorden'
        
    tareas_filtradas = ordenar_arreglo_tareas(tareas_filtradas, tipo_orden)
    
    # Separo en favoritos, completadas y no completadas para renderizar mejor en frontend
    favoritos = []
    for t in datos['tareas']:
        if t['favorito'] == True:
            favoritos.append(t)
            
    tareas_completadas = []
    if seleccionado == 'Favoritas':
        for t in datos['tareas']:
            if t['favorito'] == True and t['completada'] == True:
                tareas_completadas.append(t)
    elif seleccionado == 'Mis tareas':
        for t in datos['tareas']:
            if ('lista' not in t or t['lista'] == '' or t['lista'] == None) and t['completada'] == True:
                tareas_completadas.append(t)
    elif seleccionado == 'Completadas':
        tareas_completadas = tareas_filtradas
    else:
        for t in datos['tareas']:
            if 'lista' in t and t['lista'] == seleccionado and t['completada'] == True:
                tareas_completadas.append(t)
                
    tareas_no_completadas = []
    if seleccionado != 'Completadas':
        for t in tareas_filtradas:
            if t['completada'] == False:
                tareas_no_completadas.append(t)
        tareas_finales = tareas_no_completadas
    else:
        tareas_finales = tareas_filtradas
        
    for t in tareas_completadas:
        if 'fecha_completado' in t:
            t['_fecha_completado_texto'] = formato_fecha_espanol(t['fecha_completado'])
        else:
            t['_fecha_completado_texto'] = ''
            
    # Sirve para ocultar el menu de lista en las categorias "Especiales" (Mis tareas, Favoritos)
    if seleccionado == 'Favoritas' or seleccionado == 'Mis tareas':
        es_especial = True
    else:
        es_especial = False
        
    return render_template('index.html', listas=listas, tareas=tareas_finales, selected=seleccionado, favoritos=favoritos, sort_type=tipo_orden, is_special=es_especial, completed_tasks=tareas_completadas)

@app.route('/agregar', methods=['POST'])
def agregar_tarea_endpoint():
    # Endponit para procesar el formulario de nueva tarea
    titulo = request.form.get('titulo')
    descripcion = request.form.get('descripcion')
    lista = request.form.get('lista')
    if lista == None:
        lista = 'Mis tareas'
        
    if lista == 'Favoritas' or lista == 'Mis tareas':
        lista = ''
        
    fecha_limite = request.form.get('fecha_limite')
    if fecha_limite == '':
        fecha_limite = None
        
    favorito_str = request.form.get('favorito')
    if favorito_str:
        favorito = True
    else:
        favorito = False
        
    exito, mensaje = agregar_nueva_tarea(titulo, lista=lista, fecha_limite=fecha_limite, favorito=favorito, descripcion=descripcion)
    if exito == False:
        if mensaje != None:
            flash(mensaje)
        else:
            flash('Error al agregar tarea')
            
    if lista == '':
        redirigir_a = 'Mis tareas'
    else:
        redirigir_a = lista
        
    return redirect(url_for('inicio', lista=redirigir_a))

@app.route('/agregar_lista', methods=['POST'])
def agregar_lista_endpoint():
    nombre = request.form.get('nombre')
    if nombre == None:
        nombre = ''
        
    exito, mensaje = agregar_lista_logica(nombre)
    if exito == False:
        if mensaje:
            flash(mensaje)
        else:
            flash('Error al agregar lista')
        
    if nombre != '':
        redirigir_a = nombre
    else:
        redirigir_a = 'Mis tareas'
        
    return redirect(url_for('inicio', lista=redirigir_a))

@app.route('/renombrar_lista', methods=['POST'])
def renombrar_lista_endpoint():
    viejo_nombre = request.form.get('old_name')
    nuevo_nombre = request.form.get('new_name')
    
    if viejo_nombre == None:
        viejo_nombre = ''
    if nuevo_nombre == None:
        nuevo_nombre = ''
        
    exito = renombrar_lista_logica(viejo_nombre, nuevo_nombre)
    if exito == False:
        flash('No se pudo renombrar la lista. Revise el nombre e intente nuevamente.')
        
    return redirect(url_for('inicio', lista=nuevo_nombre))

@app.route('/borrar_lista', methods=['POST'])
def eliminar_lista_endpoint():
    nombre = request.form.get('nombre')
    confirmacion = request.form.get('confirm')
    
    if nombre == None:
        nombre = ''
    if confirmacion == None:
        confirmacion = ''
        
    # Doble check de seguridad para no borrar listas por accidente
    if nombre != confirmacion:
        flash('El nombre ingresado no coincide para confirmar la eliminación.')
        return redirect(url_for('inicio', lista=nombre))
        
    exito = borrar_lista_logica(nombre)
    if exito == False:
        flash('No se pudo borrar la lista. Revise el nombre e intente nuevamente.')
        
    return redirect(url_for('inicio', lista='Mis tareas'))

@app.route('/limpiar_lista', methods=['POST'])
def limpiar_lista_endpoint():
    nombre = request.form.get('nombre')
    if nombre == None:
        nombre = ''
        
    exito = limpiar_completadas_logica(nombre)
    if exito == False:
        flash('No se pudo limpiar la lista.')
        
    if nombre != '':
        redirigir_a = nombre
    else:
        redirigir_a = 'Mis tareas'
        
    return redirect(url_for('inicio', lista=redirigir_a))

@app.route('/reordenar', methods=['POST'])
def reordenar_endpoint():
    # Usado por SortableJS para guardar el orden tras el drag and drop
    orden_str = request.form.get('orden')
    if orden_str == None:
        orden_str = ''
        
    partes = orden_str.split(',')
    ids = []
    for x in partes:
        if x.isdigit():
            ids.append(int(x))
            
    if len(ids) == 0:
        if request.referrer:
            return redirect(request.referrer)
        return redirect(url_for('inicio'))
        
    datos = cargar_datos()
    
    actual = 1
    for id_tarea in ids:
        for t in datos['tareas']:
            if t['id'] == id_tarea:
                t['orden'] = actual
                actual = actual + 1
                break
                
    # Le asigno orden a los que no llegaron en la petición por si acaso
    for t in datos['tareas']:
        encontrado = False
        for id_tarea in ids:
            if t['id'] == id_tarea:
                encontrado = True
                break
        if encontrado == False:
            t['orden'] = actual
            actual = actual + 1
            
    guardar_datos(datos)
    
    if request.referrer:
        return redirect(request.referrer)
    return redirect(url_for('inicio'))

@app.route('/completar/<int:id_tarea>', methods=['POST'])
def completar_endpoint(id_tarea):
    exito = alternar_completada(id_tarea)
    if exito == False:
        flash('No se encontró la tarea para completar.')
        
    if request.referrer:
        return redirect(request.referrer)
    return redirect(url_for('inicio'))

@app.route('/borrar/<int:id_tarea>', methods=['POST'])
def eliminar_endpoint(id_tarea):
    datos = cargar_datos()
    lista_nombre = 'Mis tareas'
    # Saco el nombre de la lista antes de borrarla para saber a donde redireccionar
    for t in datos['tareas']:
        if t['id'] == id_tarea:
            if 'lista' in t and t['lista'] != '':
                lista_nombre = t['lista']
            break
            
    exito = borrar_tarea_logica(id_tarea)
    if exito == False:
        flash('No se encontró la tarea para eliminar.')
        
    referrer = request.referrer
    str_tarea = '/tarea/' + str(id_tarea)
    if referrer and str_tarea in referrer:
        return redirect(url_for('inicio', lista=lista_nombre))
        
    if referrer:
        return redirect(referrer)
    return redirect(url_for('inicio', lista=lista_nombre))

@app.route('/favorito/<int:id_tarea>', methods=['POST'])
def favorito_endpoint(id_tarea):
    exito = alternar_favorito(id_tarea)
    if exito == False:
        flash('No se encontró la tarea para marcar favorito.')
        
    if request.referrer:
        return redirect(request.referrer)
    return redirect(url_for('inicio'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

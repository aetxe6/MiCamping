
# =========================
# IMPORTACIONES
# =========================
from datetime import datetime
from dataBase import conectar
import sqlite3


# =========================
# INICIALIZAR PARCELAS
# =========================
def inicializar_parcelas():
    """
    Inserta automáticamente las 20 parcelas iniciales
    del camping dentro de la base de datos.

    Todas las parcelas se crean inicialmente como:
        disponible = 1 (libre)

    INSERT OR IGNORE evita insertar parcelas duplicadas
    si la tabla ya contiene información.

    Ejemplo de uso:
        inicializar_parcelas()
    """

    conn = conectar()
    cursor = conn.cursor()

    # =========================
    # CONSULTA SQL:
    # Insertar parcelas iniciales del camping.
    #
    # Se crean parcelas del 1 al 20.
    # Todas se inicializan como disponibles.
    # =========================
    for i in range(1, 21):
        cursor.execute(
            "INSERT OR IGNORE INTO parcelas VALUES (?, 1)",
            (i,)
        )

    conn.commit()
    conn.close()


# =========================
# ALTA CLIENTE
# =========================
def alta_cliente_datos(nombre, apellidos, matricula, pais, telefono):
    """
    Registra un nuevo cliente en la base de datos.

    Parámetros:
        nombre (str): nombre del cliente
        apellidos (str): apellidos del cliente
        matricula (str): matrícula de la caravana
        pais (str): país del vehículo
        telefono (str): teléfono del cliente

    Si el cliente ya existe, no se produce error.

    Ejemplo de uso:
        alta_cliente_datos(
            "Juan",
            "Pérez",
            "1234ABC",
            "España",
            "666555444"
        )
    """

    conn = conectar()
    cursor = conn.cursor()

    try:

        # =========================
        # CONSULTA SQL:
        # Insertar un nuevo cliente.
        #
        # Guarda toda la información personal
        # asociada a la caravana.
        # =========================
        cursor.execute("""
        INSERT INTO clientes(
            nombre,
            apellidos,
            matricula,
            pais,
            telefono
        ) 
        VALUES (?, ?, ?, ?, ?)
        """, (nombre, apellidos, matricula, pais, telefono))

        conn.commit()

    except sqlite3.IntegrityError:  # Si el cliente ya existe,
        # simplemente se ignora el error.
        pass

    conn.close()


# =========================
# INGRESO AUTOCARAVANA
# =========================
def ingreso(matricula, pais, fecha_actual, fecha_prevista):
    """
    Gestiona la entrada de una nueva caravana.

    Proceso:
    - Busca una parcela libre.
    - Inserta la estancia en la base de datos.
    - Marca la parcela como ocupada.

    Parámetros:
        matricula (str)
        pais (str)
        fecha_actual (datetime)
        fecha_prevista (str)

    Devuelve:
        int -> id de parcela asignada
        None -> si el camping está lleno

    Ejemplo de uso:
        ingreso(
            "1234ABC",
            "España",
            fecha_actual,
            "2026-05-30"
        )
    """

    conn = conectar()
    cursor = conn.cursor()

    # =========================
    # CONSULTA SQL:
    # Buscar una parcela libre.
    #
    # disponible = 1 significa libre.
    # LIMIT 1 obtiene solamente
    # la primera parcela encontrada.
    # =========================
    cursor.execute("""
    SELECT id_parcela
    FROM parcelas 
    WHERE disponible = 1 
    LIMIT 1
    """)

    parcela = cursor.fetchone()

    # Si no hay parcelas disponibles
    if parcela is None:
        conn.close()
        return None

    id_parcela = parcela[0]

    fecha_entrada = fecha_actual.strftime("%Y-%m-%d")

    # =========================
    # CONSULTA SQL:
    # Insertar nueva estancia.
    #
    # Guarda:
    # - cliente
    # - parcela
    # - fecha entrada
    # - fecha prevista
    # =========================
    cursor.execute("""
    INSERT INTO estancias (
        matricula,
        pais,
        id_parcela,
        fecha_entrada,
        fecha_prevista
    )
    VALUES (?, ?, ?, ?, ?)
    """, (
        matricula,
        pais,
        id_parcela,
        fecha_entrada,
        fecha_prevista
    ))

    # =========================
    # CONSULTA SQL:
    # Marcar parcela como ocupada.
    # disponible = 0 -> significa ocupada.
    # =========================
    cursor.execute("""
    UPDATE parcelas
    SET disponible = 0 
    WHERE id_parcela = ?
    """, (id_parcela,))

    conn.commit()
    conn.close()

    return id_parcela


# =========================
# FACTURACIÓN
# Precio:
# 20€ entrada fija + 40€ por día alojado
# =========================
def facturar_datos(matricula, pais, fecha_actual):
    """
    Gestiona la salida de una caravana y calcula
    la factura correspondiente.

    Proceso:
    - Obtiene la estancia activa.
    - Calcula días alojados.
    - Calcula el precio total.
    - Guarda la fecha de salida.
    - Libera la parcela.

    Parámetros:
        matricula (str)
        pais (str)
        fecha_actual (datetime)

    Devuelve:
        tuple:
        (dias, total, id_parcela)

    Ejemplo:
        facturar_datos(
            "1234ABC",
            "España",
            fecha_actual
        )
    """

    conn = conectar()
    cursor = conn.cursor()

    # =========================
    # CONSULTA SQL:
    # Obtener estancia activa del cliente.
    #
    # fecha_salida IS NULL indica que
    # la estancia todavía no ha finalizado.
    # =========================
    cursor.execute("""
    SELECT id_estancia,
           fecha_entrada,
           id_parcela
    FROM estancias 
    WHERE matricula=? 
    AND pais=? 
    AND fecha_salida IS NULL
    """, (matricula, pais))

    estancia = cursor.fetchone()

    # Si no existe estancia activa
    if estancia is None:
        conn.close()
        return None

    id_estancia, fecha_entrada, id_parcela = estancia

    fecha_salida = fecha_actual

    fecha_entrada = datetime.strptime(
        fecha_entrada,
        "%Y-%m-%d"
    )

    # Cálculo de días alojados
    dias = (fecha_salida - fecha_entrada).days

    if dias <= 0:
        dias = 1

    # =========================
    # CÁLCULO FACTURA
    # =========================
    total = 20 + dias * 40

    # =========================
    # CONSULTA SQL:
    # Cerrar estancia.
    # Se guarda la fecha real
    # de salida del cliente.
    # =========================
    cursor.execute("""
    UPDATE estancias 
    SET fecha_salida=? 
    WHERE id_estancia=?
    """, (
        fecha_salida.strftime("%Y-%m-%d"),
        id_estancia
    ))

    # =========================
    # CONSULTA SQL:
    # Liberar parcela.
    # disponible = 1 significa libre.
    # =========================
    cursor.execute("""
    UPDATE parcelas 
    SET disponible = 1 
    WHERE id_parcela=?
    """, (id_parcela,))

    conn.commit()
    conn.close()

    return dias, total, id_parcela


# =========================
# DINERO CAMPING
# Persistencia de datos:
# La información permanece guardada incluso
# después de cerrar la aplicación.
# =========================
def obtener_dinero():
    """
    Obtiene el dinero actual del camping
    almacenado en la tabla configuracion.

    Devuelve:
        int: dinero actual

    Ejemplo:
        dinero = obtener_dinero()
    """

    conn = conectar()
    cursor = conn.cursor()

    # =========================
    # CONSULTA SQL:
    # Obtener el dinero guardado
    # en la configuración.
    # =========================
    cursor.execute("""
    SELECT valor
    FROM configuracion
    WHERE clave='dinero'
    """)

    dinero = cursor.fetchone()

    conn.close()

    if dinero is None:
        return 0

    return int(dinero[0])


def guardar_dinero(nuevo_dinero):
    """
    Actualiza el dinero del camping.

    Parámetros:
        nuevo_dinero (int)

    Ejemplo:
        guardar_dinero(500)
    """

    conn = conectar()
    cursor = conn.cursor()

    # =========================
    # CONSULTA SQL:
    # Actualizar el dinero
    # almacenado en configuración.
    # =========================
    cursor.execute("""
    UPDATE configuracion
    SET valor=?
    WHERE clave='dinero'
    """, (str(nuevo_dinero),))

    conn.commit()
    conn.close()


# =========================
# FECHA DEL SISTEMA
# Persistencia de datos:
# La información permanece guardada incluso
# después de cerrar la aplicación.
# =========================
def obtener_fecha():
    """
    Obtiene la fecha actual de la simulación.

    Si no existe ninguna fecha guardada,
    devuelve por defecto:
        01/01/2026

    Devuelve:
        datetime

    Ejemplo:
        fecha = obtener_fecha()
    """

    conn = conectar()
    cursor = conn.cursor()

    # =========================
    # CONSULTA SQL:
    # Obtener la fecha actual
    # almacenada en configuración.
    # =========================
    cursor.execute("""
    SELECT valor
    FROM configuracion
    WHERE clave='fecha'
    """)

    fecha = cursor.fetchone()

    conn.close()

    if fecha is None:
        return datetime(2026, 1, 1)

    return datetime.strptime(
        fecha[0],
        "%Y-%m-%d"
    )


def guardar_fecha(fecha):
    """
    Guarda la fecha actual del sistema.

    Parámetros:
        fecha (datetime)

    Ejemplo:
        guardar_fecha(fecha_actual)
    """

    conn = conectar()
    cursor = conn.cursor()

    # =========================
    # CONSULTA SQL:
    # Actualizar la fecha actual
    # dentro de configuración.
    # =========================
    cursor.execute("""
    UPDATE configuracion
    SET valor=?
    WHERE clave='fecha'
    """, (fecha.strftime("%Y-%m-%d"),))

    #========================
    # Guardar cambios y cerrar conexión.
    #========================
    conn.commit()

    #========================
    # Cerrar conexión.
    #========================
    conn.close()

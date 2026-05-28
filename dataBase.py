import sqlite3
from datetime import datetime

# =========================
# MÓDULO DE BASE DE DATOS
# =========================
# Este módulo gestiona la conexión con SQLite y
# la creación inicial de las tablas necesarias.
# Todas las operaciones de la aplicación central
# usan estas funciones para acceder a camping.db.
# =========================


def conectar():
    """
    Realiza la conexión con la base de datos SQLite.

    Devuelve:
        sqlite3.Connection: conexión activa a camping.db

    Ejemplo de uso:
        conn = conectar()
        cursor = conn.cursor()
    """
    return sqlite3.connect("camping.db")
    


#===========
# ejemplo
#===========
# conn = conectar()
# cursor = conn.cursor()
#===========


# =========================
# CREAR TABLAS
# =========================
def crear_tablas():
    """
    Crea todas las tablas necesarias para el funcionamiento
    del sistema de gestión del camping.

    Tablas creadas:
    - clientes
    - parcelas
    - estancias
    - configuracion

    Además:
    - Inserta el dinero inicial del camping.
    - Inserta la fecha inicial del sistema si no existe.

    Ejemplo de uso:
        crear_tablas()
    """
    conn = conectar()
    cursor = conn.cursor()


    # =========================
    # CONSULTA SQL:
    # Crear tabla de clientes.
    #
    # Guarda la información personal de cada cliente.
    # La clave primaria está formada por:
    # - matrícula
    # - país
    #
    # Esto evita clientes duplicados.
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clientes (
        nombre TEXT,
        apellidos TEXT,
        matricula TEXT,
        pais TEXT,
        telefono TEXT,
        PRIMARY KEY (matricula, pais)
    )
    """)

    # =========================
    # CONSULTA SQL:
    # Crear tabla de parcelas.
    #
    # Guarda todas las parcelas del camping y
    # su disponibilidad:
    #
    # disponible = 1 -> libre
    # disponible = 0 -> ocupada
    # =========================    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS parcelas (
        id_parcela INTEGER PRIMARY KEY,
        disponible INTEGER
    )
    """)

    # =========================
    # CONSULTA SQL:
    # Crear tabla de estancias.
    #
    # Guarda toda la información relacionada
    # con las estancias de las caravanas:
    # - cliente
    # - parcela ocupada
    # - fecha de entrada
    # - fecha prevista de salida
    # - fecha real de salida
    #
    # id_estancia se incrementa automáticamente.
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS estancias (
        id_estancia INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula TEXT,
        pais TEXT,
        id_parcela INTEGER,
        fecha_entrada TEXT,
        fecha_prevista TEXT,
        fecha_salida TEXT
    )
    """)

    # =========================
    # CONSULTA SQL:
    # Crear tabla de configuración.
    #
    # Esta tabla almacena valores generales
    # del sistema:
    # - dinero del camping
    # - fecha actual de la simulación
    # =========================    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS configuracion (
        clave TEXT PRIMARY KEY,
        valor TEXT
    )
    """)


    # =========================
    # CONSULTA SQL:
    # Inserta el dinero inicial del camping
    # solamente si todavía no existe.
    #
    # INSERT OR IGNORE evita duplicados.
    # =========================    
    cursor.execute("""
    INSERT OR IGNORE INTO configuracion (clave, valor)
    VALUES ('dinero', '0')
    """)

    # =========================
    # CONSULTA SQL:
    # Inserta la fecha inicial del sistema.
    #
    # Si la fecha ya existe,
    # no se vuelve a insertar.
    # =========================  
    cursor.execute("""
    INSERT OR IGNORE INTO configuracion (clave, valor)
    VALUES ('fecha', ?)
    """, (datetime.now().strftime("%Y-%m-%d"),))

    # =========================
    # Guardar cambios y cerrar conexión.        
    # =========================
    conn.commit()
    conn.close()

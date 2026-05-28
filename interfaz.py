import tkinter as tk
from tkcalendar import DateEntry
from tkinter import messagebox
from funciones import ingreso, alta_cliente_datos, facturar_datos, inicializar_parcelas,obtener_dinero, guardar_dinero, obtener_fecha, guardar_fecha
from dataBase import conectar, crear_tablas
from datetime import datetime, timedelta
import random


# =========================================================
# INICIALIZACIÓN DEL SISTEMA
# Se crean las tablas de la base de datos si no existen
# y se inicializan las parcelas del camping.
# =========================================================

crear_tablas()
inicializar_parcelas()

# =========================================================
# FECHA DEL JUEGO
# Se obtiene la fecha actual del sistema persistente (SQLite)
# Esto permite que el "tiempo del juego" continúe entre sesiones.
# # =======================================================
fecha_actual = obtener_fecha()

# =========================================================
# DINERO DEL CAMPING
# Se obtiene el dinero acumulado guardado en la base de datos
# =========================================================
dinero_camping = obtener_dinero()

#========================
# ESTADO DE PARPADEO
# =========================
parpadeo_estado = False
filas_interfaz = {}

# =========================
# CREACIÓN DE LA VENTANA PRINCIPAL (Tkinter)
# =========================
ventana = tk.Tk()
ventana.title("Camping Buena Vista")
ventana.geometry("1408x768")

canvas = tk.Canvas(ventana, width=1408, height=768)
canvas.pack()

# =========================
# CERRAR APLICACIÓN
# =========================
def cerrar_app():
    """
    Se ejecuta al cerrar la ventana.
    Guarda el estado del dinero y la fecha en SQLite.
    """
    guardar_dinero(dinero_camping)
    guardar_fecha(fecha_actual)
    ventana.destroy()

ventana.protocol("WM_DELETE_WINDOW", cerrar_app)

# =========================
# INTERFAZ DE FECHA
# =========================
label_fecha = tk.Label(ventana, text="")
label_fecha.place(x=600, y=20)

def actualizar_fecha():
    """Actualiza el label con la fecha actual del juego"""

    label_fecha.config(text=f"Día: {fecha_actual.strftime('%Y-%m-%d')}")

actualizar_fecha()

def pasar_dia():
    """
    Simula el paso de un día en el juego.
    Aumenta la fecha y la guarda en la base de datos.
    """
    global fecha_actual
    fecha_actual += timedelta(days=1)
    guardar_fecha(fecha_actual)
    actualizar_fecha()

# =========================
# INTERFAZ DE DINERO
# =========================
label_dinero = tk.Label(ventana,text=f"Monedero: {dinero_camping} €",font=("Arial", 10),bg="white")
label_dinero.place(x=1150, y=20)

# =========================================================
# CARGA DE IMÁGENES DEL JUEGO
# Imagen del mapa de parcelas
# =========================================================

parcela_img = tk.PhotoImage(file="imagenes/parcelasDefinitivo.png")
caravana_mov = tk.PhotoImage(file="imagenes/cocheCarretera.png")
caravana_parada = tk.PhotoImage(file="imagenes/cocheAparcado.png")

canvas.parcela_img = parcela_img
canvas.caravana_mov = caravana_mov
canvas.caravana_parada = caravana_parada

canvas.create_image(0, 0, anchor="nw", image=parcela_img)

clientes_imgs = [
    f"imagenes/cliente{i}.png" for i in range(1, 24)
]

libro_img = tk.PhotoImage(file="imagenes/libro.png")


# =========================================================
# DEFINICIÓN DE PARCELAS (COORDENADAS EN PANTALLA)
# =========================================================
parcelas = {}

x_base = 471
y_base = 178
espacio_x = 90
espacio_y = 400

id_parcela = 1

for fila in range(2):
    for col in range(10):
        x = x_base + col * espacio_x
        y = y_base + fila * espacio_y
        parcelas[id_parcela] = (x, y)
        id_parcela += 1

# =========================================================
# CARAVANAS EN PANTALLA
# Guarda las caravanas activas en el canvas
# =========================================================
caravanas_canvas = {}



# =========================================================
# CARGAR ESTADO DESDE BASE DE DATOS (SQL)
# =========================================================
def cargar_estado():
    """
    Recupera las estancias activas desde SQLite
    (aquellas que no tienen fecha de salida).
    """
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id_parcela, matricula, pais
        FROM estancias
        WHERE fecha_salida IS NULL
    """)

    for id_parcela, mat, pa in cursor.fetchall():

        if id_parcela not in parcelas:
            continue

        x, y = parcelas[id_parcela]

        caravana = canvas.create_image(x, y, image=caravana_parada)

        caravanas_canvas[id_parcela] = (caravana, mat, pa)

        canvas.tag_bind(caravana, "<Button-1>", lambda e, p=id_parcela: salida(p))

    conn.close()

# =========================================================
# FORMULARIO DE CHECK-IN
# =========================================================
def abrir_formulario(callback_aparcar):
    """
    Abre una ventana para registrar un nuevo cliente
    y asignarle una parcela.
    """

    form = tk.Toplevel(ventana)
    form.title("Check-in cliente")

    # -------------------------
    # PANEL IZQUIERDO (DATOS)
    # -------------------------
    izquierda = tk.Frame(form)
    izquierda.pack(side="left", padx=20, pady=20)

    # -------------------------
    # PANEL DERECHO (IMAGEN)
    # -------------------------
    derecha = tk.Frame(form)
    derecha.pack(side="right", padx=20, pady=20)

    # =========================
    # FORMULARIO (IZQUIERDA)
    # =========================
    tk.Label(izquierda, text="Nombre").pack()
    nombre = tk.Entry(izquierda)
    nombre.pack()

    tk.Label(izquierda, text="Apellidos").pack()
    apellidos = tk.Entry(izquierda)
    apellidos.pack()

    tk.Label(izquierda, text="Matrícula").pack()
    matricula = tk.Entry(izquierda)
    matricula.pack()

    tk.Label(izquierda, text="País").pack()
    pais = tk.Entry(izquierda)
    pais.pack()

    tk.Label(izquierda, text="Teléfono").pack()
    telefono = tk.Entry(izquierda)
    telefono.pack()

    tk.Label(izquierda, text="Fecha de salida").pack()
    fecha_prevista = DateEntry(
        izquierda,
        date_pattern='yyyy-mm-dd',
        mindate=datetime.now()
    )
    fecha_prevista.pack()

    # =========================
    # IMAGEN ALEATORIA (DERECHA)
    # =========================
    img_random = random.choice(clientes_imgs)
    imagen = tk.PhotoImage(file=img_random)

    label_img = tk.Label(derecha, image=imagen)
    label_img.image = imagen  # IMPORTANTE (evita garbage collector)
    label_img.pack()

    # =========================
    # GUARDAR CLIENTE
    # =========================
    def guardar():
        """
        Inserta cliente en BD y registra estancia.
        """

        nom = nombre.get().strip()
        ape = apellidos.get().strip()
        mat = matricula.get().strip()
        pa = pais.get().strip()
        tel = telefono.get().strip()
        fecha_prev = fecha_prevista.get()
        

        if not mat or not pa or not nom or not tel or not ape:
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return

        alta_cliente_datos(nom,ape,mat,pa,tel)

        id_parcela = ingreso(mat, pa, fecha_actual, fecha_prev)

        if id_parcela is None:
            messagebox.showerror("Error", "Camping lleno")
            return

        form.destroy()
        callback_aparcar(id_parcela, mat, pa)

    tk.Button(izquierda, text="Guardar", command=guardar).pack(pady=10)

# =========================
# LLEGADA DE CARAVANA
# =========================
def llegada():
    """
    Simula la llegada de una caravana al camping.
    """

    caravana = canvas.create_image(175, 590, image=caravana_mov)

    def on_click(event):

        def aparcar(id_parcela, mat, pa):

            if id_parcela not in parcelas:
                return

            x, y = parcelas[id_parcela]

            canvas.delete(caravana)

            nueva = canvas.create_image(x, y, image=caravana_parada)

            caravanas_canvas[id_parcela] = (nueva, mat, pa)

            canvas.tag_bind(nueva, "<Button-1>", lambda e, p=id_parcela: salida(p))

        abrir_formulario(aparcar)

    canvas.tag_bind(caravana, "<Button-1>", on_click)

# =========================
# SALIDA + FACTURA
# =========================
def salida(id_parcela):
    """
    Calcula factura y libera parcela.
    """


    if id_parcela not in caravanas_canvas:
        return

    _, mat, pa = caravanas_canvas[id_parcela]

    # =========================
    # CALCULAR factura SIN cerrar estancia
    # =========================
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT fecha_entrada
    FROM estancias
    WHERE matricula=? AND pais=? AND fecha_salida IS NULL
    """, (mat, pa))

    estancia = cursor.fetchone()

    conn.close()

    if estancia is None:
        return

    fecha_entrada = datetime.strptime(estancia[0], "%Y-%m-%d")

    dias = (fecha_actual - fecha_entrada).days

    if dias <= 0:
        dias = 1

    total = 20 + dias * 40

    # =========================
    # VENTANA FACTURA
    # =========================
    ventana_factura = tk.Toplevel(ventana)
    ventana_factura.title("Factura")

    # =========================
    # LOGO
    # =========================
    logo_img = tk.PhotoImage(file="imagenes/LogoCamping.png")

    label_logo = tk.Label(ventana_factura, image=logo_img)
    label_logo.image = logo_img  # IMPORTANTE: evitar que desaparezca
    label_logo.pack(pady=10)

    # =========================
    # INFORMACIÓN DE LA FACTURA
    # =========================

    tk.Label(ventana_factura, text="Camping Buena Vista").pack(pady=5)
    tk.Label(ventana_factura, text=f"Parcela usada: {id_parcela}").pack()
    tk.Label(ventana_factura, text="Precio entrada: 20€").pack()
    tk.Label(ventana_factura, text=f"Precio día: 40€ x {dias}").pack()
    tk.Label(ventana_factura, text=f"TOTAL: {total} €").pack(pady=10)

    # =========================
    # CONFIRMAR PAGO
    # =========================
    def confirmar():
        """
        Confirma pago:
        - actualiza dinero (SQLite)
        - cierra estancia
        - libera parcela
        """

        global dinero_camping

        dinero_camping += total

        guardar_dinero(dinero_camping)

        label_dinero.config(
            text=f"Dinero: {dinero_camping} €"
        )

        facturar_datos(mat, pa, fecha_actual)

        canvas.delete(caravanas_canvas[id_parcela][0])

        del caravanas_canvas[id_parcela]

        ventana_factura.destroy()

    tk.Button(
        ventana_factura,
        text="Pagar y salir",
        command=confirmar
    ).pack(pady=10)


# =========================
# CONSULTAR BASE DE DATOS
# =========================
def ver_base_datos():
    """
    Muestra un “libro” con datos de clientes, estancias y parcelas.
    """

    ventana_bd = tk.Toplevel(ventana)
    ventana_bd.title("Libro del Camping")
    ventana_bd.geometry("900x700")

    pagina_actual = [0]

    # =========================
    # ZONA TEXTO
    # =========================
    texto = tk.Text(
    ventana_bd,
    width=70,
    height=35,
    font=("Arial", 12),
    padx=80,
    pady=30,
    bg="#f5e6c8",
    fg="black"
    )
    texto.pack(pady=20)

    # =========================
    # CARGAR CONTENIDO
    # =========================
    def cargar_pagina():
        # =========================
        # ACTIVAR EDICIÓN
        # =========================
        texto.config(state="normal")

        texto.delete("1.0", tk.END)

        conn = conectar()
        cursor = conn.cursor()

        # =========================
        # PÁGINA 1 → CLIENTES
        # =========================
        if pagina_actual[0] == 0:

            texto.insert(tk.END, "======== CLIENTES ========\n\n")

            cursor.execute("SELECT * FROM clientes")

            clientes = cursor.fetchall()

            for cliente in clientes:

                nombre = cliente[0]
                apellidos = cliente[1]
                matricula = cliente[2]
                pais = cliente[3]
                telefono = cliente[4]

                texto.insert(tk.END,
                    f"Nombre: {nombre}\n"
                    f"Apellidos: {apellidos}\n"
                    f"Matrícula: {matricula}\n"
                    f"País: {pais}\n"
                    f"Teléfono: {telefono}\n"
                )

                texto.insert(tk.END, "\n-----------------------------\n\n")

        # =========================
        # PÁGINA 2 → ESTANCIAS
        # =========================
        elif pagina_actual[0] == 1:

            texto.insert(tk.END, "======== ESTANCIAS ========\n\n")

            cursor.execute("SELECT * FROM estancias")

            estancias = cursor.fetchall()

            for estancia in estancias:

                id_estancia = estancia[0]
                matricula = estancia[1]
                pais = estancia[2]
                id_parcela = estancia[3]
                fecha_entrada = estancia[4]
                fecha_prevista = estancia[5]
                fecha_salida = estancia[6]

                texto.insert(tk.END,
                    f"Nº estancia: {id_estancia}\n"
                    f"Matrícula: {matricula}\n"
                    f"País: {pais}\n"
                    f"Id. parcela: {id_parcela}\n"
                    f"Fecha entrada: {fecha_entrada}\n"
                    f"Fecha prevista: {fecha_prevista}\n"
                    f"Fecha salida: {fecha_salida}\n"
                )

                texto.insert(tk.END, "\n-----------------------------\n\n")

        # =========================
        # PÁGINA 3 → PARCELAS
        # =========================
        elif pagina_actual[0] == 2:

            texto.insert(tk.END, "======== PARCELAS ========\n\n")

            cursor.execute("SELECT * FROM parcelas")

            parcelas_db = cursor.fetchall()

            for parcela in parcelas_db:

                id_parcela = parcela[0]
                disponible = parcela[1]

                estado = "Libre"

                if disponible == 0:
                    estado = "Ocupada"

                texto.insert(tk.END,
                    f"Parcela {id_parcela}: {estado}\n"
                )

                texto.insert(tk.END, "\n-----------------------------\n\n")

        conn.close()
        # =========================
        # BLOQUEAR EDICIÓN
        # =========================
        texto.config(state="disabled")
    

    # =========================
    # PASAR PÁGINA 
    # =========================
    def siguiente():

        if pagina_actual[0] < 2:
            pagina_actual[0] += 1
            cargar_pagina()

    # =========================
    # PÁGINA ANTERIOR
    # =========================
    def anterior():

        if pagina_actual[0] > 0:
            pagina_actual[0] -= 1
            cargar_pagina()

    # =========================
    # BOTONES
    # =========================
    btn_anterior = tk.Button(
        ventana_bd,
        text="⬅",
        font=("Arial", 20),
        command=anterior
    )

    btn_anterior.place(x=20, y=300)

    btn_siguiente = tk.Button(
        ventana_bd,
        text="➡",
        font=("Arial", 20),
        command=siguiente
    )

    btn_siguiente.place(x=830, y=300)

    # =========================
    # CARGAR PRIMERA PÁGINA
    # =========================
    cargar_pagina()

def caravanas_salen_hoy():
    """
    Obtiene desde SQLite las caravanas cuya fecha
    prevista de salida coincide con el día actual.
    
    Ejemplo de uso:
    datos = caravanas_salen_hoy()
    """
    conn = conectar()
    cursor = conn.cursor()

    fecha_hoy = obtener_fecha().strftime("%Y-%m-%d")

    cursor.execute("""
    SELECT id_estancia, matricula, id_parcela
    FROM estancias
    WHERE fecha_prevista = ? AND fecha_salida IS NULL
    """, (fecha_hoy,))

    datos = cursor.fetchall()
    conn.close()

    return datos
def actualizar_parpadeo():
    """
    Hace parpadear las caravanas cuya salida es hoy.
    El efecto visual se consigue ocultando y mostrando
    la imagen repetidamente.

    Ejemplo de uso:
    actualizar_parpadeo()
    """
    global parpadeo_estado

    datos = caravanas_salen_hoy()

    parpadeo_estado = not parpadeo_estado

    for idestancia, mat, idparcela in datos:

        if idparcela in caravanas_canvas:

            caravana_id, _, _ = caravanas_canvas[idparcela]

            # MOSTRAR / OCULTAR
            if parpadeo_estado:
                canvas.itemconfig(caravana_id, state="hidden")
            else:
                canvas.itemconfig(caravana_id, state="normal")

    ventana.after(700, actualizar_parpadeo)

# =========================
# BOTÓN LIBRO
# =========================
btn_libro = tk.Button(ventana,image=libro_img,command=ver_base_datos,borderwidth=0)
btn_libro.place(x=20, y=20)

# =========================
# BOTÓN LLEGADA
# =========================
tk.Button(ventana, text="Llega caravana", command=llegada).place(x=160, y=20)

# =========================
#BOTÓN PASAR DÍA
# =========================
tk.Button(ventana, text="Pasar día", command=pasar_dia).place(x=270, y=20)


# =========================
# INICIALIZAR ESTADO BD
# =========================
cargar_estado()

actualizar_parpadeo()

ventana.mainloop()
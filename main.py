# =========================
# MENÚ
# =========================
from dataBase import crear_tablas
from funciones import alta_cliente, facturar, ingreso, inicializar_parcelas

def menu():
    while True:
        print("\n1. Alta cliente")
        print("2. Ingreso autocaravana")
        print("3. Facturar")
        print("4. Salir")

        opcion = input("Opción: ")

        if opcion == "1":
            alta_cliente()
        elif opcion == "2":
            ingreso()
        elif opcion == "3":
            facturar()
        elif opcion == "4":
            break


# =========================
# MAIN
# =========================



if __name__ == "__main__":
    crear_tablas()
    inicializar_parcelas()
    menu()
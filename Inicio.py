import os
import sys

# Agrega la carpeta raíz del proyecto al path de Python
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from seguridad import hash_contrasena, verificar_contrasena, leer_contrasena_asteriscos

from DAO.EmpleadoDAO import validacion
from DAO.UsuarioDao import Registro
from main import main
from validaciones import validar_correo, validar_telefono, validar_fecha, validar_positivo


def mostrar_menu():
    print("\n==========================")
    print("||   Elija una opcion   ||")
    print("||======================||")
    print("||   1. Iniciar Sesion  ||")
    print("||   2. Registrarse     ||")
    print("==========================")


# Bucle principal para mantener el programa corriendo
ejecutando = True

while ejecutando:
    mostrar_menu()
    opcion = None

    try:
        opcion = int(input("Ingrese una opcion: "))
    except ValueError:
        print("\n Opción no válida. Por favor, ingrese un número.")

    if opcion is not None:
        if opcion == 1:
            sesion_activa = True

            while sesion_activa:
                print("\n--- INICIO DE SESIÓN ---")
                correo = input("Ingrese su correo Electronico: ")
                contrasena = leer_contrasena_asteriscos("Ingrese su contraseña: ")

                es_valido = validacion(correo, contrasena)

                if es_valido:
                    print("\n ¡Inicio de sesión exitoso! Bienvenido.")
                    main()
                    sesion_activa = False
                else:
                    print("\n Correo o contraseña inválida. Intente nuevamente.")

        elif opcion == 2:
            print("\n--- REGISTRO ---")
            print("Ingrese los siguientes datos:")

            nombreRegistro = input("Ingrese su nombre: ")
            direccionRegistro = input("Ingrese su direccion: ")
            telefonoRegistro = input("Ingrese su numero telefonico: ")
            correoRegistro = input("Ingrese su correo: ")
            contrasena = leer_contrasena_asteriscos("Ingrese su contraseña: ")

            registro = Registro(nombreRegistro, direccionRegistro, telefonoRegistro, correoRegistro, contrasena)

            if registro:
                print("\n ¡Se registró con éxito!\n")
            else:
                print("\n Error al registrarse.\n")

        else:
            print("\n Opción no válida. Intente nuevamente.\n")
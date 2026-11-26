import hashlib
import os
import hmac
import sys
import msvcrt

def hash_contrasena(contrasena: str):

    salt = os.urandom(16).hex()

    dk = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )

    return f"{salt}:{dk.hex()}"
    
def verificar_contrasena(contrasena_ingresada: str, almacenado: str) -> bool:
    if not almacenado or ":" not in almacenado:
        return False
    salt, hash_guardado = almacenado.split(":", 1)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena_ingresada.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ) 

    return hmac.compare_digest(dk.hex(), hash_guardado)

def leer_contrasena_asteriscos(prompt: str = "Ingrese su contraseña: ") -> str:
    print(prompt, end="", flush=True)
    caracteres = []
    leyendo = True

    while leyendo:
        tecla = msvcrt.getch()

        # Enter ('\r' o '\n') -> termina la lectura
        if tecla in (b"\r", b"\n"):
            print()
            leyendo = False
        # Backspace ('\x08') -> borra un carácter y un '*' si hay algo escrito
        elif tecla == b"\x08":
            if len(caracteres) > 0:
                caracteres.pop()
                print("\b \b", end="", flush=True)
        # Ignorar teclas especiales/extendidas (flechas, funciones, etc.) que empiezan con b"\x00" o b"\xe0"
        elif tecla in (b"\x00", b"\xe0"):
            msvcrt.getch()
        # Ignorar Ctrl+C
        elif tecla == b"\x03":
            print()
            raise KeyboardInterrupt
        else:
            try:
                caracter = tecla.decode("utf-8")
                caracteres.append(caracter)
                print("*", end="", flush=True)
            except UnicodeDecodeError:
                pass

    return "".join(caracteres)
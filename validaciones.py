import os
import sys

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

import re
from datetime import datetime

def validar_correo(correo: str) -> str | None:    
    limpio = correo.strip().lower()
    if len(limpio) > 100:
        return None
    if not re.fullmatch(r"[\w.+-]+@[\w-]+\.[\w.-]+", limpio):
        return None
    return limpio

def validar_telefono(telefono: str) -> str | None:
    limpio = telefono.strip().replace(" ", "")
    return limpio if re.fullmatch(r"\+?\d{9,12}", limpio) else None

def validar_fecha(fecha: str) -> str | None:
    try:
        datetime.strptime(fecha.strip(), "%d-%m-%Y")
        return fecha.strip()
    except ValueError:
        return None

def validar_positivo(texto: str) -> float | None:
    try:
        valor = float(texto)
    except ValueError:
        return None
    return valor if valor > 0 else None
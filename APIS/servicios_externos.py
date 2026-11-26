import json
import os
import re
from datetime import datetime, timezone
import requests
from DAO.APISDao import *


ARCHIVO_PERSISTENCIA = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "datos_externos.json",
)


def _sanear_ciudad(ciudad: str) -> str | None:
    if not isinstance(ciudad, str):
        return None
    limpia = " ".join(ciudad.strip().split())
    if not limpia or len(limpia) > 60:
        return None
    if not re.fullmatch(r"[A-Za-zÁÉÍÓÚÜáéíóúüÑñ\s\-]+", limpia):
        return None
    return limpia


def _sanear_moneda(codigo: str) -> str | None:
    if not isinstance(codigo, str):
        return None
    limpia = codigo.strip().upper()
    if not re.fullmatch(r"[A-Z]{3}", limpia):
        return None
    return limpia


def _peticion_json(url: str, params: dict | None = None) -> tuple[bool, dict | str]:
    try:
        resp = requests.get(url, params=params, timeout=10)
    except requests.exceptions.Timeout:
        return False, "La consulta tardó demasiado y superó el tiempo de espera."
    except requests.exceptions.ConnectionError:
        return False, "No fue posible conectarse con el servicio externo. Revise su red."
    except requests.exceptions.RequestException:
        return False, "Ocurrió un error de comunicación con el servicio externo."

    if resp.status_code == 200:
        try:
            datos = resp.json()
        except ValueError:
            return False, "El servicio devolvió una respuesta con formato inválido."
        if not isinstance(datos, dict):
            return False, "Estructura de datos inesperada en la respuesta."
        return True, datos
    if resp.status_code == 404:
        return False, "El recurso o ubicación solicitada no fue encontrado."
    if resp.status_code in (400, 422):
        return False, "Los parámetros enviados a la consulta no son válidos."
    if resp.status_code == 429:
        return False, "Se alcanzó el límite de consultas del servicio. Intente más tarde."
    if resp.status_code >= 500:
        return False, "El servicio externo presenta fallas temporales en su servidor."
    return False, f"Respuesta no esperada del servicio (código {resp.status_code})."


def guardar_registro_local(tipo_consulta: str, payload: dict) -> None:
    registro = {
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "tipo": tipo_consulta,
        "datos": payload,
    }
    historial = []
    if os.path.exists(ARCHIVO_PERSISTENCIA):
        try:
            with open(ARCHIVO_PERSISTENCIA, "r", encoding="utf-8") as f:
                contenido = json.load(f)
                if isinstance(contenido, list):
                    historial = contenido
        except (OSError, ValueError):
            historial = []

    historial.append(registro)
    with open(ARCHIVO_PERSISTENCIA, "w", encoding="utf-8") as f:
        json.dump(historial, f, indent=2, ensure_ascii=False)


def consultar_clima_proyecto(ciudad_input: str, id_proyecto: int | None = None) -> tuple[bool, dict | str]:
    ciudad = _sanear_ciudad(ciudad_input)
    if not ciudad:
        return False, "Ingrese un nombre de ciudad válido (solo letras y espacios)."

    ok_geo, res_geo = _peticion_json(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": ciudad, "count": 1, "language": "es", "format": "json"},
    )
    if not ok_geo:
        return False, res_geo

    resultados = res_geo.get("results")
    if not isinstance(resultados, list) or not resultados:
        return False, "No se encontraron coordenadas para la ciudad indicada."

    ubicacion = resultados[0]
    lat = ubicacion.get("latitude")
    lon = ubicacion.get("longitude")
    nombre_oficial = ubicacion.get("name", ciudad)
    pais = ubicacion.get("country", "")

    if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
        return False, "Coordenadas climáticas inválidas recibidas del servicio."

    ok_clima, res_clima = _peticion_json(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,weather_code",
            "timezone": "auto",
        },
    )
    if not ok_clima:
        return False, res_clima

    actual = res_clima.get("current")
    if not isinstance(actual, dict):
        return False, "No se encontraron datos meteorológicos actuales."

    temperatura = actual.get("temperature_2m")
    humedad = actual.get("relative_humidity_2m")
    codigo_clima = actual.get("weather_code")

    if not isinstance(temperatura, (int, float)) or not isinstance(humedad, (int, float)):
        return False, "Los valores de temperatura o humedad no son numéricos."

    alerta_operativa = (
        "Precaución: condiciones adversas pueden afectar faenas en terreno."
        if isinstance(codigo_clima, int) and codigo_clima >= 51
        else "Condiciones favorables para planificación operativa."
    )

    resumen = {
        "ciudad": nombre_oficial,
        "pais": pais,
        "temperatura_c": float(temperatura),
        "humedad_pct": float(humedad),
        "codigo_clima": codigo_clima,
        "recomendacion_operativa": alerta_operativa,
    }
    guardar_registro_local("clima_proyecto", resumen)
    registrar_consulta_api(
        tipo="clima",
        parametros={"ciudad": nombre_oficial},
        resultado=resumen,
        id_proyecto=id_proyecto,
    )
    return True, resumen


def consultar_tipo_cambio(moneda_origen_input: str, moneda_destino_input: str, monto: float) -> tuple[bool, dict | str]:
    origen = _sanear_moneda(moneda_origen_input)
    destino = _sanear_moneda(moneda_destino_input)
    if not origen or not destino:
        return False, "Use códigos de moneda de 3 letras (ej. CLP, USD, EUR)."
    if origen == destino:
        return False, "La moneda de origen y destino deben ser distintas."
    if not isinstance(monto, (int, float)) or monto <= 0:
        return False, "Ingrese un monto positivo válido para calcular el pago."

    ok, data = _peticion_json(
        "https://api.frankfurter.app/latest",
        params={"from": origen, "to": destino, "amount": float(monto)},
    )
    if not ok:
        return False, data

    rates = data.get("rates")
    if not isinstance(rates, dict) or destino not in rates:
        return False, "No se obtuvo la tasa de conversión solicitada."

    convertido = rates.get(destino)
    if not isinstance(convertido, (int, float)):
        return False, "El monto convertido devuelto no es numérico."

    tasa_unitaria = float(convertido) / float(monto)
    resumen = {
        "moneda_origen": origen,
        "moneda_destino": destino,
        "monto_original": float(monto),
        "tasa_conversion": round(tasa_unitaria, 6),
        "monto_convertido": round(float(convertido), 2),
    }
    guardar_registro_local("tipo_cambio_pago", resumen)
    return True, resumen


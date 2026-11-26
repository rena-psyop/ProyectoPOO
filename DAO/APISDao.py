import json
import os
import sys
from datetime import datetime

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from conn.conexion import conexion

NOMBRE_TABLA = "consulta_api"  # Cambia por el nombre exacto de tu tabla en MySQL


def registrar_consulta_api(tipo, parametros, resultado, id_proyecto=None):
    mi_conexion = conexion()
    if not mi_conexion:
        print("Error de conexión.")
        return False

    cursor = mi_conexion.cursor()
    try:
        sql = f"""
            INSERT INTO {NOMBRE_TABLA} (tipo, parametros, resultado, fecha, id_proyecto)
            VALUES (%s, %s, %s, %s, %s)
        """
        valores = (
            tipo,
            json.dumps(parametros, ensure_ascii=False) if isinstance(parametros, (dict, list)) else str(parametros),
            json.dumps(resultado, ensure_ascii=False) if isinstance(resultado, (dict, list)) else str(resultado),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            id_proyecto,
        )
        cursor.execute(sql, valores)
        mi_conexion.commit()
        return True
    except Exception as e:
        print(f"Error al subir consulta a la BD: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if mi_conexion:
            mi_conexion.close()
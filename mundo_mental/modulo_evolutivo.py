"""Módulo operativo sujeto a evolución física."""

def funcion_auxiliar_estable():
    return "preservada"

def consolidar_registros_duplicados(registros):
    resultado = []
    vistos_ids = set()
    for r in registros:
        r_id = r['id']
        if r_id not in vistos_ids:
            vistos_ids.add(r_id)
            resultado.append(r)
    return resultado

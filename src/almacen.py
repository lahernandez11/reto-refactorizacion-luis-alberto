# -*- coding: utf-8 -*-
"""Persistencia del gestor: carga y guardado de datos en JSON."""

import json
import os

import gestor

# Espacios de sangria al escribir el archivo JSON (legible para humanos)
SANGRIA_JSON = 2


def guardar_datos(ruta):
    """Guarda el inventario, las ventas y el folio actual en un JSON."""
    datos = {}
    datos["inventario"] = gestor.INVENTARIO
    datos["ventas"] = gestor.VENTAS
    datos["contador"] = gestor.contador_ventas
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=SANGRIA_JSON, ensure_ascii=False)
    return True


def cargar_datos(ruta):
    """Lee el archivo JSON y deja los datos en el estado global.

    Regresa False si el archivo no existe o esta corrupto.
    """
    if not os.path.exists(ruta):
        gestor.ultimo_error = "el archivo no existe"
        return False
    # ValueError cubre JSON mal formado (json.JSONDecodeError) y archivos
    # que no son UTF-8 valido (UnicodeDecodeError)
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except ValueError:
        gestor.ultimo_error = "archivo corrupto"
        return False
    gestor.INVENTARIO.clear()
    for codigo in datos["inventario"]:
        gestor.INVENTARIO[codigo] = datos["inventario"][codigo]
    gestor.VENTAS.clear()
    for venta in datos["ventas"]:
        gestor.VENTAS.append(venta)
    gestor.contador_ventas = datos.get("contador", 0)
    return True


def hay_archivo(ruta):
    # checa si ya existe el archivo de datos
    if os.path.exists(ruta):
        return True
    else:
        return False

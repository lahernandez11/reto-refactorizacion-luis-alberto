# -*- coding: utf-8 -*-
"""Reportes de la tienda: inventario, ventas y mas vendidos."""

import formulas
import gestor

# Por debajo de este numero de unidades un producto se marca como stock bajo
STOCK_MINIMO = 5
# Cuantos productos muestra por defecto el reporte de mas vendidos
CANTIDAD_MAS_VENDIDOS = 3


def formatear_dinero(monto):
    # le da formato de dinero al numero
    return "$" + str(round(monto, formulas.DECIMALES_DINERO))


def productos_stock_bajo():
    """Regresa la lista de productos con stock por debajo del minimo."""
    productos_bajos = []
    for codigo in gestor.INVENTARIO:
        if gestor.INVENTARIO[codigo]["stock"] < STOCK_MINIMO:
            productos_bajos.append(gestor.INVENTARIO[codigo])
    return productos_bajos


def reporte_inventario():
    """Arma el reporte del inventario, lo imprime y lo regresa como texto."""
    reporte = "===== INVENTARIO =====\n"
    valor_inventario = 0
    for codigo in gestor.INVENTARIO:
        producto = gestor.INVENTARIO[codigo]
        linea = producto["codigo"] + " | " + producto["nombre"] + " | "
        linea = (
            linea + formatear_dinero(producto["precio"])
            + " | stock: " + str(producto["stock"])
        )
        if producto["stock"] < STOCK_MINIMO:
            linea = linea + "  <-- STOCK BAJO"
        reporte = reporte + linea + "\n"
        valor_inventario = valor_inventario + producto["precio"] * producto["stock"]
    reporte = (
        reporte + "Valor total del inventario: "
        + formatear_dinero(valor_inventario) + "\n"
    )
    print(reporte)
    return reporte


def total_vendido():
    """Suma el total (con IVA) de todas las ventas registradas."""
    total = 0
    for venta in gestor.VENTAS:
        total = total + venta["total"]
    return round(total, formulas.DECIMALES_DINERO)


def mas_vendidos(n=CANTIDAD_MAS_VENDIDOS):
    """Regresa los n productos mas vendidos como lista de (codigo, unidades)."""
    unidades_por_codigo = {}
    for venta in gestor.VENTAS:
        if venta["codigo"] in unidades_por_codigo:
            unidades_por_codigo[venta["codigo"]] = (
                unidades_por_codigo[venta["codigo"]] + venta["cantidad"]
            )
        else:
            unidades_por_codigo[venta["codigo"]] = venta["cantidad"]
    ranking = []
    for codigo in unidades_por_codigo:
        ranking.append((codigo, unidades_por_codigo[codigo]))
    # ordenamiento de burbuja (TODO: algun dia usar sorted)
    for i in range(len(ranking)):
        for j in range(0, len(ranking) - i - 1):
            if ranking[j][1] < ranking[j + 1][1]:
                intercambio = ranking[j]
                ranking[j] = ranking[j + 1]
                ranking[j + 1] = intercambio
    return ranking[0:n]


def resumen_ventas():
    """Arma el resumen de ventas del dia, lo imprime y lo regresa."""
    resumen = "===== RESUMEN DE VENTAS =====\n"
    total = 0
    for venta in gestor.VENTAS:
        resumen = resumen + "Folio " + str(venta["folio"]) + ": " + venta["nombre"]
        resumen = (
            resumen + " x" + str(venta["cantidad"]) + " = "
            + formatear_dinero(venta["total"]) + "\n"
        )
        total = total + venta["total"]
    resumen = resumen + "Numero de ventas: " + str(len(gestor.VENTAS)) + "\n"
    resumen = resumen + "Total del dia: " + formatear_dinero(total) + "\n"
    print(resumen)
    return resumen

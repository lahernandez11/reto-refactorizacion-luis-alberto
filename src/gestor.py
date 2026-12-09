# -*- coding: utf-8 -*-
"""Modulo principal del gestor de inventario y ventas de "La Esquina".

Aqui vive casi toda la logica del negocio. Historicamente este archivo
lo fueron parchando varias personas, asi que hay de todo un poco.
"""

from datetime import datetime

import formulas

FORMATO_FECHA_VENTA = "%Y-%m-%d %H:%M:%S"

# ---------------------------------------------------------------
# Estado global de la aplicacion (inventario, ventas y contadores)
# ---------------------------------------------------------------
INVENTARIO = {}
VENTAS = []
contador_ventas = 0
ultimo_error = ""


def reiniciar_sistema():
    """Borra todo el estado del sistema (inventario, ventas y folios)."""
    global contador_ventas, ultimo_error
    INVENTARIO.clear()
    VENTAS.clear()
    contador_ventas = 0
    ultimo_error = ""


def agregarProducto(codigo, nombre, precio, stock):
    # valida los datos y da de alta un producto en el inventario
    global ultimo_error
    if codigo is None or codigo == "":
        ultimo_error = "codigo vacio"
        return False
    if codigo in INVENTARIO:
        ultimo_error = "el producto ya existe"
        return False
    if precio <= 0:
        ultimo_error = "precio invalido"
        return False
    if stock < 0:
        ultimo_error = "stock invalido"
        return False
    producto = {}
    producto["codigo"] = codigo
    producto["nombre"] = nombre
    producto["precio"] = precio
    producto["stock"] = stock
    INVENTARIO[codigo] = producto
    return True


def eliminar_producto(codigo):
    """Quita un producto del inventario. Regresa False si no existe."""
    global ultimo_error
    if codigo in INVENTARIO:
        del INVENTARIO[codigo]
        return True
    ultimo_error = "producto no existe"
    return False


def actualizar_stock(codigo, cantidad):
    """Suma unidades al stock (o resta si la cantidad es negativa)."""
    global ultimo_error
    if codigo not in INVENTARIO:
        ultimo_error = "producto no existe"
        return False
    nuevo_stock = INVENTARIO[codigo]["stock"] + cantidad
    if nuevo_stock < 0:
        ultimo_error = "el stock no puede quedar negativo"
        return False
    INVENTARIO[codigo]["stock"] = nuevo_stock
    return True


def buscarProducto(texto):
    # busca productos cuyo nombre contenga el texto (sin importar mayusculas)
    resultados = []
    for codigo in INVENTARIO:
        if texto.lower() in INVENTARIO[codigo]["nombre"].lower():
            resultados.append(INVENTARIO[codigo])
    return resultados


def _validar_venta(codigo, cantidad):
    """Valida los datos de una venta.

    Regresa el producto del inventario si la venta procede; si no, regresa
    None y deja el motivo en ultimo_error.
    """
    global ultimo_error
    # los casos se revisan en orden: el primero que coincide decide el error
    match codigo, cantidad:
        case (None | ""), _:
            ultimo_error = "codigo vacio"
        case _ if codigo not in INVENTARIO:
            ultimo_error = "producto no existe"
        case _ if cantidad is None or not cantidad > 0:
            ultimo_error = "cantidad invalida"
        case _ if INVENTARIO[codigo]["stock"] < cantidad:
            ultimo_error = "stock insuficiente"
        case _:
            return INVENTARIO[codigo]
    return None


def _armar_venta(folio, codigo, producto, cantidad, cliente, montos):
    """Arma el registro (dict) de una venta con sus montos redondeados.

    montos es la tupla (subtotal, descuento, impuesto, total).
    """
    subtotal, descuento, impuesto, total = montos
    venta = {}
    venta["folio"] = folio
    venta["codigo"] = codigo
    venta["nombre"] = producto["nombre"]
    venta["cantidad"] = cantidad
    venta["subtotal"] = round(subtotal, formulas.DECIMALES_DINERO)
    venta["descuento"] = round(descuento, formulas.DECIMALES_DINERO)
    venta["impuesto"] = round(impuesto, formulas.DECIMALES_DINERO)
    venta["total"] = total
    venta["cliente"] = cliente
    venta["fecha"] = datetime.now().strftime(FORMATO_FECHA_VENTA)
    return venta


def _armar_ticket(venta, cantidad, descuento):
    """Arma el ticket en texto plano de una venta.

    descuento es el descuento sin redondear: la linea de descuento solo se
    imprime si es mayor que cero.
    """
    ticket = ""
    ticket = ticket + "TIENDA LA ESQUINA\n"
    ticket = ticket + "----------------------------\n"
    ticket = ticket + "Folio: " + str(venta["folio"]) + "\n"
    ticket = ticket + venta["nombre"] + " x" + str(cantidad) + "\n"
    ticket = ticket + "Subtotal: $" + str(venta["subtotal"]) + "\n"
    if descuento > 0:
        ticket = ticket + "Descuento: -$" + str(venta["descuento"]) + "\n"
    ticket = ticket + "IVA: $" + str(venta["impuesto"]) + "\n"
    ticket = ticket + "TOTAL: $" + str(venta["total"]) + "\n"
    return ticket


def registrar_venta(codigo, cantidad, cliente=""):
    """Registra una venta completa.

    Valida los datos, calcula descuentos e impuestos, descuenta el stock,
    genera el folio, arma el ticket en texto y guarda el registro en la
    lista de ventas. Si algo falla regresa None y deja el motivo en
    ultimo_error.
    """
    global contador_ventas
    producto = _validar_venta(codigo, cantidad)
    if producto is None:
        return None
    # calculo del subtotal
    subtotal = producto["precio"] * cantidad
    # descuentos (volumen + VIP) e IVA
    descuento, impuesto, total = formulas.calcular_montos(subtotal, cliente)
    # descontar del inventario
    producto["stock"] = producto["stock"] - cantidad
    contador_ventas = contador_ventas + 1
    venta = _armar_venta(
        contador_ventas, codigo, producto, cantidad, cliente,
        (subtotal, descuento, impuesto, total),
    )
    venta["ticket"] = _armar_ticket(venta, cantidad, descuento)
    VENTAS.append(venta)
    return venta


def cotizar(codigo, cantidad):
    """Calcula cuanto costaria una compra sin registrar la venta."""
    global ultimo_error
    if codigo not in INVENTARIO:
        ultimo_error = "producto no existe"
        return None
    if cantidad is None or cantidad <= 0:
        ultimo_error = "cantidad invalida"
        return None
    subtotal = INVENTARIO[codigo]["precio"] * cantidad
    # la cotizacion no aplica el descuento VIP (no se pasa cliente)
    _, _, total = formulas.calcular_montos(subtotal)
    return total

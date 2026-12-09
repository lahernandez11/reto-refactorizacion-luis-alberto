"""Formulas de precios de la tienda: descuentos por volumen, VIP e IVA.

Las usan tanto el registro de ventas como las cotizaciones, para que la
regla de negocio viva en un solo lugar.
"""

# ---------------------------------------------------------------
# Reglas de negocio: descuentos, impuestos y clientes VIP
# ---------------------------------------------------------------
# Descuento por volumen: se aplica segun el subtotal de la compra
MONTO_MINIMO_DESCUENTO_MAYOR = 1000
PORCENTAJE_DESCUENTO_MAYOR = 0.10
MONTO_MINIMO_DESCUENTO_MENOR = 500
PORCENTAJE_DESCUENTO_MENOR = 0.05

# Clientes VIP: descuento extra si la compra ya descontada supera el minimo
PREFIJO_CLIENTE_VIP = "VIP"
MONTO_MINIMO_DESCUENTO_VIP = 200
PORCENTAJE_DESCUENTO_VIP = 0.02

TASA_IVA = 0.16
DECIMALES_DINERO = 2


def calcular_descuento_volumen(subtotal):
    """Regresa el descuento por volumen que le toca a un subtotal."""
    if subtotal >= MONTO_MINIMO_DESCUENTO_MAYOR:
        return subtotal * PORCENTAJE_DESCUENTO_MAYOR
    if subtotal >= MONTO_MINIMO_DESCUENTO_MENOR:
        return subtotal * PORCENTAJE_DESCUENTO_MENOR
    return 0


def calcular_descuento_vip(subtotal, descuento, cliente):
    """Regresa el descuento extra VIP (0 si no aplica).

    Los clientes cuyo codigo empieza con VIP tienen un extra, pero solo si
    su compra (ya con descuento) pasa de cierto monto.
    """
    largo_prefijo_vip = len(PREFIJO_CLIENTE_VIP)
    if cliente != "" and cliente is not None:
        if len(cliente) >= largo_prefijo_vip:
            if cliente[0:largo_prefijo_vip] == PREFIJO_CLIENTE_VIP:
                if subtotal - descuento > MONTO_MINIMO_DESCUENTO_VIP:
                    return subtotal * PORCENTAJE_DESCUENTO_VIP
    return 0


def calcular_iva(base):
    """Regresa el IVA de una base gravable."""
    return base * TASA_IVA


def calcular_montos(subtotal, cliente=None):
    """Calcula descuento, IVA y total de una compra.

    Con cliente=None no se evalua el descuento VIP (asi cotiza la tienda).
    Regresa la tupla (descuento, impuesto, total), con el total redondeado.
    """
    descuento = calcular_descuento_volumen(subtotal)
    if cliente is not None:
        descuento = descuento + calcular_descuento_vip(subtotal, descuento, cliente)
    base = subtotal - descuento
    impuesto = calcular_iva(base)
    total = round(base + impuesto, DECIMALES_DINERO)
    return descuento, impuesto, total

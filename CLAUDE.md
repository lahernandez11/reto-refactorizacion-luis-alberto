# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Qué es este repo

Ejercicio de curso ("Reto: Refactorización Asistida por IA"). `src/` es una app de
consola en Python 3.10+ para el inventario y las ventas de la tienda "La Esquina".
El código funciona, pero está lleno de *code smells* a propósito. El objetivo es
**refactorizar sin cambiar el comportamiento observable**. El código, los
comentarios y los mensajes están en español. Escribe el código nuevo en español
también, sin acentos en los identificadores, siguiendo el estilo existente.

## Comandos

```bash
.venv\Scripts\activate            # Windows (bash: source .venv/Scripts/activate)
pip install -r requirements.txt   # pytest + ruff

pytest                                         # suite completa (testpaths = tests)
pytest tests/test_gestor.py                    # un archivo
pytest tests/test_gestor.py::test_nombre -v    # una prueba
ruff check src                                 # debe terminar con 0 errores
ruff check src --fix                           # solo arregla lo trivial

cd src && python main.py          # menú interactivo; lee/escribe datos_ejemplo.json en el cwd
```

Corre **tanto `pytest` como `ruff check src` después de cada refactorización**.

## Reglas estrictas

- **Nunca modifiques `tests/` ni `pyproject.toml`.** Los tests son de caja negra.
  Si uno falla, el cambio alteró el comportamiento y hay que corregir `src/`, nunca
  el test. La configuración de ruff tampoco se debe aflojar.
- `agregarProducto` y `buscarProducto` **conservan su nombre camelCase**: los tests
  los llaman (están en `ignore-names` de ruff). Cualquier otro nombre puede pasar a
  snake_case.
- Mantén estos nombres públicos, porque los tests los usan directamente:
  `gestor.INVENTARIO`, `gestor.VENTAS`, `gestor.reiniciar_sistema`,
  `gestor.registrar_venta`, `gestor.cotizar`, `gestor.actualizar_stock`,
  `gestor.eliminar_producto`, `almacen.guardar_datos`, `almacen.cargar_datos`,
  `reportes.productos_stock_bajo`, `reportes.total_vendido`,
  `reportes.mas_vendidos` y `reportes.reporte_inventario`.
- Ruff (`pyproject.toml`) activa E, W, F, I, N, B, SIM, UP y C90 con
  `max-complexity = 10` y `line-length = 88`. `registrar_venta` y `menu` superan la
  complejidad permitida, así que hay que dividirlas.
- El flujo de trabajo del reto es una refactorización por commit en la rama
  `refactorizacion` (PR hacia `main`). Cada refactorización se registra en
  `BITACORA.md`, una copia de `BITACORA_TEMPLATE.md`, con el prompt usado, el
  cambio, la justificación y el resultado de los tests.

## Arquitectura

- **Imports planos, no un paquete.** Los módulos se importan como `import gestor`
  (sin `src.`). `tests/conftest.py` agrega `src/` a `sys.path`, y `main.py` se corre
  desde dentro de `src/`. No agregues `__init__.py` ni imports relativos.
- **Estado global mutable en `gestor`.** Contiene `INVENTARIO` (dict
  código → dict de producto `{codigo, nombre, precio, stock}`), `VENTAS` (lista de
  dicts de venta), `contadorVentas` (folio) y `ultimo_error`. Los demás módulos
  acceden a él como `gestor.X`. Ten en cuenta lo siguiente:
  - `almacen.cargar_datos` y `conftest` (vía `reiniciar_sistema`) **mutan en sitio**
    `INVENTARIO` y `VENTAS` (`.clear()` y luego se rellenan). Si los reasignas, las
    referencias que ya existen se rompen. En cambio, `almacen` **reasigna**
    `gestor.contadorVentas` y `gestor.ultimo_error` como atributos del módulo. Si
    renombras o encapsulas ese estado, actualiza esos accesos.
  - Para reportar errores, las funciones regresan `False`/`None` y dejan el motivo
    en `gestor.ultimo_error`, que `main.py` imprime. No los cambies por excepciones
    sin conservar esa interfaz.
- **Reglas de negocio** (duplicadas entre `registrar_venta` y `cotizar`, un buen
  candidato para extraerlas):
  - Descuento por volumen: 10 % si el subtotal es ≥ 1000 y 5 % si es ≥ 500.
  - Clientes cuyo código empieza con `"VIP"` reciben un 2 % extra sobre el
    subtotal, pero solo si el subtotal menos el descuento es > 200. Esto aplica en
    `registrar_venta`; `cotizar` no lo considera.
  - IVA del 16 % sobre la base (subtotal − descuento). El total se redondea a 2
    decimales.
  - Stock bajo: < 5 (literal repetido en `reportes`).
- Los tests verifican montos exactos como `23.2`, `661.2`, `2088.0` y `647.28`.
  Conserva el orden de las operaciones y los puntos donde se aplica `round` para no
  alterar los resultados de punto flotante.
- `registrar_venta` también arma un `ticket` de texto que guarda en la venta, y
  `main.py` lo imprime. `reporte_inventario` y `resumen_ventas` imprimen el texto
  **y** lo regresan.
- Hay código muerto: `calcular_descuento_viejo`, `exportar_txt` (comentado),
  `reportes.reporteViejoCSV`, la variable `MODO_DEBUG` y el `import os` sin usar
  en `reportes`.

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 1. Qué hace el proyecto, arquitectura y lenguaje

### Qué hace

Es una aplicación de consola para el inventario y las ventas de la tienda
"La Esquina". Permite dar de alta productos, registrar ventas con descuentos e
IVA, hacer cotizaciones, ver alertas de stock bajo y el reporte de los más
vendidos, y guardar los datos en JSON.

Es un ejercicio de curso ("Reto: Refactorización Asistida por IA"). El código
funciona y todas las pruebas pasan, pero tiene *code smells* a propósito. El
objetivo es **refactorizarlo sin cambiar su comportamiento observable**.

### Lenguaje

- Python 3.10 o superior, sin dependencias de ejecución. Las únicas dependencias
  son de desarrollo (`pytest` y `ruff`, en `requirements.txt`).
- El código, los comentarios y los mensajes están en español. El código nuevo
  debe seguir ese estilo, sin acentos en los identificadores.

### Arquitectura

```
src/
├── gestor.py    # Lógica de negocio: productos, ventas, cotizaciones. Dueño del estado global
├── almacen.py   # Persistencia: guarda y carga el estado global en JSON
├── reportes.py  # Reportes de solo lectura sobre el estado global
└── main.py      # Menú de consola (entrada/salida); orquesta los otros tres módulos
```

- **Imports planos, no un paquete.** Los módulos se importan como `import gestor`
  (sin `src.`). `tests/conftest.py` agrega `src/` a `sys.path`, y `main.py` se
  corre desde dentro de `src/`. No agregues `__init__.py` ni imports relativos.
- **El estado global vive en `gestor`.** Son cuatro variables:
  - `INVENTARIO`: dict de código a producto `{codigo, nombre, precio, stock}`.
  - `VENTAS`: lista de dicts de venta.
  - `contadorVentas`: el último folio asignado.
  - `ultimo_error`: el motivo del último error.

  `almacen` y `reportes` leen y escriben ese estado como `gestor.X`.
  - `almacen.cargar_datos` y `reiniciar_sistema` **mutan en sitio** `INVENTARIO`
    y `VENTAS` (`.clear()` y luego se rellenan). No los reasignes, porque las
    referencias que ya existen se romperían.
  - `almacen` **reasigna** `gestor.contadorVentas` y `gestor.ultimo_error`. Si
    renombras o encapsulas ese estado, actualiza esos accesos.
- **Manejo de errores.** Las funciones regresan `False` o `None` y dejan el
  motivo en `gestor.ultimo_error`, que `main.py` imprime. No lo cambies por
  excepciones sin conservar esa interfaz.
- **Reglas de negocio.** Están en `gestor.registrar_venta` y `gestor.cotizar`, y
  la lógica de descuentos está duplicada entre ambas.
  - Descuento por volumen: 10 % si el subtotal es ≥ 1000 y 5 % si es ≥ 500.
  - Clientes cuyo código empieza con `"VIP"`: 2 % extra sobre el subtotal, solo
    si el subtotal menos el descuento es > 200. Solo aplica en `registrar_venta`;
    `cotizar` no lo considera.
  - IVA del 16 % sobre la base (subtotal − descuento). El total se redondea a 2
    decimales.
  - Stock bajo: menos de 5 unidades. El literal está repetido en `reportes`.
- **Salidas que hay que conservar.** `registrar_venta` arma un `ticket` de texto
  dentro de la venta, y `main.py` lo imprime. `reporte_inventario` y
  `resumen_ventas` imprimen el texto **y** lo regresan.
- **Código muerto conocido.** `gestor.calcular_descuento_viejo`, la función
  `exportar_txt` (comentada), `reportes.reporteViejoCSV`, la variable
  `MODO_DEBUG` y el `import os` sin usar en `reportes`.

## 2. Cómo se ejecutan las pruebas

```bash
# Preparar el entorno (una sola vez)
python -m venv .venv
.venv\Scripts\activate                 # Windows (Git Bash: source .venv/Scripts/activate)
pip install -r requirements.txt

# Pruebas (pytest; testpaths = tests en pyproject.toml)
pytest                                         # suite completa
pytest tests/test_gestor.py                    # un archivo
pytest tests/test_gestor.py::test_nombre -v    # una sola prueba

# Linter (el código final de src/ debe dar 0 errores)
ruff check src
ruff check src --fix                           # solo arregla lo trivial

# Probar la app a mano (lee y escribe datos_ejemplo.json en el directorio actual)
cd src && python main.py
```

- Corre **`pytest` y `ruff check src` después de cada refactorización**.
- Las pruebas son de caja negra. Verifican montos exactos (`23.2`, `661.2`,
  `2088.0`, `647.28`, `46.4`), así que conserva el orden de las operaciones y los
  puntos donde se aplica `round` para no alterar los resultados de punto
  flotante.
- Ruff activa las reglas E, W, F, I, N, B, SIM, UP y C90, con
  `max-complexity = 10` y `line-length = 88`. Hoy `registrar_venta` (complejidad
  12) y `menu` (17) pasan el límite, así que hay que dividirlas.

## 3. Reglas que la IA debe respetar

- **No modificar nada dentro de `tests/`.** Si una prueba falla, el cambio alteró
  el comportamiento y se corrige `src/`, nunca la prueba.
- **No modificar `pyproject.toml`.** No hay que aflojar ni desactivar reglas de
  ruff (ni con `# noqa`) para que el linter pase.
- **No cambiar el comportamiento observable.** Montos, folios, mensajes de error,
  formato del ticket y de los reportes, y formato del JSON guardado tienen que
  quedar idénticos.
- **No renombrar `agregarProducto` ni `buscarProducto`.** Las pruebas las llaman
  así y están en `ignore-names` de ruff. Los demás nombres pueden pasar a
  snake_case.
- **No romper la API que usan las pruebas.** Son estos nombres:
  - `gestor`: `INVENTARIO`, `VENTAS`, `reiniciar_sistema`, `agregarProducto`,
    `buscarProducto`, `registrar_venta`, `cotizar`, `actualizar_stock` y
    `eliminar_producto`.
  - `almacen`: `guardar_datos` y `cargar_datos`.
  - `reportes`: `productos_stock_bajo`, `total_vendido`, `mas_vendidos` y
    `reporte_inventario`.
- **Una refactorización a la vez,** con un commit por cambio en la rama
  `refactorizacion`. El PR va de `refactorizacion` hacia `main`.
- **No commitear ni pushear sin que el usuario lo pida.**
- **Bitácora.** Cada refactorización se documenta en `BITACORA.md`, una copia de
  `BITACORA_TEMPLATE.md`, con el prompt usado, el cambio, la justificación y el
  resultado de las pruebas.
- **No sobrescribir `datos_ejemplo.json`** con datos de prueba. Si corres
  `main.py` y eliges "Guardar y salir", restaura el archivo con
  `git checkout -- datos_ejemplo.json`.

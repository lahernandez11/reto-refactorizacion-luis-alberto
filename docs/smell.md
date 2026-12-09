# Diagnóstico de code smells y orden de refactorización

Prompt usado (plan mode): *haz un diagnostico con code smells y dime el orden en que deben de ser atentidas cada una de estás refactorizaciones, de momento no modifiques nada, revisa las reglas de CLAUDE.md*

Respuesta de Claude Code:

```
 Contexto

 El reto pide al menos 5 refactorizaciones significativas en src/ sin cambiar el
 comportamiento. Al terminar, pytest debe pasar completo y ruff check src debe
 dar 0 errores. Este documento es solo el diagnóstico y el orden propuesto; no se
 ha modificado nada. Cada paso se aplica después, por separado y cuando el
 usuario lo pida, con su commit y su fila en BITACORA.md (reglas de CLAUDE.md).

 Estado actual: 20 pruebas pasan y ruff reporta 20 errores. De esos, 7 los
 corrige --fix; los otros requieren refactorizar.

 Diagnóstico

 ┌─────┬──────────────────────────────┬─────────────────────────────────────────────────────────────────────────────────────────────────┬────────────────┐
 │  #  │          Code smell          │                                              Dónde                                              │      Ruff      │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ A   │ Código muerto                │ gestor.calcular_descuento_viejo, exportar_txt comentado, MODO_DEBUG, reportes.reporteViejoCSV,  │ F401, N802,    │
 │     │                              │ import os sin usar                                                                              │ SIM115         │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ B   │ Números mágicos              │ 1000, 500, 0.10, 0.05, 0.02, 200, 0.16, "VIP" en gestor; 5 (stock bajo) repetido en reportes    │ —              │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ C   │ Lógica duplicada             │ El cálculo de descuento por volumen + IVA está copiado en registrar_venta y cotizar             │ SIM108         │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ D   │ Función gigante              │ registrar_venta (C=12): valida, calcula precios, descuenta stock, asigna folio, arma el         │ C901           │
 │     │                              │ registro y el ticket                                                                            │                │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ E   │ Anidamiento excesivo         │ Validación en 4 niveles de if/else en registrar_venta; la regla VIP también usa 4 if anidados   │ SIM102 ×3      │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ F   │ Archivos sin with            │ almacen.guardar_datos, cargar_datos (además usa except Exception, muy amplio)                   │ SIM115 ×2,     │
 │     │                              │                                                                                                 │ UP015          │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ G   │ Nombres crípticos e          │ x, aux, temp, temp2, t, d, desc; hacer_cosa (formato de dinero); camelCase en contadorVentas y  │ N816, N802     │
 │     │ inconsistentes               │ hayArchivo                                                                                      │                │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ H   │ Mezcla de lógica y E/S; menú │ main.menu (C=17) contiene todas las opciones en un if/elif                                      │ C901           │
 │     │  gigante                     │                                                                                                 │                │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ I   │ Algoritmo reinventado        │ Ordenamiento de burbuja y conteo manual en reportes.mas_vendidos                                │ —              │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ J   │ Construcción manual          │ Strings armados con + y str() (ticket, reportes); dicts armados clave por clave; hayArchivo con │ SIM103         │
 │     │                              │  if/else que regresa un booleano                                                                │                │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ K   │ Triviales                    │ # -*- coding: utf-8 -*- en los 4 archivos, imports desordenados en main                         │ UP009 ×4, I001 │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ L   │ Estado global mutable        │ INVENTARIO, VENTAS, contadorVentas, ultimo_error con global en todos lados                      │ —              │
 ├─────┼──────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────┤
 │ M   │ Sin type hints               │ En todo src/                                                                                    │ —              │
 └─────┴──────────────────────────────┴─────────────────────────────────────────────────────────────────────────────────────────────────┴────────────────┘

 Orden propuesto

 El criterio es ir de menor a mayor riesgo, y que cada paso prepare el siguiente.
 Lo que hace más fácil leer el código va primero; lo que toca la estructura, al
 final.

 1. Eliminar código muerto (A). No tiene riesgo porque nadie lo llama, ni las
    pruebas ni main. Reduce ruido antes de los cambios grandes y elimina 3
    errores de ruff.
 2. Reemplazar números mágicos por constantes (B). Se hace en gestor
    (DESCUENTO_MAYOR=0.10, UMBRAL_DESCUENTO_MAYOR=1000, TASA_IVA=0.16,
    PREFIJO_VIP, STOCK_MINIMO=5, etc.) y reportes importa STOCK_MINIMO. Va
    antes del paso 3 para que la función extraída ya use las constantes.
 3. Extraer la lógica de precios duplicada (C). Funciones privadas como
    _descuento_por_volumen(subtotal), _descuento_vip(subtotal, descuento, cliente) y _calcular_iva(base), que usan tanto registrar_venta como
    cotizar.
    - Cuidado: cotizar no aplica la regla VIP.
    - Cuidado: hay que conservar el orden de las operaciones y los round,
      porque las pruebas comparan montos exactos (647.28, 661.2).
 4. Aplanar condicionales (E). Usar cláusulas de guarda en la validación y una
    sola condición con cliente.startswith(PREFIJO_VIP) para la regla VIP.
    - Cuidado: hay que conservar los mensajes de error y su orden.
    - Cuidado: para un código vacío, registrar_venta responde "codigo vacio"
      y cotizar responde "producto no existe". Esa diferencia se conserva.
 5. Dividir registrar_venta (D). Separarla en _validar_venta,
    _crear_registro_venta y _armar_ticket; el ticket se puede armar con
    f-strings. Con esto se resuelve C901 en gestor. Los pasos 3 y 4 ya hacen la
    mayor parte del trabajo.
 6. Usar with en almacen (F). Usar context managers y capturar
    json.JSONDecodeError en lugar de Exception. Simplificar hayArchivo a
    return os.path.exists(ruta).
 7. Renombrar con nombres descriptivos y snake_case (G).
    - contadorVentas → contador_ventas: actualizar almacen; la clave "contador"
      del JSON no cambia.
    - hayArchivo → hay_archivo: actualizar main.
    - hacer_cosa → formatear_dinero.
    - Las variables aux/temp2/x... toman nombres que digan qué guardan.
    - No se tocan agregarProducto ni buscarProducto.
 8. Separar el menú de main en funciones por opción (H). Por ejemplo,
    opcion_agregar_producto() y opcion_registrar_venta(), despachadas desde un
    dict {"1": ..., "8": ...}. Así se resuelve C901 en main y se separa la E/S
    de la lógica.
 9. Simplificar reportes (I + J). Usar sorted(..., key=..., reverse=True) y
    un conteo con dict.get, más comprensiones en productos_stock_bajo y
    buscarProducto.
    - Cuidado: sorted es estable igual que la burbuja, y los empates deben
      salir en el mismo orden. Hay que verificarlo.
 10. Agregar type hints (M) a las funciones públicas y privadas.
 11. Triviales (K): correr ruff check src --fix (encoding e imports). Se
     puede hacer en cualquier momento; no cuenta como refactorización
     significativa.
 12. Opcional: reducir el estado global (L). Es lo más riesgoso. Las pruebas
     acceden a gestor.INVENTARIO y gestor.VENTAS directamente, y almacen
     reasigna el contador. Solo vale la pena encapsular contador_ventas y
     ultimo_error con funciones auxiliares, sin quitar INVENTARIO ni VENTAS.
     Se puede omitir.

 Con los pasos 1 a 8 se cubren los 5 o más cambios significativos que pide el reto
 y se llega a 0 errores de ruff.

 Archivos afectados

 src/gestor.py (pasos 1–5, 7, 10), src/reportes.py (1, 2, 7, 9),
 src/almacen.py (6, 7), src/main.py (7, 8). No se tocan tests/ ni
 pyproject.toml.

 Verificación por paso

 - Correr pytest (deben pasar las 20 pruebas) y ruff check src (el conteo baja
   hasta llegar a 0).
 - En los pasos 3, 4 y 9, comparar los resultados antes y después con casos borde:
   montos en 200/500/1000, clientes VIP, código vacío y empates en
   mas_vendidos.
 - En los pasos 7 y 8, una prueba manual con cd src && python main.py, y después
   git checkout -- datos_ejemplo.json.
 - Un commit por paso y su fila en BITACORA.md.
```

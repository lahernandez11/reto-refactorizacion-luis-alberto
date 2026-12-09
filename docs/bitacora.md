# Bitácora de refactorización

**Nombre:** Luis Alberto Hernández González
**Matrícula:**
**Fecha:** 9 de diciembre de 2026

Registra aquí **cada refactorización** que realices con Claude Code. Copia el
prompt tal cual lo escribiste (o un resumen fiel si fue una conversación larga),
describe el cambio que se aplicó al código y justifica por qué mejora la calidad.
Después de cada cambio ejecuta `pytest` y anota el resultado.

| #  | Prompt usado | Cambio realizado | Justificación | Tests OK |
|----|--------------|------------------|---------------|----------|
| 1  | Revisa el proyecto y crea CLAUDE.md y llenalo con los siguientes puntos: 1. Dime que hace el proyecto, cual es tu arquitectura, en que está programado? 2. Como se ejecutan las pruebas 3. Revisa que reglas no deben de ser ejecuadas por la IA, ejemplo no modificar test. Por otro lado crea .claudeignore y agrega los archivos que deben de ser ignorados por cualquier IA por ejemplo archivos de cache.venv o archivos de cache | Se crearon `CLAUDE.md` (qué hace el proyecto, arquitectura, lenguaje, cómo correr `pytest` y `ruff`, y reglas para la IA: no modificar `tests/` ni `pyproject.toml`, conservar `agregarProducto`/`buscarProducto` y la API que usan los tests, salida idéntica, no hacer commit sin permiso) y `.claudeignore` (entornos virtuales, cachés, archivos de editor, secretos y datos generados). | Le da a Claude Code el contexto y las restricciones del proyecto en cada sesión, para que sus cambios no rompan el comportamiento ni las reglas del reto. Es la segunda versión: la primera se hizo con `/init`, y la rehice con un prompt propio para controlar las reglas. | N/A (sin cambios en `src/`) · pytest: 20 passed · ruff: 20 |
| 2  | haz un diagnostico con code smells y dime el orden en que deben de ser atentidas cada una de estás refactorizaciones, de momento no modifiques nada, revisa las reglas de CLAUDE.md | Sin cambios en el código (plan mode). Claude Code detectó 13 code smells: código muerto, números mágicos, lógica duplicada, función gigante, `if` anidados, archivos sin `with`, nombres crípticos, menú gigante, algoritmo reinventado, construcción manual de textos, triviales, estado global y falta de type hints. Propuso un orden de menor a mayor riesgo. | Priorizar evita empezar por los cambios más riesgosos y hace que cada paso prepare el siguiente. | N/A (sin cambios en `src/`) |
| 3.1 | Revisa el proyecto y elimina el código muerto calcular_descuento_viejo, exportar_txt comentado, MODO_DEBUG, reporteViejoCSV y el import os sin usar. De momento solo resuelve este code smell. Al terminar corre pruebas y me dices cuantos quedan con ruff. | Se eliminaron `calcular_descuento_viejo`, la función comentada `exportar_txt` y la variable `MODO_DEBUG` de `gestor.py`, y la función `reporteViejoCSV` y el `import os` sin usar de `reportes.py`. | El código muerto confunde a quien lee el programa y suma mantenimiento sin aportar nada. Nada lo llamaba: ni las pruebas ni `main.py`; Claude Code lo confirmó buscando los nombres en todo el proyecto. | ✅ pytest: 20 passed · ruff: 20 → 17 |
| 3.2 | Revisa en que archivos salen los números magicos y cambialos por constantes con nombre en MAYÚSCULAS, pero dales un nombre acorde a lo que representan. De momento solo resuelve este code smell. Al terminar corre las pruebas, dime cuántos problemas quedan | Los números sueltos se cambiaron por constantes con nombre en gestor.py (descuentos, montos mínimos, IVA, prefijo VIP, decimales y formato de fecha), reportes.py (STOCK_MINIMO, CANTIDAD_MAS_VENDIDOS) y almacen.py (SANGRIA_JSON). | Con un nombre se entiende qué significa cada número, y si cambia (por ejemplo el IVA) solo se cambia en un lugar. Claude me avisó que un error de ruff (SIM108) desapareció sin estar resuelto de verdad; se arregla en el siguiente paso. | ✅ pytest: 20 passed · ruff: 17 → 16 |
| 3.3 | Revisa registrar_venta y cotizar, el cálculo del descuento está repetido en las dos, revisa si hay un .py de formulas, si no creala y redirecciona todo ahi. Ojo, cotizar no lleva el descuento VIP. De momento solo resuelve este code smell. Al terminar corre las pruebas, dime cuántos problemas quedan con ruff. | El cálculo del descuento, que estaba repetido en registrar_venta y cotizar, se pasó a un archivo nuevo, src/formulas.py (descuento por volumen, descuento VIP, IVA y total). registrar_venta y cotizar lo usan desde ahí; cotizar no le pasa el cliente, así que no aplica VIP. | Si la regla del descuento cambia, ahora se cambia en un solo lugar y no hay riesgo de que las dos funciones den resultados distintos. Además, registrar_venta quedó más corta. Claude comparó 64 casos antes y después (montos cerca de 200, 500 y 1000, clientes VIP y errores) y salieron idénticos. | ✅ pytest: 20 passed · ruff: 16 → 15 |
| 3.4 | Revisa registrar_venta, Divídela en funciones más pequeñas, una para validar, otra para armar la venta y otra para armar el ticket. No alteres la lógica ni los textos, solo neceisto que hagas funciones más pequeñas. De momento solo resuelve este code smell. Al terminar corre las pruebas, dime cuántos problemas quedan con ruff. | registrar_venta se dividió en funciones más pequeñas: una que valida los datos, otra que arma el registro de la venta y otra que arma el ticket. registrar_venta ahora solo las llama en orden. Su complejidad bajó de 12 a 2. | Cada función hace una sola cosa, así es más fácil de leer, de probar y de cambiar sin romper lo demás. Los textos del ticket y los mensajes de error quedaron iguales (Claude lo confirmó con 64 casos de comparación). Ruff no bajó porque el error de complejidad ya se había resuelto en el paso 3.3. | ✅ pytest: 20 passed · ruff: 15 → 15 |
| 3.5 | Cambia el anidamiento excesivo de _validar_venta y de la regla VIP y usa switch en vez de if anidados. De momento solo resuelve este code smell. Al terminar corre las pruebas, dime cuántos problemas quedan con ruff y no hagas commit. | Se quitaron los if anidados de _validar_venta y de la regla VIP en formulas.py. Claude me explicó que Python no tiene switch y usó su equivalente, match/case (desde Python 3.10), con un caso por cada error en el mismo orden de antes. En la regla VIP usó cliente.startswith("VIP"). | Con menos niveles de if el código se lee de arriba hacia abajo y es más fácil ver cada condición. Los mensajes de error y su orden no cambiaron (los 64 casos de comparación dan lo mismo). | ✅ pytest: 20 passed · ruff: 15 → 12 |
| 3.6 | Revisa almacen.guardar_datos y cargar_datos, cámbialos para que use with. Cambia el except Exception por except ValueError. De momento solo resuelve este code smell. Al terminar corre las pruebas, dime cuántos problemas quedan con ruff y no hagas commit. | guardar_datos y cargar_datos ahora abren los archivos con with, y el except Exception se cambió por except ValueError. | Con with el archivo siempre se cierra, aunque haya un error. except ValueError atrapa solo los errores esperados (JSON dañado o mal codificado) y no esconde otros problemas. | ✅ pytest: 20 passed · ruff: 12 → 10 |
| 3.7 | Revisa el proyecto y cambia los nombres poco claros y en camelCase, dales el formato recomendado. De momento solo resuelve este code smell. Al terminar corre las pruebas, dime cuántos problemas quedan con ruff | Los nombres poco claros y en camelCase se cambiaron a snake_case con nombres que dicen qué guardan. | Con nombres claros se entiende el código sin tener que adivinar qué es cada variable, y todo el proyecto sigue el mismo estilo (PEP 8). | ✅ pytest: 20 passed · ruff: 10 → 8 |
| Extra | ruff check src --fix (corrido por mí en la terminal) | Se quitaron los comentarios `coding: utf-8`, se ordenaron los imports y se quitó el "r" innecesario de open. | Son cambios triviales de estilo; no cuentan como refactorización, pero dejan el código más limpio. | ✅ pytest: 20 passed · ruff: 8 → 2 |

> Agrega más filas si realizas más de 5 refactorizaciones.

## Reflexión final (10-15 líneas)

Responde: ¿Qué tan útil fue Claude Code para detectar y corregir los problemas?
¿Qué propuso la IA que tú no habías notado? ¿En qué casos tuviste que corregir
o rechazar sus sugerencias? ¿Qué aprendiste sobre refactorizar con apoyo de IA?

**¿Qué tan útil fue Claude Code?**
Muy útil. En pocos minutos me dio un diagnóstico completo del código, con los problemas ordenados de menor a mayor riesgo. En cada cambio corrió las pruebas y ruff, y me decía cuántos problemas quedaban. Además, comparó 64 casos antes y después de cada cambio para asegurarse de que el programa siguiera dando los mismos resultados.

**¿Qué propuso la IA que yo no había notado?**
- Que `cotizar` no aplica el descuento VIP y que eso había que respetarlo.
- Que el orden de los redondeos importa, porque las pruebas comparan montos exactos.
- Me avisó que un error de ruff "desapareció" sin estar resuelto de verdad, solo porque los nombres largos hacían la línea muy larga.
- Cuando le pedí usar `switch`, me explicó que Python no lo tiene y usó su equivalente, `match/case`.

**¿Qué tuve que corregir o rechazar?**
- Intentó hacer commits por su cuenta y crear `BITACORA.md` en la raíz; le dije que no, porque los commits y la bitácora los llevo yo.
- No usé el modo automático para poder revisar cada cambio antes de aceptarlo.

**¿Qué aprendí?**
- El `CLAUDE.md` sí cambia lo que hace la IA: como ahí le dije que no tocara los tests ni cambiara los textos, lo respetó en todos los pasos.
- Es mejor pedir un solo cambio a la vez y revisarlo antes de seguir.
- Debo hacer commit después de cada paso: no lo hice a tiempo y al final tuve que pedirle a Claude Code que separara los cambios en un commit por refactorización.
- La IA hace el trabajo rápido, pero yo soy responsable de revisar lo que entra al código.

# Reflexión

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
- Yo soy totalemnete responsable de revisar lo que entra al código.


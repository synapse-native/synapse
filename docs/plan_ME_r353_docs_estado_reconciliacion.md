# Plan ME r353 — Reconciliación Documental y Estado

## Objetivo

Reconciliar `docs/gobernancia/PLAN_MAESTRO_INDUSTRIAL.md` §3 con la realidad de commits, reportes y memoria. Cerrar derivas documentales que generan confusión y retrabajo.

## Problemas Identificados

1. **§3.1/§3.2 marcan MEs como "HECHO" o "CERRADO" que no tienen reporte R<N>.md correspondiente ni evidencia en `MEMORIA_PROYECTO.md`**
2. **Reportes históricos faltantes**: R299b, R323b, R333, R334 (citados en memoria pero no existen en `docs/reportes/`)
3. **`plan_ME_r335_suite_reparacion.md`** sigue activo pero su contenido se solapa con r349/r354 y no tiene ME ejecutado
4. **`verificar_manuales.py --todo`** no se ha ejecutado como gate final de r271/r272

## Requisitos (MTS)

### Requisito 1: Reconciliar §3.1 y §3.2 con commits reales y memoria
requisito: Manual 1 §7.4
texto: "Definition of Done: Aprobación del 100% de los tests unitarios, de integración y fuzzing sin regresiones"
implementacion: Auditar cada fila de §3.1 y §3.2 contra `git log --oneline --grep="rXXX"` y `MEMORIA_PROYECTO.md`. Actualizar estado a: HECHO (commit + reporte), PARCIAL (commit sin reporte), PENDIENTE (sin commit), o ERRÓNEO (marcado HECHO sin evidencia). Mover MEs sin evidencia a "PENDIENTE" y añadir nota de deuda.
oraculo: auditoria/oraculos/oraculo_r353_docs_estado_reconciliacion.py

### Requisito 2: Crear/asignar reportes faltantes
requisito: Manual 1 §7.4
texto: "La bitácora canónica es la fuente de verdad; cada ME cerrado debe tener fila en bitácora y reporte R<N>.md"
implementacion: Para cada reporte faltante (R299b, R323b, R333, R334): si hay commit asociado, crear reporte mínimo con evidencia; si no hay commit, documentar como "ME no ejecutado — deuda registrada" y mover a pendientes en Plan Maestro.
oraculo: auditoria/oraculos/oraculo_r353_docs_estado_reconciliacion.py

### Requisito 3: Retirar/absorber plan_ME_r335_suite_reparacion.md
requisito: Manual 1 §7.2
texto: "Fuzzing destructivo (tests/fuzz/fuzz_engine.py con 500+ iteraciones, 0 crashes). Pruebas de estrés de concurrencia y memoria."
implementacion: El plan r335 propone "soluciones a lentitud y skips (246): caché extendida, bootstrap automático, toolchain bundled, CI deps, mocks, TDD→fail, medición en CI, markers slow". Esto se solapa con r349 (suite confiabilidad fase 1) y r354 (fusión completa). Opción A: retirar r335 y referenciar r349/r354. Opción B: fusionar contenido en r354. Decisión: Opción A — r335 se archiva como `docs/historial/plan_ME_r335_suite_reparacion.md` y se añade nota en Plan Maestro.
oraculo: auditoria/oraculos/oraculo_r353_docs_estado_reconciliacion.py

### Requisito 4: Ejecutar verificar_manuales.py --todo
requisito: Manual 2 §1.2
texto: "Los manuales son la ley del proyecto: el código desviado se corrige hacia el manual"
implementacion: Ejecutar `python auditoria/verificar_manuales.py --todo` y documentar resultado. Si hay errores, registrar como deuda en `docs/plan_maestro_deudas.md` con resolución asignada.
oraculo: auditoria/oraculos/oraculo_r353_docs_estado_reconciliacion.py

## Archivos a Modificar

| Archivo | Cambio |
|---|---|
| `docs/gobernancia/PLAN_MAESTRO_INDUSTRIAL.md` | §3.1/§3.2 reconciliados; notas de deuda añadidas |
| `docs/reportes/R299b.md` | Reporte mínimo o nota de deuda |
| `docs/reportes/R323b.md` | Reporte mínimo o nota de deuda |
| `docs/reportes/R333.md` | Reporte mínimo o nota de deuda |
| `docs/reportes/R334.md` | Reporte mínimo o nota de deuda |
| `docs/historial/plan_ME_r335_suite_reparacion.md` | Plan archivado (movido desde `docs/`) |
| `docs/plan_maestro_deudas.md` | Nota de retiro r335 + deudas de manuales si las hay |
| `MEMORIA_PROYECTO.md` | Entrada de cierre r353 |

## Criterio de Cierre

1. `verificar_alineacion.py` → 0 brechas
2. `verificar_manuales.py --todo` → rc=0 (o deuda registrada con resolución)
3. §3.1/§3.2 de Plan Maestro reflejan estado real verificado
4. 4 reportes faltantes creados o documentados como deuda
5. r335 archivado y referenciado en Plan Maestro
6. `contrastar.py` PASS para este plan
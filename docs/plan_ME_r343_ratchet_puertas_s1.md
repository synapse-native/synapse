# Plan ME r343 — Ratchet S2 sobre las tres puertas de S1

## Objetivo

Cerrar H-R340-1: el ratchet S2 sólo detectaba `main.py`. El compilador S1 se
invoca además por el módulo `pipeline` (entradas `ejecutar_compilador`,
`compilar_desde_texto`, `compilar_desde_syq`) y por el helper
`tests/conftest.compilar_texto`. Medido sobre el árbol: 45 tests usan el módulo
`pipeline` como entrada S1 (44 por import con entrada S1 y 1 por invocación CLI),
44 usan `compilar_texto` y 82 `main.py`; la unión es 158 archivos, de los cuales
76 no estaban congelados. El baseline se regenera 82 → 158 con el alcance aprobado por el Arquitecto.

Las menciones puramente textuales a `pipeline.py` (tests que leen su fuente para
inspeccionar flags, 8 archivos) NO cuentan como deuda: no ejecutan S1.

## Requisitos

requisito: Manual 1 §3.1
texto: El compilador unificado procesa código fuente de Synapse (.syn), Syquex (.syq) e incluso prompts en lenguaje natural (via OpenSyn) a través de un pipeline compartido:
implementacion: `auditoria/verificar_harness_s2.py` detecta `import pipeline`/`from pipeline import` combinado con una entrada S1 (`ejecutar_compilador`, `compilar_desde_texto`, `compilar_desde_syq`), además de la invocación de `pipeline.py` en línea de comandos, para que todo test nuevo pase por el pipeline nativo S2.
oraculo: auditoria/oraculos/oraculo_r343_ratchet_puertas_s1.py

requisito: Manual 9 §6.2
texto: La suite de tests completa en cada target.
implementacion: `auditoria/verificar_harness_s2.py` agrega las puertas `pipeline.py` y `compilar_texto` al ratchet y regenera `auditoria/harness_s1_baseline.txt` con 158 archivos congelados; cualquier alta nueva hace fallar CI con `[BRECHA]`.
oraculo: auditoria/oraculos/oraculo_r343_ratchet_puertas_s1.py

## Criterio de cierre

- El ratchet reporta 158 archivos, 0 altas, y el JSON expone la puerta por archivo (base 158).
- Un archivo nuevo que use cualquiera de las tres puertas falla con rc=1.
- Un archivo que sólo lea `pipeline.py` como texto no se detecta.
- Los 82 archivos previos del baseline siguen congelados (sin churn por la regla textual de `main.py`).

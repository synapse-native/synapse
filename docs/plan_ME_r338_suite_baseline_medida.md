# Plan ME r338 — Línea base medida completa

## Objetivo
Hacer que `verificar_suite.py --comparar` no pase en vacío cuando una suite no
tiene medición registrada, y que `--guardar-medido` actualice la composición.

## Requisitos

requisito: Manual 9 §6.2
texto: La suite completa debe ejecutarse y compararse en cada target.
implementacion: `comparar_medicion` falla si falta la entrada medida de una suite; `--guardar-medido` reescribe composición y medición.
oraculo: tests/auditoria/test_r338_suite_baseline_medida.py

requisito: Manual 1 §7.2
texto: Todo cambio debe pasar la suite completa de pruebas.
implementacion: La línea base medida queda completa para las diez suites con la corrida de CI `45928455897`.
oraculo: tests/auditoria/test_r338_suite_baseline_medida.py

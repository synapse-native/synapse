# Plan ME r291b — Ratchet de harness S2

## Objetivo
Impedir que la migración de S1 a S2 crezca: ningún test nuevo puede invocar
`main.py` directamente mientras H-PARIDAD-S1-S2 está en curso.

## Requisitos

requisito: Manual 9 §6.2
texto: El harness debe ejecutar el compilador nativo de producción.
implementacion: `auditoria/verificar_harness_s2.py` congela los 89 tests que aún usan S1 y falla ante cualquier archivo nuevo.
oraculo: tests/auditoria/test_r291b_harness_ratchet.py

requisito: Manual 1 §7.4
texto: La definición de terminado exige una única fuente viva.
implementacion: El job `suite-ratchet` de CI ejecuta el ratchet; migrar reduce la lista con `--baseline`.
oraculo: tests/auditoria/test_r291b_harness_ratchet.py

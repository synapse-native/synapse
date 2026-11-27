# Plan ME r291c — Contratos en línea en el parser nativo

## Objetivo
Cerrar la brecha S1↔S2 que impedía migrar tests a S2: el parser nativo no
reconocía contratos en una línea (`requiere: expr` / `garantiza: expr`) y los
emitía como sentencias del cuerpo, sin `assert_contrato`.

## Requisitos

requisito: Manual 2 §5.1
texto: Las cláusulas requiere/garantiza se evalúan como contratos de la función.
implementacion: `parsear_bloque_contrato` acepta la forma en línea, la registra en el nodo de contrato y no la deja caer al cuerpo.
oraculo: tests/opensyn/test_run_manager_comportamiento.py

requisito: Manual 9 §6.2
texto: El harness debe ejecutar el compilador nativo de producción.
implementacion: Los tests de opensyn migran de `main.py` a `compilador_canonico` (S2) y la línea base del ratchet baja a 88.
oraculo: tests/opensyn/test_sesiones_undo_comportamiento.py

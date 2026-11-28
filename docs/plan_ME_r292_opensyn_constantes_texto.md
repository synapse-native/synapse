# Plan ME r292 — Constantes de texto en el generador nativo y migración de 4 tests opensyn a S2

## Objetivo
Cerrar el lote de migración de tests opensyn (architect, explorer, grafo, router) al
compilador canónico S2, reparando la causa raíz que impedía compilar los drivers:
el generador nativo infería `int64_t` para variables inicializadas con una constante
de módulo de texto (`SYSTEM_PROMPT`, `NODO_*`), mientras S1 emitía `CadenaSegura`.

## Requisitos

requisito: Manual 2 §8.2
texto: El generador debe inferir el tipo de una variable a partir de su inicializador,
incluyendo identificadores que resuelven a constantes de módulo.
implementacion: En `gen_visitar_declaracion` y el hoisting de variables se consulta
`_G_native_consts`/`_G_native_consts_txt` para heredar `CadenaSegura` cuando el
identificador derecho es una constante de texto.
oraculo: tests/opensyn/test_router_chat_comportamiento.py

requisito: Manual 7 §2.4
texto: El router clasifica y enruta tareas con las heurísticas definidas por el manual.
implementacion: El driver de `test_router_chat_comportamiento.py` compila con S2 y
ejecuta la clasificación/enrutado esperado.
oraculo: tests/opensyn/test_router_chat_comportamiento.py

requisito: Manual 6 §1.1
texto: El detector architect mantiene su comportamiento esperado.
implementacion: El driver de architect compila con S2 y pasa sus aserciones E2E.
oraculo: tests/opensyn/test_architect_det_comportamiento.py

requisito: Manual 6 §1.1
texto: El detector explorer mantiene su comportamiento esperado.
implementacion: El driver de explorer compila con S2 y pasa sus aserciones E2E.
oraculo: tests/opensyn/test_explorer_det_comportamiento.py

requisito: Manual 6 §1.1
texto: El grafo de conocimiento mantiene su comportamiento esperado.
implementacion: El driver de grafo compila con S2 y pasa sus aserciones E2E.
oraculo: tests/opensyn/test_grafo_comportamiento.py

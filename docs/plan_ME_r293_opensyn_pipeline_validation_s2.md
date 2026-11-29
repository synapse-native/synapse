# Plan ME r293 — Migración de pipeline y validation_loop a S2

## Objetivo
Cerrar el siguiente lote de H-PARIDAD-S1-S2: los drivers E2E de
`opensyn/pipeline_multiagente.syn` y `opensyn/validation_loop.syn` compilan con el
compilador canónico S2. Las fallas destapadas se reparan en la causa raíz del
generador nativo, sin tocar las aserciones de los tests ni volver a S1.

## Requisitos

requisito: Manual 2 §8.2
texto: "Synapse utiliza un algoritmo de inferencia de tipos basado en **Hindley‑Milner** (algoritmo W)."
implementacion: `_syn_nativo_campo_tipo_de` resuelve el tipo Synapse crudo del campo de un objeto; cuando el objeto es `_resultado_` dentro de un contrato, hereda el tipo de retorno de la función (`_G_fn_ret_tipo_c`) porque ese identificador no está en la tabla de símbolos.
oraculo: tests/opensyn/test_pipeline_multiagente_comportamiento.py

requisito: Manual 2 §4.3
texto: "**Listas:** `Lista<T>` (dinámica, definida en la biblioteca estándar)." / "**Mapas:** `Mapa<K,V>` (diccionario, definido en la biblioteca estándar)."
implementacion: `longitud(objeto.campo)` recupera el span `Lista<T>`/`Mapa<K,V>` del campo y emite `_syn_lista_longitud`/`_syn_mapa_longitud`; antes caía en `.longitud` sobre el handle `void*` y GCC fallaba.
oraculo: tests/opensyn/test_pipeline_multiagente_comportamiento.py

requisito: Manual 2 §5.1
texto: "**`garantiza`:** Se evalúa inmediatamente antes de cada `retornar`. La variable `_resultado_` contiene el valor que se va a retornar."
implementacion: Las cláusulas `garantiza` que llaman `longitud(_resultado_.campo)` sobreviven a la compilación nativa y evalúan el campo real del valor retornado.
oraculo: tests/opensyn/test_pipeline_multiagente_comportamiento.py

requisito: Manual 6 §1.1
texto: "El backend (análisis semántico, generación de código, optimizaciones) es **compartido** y solo opera sobre `SemNodo[]`."
implementacion: Los drivers E2E de pipeline y validation_loop se compilan con `compilador_canonico` (S2). El wrapper `synapse` de `validation_loop` conserva `main.py --check --no-emit` porque S2 aún no detecta variables no declaradas; solo cambia la compilación del driver.
oraculo: auditoria/oraculos/oraculo_r293_validation_s2.py

requisito: Manual 9 §6.2
texto: "El pipeline de CI/CD ejecuta automáticamente:" / "La suite de tests completa en cada target."
implementacion: `verificar_harness_s2.py --baseline` baja el ratchet de tests que invocan S1; la suite migrada queda como evidencia de paridad S1→S2.
oraculo: tests/auditoria/test_r291b_harness_ratchet.py

criterio_cierre: `pytest tests/opensyn/test_pipeline_multiagente_comportamiento.py tests/opensyn/test_validation_loop_comportamiento.py -q` verde con S2; `python auditoria/verificar_harness_s2.py` sin altas; `contrastar --plan docs/plan_ME_r293_opensyn_pipeline_validation_s2.md` PASS; `alineacion.py --verificar --me r293_opensyn_pipeline_validation_s2` sellado; `verificar_alineacion.py` 0 brechas.

produccion_modificada: `nucleo/generator.syn` lleva `// cumple Manual 2 §4.3`, `§5.1` y `§8.2` en las ramas nuevas. Los tests migrados conservan sus aserciones y solo cambian de compilador.

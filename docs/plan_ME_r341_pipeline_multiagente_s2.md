# Plan ME r341 — Wrapper de pipeline multiagente sobre S2

## Objetivo
Cerrar el siguiente lote de H-PARIDAD-S1-S2: el wrapper `synapse` de
`tests/opensyn/test_pipeline_multiagente_comportamiento.py` deja de invocar
`python main.py <archivo> --check --no-emit` y llama al compilador canónico S2
con el mismo verbo. Las aserciones de comportamiento no cambian.

## Requisitos

requisito: Manual 6 §1.1
texto: "El backend (análisis semántico, generación de código, optimizaciones) es **compartido** y solo opera sobre `SemNodo[]`."
implementacion: El wrapper del test ejecuta `synapse check --no-emit <archivo>` del binario canónico S2, que es el backend compartido de producción, en lugar de `main.py` (S1).
oraculo: tests/opensyn/test_pipeline_multiagente_comportamiento.py

requisito: Manual 7 §4.2
texto: "El LSP toma el código generado y ejecuta el compilador de Synapse/Syquex en modo `--check` (solo validación, sin generar binario). Esto se hace mediante el CLI `synapse check --no-emit <archivo>`."
implementacion: El wrapper conserva el contrato del CLI (`synapse check --no-emit <archivo>`) pero apunta al binario S2; el driver se sigue compilando con `compilador_canonico` y el pipeline valida cada respuesta del LLM falso.
oraculo: tests/opensyn/test_pipeline_multiagente_comportamiento.py

requisito: Manual 9 §6.2
texto: "La suite de tests completa en cada target."
implementacion: Los 2 tests E2E ejecutan el pipeline completo (LLM falso + compilador real S2) y conservan sus 3 inferencias, código final y caso de respuesta vacía.
oraculo: tests/opensyn/test_pipeline_multiagente_comportamiento.py

criterio_cierre: `pytest tests/opensyn/test_pipeline_multiagente_comportamiento.py -q` verde; `verificar_harness_s2.py` sin altas; `contrastar --plan docs/plan_ME_r341_pipeline_multiagente_s2.md` PASS; `verificar_alineacion.py` 0 brechas.

produccion_modificada: ninguna. Solo se modifica un test existente con aprobación explícita registrada en `docs/gobernancia/aprobaciones_tests.json`.

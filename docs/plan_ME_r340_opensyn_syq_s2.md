# Plan ME r340 — Transpilación y hardware de OpenSyn sobre S2

## Objetivo
Cerrar el siguiente lote de H-PARIDAD-S1-S2: `tests/opensyn/test_os_syn_hw.py`
deja de compilar con `pipeline.py` (S1) y `tests/opensyn/test_transpile.py`
deja de validar el `.syq` generado con `compilar_texto` (parser S1). Ambos usan
el compilador canónico S2; las aserciones de comportamiento no cambian.

## Requisitos

requisito: Manual 9 §6.2
texto: "La suite de tests completa en cada target."
implementacion: Los tres casos de `test_os_syn_hw.py` invocan `compilador_canonico` (S2): `check` valida `std/os.syn` y el fixture se compila a ejecutable con `--output`, igual que el instalador. Se elimina la invocación a `pipeline.py`.
oraculo: tests/opensyn/test_os_syn_hw.py

requisito: Manual 9 §5.7
texto: "El módulo `std/os.syn` proporciona funciones de detección de hardware y sistema utilitarias, utilizadas por el instalador de OpenSyn (ver §5.1)."
implementacion: La validación de `std/os.syn` y la ejecución de `test_os_hw.syq` (RAM/CPU/Arch) pasan por S2, que es el compilador de producción del instalador; el comportamiento observable del fixture no cambia.
oraculo: tests/opensyn/test_os_syn_hw.py

requisito: Manual 6 §1.1
texto: "El backend (análisis semántico, generación de código, optimizaciones) es **compartido** y solo opera sobre `SemNodo[]`."
implementacion: `test_transpile.py` escribe el Syquex generado por el transpiler y lo valida con `synapse check` (S2), en lugar de `compilar_texto` (parser S1). El mapeo de tipos y el texto generado se siguen verificando igual.
oraculo: tests/opensyn/test_transpile.py

criterio_cierre: `pytest tests/opensyn/test_os_syn_hw.py tests/opensyn/test_transpile.py -q` verde con S2; `python auditoria/verificar_harness_s2.py` sin altas; `contrastar --plan docs/plan_ME_r340_opensyn_syq_s2.md` PASS; `alineacion.py --verificar --me r340_opensyn_syq_s2` sellado; `verificar_alineacion.py` 0 brechas.

produccion_modificada: ninguna. Solo se modifican dos tests existentes (fixture de compilación) con aprobación explícita del Arquitecto registrada en `docs/gobernancia/aprobaciones_tests.json`.

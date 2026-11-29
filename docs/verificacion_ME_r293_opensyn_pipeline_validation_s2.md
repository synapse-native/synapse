# Verificación ME r293 — pipeline y validation_loop con S2

**Fecha:** 2026-11-28
**Plan:** `docs/plan_ME_r293_opensyn_pipeline_validation_s2.md`

## 1. Manual 2 §8.2 CUMPLE — inferencia del tipo de campo

- Cita: "Synapse utiliza un algoritmo de inferencia de tipos basado en
  **Hindley‑Milner** (algoritmo W)."
- `nucleo/generator.syn:1083` infiere el span del campo con
  `_syn_nativo_campo_tipo_de` para `longitud(objeto.campo)`.
- `_syn_nativo_campo_tipo_de` resuelve `_resultado_.campo` con
  `_G_fn_ret_tipo_c` cuando el identificador no está en la tabla de símbolos.
- Oráculo: `tests/opensyn/test_pipeline_multiagente_comportamiento.py`
  (2 passed con `compilador_canonico`).

## 2. Manual 2 §4.3 CUMPLE — Lista<T> y Mapa<K,V>

- Cita: "**Listas:** `Lista<T>` (dinámica, definida en la biblioteca estándar)."
  y "**Mapas:** `Mapa<K,V>` (diccionario, definido en la biblioteca estándar)."
- `longitud(objeto.campo)` recupera el span `Lista<T>`/`Mapa<K,V>` y emite
  `_syn_lista_longitud`/`_syn_mapa_longitud`; antes GCC fallaba con
  `request for member 'longitud' in something not a structure or union`.
- Evidencia: `nucleo/generator.syn:1078`.

## 3. Manual 2 §5.1 CUMPLE — `garantiza` y `_resultado_`

- Cita: "**`garantiza`:** Se evalúa inmediatamente antes de cada `retornar`.
  La variable `_resultado_` contiene el valor que se va a retornar."
- Las cláusulas `garantiza` con `longitud(_resultado_.campo)` compilan y
  evalúan el campo real del valor retornado.
- Evidencia: `nucleo/generator.syn:6360`.

## 4. Manual 6 §1.1 CUMPLE — backend compartido

- Cita: "El backend (análisis semántico, generación de código, optimizaciones)
  es **compartido** y solo opera sobre `SemNodo[]`."
- Los drivers E2E de `pipeline_multiagente.syn` y `validation_loop.syn` se
  compilan con `compilador_canonico` (S2).
- Excepción declarada: el wrapper `synapse` de `validation_loop` conserva
  `main.py --check --no-emit` porque S2 aún no detecta variables no
  declaradas; solo cambia la compilación del driver, no las aserciones.
- Oráculo: `auditoria/oraculos/oraculo_r293_validation_s2.py` (caso
  representativo de compilación + corrección con S2).

## 5. Manual 9 §6.2 CUMPLE — ratchet de CI

- Cita: "El pipeline de CI/CD ejecuta automáticamente:" / "La suite de tests
  completa en cada target."
- `verificar_harness_s2.py --baseline` bajó el ratchet de 84 a 83 tests con
  S1 directo; no hubo altas.
- Oráculo: `tests/auditoria/test_r291b_harness_ratchet.py`.

## Evidencia de ejecución

- `tests/opensyn/test_pipeline_multiagente_comportamiento.py` → **2 passed**
  (469.92 s).
- `tests/opensyn/test_validation_loop_comportamiento.py` → **6 passed**
  (1321.40 s).
- Compilación manual de `D:/tmp/probe_pipeline.syn` con
  `dist/bin/synapse.exe` → rc=0, 0 errores GCC.
- `alineacion.py --verificar --me r293_opensyn_pipeline_validation_s2` →
  `[OK]`, evidencia `auditoria/evidencia/80d82ac5a7c8fc72.json`.

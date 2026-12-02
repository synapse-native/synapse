# Verificación ME r357 — Paridad FFI de colecciones en S2

**Fecha:** 2026-12-02
**Alcance:** `nucleo/generador/orquestador.syn`, `nucleo/generador/expr_eval.syn`,
`nucleo/generator.syn` (regenerado)
**Cierra:** H-R354-1

## Cumplimiento

- Manual 6 §3.1 — "Tanto Synapse como Syquex permiten declarar funciones de C con la palabra clave `externo`.": **CUMPLE**. S2 emite un solo prototipo por FFI de colección, con la firma C canónica del preludio, y castea el sitio de llamada (`(void*)(intptr_t)(handle)`, `(clave).datos`, `(intptr_t)` en retornos que el .syn declara `entero`). Evidencia: `nucleo/generador/expr_eval.syn:21`, `nucleo/generador/orquestador.syn:666`.
- Manual 2 §5.1 — "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas.": **CUMPLE**. Las dos funciones nuevas llevan `requiere`/`garantiza` booleanos. Evidencia: `nucleo/generador/expr_eval.syn:26`, `nucleo/generador/orquestador.syn:672`.
- Manual 2 §8.2 — "Synapse utiliza un algoritmo de inferencia de tipos basado en **Hindley‑Milner** (algoritmo W).": **CUMPLE**. `nucleo/generator.syn` es la concatenación exacta de los submódulos (`_rebuild_generator.py`), sin edición a mano del combinado. Evidencia: `nucleo/generator.syn:10`.

Oráculo: `auditoria/oraculos/oraculo_r357_paridad_ffi_mapa.py`.

## Causa raíz

El emisor nativo de `DeclaracionExterna` reemitía los prototipos con los tipos
.syn (`extern int64_t _syn_mapa_claves(int64_t)`), mientras el preludio ya los
declaraba con la firma C (`extern void* _syn_mapa_claves(void* m)`): 16
`conflicting types` y gcc rc=5. S1 lo evitaba saltando el prototipo cuando el
nombre está en `_C_FUNCTIONS_NEED_DATOS` y casteando el sitio de llamada. Faltaba
además `_syn_lista_limpiar`/`_syn_mapa_limpiar` en el preludio nativo.

## Mediciones

| Chequeo | Resultado |
|---|---|
| Build con bootstrap | `S2==S3 sha f39cf988fb65` (2.151.689 B) |
| Binarios distribuidos (`synapse.exe`, `dist/bin/synapse.exe`) | refrescados desde la etapa 2 |
| `oraculo_r357_paridad_ffi_mapa.py` | PASS (compila + ejecuta el driver; un prototipo por símbolo; casts presentes) |
| `pytest tests/unit/test_puente_ffi_lista_mapa.py` | 12 passed (2,47 s) |
| `pytest tests/unit/test_puente_ffi_lista_mapa.py tests/auditoria/test_r343_ratchet_puertas_s1.py` | 21 passed (13,15 s) |
| `verificar_harness_s2.py --baseline` | 147 (`main.py=74`, `pipeline.py=42`, `compilar_texto=44`) |
| `test_r343_ratchet_puertas_s1.py` | expectativa 147 |

## Nota de alcance

El driver del test se amplió a `mapa_claves`/`mapa_valores` —los símbolos que
producían el conflicto— y verifica en ejecución `total == 1`, `v == 99`,
`c == 1`, `nk == 1`, además del criterio previo de compilación (rc=0).

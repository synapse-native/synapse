# Plan ME r344 — Lote S1→S2: bajar baseline del ratchet

## Objetivo

Migrar un lote pequeño y verificable de tests del harness S1 al compilador
canónico S2, reduciendo la deuda congelada del ratchet H-PARIDAD-S1-S2. El lote
se elige entre tests que S2 compila correctamente sin modificar aserciones de
comportamiento: compilaciones `.syn` simples y checks nativos.

Baseline antes: 158. Baseline después: 152 (6 archivos migrados).

## Lote (6 archivos)

| Archivo | Puerta S1 | Migración |
|---|---|---|
| `tests/auditoria/test_r331_lsp_compila.py` | `main.py` | `main.py --check --no-emit` → `synapse.exe check` |
| `tests/integration/test_cluster_nodes.py` | `pipeline.py` | `ejecutar_compilador` → subprocess S2 |
| `tests/integration/test_cluster_raft.py` | `pipeline.py` | `ejecutar_compilador` → subprocess S2 (tests binario Raft intactos) |
| `tests/integration/test_opensyn_doctor.py` | `main.py` (textual) | elimina mención textual S1; lógica intacta |
| `tests/opensyn/test_installer.py` | `main.py` (textual) | elimina mención textual S1; ya usa `compilador_canonico` |
| `tests/syquex/test_sandbox_cover_r196.py` | `pipeline.py` | `ejecutar_compilador` → subprocess S2 |

Fuera de alcance en este ME: tests que S2 no compila hoy por paridad pendiente
(`std.debug`/TraceEvent, structs `crear()` en Syquex, `variable` global S2,
.frontend .syq rechazado por S2, APIs internas S1 `compilar_desde_texto`/parser
S1, flags S1 sbom/sign/release), y actualización de tests que verifican
semántica interna de S1 (`test_aislamiento_gcc.py`, `test_release_flags.py`,
etc.). Esos quedan en baseline.

## Requisitos

requisito: Manual 1 §3.1
texto: "El compilador unificado procesa código fuente de Synapse (.syn), Syquex (.syq) e incluso prompts en lenguaje natural (via OpenSyn) a través de un pipeline compartido:"
implementacion: Los 6 tests migrados dejan de invocar las puertas S1 (`main.py`, `pipeline.py`) y usan el binario canónico S2 (`dist/bin/synapse.exe` / `synapse.exe`) o `compilador_canonico`; `auditoria/harness_s1_baseline.txt` se regenera en 152.
oraculo: auditoria/oraculos/oraculo_r344_lote_siguiente_s2.py

requisito: Manual 9 §6.2
texto: "La suite de tests completa en cada target."
implementacion: El ratchet `auditoria/verificar_harness_s2.py` sigue en 0 altas con baseline 152; el oráculo ejecuta los tests migrados y el gate; `tests/auditoria/test_r343_ratchet_puertas_s1.py` actualiza la expectativa del repositorio congelado al nuevo baseline.
oraculo: auditoria/oraculos/oraculo_r344_lote_siguiente_s2.py

## Ajustes de soporte (aprobados por el Arquitecto)

- **Timeouts de compilación** de los tests migrados, medidos sobre el cuello de
  botella real (gcc unity build con `vendor/sqlite3/sqlite3.c`, 257.673 líneas):
  `test_installer.py` 120→300 s; `test_cluster_nodes.py` y `test_cluster_raft.py`
  240→600 s. Ninguna aserción se modifica; el aumento solo absorbe la
  compilación nativa.
- **Caché de objetos del runtime** (`~/.synapse/cache/runtime_obj/`, Manual 9
  §1): S2 resuelve gcc como `<dir exe>/../../toolchain_gcc12/...` sin normalizar,
  por lo que el `strcmp` contra el sidecar canónico fallaba y cada compilación
  recompilaba sqlite3 + runtime (~170 s). El oráculo exporta `SYNAPSE_GCC_PATH`
  con la ruta canónica (el mismo binario que S2 ya usaría) y calienta los
  objetos ausentes; los `.o` se validan por SHA-256 del fuente en el sidecar.
  Medición: `test_cluster_nodes.py` 1337 s → 12 s; oráculo completo 60 s.

## Riesgos

- Modificar tests existentes requiere aprobación explícita del Arquitecto en
  `docs/gobernancia/aprobaciones_tests.json` (gate `verificar_agentes.py`).
- Compilaciones S2 son más lentas que `ejecutar_compilador` in-process; con el
  caché de objetos caliente el lote completo queda por debajo del plazo de
  `contrastar.py` (900 s por oráculo); con caché frío el oráculo lo calienta
  primero (una pasada de gcc) y sigue cabiendo.
- `test_sandbox_cover_r196.py` es cubierto por `test_oraculos_r196_contrato_cobertura.py`;
  se verifica que el oráculo R196 siga verde.

## Criterio de cierre

- Los 6 tests migrados pasan con S2.
- `python auditoria/verificar_harness_s2.py` reporta baseline 152, 0 altas.
- `python auditoria/contrastar.py --plan docs/plan_ME_r344_lote_siguiente_s2.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.
- Aprobación del Arquitecto registrada para los tests modificados.

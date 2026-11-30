# Verificación — ME r344_lote_siguiente_s2

CUMPLE.

## Cambio

Migración de 6 archivos de test del harness S1 (`main.py`, `pipeline.py`,
`ejecutar_compilador`) al compilador canónico S2, con reducción del baseline
congelado del ratchet de 158 a 152 (H-PARIDAD-S1-S2).

| Archivo | Puerta S1 | Migración |
|---|---|---|
| `tests/auditoria/test_r331_lsp_compila.py` | `main.py` | `synapse.exe check` |
| `tests/integration/test_cluster_nodes.py` | `pipeline.py` | subprocess S2 |
| `tests/integration/test_cluster_raft.py` | `pipeline.py` | subprocess S2 |
| `tests/integration/test_opensyn_doctor.py` | `main.py` (textual) | sin mención S1 |
| `tests/opensyn/test_installer.py` | `main.py` (textual) | sin mención S1 |
| `tests/syquex/test_sandbox_cover_r196.py` | `pipeline.py` | subprocess S2 |

Aprobación explícita del Arquitecto registrada en
`docs/gobernancia/aprobaciones_tests.json` (5.ª entrada, `me:
r344_lote_siguiente_s2`).

## Ajustes de soporte

- Timeouts de compilación medidos sobre el cuello de botella real (gcc unity
  build con `vendor/sqlite3/sqlite3.c`): `test_installer.py` 120→300 s;
  `test_cluster_nodes.py` y `test_cluster_raft.py` 240→600 s. Aserciones
  intactas.
- El oráculo exporta `SYNAPSE_GCC_PATH` con la ruta canónica del toolchain y
  calienta los objetos ausentes de `~/.synapse/cache/runtime_obj/`. S2 resolvía
  gcc como `<dir exe>/../../toolchain_gcc12/...` (sin normalizar), el `strcmp`
  con el sidecar canónico fallaba y cada compilación recompilaba sqlite3 +
  runtime (~170 s) en lugar de enlazar objetos (~2 s).

## Verificación

| requisito | verificación | resultado |
|---|---|---|
| Manual 1 §3.1 — CUMPLE — pipeline compartido, lote sobre S2 | `python auditoria/oraculos/oraculo_r344_lote_siguiente_s2.py` | PASS — 22 tests verdes, 60 s |
| Manual 9 §6.2 — CUMPLE — suite en cada target, ratchet sin altas | `python auditoria/verificar_harness_s2.py` | OK 152/152, 0 altas |
| MTS — cita textual ↔ código ↔ oráculo | `python auditoria/contrastar.py --plan docs/plan_ME_r344_lote_siguiente_s2.md` | PASS |
| Gate de alineación | `python auditoria/verificar_alineacion.py` | 0 brechas |
| Gate de alineación dirigida | `python auditoria/alineacion.py --verificar --me r344_lote_siguiente_s2` | OK (sin archivos de producción) |

Desglose de los 22 tests del oráculo: `test_r331_lsp_compila.py` 2,
`test_cluster_nodes.py` 6, `test_cluster_raft.py` 7,
`test_opensyn_doctor.py` 4, `test_installer.py` 1,
`test_sandbox_cover_r196.py` 2.

Evidencia: `auditoria/evidencia/r344_oraculo.log` (antes de la optimización) y
`auditoria/evidencia/r344_contrastar.log` (gate MTS).

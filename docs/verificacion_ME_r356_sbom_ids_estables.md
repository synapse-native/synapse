# Verificación ME r356 — SBOM: SPDXID estable por ruta

**Fecha:** 2026-12-01
**Alcance:** `nucleo/sbom.py`, `synapse.spdx.json`, `synapse.spdx.json.sha256`
**Origen:** auditoría de los últimos 3 días (2026-11-29 → 2026-12-01), hallazgo A-2.

## Cumplimiento

- Manual 9 §6.1 — "SBOM y SLSA: generados y firmados correctamente.": **CUMPLE**. El
  inventario SPDX 2.3 sigue completo, determinista y con relaciones
  `SPDXRef-ROOT CONTAINS`; sólo cambia la forma del identificador por archivo.
  Evidencia: `nucleo/sbom.py:190`.
  Oráculo: `auditoria/oraculos/oraculo_r356_sbom_ids_estables.py`.

## Mediciones

| Chequeo | Resultado |
|---|---|
| SPDXID únicos | 2613/2613 |
| Estabilidad ante un alta en medio del inventario | 2613/2613 ids conservados (antes: renumeraba 2602/2607) |
| Determinismo (2 generaciones) | idénticas salvo `creationInfo.created` |
| Coherencia packages ↔ files ↔ relationships | 2613/2613 |
| Deriva del SBOM versionado (`--check`) | OK |
| Tests de SBOM/SLSA (`test_r304_sbom_determinista`, `test_sbom_slsa_release`, `test_slsa_sbom_10`, `test_slsa_sbom_security`, `test_slsa_sbom`) | 93 passed, 2 skipped (145 s) |
| `contrastar.py --plan` | PASS |
| `alineacion.py --verificar` | OK (cita textual verificada, 1 oráculo ejecutado, evidencia `4872ef780cba8cd8`) |
| `verificar_alineacion.py` | 0 brechas |

## Efecto sobre el diff

Antes: un alta de archivo reescribía el SBOM completo (~10k líneas por commit).
Después: la regeneración de este ME mueve el documento una única vez por el
cambio de esquema (`synapse-sbom-2.0` → `2.1`); los cambios posteriores sólo
tocan las entradas de los archivos que cambian.

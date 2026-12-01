# Plan ME r356 — SBOM: SPDXID estable por ruta (auditoría de 3 días, hallazgo A-2)

## Objetivo

Que un alta o baja de archivos no renumere el inventario SPDX. Hoy los ids son
`SPDXRef-FILE-<índice>`: en `r355b` un cambio de 25 líneas de código produjo
10.342 líneas de diff en `synapse.spdx.json`, porque agregar un archivo
renumeró 2602 de 2607 entradas. Eso hace irrevisables los commits, multiplica
los conflictos de merge y mete ruido en cualquier gate que diffee el SBOM.

## Causa raíz y cambio

- `nucleo/sbom.py`: nuevo `_ids_archivos(archivos)` que deriva el id del
  `fileName` (`SPDXRef-FILE-<12 hex>` del SHA-256, con resolución determinista
  de colisiones por extensión del prefijo). `_generar_packages` y
  `_generar_relationships` reciben el mapa (parámetro opcional, sin romper
  firmas) y `generar_sbom` lo calcula una sola vez tras ordenar el inventario.
  El prefijo `SPDXRef-FILE-` se conserva porque los tests de SLSA lo consumen.
- `synapse.spdx.json` y su `.sha256`: regeneración única con el esquema nuevo.
- `creationInfo.creators` pasa de `synapse-sbom-2.0` a `synapse-sbom-2.1`
  porque el esquema de identificadores cambia para los consumidores.

## Requisitos

requisito: Manual 9 §6.1
texto: "**SBOM y SLSA**: generados y firmados correctamente."
implementacion: el inventario SPDX 2.3 se sigue generando completo y
determinista (mismos archivos, mismos checksums, mismas relaciones
`SPDXRef-ROOT CONTAINS`), pero cada `SPDXID` pasa a depender de la ruta y no de
la posición, de modo que el SBOM versionado sólo cambia en las entradas de los
archivos que cambian y el gate `--check` de deriva sigue siendo exacto.
oraculo: auditoria/oraculos/oraculo_r356_sbom_ids_estables.py

## Riesgos

- Cambia el valor de los `SPDXID`: cualquier consumidor externo que los
  persista se ve afectado. Se mitiga versionando la herramienta (2.1) y
  conservando el prefijo y la estructura del documento.
- El diff de la regeneración única es grande (~15,7k líneas); es la última vez
  que el SBOM completo se mueve por un cambio de esquema.
- No se tocan tests: la aserción existente (`startswith("SPDXRef-FILE-")`) se
  mantiene válida, así que no hace falta aprobación del Arquitecto.

## Criterio de cierre

- `python auditoria/oraculos/oraculo_r356_sbom_ids_estables.py` PASS
  (unicidad, estabilidad ante altas, determinismo, relaciones y deriva).
- `python nucleo/sbom.py --versionados --check` OK.
- Tests de SBOM/SLSA: 93 passed, 2 skipped.
- `python auditoria/contrastar.py --plan docs/plan_ME_r356_sbom_ids_estables.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.

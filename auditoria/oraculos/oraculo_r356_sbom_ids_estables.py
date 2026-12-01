#!/usr/bin/env python3
# ============================================================================
# oraculo_r356_sbom_ids_estables.py — Oráculo MTS del ME r356.
# Manual 9 §6.1: "SBOM y SLSA: generados y firmados correctamente." El
# inventario debe ser completo y determinista, y sus SPDXID no pueden depender
# de la posición en la lista: con ids posicionales un alta renumeraba 2602 de
# 2607 entradas y un cambio de 25 líneas producía ~10k líneas de diff.
# ============================================================================
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(RAIZ))

from nucleo.sbom import (  # noqa: E402  (import tras fijar sys.path)
    _escanear_archivos,
    _ids_archivos,
    comparar_sbom,
    generar_sbom,
)

RE_ID = re.compile(r"^SPDXRef-FILE-[0-9a-f]{12,}$")


def _fallar(mensaje: str) -> None:
    print(f"FAIL: {mensaje}")
    sys.exit(1)


def main() -> int:
    archivos = _escanear_archivos(str(RAIZ), solo_versionados=True)
    archivos.sort(key=lambda f: f["fileName"])
    if not archivos:
        _fallar("el inventario versionado quedó vacío")
    ids = _ids_archivos(archivos)

    # 1) Forma y unicidad
    fuera_de_forma = [v for v in ids.values() if not RE_ID.match(v)]
    if fuera_de_forma:
        _fallar(f"SPDXID fuera de formato: {fuera_de_forma[:3]}")
    if len(set(ids.values())) != len(ids):
        _fallar("hay SPDXID duplicados: el documento SPDX exige ids únicos")

    # 2) Estabilidad: un alta no puede renumerar las entradas existentes
    falso = {"fileName": "aaa_probe_del_medio.py", "type": "SOURCE",
             "size": 1, "SHA256": "0" * 64}
    medio = len(archivos) // 2
    ids_altas = _ids_archivos(archivos[:medio] + [falso] + archivos[medio:])
    movidos = [n for n, i in ids.items() if ids_altas.get(n) != i]
    if movidos:
        _fallar(f"un alta renumeró {len(movidos)} entradas "
                f"(p.ej. {movidos[0]}: {ids[movidos[0]]} -> {ids_altas[movidos[0]]})")

    # 3) Determinismo: dos generaciones idénticas salvo la marca de tiempo
    uno = json.loads(generar_sbom(str(RAIZ), solo_versionados=True))
    dos = json.loads(generar_sbom(str(RAIZ), solo_versionados=True))
    uno.get("creationInfo", {}).pop("created", None)
    dos.get("creationInfo", {}).pop("created", None)
    if uno != dos:
        _fallar("dos generaciones seguidas del SBOM difieren más allá de 'created'")

    # 4) Coherencia: paquetes, files y relaciones apuntan a los mismos ids
    ids_doc = {p["SPDXID"] for p in uno["packages"] if p["SPDXID"].startswith(
        "SPDXRef-FILE-")}
    ids_files = {f["SPDXID"] for f in uno["files"]}
    if ids_doc != ids_files:
        _fallar(f"packages y files no coinciden: {len(ids_doc)} vs {len(ids_files)}")
    relaciones = [r for r in uno["relationships"]
                  if r["relatedSpdxElement"].startswith("SPDXRef-FILE-")]
    if len(relaciones) != len(uno["files"]):
        _fallar(f"relaciones {len(relaciones)} != archivos {len(uno['files'])}")
    if any(r["relatedSpdxElement"] not in ids_doc for r in relaciones):
        _fallar("alguna relación CONTAINS apunta a un SPDXID inexistente")

    # 5) Deriva: el SBOM versionado debe coincidir con el inventario actual
    diferencias = comparar_sbom(str(RAIZ / "synapse.spdx.json"), str(RAIZ),
                                solo_versionados=True)
    if diferencias:
        _fallar("SBOM versionado desincronizado: " + "; ".join(diferencias[:5]))

    print(f"PASS: {len(ids)} SPDXID estables por ruta, unicos, deterministas y "
          f"sin deriva en synapse.spdx.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())

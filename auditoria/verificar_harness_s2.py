#!/usr/bin/env python3
# cumple Manual 9 §6.2 — el harness de tests debe ejecutar el compilador nativo
# (S2); S1 queda congelado y sólo se usa para comparación explícita.
"""Ratchet de H-PARIDAD-S1-S2: impide nuevos tests que invoquen `main.py`.

La migración de los tests que hoy usan S1 es progresiva. Este gate no obliga a
migrarlos todos de golpe, pero sí prohíbe sumar archivos nuevos que invoquen
`main.py` directamente. La lista congelada vive en
`auditoria/harness_s1_baseline.txt`.

Modos:
    python auditoria/verificar_harness_s2.py             # verifica el ratchet
    python auditoria/verificar_harness_s2.py --baseline  # re-escribe la lista
    python auditoria/verificar_harness_s2.py --json RUTA # deja evidencia
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASELINE = RAIZ / "auditoria" / "harness_s1_baseline.txt"
PATRON = re.compile(r"main\.py")
EXENTOS = {"tests/conftest.py"}


def _archivos_python() -> list[str]:
    try:
        salida = subprocess.run(
            ["git", "ls-files", "tests/*.py", "tests/**/*.py"],
            cwd=str(RAIZ), capture_output=True, text=True, timeout=30,
            encoding="utf-8", errors="replace",
        )
        if salida.returncode != 0:
            raise OSError(salida.stderr)
        rutas = [l.strip() for l in salida.stdout.splitlines() if l.strip()]
    except (OSError, subprocess.SubprocessError):
        rutas = [str(p.relative_to(RAIZ)).replace("\\", "/")
                 for p in (RAIZ / "tests").rglob("*.py")]
    return sorted(r for r in rutas if r.endswith(".py"))


def detectar(raiz: Path | None = None) -> list[str]:
    """Devuelve las rutas de tests que mencionan `main.py`."""
    raiz = raiz or RAIZ
    encontrados: list[str] = []
    for relativo in _archivos_python():
        if relativo in EXENTOS:
            continue
        ruta = raiz / relativo
        try:
            texto = ruta.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if PATRON.search(texto):
            encontrados.append(relativo)
    return encontrados


# cumple Manual 9 §6.2: la ruta se resuelve al invocar, no al importar, para que
# los tests puedan aislar el baseline y no pisar el del repositorio.
def leer_baseline(ruta: Path | None = None) -> set[str]:
    ruta = ruta or BASELINE
    if not ruta.is_file():
        return set()
    return {
        linea.strip()
        for linea in ruta.read_text(encoding="utf-8").splitlines()
        if linea.strip() and not linea.lstrip().startswith("#")
    }


def escribir_baseline(archivos: list[str], ruta: Path | None = None) -> None:
    ruta = ruta or BASELINE
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(sorted(archivos)) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ratchet de harness S2")
    parser.add_argument("--baseline", action="store_true",
                        help="re-escribe la lista congelada")
    parser.add_argument("--json", default=None, help="escribe evidencia JSON")
    args = parser.parse_args(argv)

    actual = detectar()
    if args.baseline:
        escribir_baseline(actual)
        print(f"[baseline] {len(actual)} test(s) con S1 directo en {BASELINE}")
        return 0

    base = leer_baseline()
    nuevos = sorted(set(actual) - base)
    migrados = sorted(base - set(actual))
    detalle = {
        "total": len(actual),
        "baseline": len(base),
        "nuevos": nuevos,
        "migrados": migrados,
        "resultado": "FAIL" if nuevos else "PASS",
    }
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(
            json.dumps(detalle, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")

    if nuevos:
        for ruta in nuevos:
            print(f"[BRECHA] test nuevo invoca S1 directamente: {ruta}")
        print(f"FAIL: harness S2 — {len(nuevos)} archivo(s) nuevo(s) con main.py")
        return 1

    print(f"OK: harness S2 — {len(actual)} test(s) con S1 directo "
          f"(línea base {len(base)}, sin altas)")
    if migrados:
        print(f"[i] {len(migrados)} archivo(s) migrado(s); actualizá con --baseline")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

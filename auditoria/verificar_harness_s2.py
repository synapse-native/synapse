#!/usr/bin/env python3
# cumple Manual 9 §6.2 — el harness de tests debe ejecutar el compilador nativo
# (S2); S1 queda congelado y sólo se usa para comparación explícita.
# cumple Manual 1 §3.1 — todo test debe pasar por el pipeline compartido, no por
# una entrada lateral al mismo.
"""Ratchet de H-PARIDAD-S1-S2: impide nuevos tests que invoquen S1.

La migración de los tests que hoy usan S1 es progresiva. Este gate no obliga a
migrarlos todos de golpe, pero sí prohíbe sumar archivos nuevos que usen las
puertas de S1. La lista congelada vive en `auditoria/harness_s1_baseline.txt`.

Puertas detectadas:

- ``main.py``: invocación textual del entry point S1 (regla histórica, sin
  cambios, para no generar churn en el baseline de 82 archivos).
- ``pipeline.py``: import del módulo ``pipeline`` combinado con una entrada S1
  (``ejecutar_compilador``, ``compilar_desde_texto``, ``compilar_desde_syq``), o
  invocación del script por línea de comandos (``sys.executable``/subprocess en
  la misma línea). Leer el fuente de ``pipeline.py`` para inspeccionar flags no
  cuenta como deuda: no ejecuta S1.
- ``compilar_texto``: helper S1 de ``tests/conftest.py``, única exención.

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
PUERTAS = ("main.py", "pipeline.py", "compilar_texto")
PATRON = re.compile(r"main\.py")
_MODULO_PIPELINE = re.compile(
    r"(?m)^\s*(?:import\s+pipeline\b|from\s+pipeline\s+import\b)")
_ENTRADA_S1 = re.compile(
    r"\b(?:ejecutar_compilador|compilar_desde_texto|compilar_desde_syq)\b")
_CLI_PIPELINE = re.compile(r"\bpipeline\.py\b")
_EJECUTOR = re.compile(
    r"(?:sys\.executable|subprocess|Popen|check_output|check_call|"
    r"os\.system|\bpython\b)")
_COMPILAR_TEXTO = re.compile(r"\bcompilar_texto\b")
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


# cumple Manual 1 §3.1: una puerta es "usar el pipeline compartido con una
# entrada concreta"; una mención textual sin ejecución no lo es.
def puertas_de(texto: str) -> list[str]:
    """Devuelve las puertas S1 que usa un archivo, en orden canónico."""
    usadas: list[str] = []
    if PATRON.search(texto):
        usadas.append("main.py")
    if _COMPILAR_TEXTO.search(texto):
        usadas.append("compilar_texto")
    if _MODULO_PIPELINE.search(texto) and _ENTRADA_S1.search(texto):
        usadas.append("pipeline.py")
    else:
        for linea in texto.splitlines():
            if _CLI_PIPELINE.search(linea) and _EJECUTOR.search(linea):
                usadas.append("pipeline.py")
                break
    return usadas


def detectar_puertas(raiz: Path | None = None) -> dict[str, list[str]]:
    """Mapea cada test que usa S1 a las puertas concretas que usa."""
    raiz = raiz or RAIZ
    encontrados: dict[str, list[str]] = {}
    for relativo in _archivos_python():
        if relativo in EXENTOS:
            continue
        ruta = raiz / relativo
        try:
            texto = ruta.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        usadas = puertas_de(texto)
        if usadas:
            encontrados[relativo] = usadas
    return encontrados


def detectar(raiz: Path | None = None) -> list[str]:
    """Devuelve las rutas de tests que usan alguna puerta S1."""
    return sorted(detectar_puertas(raiz))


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

    puertas = detectar_puertas()
    actual = sorted(puertas)
    conteo = {p: sum(p in v for v in puertas.values()) for p in PUERTAS}
    if args.baseline:
        escribir_baseline(actual)
        print(f"[baseline] {len(actual)} test(s) con S1 directo en {BASELINE}")
        print("[baseline] puertas: " +
              ", ".join(f"{p}={n}" for p, n in conteo.items()))
        return 0

    base = leer_baseline()
    nuevos = sorted(set(actual) - base)
    migrados = sorted(base - set(actual))
    detalle = {
        "total": len(actual),
        "baseline": len(base),
        "puertas": {p: n for p, n in conteo.items()},
        "detalle": puertas,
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
            print(f"[BRECHA] test nuevo invoca S1 directamente: {ruta} "
                  f"({', '.join(puertas[ruta])})")
        print(f"FAIL: harness S2 — {len(nuevos)} archivo(s) nuevo(s) con S1 "
              f"(main.py/pipeline.py/compilar_texto)")
        return 1

    print(f"OK: harness S2 — {len(actual)} test(s) con S1 directo "
          f"(línea base {len(base)}, sin altas)")
    print("[i] puertas: " + ", ".join(f"{p}={n}" for p, n in conteo.items()))
    if migrados:
        print(f"[i] {len(migrados)} archivo(s) migrado(s); actualizá con --baseline")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

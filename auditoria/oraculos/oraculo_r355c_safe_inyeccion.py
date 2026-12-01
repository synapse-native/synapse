#!/usr/bin/env python3
# ============================================================================
# oraculo_r355c_safe_inyeccion.py — Oráculo MTS del ME r355c.
# Manual 8 §4.2: "| `--safe` | Activa verificación formal (ATP). |"
# Manual 9 §6.2: "La verificación del bootstrap (diff 0 bytes)."
#
# H-R355b-1: el compilador inyectaba 20 de los 27 bytes de
# "\n    _G_safe_mode = 1;\n    " y el C generado quedaba con
# `_G_safe_mode = _g_argc = argc;` (funcionaba por accidente). El oráculo
# compila un programa real con y sin --safe y mira el C generado.
# ============================================================================
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
FUENTE = "nucleo/principal.syn"
CANDIDATOS = ["dist/bin/synapse.exe", "synapse.exe", "synapse_stage2.exe"]
PROGRAMA = "#lang: es\n\nfuncion principal() -> nulo:\n    escribir_linea(\"hola\")\n"
INYECTADA = "_G_safe_mode = 1;"
TRUNCADA = "_G_safe_mode = _g_argc"


def _fallar(mensaje: str) -> None:
    print(f"FAIL: {mensaje}")
    sys.exit(1)


def _binario() -> Path:
    """Primer candidato FRESCO: un exe anterior a la fuente no prueba nada."""
    fuente = RAIZ / FUENTE
    existentes = [RAIZ / c for c in CANDIDATOS if (RAIZ / c).is_file()]
    if not existentes:
        _fallar("no hay compilador S2 desplegado; corré `python build.py --skip-test`")
    frescos = [p for p in existentes if p.stat().st_mtime >= fuente.stat().st_mtime]
    if not frescos:
        _fallar(f"todos los binarios son anteriores a {FUENTE} (exe stale): "
                "corré `python build.py --skip-test` y refrescá los distribuidos")
    return frescos[0]


def _compilar(exe: Path, extra: list) -> tuple:
    """Compila el programa en un directorio limpio y devuelve el C generado."""
    carpeta = Path(tempfile.mkdtemp(prefix="r355c_"))
    (carpeta / "probe.syn").write_text(PROGRAMA, encoding="utf-8")
    res = subprocess.run(
        [str(exe), "probe.syn", *extra, "-o", "probe.exe"],
        cwd=str(carpeta), capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=900,
    )
    unity = carpeta / "synapse_unity.c"
    if res.returncode != 0:
        _fallar(f"build {extra or '(sin flags)'} rc={res.returncode}: "
                f"{(res.stderr or res.stdout or '')[-400:]}")
    if not unity.is_file():
        _fallar(f"el build no dejó synapse_unity.c en {carpeta}")
    return unity.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    exe = _binario()
    print(f"compilador: {exe.relative_to(RAIZ)}")

    con_safe = _compilar(exe, ["--safe"])
    if INYECTADA not in con_safe:
        _fallar(f"--safe no inyectó {INYECTADA!r} en el C generado")
    if TRUNCADA in con_safe:
        _fallar("el C generado conserva la inyección truncada "
                f"({TRUNCADA!r}): el memcpy sigue midiendo mal")
    cuerpo_main = con_safe.split("int main(int argc, char** argv) {", 1)
    if len(cuerpo_main) != 2 or INYECTADA not in cuerpo_main[1][:200]:
        _fallar("la asignación no quedó al inicio del cuerpo de main")

    sin_safe = _compilar(exe, [])
    if INYECTADA in sin_safe:
        _fallar("sin --safe el C generado igual incluye la inyección")

    print("PASS: --safe inyecta '_G_safe_mode = 1;' completa al inicio de main; "
          "sin --safe no inyecta nada")
    return 0


if __name__ == "__main__":
    sys.exit(main())

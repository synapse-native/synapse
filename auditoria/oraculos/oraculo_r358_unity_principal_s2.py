#!/usr/bin/env python3
# ============================================================================
# oraculo_r358_unity_principal_s2.py — Oráculo MTS del ME r358.
# Manual 8 §4.1: "| `synapse build <archivo>` | Compila el archivo (`.syn` o
# `.syq`) a binario. |"
# Manual 9 §6.2: "La verificación del bootstrap (diff 0 bytes)."
#
# H-R358-1: S2 decidía "esta es mi propia fuente" con un sufijo de NOMBRE
# ("/principal.syn"), así que un programa de usuario llamado principal.syn se
# compilaba como una copia byte-idéntica del compilador (rc=0, sin error).
# El oráculo exige:
#   1. principal.syn de usuario -> compila standalone y ejecuta SU programa.
#   2. opensyn/principal.syn   -> NUNCA dispara el unity build del núcleo.
#   3. módulo del compilador con ruta absoluta -> sí dispara el unity build.
#   4. nucleo/principal.syn (bootstrap) -> unity build y binario idéntico al
#      compilador (S2==S3, Manual 9 §6.2).
# ============================================================================
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
FUENTE = RAIZ / "nucleo" / "principal.syn"
CANDIDATOS = ["dist/bin/synapse.exe", "synapse.exe", "synapse_stage2.exe"]
MARCA_UNITY = "[Synapse] Procesando nucleo/"

USUARIO = """#lang: es

funcion principal() -> entero:
    escribir_linea("hola r358")
    retornar 0
"""


def _fallar(mensaje: str) -> None:
    print(f"FAIL: {mensaje}", file=sys.stderr)
    sys.exit(1)


def _compilador() -> Path:
    for relativo in CANDIDATOS:
        ruta = RAIZ / relativo
        if ruta.is_file():
            if ruta.stat().st_mtime < FUENTE.stat().st_mtime:
                _fallar(f"{relativo} es anterior a {FUENTE.name}: refrescá los "
                        f"binarios desde la etapa 2 (ejecutable stale = evidencia "
                        f"inválida)")
            return ruta
    _fallar("no hay compilador S2 (dist/bin/synapse.exe, synapse.exe)")
    return Path()


def _sha(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def _compilar(exe: Path, fuente: Path, salida: Path) -> tuple[int, str]:
    p = subprocess.run(
        [str(exe), str(fuente), "-o", str(salida)],
        cwd=str(RAIZ), capture_output=True, text=True, timeout=900,
        encoding="utf-8", errors="replace",
    )
    return p.returncode, p.stdout + p.stderr


def main() -> int:
    exe = _compilador()
    sha_compilador = _sha(exe)

    with tempfile.TemporaryDirectory(prefix="r358_unity_") as tmp:
        carpeta = Path(tmp)

        # 1) Programa de usuario llamado principal.syn: debe compilar SU fuente.
        fuente_usuario = carpeta / "principal.syn"
        fuente_usuario.write_text(USUARIO, encoding="utf-8")
        salida = carpeta / "usuario.exe"
        rc, log = _compilar(exe, fuente_usuario, salida)
        if rc != 0:
            _fallar(f"principal.syn de usuario no compila con S2 (rc={rc}):\n"
                    f"{log[-1500:]}")
        if MARCA_UNITY in log:
            _fallar("principal.syn de usuario disparó el unity build del núcleo "
                    "(la detección sigue siendo por nombre de archivo)")
        if not salida.is_file():
            _fallar("no se generó el binario del programa de usuario")
        if _sha(salida) == sha_compilador:
            _fallar("el binario del usuario es una copia del compilador")
        run = subprocess.run([str(salida)], cwd=str(carpeta),
                             capture_output=True, text=True, timeout=120)
        if run.returncode != 0 or "hola r358" not in run.stdout:
            _fallar(f"el programa de usuario no ejecutó su código: rc={run.returncode} "
                    f"stdout={run.stdout!r}")

        # 2) opensyn/principal.syn: no es la fuente del compilador.
        salida_opensyn = carpeta / "opensyn.exe"
        rc_os, log_os = _compilar(exe, RAIZ / "opensyn" / "principal.syn",
                                  salida_opensyn)
        if MARCA_UNITY in log_os:
            _fallar("opensyn/principal.syn disparó el unity build del núcleo "
                    "(se compiló el compilador en vez de OpenSyn)")
        if rc_os == 0 and _sha(salida_opensyn) == sha_compilador:
            _fallar("opensyn/principal.syn produjo una copia del compilador")

        # 3) Módulo del compilador con ruta ABSOLUTA: sí es unity build.
        salida_modulo = carpeta / "modulo.exe"
        rc_mod, log_mod = _compilar(exe, RAIZ / "nucleo" / "lint.syn",
                                    salida_modulo)
        if rc_mod != 0:
            _fallar(f"nucleo/lint.syn con ruta absoluta no compila (rc={rc_mod}):\n"
                    f"{log_mod[-1500:]}")
        if MARCA_UNITY not in log_mod:
            _fallar("nucleo/lint.syn con ruta absoluta NO se reconoció como "
                    "módulo del compilador (sin unity build)")

        # 4) Bootstrap: nucleo/principal.syn sigue siendo el unity build y el
        #    binario es idéntico al compilador (S2==S3, Manual 9 §6.2).
        salida_boot = carpeta / "bootstrap.exe"
        rc_boot, log_boot = _compilar(exe, FUENTE, salida_boot)
        if rc_boot != 0:
            _fallar(f"el bootstrap no compila su propia fuente (rc={rc_boot}):\n"
                    f"{log_boot[-1500:]}")
        if MARCA_UNITY not in log_boot:
            _fallar("nucleo/principal.syn dejó de usar el unity build del núcleo "
                    "(bootstrap roto)")
        if _sha(salida_boot) != sha_compilador:
            _fallar("el binario del bootstrap no es idéntico al compilador "
                    "(Manual 9 §6.2: diff 0 bytes)")

    print("PASS: el unity build del núcleo sólo aplica a la fuente del compilador "
          "(relativa o absoluta); un principal.syn de usuario y OpenSyn compilan "
          "standalone y el bootstrap S2==S3 se conserva")
    return 0


if __name__ == "__main__":
    sys.exit(main())

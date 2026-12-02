#!/usr/bin/env python3
# ============================================================================
# oraculo_r359_h358_2.py - Oraculo MTS del ME r359 (H-R358-2).
# Manual 2 §8.2: inferencia de tipos Hindley-Milner (algoritmo W).
# Manual 6 §3.1: texto <-> CadenaSegura (struct).
# Manual 2 §5.1: contratos de las funciones modificadas.
#
# Verifica que S2 compile opensyn/principal.syn completo y que el C emitido
# tenga paridad con S1:
#   1. MODO_DEFAULT se emite como #define (inicializador no constante).
#   2. `modo` en chat_tui y modo_oraculo se infiere entero, no CadenaSegura.
#   3. Ninguna llamada a concat tiene 3+ argumentos (se anidan binarias).
# ============================================================================
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
FUENTE = RAIZ / "opensyn" / "principal.syn"
CANDIDATOS = ["dist/bin/synapse.exe", "synapse.exe", "synapse_stage2.exe"]


def _fallar(mensaje: str) -> None:
    print(f"FAIL: {mensaje}", file=sys.stderr)
    sys.exit(1)


def _compilador() -> Path:
    for relativo in CANDIDATOS:
        ruta = RAIZ / relativo
        if ruta.is_file():
            return ruta
    _fallar("no hay compilador S2 (dist/bin/synapse.exe, synapse.exe)")
    return Path()


def _concat_con_aridad_invalida(texto: str) -> list[str]:
    """Devuelve fragmentos concat(...) con 3+ argumentos de primer nivel.

    Cuenta comas solo a profundidad de parentesis 1 y fuera de llaves,
    corchetes y literales de cadena (los compound literals
    `(CadenaSegura){.longitud=...,.datos=...}` contienen comas internas).
    """
    malos = []
    inicio = 0
    while True:
        pos = texto.find("concat(", inicio)
        if pos < 0:
            break
        i = pos + len("concat(")
        paren = 1
        brace = 0
        bracket = 0
        comas = 0
        en_cadena = False
        escape = False
        while i < len(texto) and paren > 0:
            c = texto[i]
            if en_cadena:
                if escape:
                    escape = False
                elif c == "\\":
                    escape = True
                elif c == '"':
                    en_cadena = False
            elif c == '"':
                en_cadena = True
            elif c == "(":
                paren += 1
            elif c == ")":
                paren -= 1
            elif c == "{":
                brace += 1
            elif c == "}":
                brace -= 1
            elif c == "[":
                bracket += 1
            elif c == "]":
                bracket -= 1
            elif c == "," and paren == 1 and brace == 0 and bracket == 0:
                comas += 1
            i += 1
        if paren == 0 and comas >= 2:
            malos.append(texto[pos:i])
        inicio = pos + len("concat(")
    return malos


def main() -> int:
    exe = _compilador()
    if not FUENTE.is_file():
        _fallar(f"no existe {FUENTE}")

    with tempfile.TemporaryDirectory(prefix="r359_h358_2_") as tmp:
        carpeta = Path(tmp)
        salida = carpeta / "opensyn_r359.exe"
        p = subprocess.run(
            [str(exe), str(FUENTE), "-o", str(salida)],
            cwd=str(carpeta), capture_output=True, text=True, timeout=900,
            encoding="utf-8", errors="replace",
        )
        log = p.stdout + p.stderr
        if p.returncode != 0:
            _fallar(f"opensyn/principal.syn no compila con S2 (rc={p.returncode}):\n"
                    f"{log[-2500:]}")
        if not salida.is_file():
            _fallar("S2 no genero el binario de opensyn/principal.syn")

        c_path = carpeta / "synapse_unity.c"
        if not c_path.is_file():
            candidatos = sorted(carpeta.glob("*.c"))
            if not candidatos:
                _fallar("S2 no dejo el C generado en el directorio temporal")
            c_path = candidatos[0]
        c_texto = c_path.read_text(encoding="utf-8", errors="replace")

        if "#define MODO_DEFAULT (MODO_ASK)" not in c_texto:
            _fallar("MODO_DEFAULT no se emitio como #define (inicializador no "
                    "constante a nivel de modulo)")
        if "int64_t MODO_DEFAULT = MODO_ASK;" in c_texto:
            _fallar("MODO_DEFAULT sigue emitiendose como global no constante")

        for nombre in ("chat_tui", "modo_oraculo"):
            firma = f"int64_t {nombre}()\n{{"
            idx = c_texto.find(firma)
            if idx < 0:
                _fallar(f"no se encontro la definicion de {nombre} en el C generado")
            cuerpo = c_texto[idx:idx + 3000]
            if "int64_t modo = {0};" not in cuerpo:
                _fallar(f"`modo` en {nombre} no se infiere entero; debe heredar "
                        "el tipo de MODO_DEFAULT/MODO_ASK")
            if "CadenaSegura modo = {0};" in cuerpo:
                _fallar(f"`modo` en {nombre} se infiere CadenaSegura")

        malos = _concat_con_aridad_invalida(c_texto)
        if malos:
            _fallar("concat con 3+ argumentos en el C generado (S2 no anida "
                    f"llamadas binarias): {malos[0][:200]}")

    print("PASS: S2 compila opensyn/principal.syn; MODO_DEFAULT es #define, "
          "`modo` es entero y concat variadico se anida en binarias")
    return 0


if __name__ == "__main__":
    sys.exit(main())

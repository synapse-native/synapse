#!/usr/bin/env python3
# ============================================================================
# oraculo_r357_paridad_ffi_mapa.py — Oráculo MTS del ME r357.
# Manual 6 §3.1: "Tanto Synapse como Syquex permiten declarar funciones de C
# con la palabra clave `externo`."
# Manual 2 §5.1: "**`requiere`:** Se evalúa antes de la primera instrucción del
# cuerpo. Todas las expresiones deben ser booleanas."
#
# H-R354-1: S2 emitía el prototipo del `externo funcion` de las colecciones con
# los tipos .syn (entero → int64_t) junto al prototipo canónico del preludio
# (void*/const char*): gcc rc=5 por conflicting types. El oráculo compila el
# driver real con S2, ejecuta el binario e inspecciona el C generado.
# ============================================================================
import re
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
FUENTE = "nucleo/generador/expr_eval.syn"
MODULO = RAIZ / "nucleo" / "puente_ffi_lista_mapa.syn"
CANDIDATOS = ["dist/bin/synapse.exe", "synapse.exe", "synapse_stage2.exe"]

DRIVER = """#lang: es
// Driver E2E para puente_ffi_lista_mapa.syn (mismo que test_puente_ffi_lista_mapa)
funcion principal() -> entero:
    let l = lista_crear()
    lista_agregar(l, 42)
    let total = lista_longitud(l)
    lista_liberar(l)
    let m = mapa_crear()
    mapa_poner(m, "x", 99)
    let v = mapa_obtener(m, "x")
    let c = mapa_contiene(m, "x")
    let ks = mapa_claves(m)
    let vs = mapa_valores(m)
    let nk = lista_longitud(ks)
    lista_liberar(ks)
    lista_liberar(vs)
    mapa_liberar(m)
    si total == 1 y v == 99 y c == 1 y nk == 1:
        retornar 0
    retornar 1
"""

# Símbolos que el preludio declara con la firma C real; el .syn los declara con
# handle `entero`, así que el prototipo duplicado chocaba en gcc.
COLECCION = [
    "_syn_lista_crear", "_syn_lista_longitud", "_syn_lista_agregar",
    "_syn_lista_obtener", "_syn_lista_establecer", "_syn_lista_eliminar",
    "_syn_lista_limpiar", "_syn_lista_liberar",
    "_syn_mapa_crear", "_syn_mapa_longitud", "_syn_mapa_poner",
    "_syn_mapa_obtener", "_syn_mapa_contiene", "_syn_mapa_eliminar",
    "_syn_mapa_limpiar", "_syn_mapa_liberar",
    "_syn_mapa_claves", "_syn_mapa_valores",
]


def _fallar(mensaje: str) -> None:
    print(f"FAIL: {mensaje}")
    sys.exit(1)


def _binario() -> Path:
    """Primer candidato FRESCO: un exe anterior a la fuente no prueba nada."""
    existentes = [RAIZ / c for c in CANDIDATOS if (RAIZ / c).is_file()]
    if not existentes:
        _fallar("no hay compilador S2 desplegado; corré `python build.py --skip-test`")
    frescos = [p for p in existentes if p.stat().st_mtime >= (RAIZ / FUENTE).stat().st_mtime]
    if not frescos:
        _fallar(f"todos los binarios son anteriores a {FUENTE} (exe stale): "
                "corré `python build.py --skip-test`")
    return frescos[0]


def main() -> int:
    exe = _binario()
    print(f"compilador: {exe.relative_to(RAIZ)}")

    fuente = MODULO.read_text(encoding="utf-8")
    lineas = [l for l in fuente.splitlines() if not l.startswith("#lang")]
    programa = DRIVER + "\n" + "\n".join(lineas) + "\n"

    carpeta = Path(tempfile.mkdtemp(prefix="r357_"))
    (carpeta / "probe.syn").write_text(programa, encoding="utf-8", newline="\n")
    res = subprocess.run(
        [str(exe), "probe.syn", "-o", "probe.exe"],
        cwd=str(carpeta), capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=900,
    )
    if res.returncode != 0:
        _fallar(f"S2 no compila el driver FFI de mapa: rc={res.returncode}: "
                f"{(res.stderr or res.stdout or '')[-800:]}")

    unity = carpeta / "synapse_unity.c"
    if not unity.is_file():
        _fallar(f"el build no dejó synapse_unity.c en {carpeta}")
    c_generado = unity.read_text(encoding="utf-8", errors="replace")

    # 1) Un solo prototipo por símbolo: los duplicados con tipos .syn chocaban.
    for nombre in COLECCION:
        protos = re.findall(rf"^extern\s+[^;]*\b{nombre}\s*\(", c_generado, re.M)
        if len(protos) != 1:
            _fallar(f"{nombre}: {len(protos)} prototipos en el C generado "
                    f"(se esperaba exactamente el canónico del preludio)")
        if "int64_t" in protos[0] and nombre in ("_syn_lista_crear", "_syn_mapa_crear",
                                                 "_syn_mapa_claves", "_syn_mapa_valores"):
            _fallar(f"{nombre}: prototipo con tipo .syn en vez de la firma C: {protos[0]}")

    # 2) Los externos de limpiar que faltaban en el preludio nativo.
    for nombre in ("_syn_lista_limpiar", "_syn_mapa_limpiar"):
        if not re.search(rf"^extern void {nombre}\(void\*", c_generado, re.M):
            _fallar(f"el preludio no declara {nombre}(void*)")

    # 3) Sitios de llamada casteados (handle entero ↔ void*, clave texto ↔ char*).
    esperados = [
        "(intptr_t)_syn_lista_crear()",
        "(intptr_t)_syn_mapa_claves((void*)(intptr_t)(m))",
        "(intptr_t)_syn_mapa_valores((void*)(intptr_t)(m))",
        "(k).datos",
    ]
    for fragmento in esperados:
        if fragmento not in c_generado:
            _fallar(f"falta el cast de paridad S1 en el sitio de llamada: {fragmento!r}")

    # 4) El binario compila y las operaciones devuelven lo esperado.
    ejecutable = carpeta / "probe.exe"
    if not ejecutable.is_file():
        _fallar("el build no generó probe.exe")
    run = subprocess.run([str(ejecutable)], cwd=str(carpeta),
                         capture_output=True, text=True, timeout=120)
    if run.returncode != 0:
        _fallar(f"el driver ejecutó con rc={run.returncode} (total/v/c/nk incorrectos)")

    print("PASS: S2 compila y ejecuta el driver FFI de lista/mapa; un solo "
          "prototipo canónico por símbolo y sitios de llamada casteados")
    return 0


if __name__ == "__main__":
    sys.exit(main())

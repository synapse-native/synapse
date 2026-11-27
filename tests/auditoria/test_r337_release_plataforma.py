# cumple Manual 9 §6.1: el smoke de release debe ejecutarse sobre la plataforma
# declarada por la matriz, no sobre la autodetectada por el runner.
"""Regresión H-R276-2: el smoke no puede saltarse en silencio.

El workflow descarga un binario por plataforma, pero si no pasa
``--plataforma`` el gate autodetecta la del runner. En macOS arm64 con Python
x86_64 el host se detectaba como ``darwin_x64`` y el gate declaraba
``no-ejecutable`` sin ejecutar el binario: el job quedaba verde sin certificar
nada. Esta regresión exige que la plataforma de la matriz llegue al gate.
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
WORKFLOW = RAIZ / ".github" / "workflows" / "release_matrix.yml"


def test_smoke_pasa_la_plataforma_de_la_matriz():
    texto = WORKFLOW.read_text(encoding="utf-8")
    assert "python scripts/verificar_release_limpio.py" in texto
    assert '--plataforma "${{ matrix.plataforma }}"' in texto, (
        "el smoke debe recibir la plataforma de la matriz; sin ella el gate "
        "autodetecta el host y puede declarar 'no-ejecutable' en silencio")

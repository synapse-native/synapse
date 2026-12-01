# cumple Manual 9 §6.2: el harness no puede sumar tests nuevos que usen S1.
# cumple Manual 1 §3.1: toda prueba debe pasar por el pipeline compartido.
"""Regresión r343: el ratchet S2 cubre las tres puertas de S1.

Los literales se concatenan a propósito para que este archivo no se auto-flaggee
al ejecutarse el propio gate sobre `tests/`.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
GATE = RAIZ / "auditoria" / "verificar_harness_s2.py"
MAIN = "main" + ".py"
PIPELINE = "pipe" + "line.py"
COMPILAR = "compilar_" + "texto"
ENTRADA_S1 = "ejecutar_" + "compilador"
ENTRADA_TEXTO = "compilar_desde_" + "texto"


def _cargar_gate():
    spec = importlib.util.spec_from_file_location("verificar_harness_s2_r343", GATE)
    modulo = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(modulo)
    return modulo


def _preparar(tmp_path, monkeypatch, contenidos):
    (tmp_path / "tests").mkdir()
    for nombre, contenido in contenidos.items():
        (tmp_path / "tests" / nombre).write_text(contenido, encoding="utf-8")
    gate = _cargar_gate()
    monkeypatch.setattr(gate, "RAIZ", tmp_path)
    monkeypatch.setattr(gate, "BASELINE", tmp_path / "auditoria" / "baseline.txt")
    monkeypatch.setattr(gate, "_archivos_python",
                        lambda: sorted(f"tests/{n}" for n in contenidos))
    return gate


def _detectar(tmp_path, monkeypatch, contenido):
    gate = _preparar(tmp_path, monkeypatch, {"test_caso.py": contenido})
    return gate.detectar_puertas().get("tests/test_caso.py", [])


def test_main_py_se_detecta(tmp_path, monkeypatch):
    usadas = _detectar(tmp_path, monkeypatch,
                       f"subprocess.run(['{MAIN}'])\n")
    assert usadas == [MAIN]


def test_pipeline_sin_entrada_s1_no_se_detecta(tmp_path, monkeypatch):
    usadas = _detectar(tmp_path, monkeypatch,
                       f"from {PIPELINE[:-3]} import DIRECTORIO\n")
    assert usadas == []


def test_pipeline_con_entrada_s1_se_detecta(tmp_path, monkeypatch):
    usadas = _detectar(
        tmp_path, monkeypatch,
        f"from {PIPELINE[:-3]} import {ENTRADA_TEXTO}\n")
    assert usadas == [PIPELINE]


def test_pipeline_por_cli_se_detecta(tmp_path, monkeypatch):
    usadas = _detectar(
        tmp_path, monkeypatch,
        f"cmd = [sys.executable, '{PIPELINE}']\n")
    assert usadas == [PIPELINE]


def test_lectura_de_fuente_no_cuenta_como_deuda(tmp_path, monkeypatch):
    contenido = (f"PIPELINE = RAIZ / '{PIPELINE}'\n"
                 "texto = PIPELINE.read_text(encoding='utf-8')\n")
    assert _detectar(tmp_path, monkeypatch, contenido) == []


def test_compilar_texto_se_detecta(tmp_path, monkeypatch):
    usadas = _detectar(tmp_path, monkeypatch,
                       f"def f():\n    return {COMPILAR}(src)\n")
    assert usadas == [COMPILAR]


def test_entrada_s1_por_api_se_detecta(tmp_path, monkeypatch):
    usadas = _detectar(tmp_path, monkeypatch,
                       f"from {PIPELINE[:-3]} import {ENTRADA_S1}\n")
    assert usadas == [PIPELINE]


def test_alta_nueva_falla_con_la_puerta(tmp_path, monkeypatch, capsys):
    gate = _preparar(tmp_path, monkeypatch, {"test_viejo.py": "pass\n"})
    assert gate.main(["--baseline"]) == 0
    capsys.readouterr()
    (tmp_path / "tests" / "test_nuevo.py").write_text(
        f"from {PIPELINE[:-3]} import {ENTRADA_S1}\n", encoding="utf-8")
    monkeypatch.setattr(gate, "_archivos_python",
                        lambda: ["tests/test_nuevo.py", "tests/test_viejo.py"])
    assert gate.main([]) == 1
    salida = capsys.readouterr().out
    assert "test nuevo invoca S1" in salida
    assert f"({PIPELINE})" in salida


def test_repositorio_congelado(tmp_path):
    gate = _cargar_gate()
    evidencia = tmp_path / "ev.json"
    assert gate.main(["--json", str(evidencia)]) == 0
    datos = json.loads(evidencia.read_text(encoding="utf-8"))
    assert datos["resultado"] == "PASS"
    assert datos["total"] == datos["baseline"] == 148
    assert datos["detalle"]["tests/integration/test_syquex_examples.py"] == [
        PIPELINE]
    assert "tests/auditoria/test_r313_link_flags.py" not in datos["detalle"]

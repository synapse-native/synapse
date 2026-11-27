# cumple Manual 9 §6.2: `--comparar` debe fallar si la suite no tiene línea
# base medida; una comparación vacua no certifica la corrida cronometrada.
"""Regresión H-R279-1: línea base medida completa y composición actualizada."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
GATE = RAIZ / "auditoria" / "verificar_suite.py"


def _cargar_gate():
    spec = importlib.util.spec_from_file_location("verificar_suite", GATE)
    modulo = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(modulo)
    return modulo


def test_comparar_falla_si_falta_la_medicion_de_una_suite():
    gate = _cargar_gate()
    medido = {"unit": {"passed": 2, "skipped": 0, "failed": 0}}
    brechas = gate.comparar_medicion(medido, {"medido": {}})
    assert brechas == [
        "unit: sin línea base medida (ejecutá --medir --guardar-medido "
        "antes de --comparar)"]


def test_comparar_passa_con_la_medicion_registrada():
    gate = _cargar_gate()
    medido = {"unit": {"passed": 2, "skipped": 0, "failed": 0}}
    baseline = {"medido": {"unit": {"passed": 2, "skipped": 0, "failed": 0}}}
    assert gate.comparar_medicion(medido, baseline) == []


def test_guardar_medido_actualiza_la_composicion(tmp_path, monkeypatch):
    gate = _cargar_gate()
    baseline = tmp_path / "auditoria" / "suite_baseline.json"
    baseline.parent.mkdir(parents=True)
    baseline.write_text(json.dumps({
        "generado": "2026-01-01",
        "suites": {"unit": {"recogidos": 1, "skips_declarados": 0}},
        "medido": {},
    }), encoding="utf-8")
    monkeypatch.setattr(gate, "BASELINE", baseline)
    monkeypatch.setattr(gate, "recoger", lambda *_: {s: 0 for s in gate.SUITES})
    monkeypatch.setattr(gate, "skips_declarados", lambda *_: {s: 0 for s in gate.SUITES})
    monkeypatch.setattr(gate, "SUITES", ["unit"])
    monkeypatch.setattr(gate, "medir_suite", lambda *_: {
        "passed": 3, "skipped": 0, "failed": 0, "errors": 0,
        "duracion_s": 0.1, "rc": 0, "resumen": "3 passed"})
    codigo = gate.main(["--raiz", str(tmp_path), "--medir", "--suite", "unit",
                        "--guardar-medido"])
    assert codigo == 0
    datos = json.loads(baseline.read_text(encoding="utf-8"))
    assert datos["suites"]["unit"]["recogidos"] == 0
    assert datos["medido"]["unit"]["passed"] == 3

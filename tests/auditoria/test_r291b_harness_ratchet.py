# cumple Manual 9 §6.2: el harness no puede sumar tests nuevos que invoquen S1
# directamente mientras se migra a S2.
"""Regresión r291b: ratchet de tests que invocan `main.py`."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
GATE = RAIZ / "auditoria" / "verificar_harness_s2.py"
CI = RAIZ / ".github" / "workflows" / "ci-tests.yml"


def _cargar_gate():
    spec = importlib.util.spec_from_file_location("verificar_harness_s2", GATE)
    modulo = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(modulo)
    return modulo


def _preparar(tmp_path, monkeypatch, archivos):
    (tmp_path / "tests").mkdir()
    for nombre in archivos:
        (tmp_path / "tests" / nombre).write_text("subprocess.run(['main.py'])\n",
                                                 encoding="utf-8")
    gate = _cargar_gate()
    monkeypatch.setattr(gate, "RAIZ", tmp_path)
    monkeypatch.setattr(gate, "BASELINE", tmp_path / "auditoria" / "baseline.txt")
    monkeypatch.setattr(gate, "_archivos_python",
                        lambda: sorted(f"tests/{n}" for n in archivos))
    return gate


def test_falla_con_un_test_nuevo(tmp_path, monkeypatch, capsys):
    gate = _preparar(tmp_path, monkeypatch, ["test_viejo.py"])
    assert gate.main(["--baseline"]) == 0
    capsys.readouterr()
    (tmp_path / "tests" / "test_nuevo.py").write_text(
        "subprocess.run(['main.py'])\n", encoding="utf-8")
    monkeypatch.setattr(gate, "_archivos_python",
                        lambda: ["tests/test_nuevo.py", "tests/test_viejo.py"])
    assert gate.main([]) == 1
    assert "test nuevo invoca S1" in capsys.readouterr().out


def test_passa_si_migra_un_archivo(tmp_path, monkeypatch, capsys):
    gate = _preparar(tmp_path, monkeypatch, ["test_viejo.py"])
    assert gate.main(["--baseline"]) == 0
    capsys.readouterr()
    (tmp_path / "tests" / "test_viejo.py").write_text("pass\n", encoding="utf-8")
    assert gate.main([]) == 0
    assert "sin altas" in capsys.readouterr().out


def test_json_deja_evidencia(tmp_path, monkeypatch):
    gate = _preparar(tmp_path, monkeypatch, ["test_viejo.py"])
    assert gate.main(["--baseline"]) == 0
    evidencia = tmp_path / "ev.json"
    assert gate.main(["--json", str(evidencia)]) == 0
    datos = json.loads(evidencia.read_text(encoding="utf-8"))
    assert datos["resultado"] == "PASS"
    assert datos["total"] == 1


def test_ci_ejecuta_el_ratchet():
    texto = CI.read_text(encoding="utf-8")
    assert "python auditoria/verificar_harness_s2.py" in texto

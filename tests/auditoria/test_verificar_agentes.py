# -*- coding: utf-8 -*-
"""Oráculo del gate de registro de agentes IA.

Manual 9 §6.2: el pipeline valida la trazabilidad y la identidad.
Manual 1 §7.4: no hay cierre sin controles innegociables.
Manual 2 §12: los tests son el oráculo ejecutable, no una declaración.

El gate debe FALLAR CERRADO: agente no registrado, trailer ausente, test
existente tocado sin aprobación y producción sin plan MTS no pueden pasar.
"""
import importlib.util
import json
import os
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "auditoria"


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, AUD / archivo)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


va = _cargar("verificar_agentes_oraculo", "verificar_agentes.py")


def _registro(tmp_path, agentes=None):
    datos = {
        "version": 1,
        "agentes": agentes or [
            {"id": "opencode", "nombre": "opencode", "estado": "activo",
             "autorizado": True},
            {"id": "codebuff", "nombre": "Codebuff", "estado": "activo",
             "autorizado": True},
            {"id": "viejo", "nombre": "Viejo", "estado": "historico",
             "autorizado": False},
        ],
    }
    ruta = tmp_path / "agentes_registrados.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    return ruta, datos


def _aprobaciones(tmp_path, archivos):
    datos = {
        "version": 1,
        "aprobaciones": [{
            "me": "r339_gobernanza_agentes",
            "fecha": "2026-11-27",
            "aprobado_por": "Arquitecto",
            "archivos": archivos,
            "motivo": "El manual cambió el contrato del test.",
        }],
    }
    ruta = tmp_path / "aprobaciones_tests.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    return ruta, datos["aprobaciones"]


def test_registro_real_es_valido():
    datos, errores = va.cargar_registro()
    assert datos is not None
    assert errores == []
    assert "opencode" in va.agentes_autorizados(datos)


def test_registro_rechaza_id_duplicado(tmp_path):
    _, datos = _registro(tmp_path, [
        {"id": "opencode", "nombre": "A", "estado": "activo",
         "autorizado": True},
        {"id": "opencode", "nombre": "B", "estado": "activo",
         "autorizado": True},
    ])
    errores = va.validar_registro(datos)
    assert any("duplicado" in e for e in errores)


def test_registro_rechaza_activo_sin_autorizacion(tmp_path):
    _, datos = _registro(tmp_path, [
        {"id": "opencode", "nombre": "A", "estado": "activo",
         "autorizado": False},
    ])
    errores = va.validar_registro(datos)
    assert any("activo pero no autorizado" in e for e in errores)


def test_agente_historico_no_autorizado(tmp_path):
    _, datos = _registro(tmp_path)
    assert va.validar_agente_id("viejo", datos)
    assert va.validar_agente_id("opencode", datos) == []


def test_mensaje_sin_trailer_falla(tmp_path):
    _, datos = _registro(tmp_path)
    errores = va.validar_mensaje("feat: algo\n", datos)
    assert any("falta el trailer" in e for e in errores)


def test_mensaje_con_trailer_no_registrado_falla(tmp_path):
    _, datos = _registro(tmp_path)
    errores = va.validar_mensaje("feat: algo\n\nAgent: intruso\n", datos)
    assert any("no autorizado" in e for e in errores)


def test_mensaje_con_trailer_valido_pasa(tmp_path):
    _, datos = _registro(tmp_path)
    assert va.validar_mensaje("feat: algo\n\nAgent: opencode\n", datos) == []


def test_test_nuevo_no_requiere_aprobacion():
    cambios = [{"estado": "A", "ruta": "tests/auditoria/test_nuevo.py",
                "origen": ""}]
    assert va.validar_cambios_tests(cambios, []) == []


def test_test_existente_modificado_sin_aprobacion_falla():
    cambios = [{"estado": "M", "ruta": "tests/auditoria/test_viejo.py",
                "origen": ""}]
    errores = va.validar_cambios_tests(cambios, [])
    assert any("sin aprobación" in e for e in errores)


def test_test_existente_modificado_con_aprobacion_pasa(tmp_path):
    ruta, aprobaciones = _aprobaciones(
        tmp_path, ["tests/auditoria/test_viejo.py"])
    assert ruta.exists()
    cambios = [{"estado": "M", "ruta": "tests/auditoria/test_viejo.py",
                "origen": ""}]
    assert va.validar_cambios_tests(cambios, aprobaciones) == []


def test_conftest_nuevo_esta_protegido():
    cambios = [{"estado": "A", "ruta": "tests/conftest.py", "origen": ""}]
    errores = va.validar_cambios_tests(cambios, [])
    assert any("conftest.py" in e for e in errores)


def test_rename_de_test_exige_aprobacion_del_origen(tmp_path):
    _, aprobaciones = _aprobaciones(
        tmp_path, ["tests/auditoria/test_nuevo.py"])
    cambios = [{"estado": "R", "ruta": "tests/auditoria/test_nuevo.py",
                "origen": "tests/auditoria/test_viejo.py"}]
    errores = va.validar_cambios_tests(cambios, aprobaciones)
    assert any("origen" in e for e in errores)


def test_produccion_sin_plan_mts_falla():
    cambios = [{"estado": "M", "ruta": "nucleo/generator.syn", "origen": ""}]
    errores = va.validar_mts(cambios)
    assert any("plan_ME" in e for e in errores)


def test_produccion_con_plan_mts_pasa():
    cambios = [
        {"estado": "M", "ruta": "nucleo/generator.syn", "origen": ""},
        {"estado": "A", "ruta": "docs/plan_ME_r339.md", "origen": ""},
    ]
    assert va.validar_mts(cambios) == []


def test_docs_no_son_produccion():
    cambios = [{"estado": "M", "ruta": "docs/gobernancia/AGENTES.md",
                "origen": ""}]
    assert va.validar_mts(cambios) == []


def test_preparar_mensaje_agrega_trailer(tmp_path, monkeypatch):
    _registro(tmp_path)
    (tmp_path / "docs" / "gobernancia").mkdir(parents=True, exist_ok=True)
    (tmp_path / "docs" / "gobernancia" /
     "agentes_registrados.json").write_text(
        (tmp_path / "agentes_registrados.json").read_text(encoding="utf-8"),
        encoding="utf-8")
    (tmp_path / ".git").mkdir()
    mensaje = tmp_path / "COMMIT_EDITMSG"
    mensaje.write_text("feat: algo\n", encoding="utf-8")
    monkeypatch.setenv("SYNAPSE_AGENT_ID", "opencode")

    errores = va.preparar_mensaje(mensaje, tmp_path)
    assert errores == []
    assert mensaje.read_text(encoding="utf-8").rstrip().endswith(
        "Agent: opencode")


def test_preparar_mensaje_rechaza_agente_no_registrado(tmp_path, monkeypatch):
    _registro(tmp_path)
    (tmp_path / "docs" / "gobernancia").mkdir(parents=True, exist_ok=True)
    (tmp_path / "docs" / "gobernancia" /
     "agentes_registrados.json").write_text(
        (tmp_path / "agentes_registrados.json").read_text(encoding="utf-8"),
        encoding="utf-8")
    mensaje = tmp_path / "COMMIT_EDITMSG"
    mensaje.write_text("feat: algo\n", encoding="utf-8")
    monkeypatch.setenv("SYNAPSE_AGENT_ID", "intruso")

    errores = va.preparar_mensaje(mensaje, tmp_path)
    assert any("no autorizado" in e for e in errores)
    assert "Agent:" not in mensaje.read_text(encoding="utf-8")


def test_preparar_mensaje_no_duplica_trailer(tmp_path, monkeypatch):
    _registro(tmp_path)
    (tmp_path / "docs" / "gobernancia").mkdir(parents=True, exist_ok=True)
    (tmp_path / "docs" / "gobernancia" /
     "agentes_registrados.json").write_text(
        (tmp_path / "agentes_registrados.json").read_text(encoding="utf-8"),
        encoding="utf-8")
    mensaje = tmp_path / "COMMIT_EDITMSG"
    mensaje.write_text("feat: algo\n\nAgent: opencode\n", encoding="utf-8")
    monkeypatch.setenv("SYNAPSE_AGENT_ID", "opencode")

    assert va.preparar_mensaje(mensaje, tmp_path) == []
    texto = mensaje.read_text(encoding="utf-8")
    assert texto.count("Agent: opencode") == 1


def _git(repo, *args):
    env = os.environ.copy()
    for clave in (
        "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_PREFIX",
        "GIT_NAMESPACE",
    ):
        env.pop(clave, None)
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True, capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=env,
    )


def _repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.name", "Test Agent")
    _git(repo, "config", "user.email", "test@example.com")
    return repo


def _commit(repo, nombre, mensaje):
    (repo / nombre).write_text(nombre, encoding="utf-8")
    _git(repo, "add", nombre)
    _git(repo, "commit", "-q", "-m", mensaje)
    return _git(repo, "rev-parse", "HEAD").stdout.strip()


def test_ci_rechaza_commit_sin_trailer(tmp_path):
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "base")
    _commit(repo, "b.txt", "sin trailer")
    _, datos = _registro(tmp_path)
    datos["desde_commit"] = base
    errores = va.validar_commits_ci(base, datos, repo)
    assert any("falta el trailer" in e for e in errores)


def test_ci_acepta_commit_con_trailer(tmp_path):
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "base")
    _commit(repo, "b.txt", "con trailer\n\nAgent: opencode")
    _, datos = _registro(tmp_path)
    datos["desde_commit"] = base
    assert va.validar_commits_ci(base, datos, repo) == []


def test_ci_ignora_historia_previa_al_registro(tmp_path):
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "base")
    corte = _commit(repo, "b.txt", "pre-registro")
    _commit(repo, "c.txt", "post-registro\n\nAgent: opencode")
    _, datos = _registro(tmp_path)
    datos["desde_commit"] = corte
    assert va.validar_commits_ci(base, datos, repo) == []

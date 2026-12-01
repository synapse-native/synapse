# -*- coding: utf-8 -*-
"""Oráculo del piso de rango del gate de agentes en CI.

Manual 9 §6.2: el pipeline valida la trazabilidad y la identidad.
Manual 1 §7.4: no hay cierre sin controles innegociables.

El gate no puede exigir aprobaciones que no existían: las modificaciones a
tests anteriores a `desde_commit` (activación del registro) no son verificables
retroactivamente, así que un `--base` más viejo que el registro no puede
convertirlas en brechas. Un cambio posterior al registro sí debe fallar.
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


va = _cargar("verificar_agentes_piso", "verificar_agentes.py")


def _env():
    env = os.environ.copy()
    for clave in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(clave, None)
    env["GIT_AUTHOR_NAME"] = env["GIT_COMMITTER_NAME"] = "Test Agent"
    env["GIT_AUTHOR_EMAIL"] = env["GIT_COMMITTER_EMAIL"] = "test@example.com"
    return env


def _git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True, capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=_env(),
    )


def _repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.name", "Test Agent")
    _git(repo, "config", "user.email", "test@example.com")
    return repo


def _commit(repo, ruta, contenido, mensaje):
    archivo = repo / ruta
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(contenido, encoding="utf-8")
    _git(repo, "add", ruta)
    _git(repo, "commit", "-q", "-m", mensaje)
    return _git(repo, "rev-parse", "HEAD").stdout.strip()


def _datos(desde):
    return {
        "version": 1,
        "desde_commit": desde,
        "agentes": [{"id": "codebuff", "nombre": "Codebuff",
                     "estado": "activo", "autorizado": True}],
    }


def test_base_previa_al_registro_se_eleva_a_desde_commit(tmp_path):
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "a", "base")
    registro = _commit(repo, "b.txt", "b", "registro")
    datos = _datos(registro)
    assert va.base_efectiva(base, datos, repo) == registro
    # la base posterior al registro no se toca
    assert va.base_efectiva(registro, datos, repo) == registro


def test_cambio_de_test_previo_al_registro_no_es_brecha(tmp_path):
    repo = _repo(tmp_path)
    base = _commit(repo, "tests/unit/test_x.py", "uno", "base")
    registro = _commit(repo, "tests/unit/test_x.py", "dos", "cambia test")
    _commit(repo, "app.syn", "codigo", "produccion")
    datos = _datos(registro)

    cambios_previos, _ = va.cambios_ci(base, repo)
    assert any(c["ruta"] == "tests/unit/test_x.py" for c in cambios_previos), \
        "el fixture debe mostrar el cambio de test entre base y HEAD"

    cambios_piso, _ = va.cambios_ci(va.base_efectiva(base, datos, repo), repo)
    tocados = [c["ruta"] for c in cambios_piso
               if c["ruta"].startswith("tests/") and c.get("estado") != "A"]
    assert tocados == [], f"el piso debe excluir la historia previa: {tocados}"


def test_cambio_de_test_posterior_al_registro_sigue_fallando(tmp_path):
    repo = _repo(tmp_path)
    base = _commit(repo, "tests/unit/test_x.py", "uno", "base")
    registro = _commit(repo, "a.txt", "a", "registro")
    _commit(repo, "tests/unit/test_x.py", "dos", "cambia test sin aprobacion")
    datos = _datos(registro)

    cambios, _ = va.cambios_ci(va.base_efectiva(base, datos, repo), repo)
    errores = va.validar_cambios_tests(cambios, [])
    assert any("test protegido modificado sin aprobación" in e for e in errores)


def test_registro_vacio_no_altera_la_base(tmp_path):
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "a", "base")
    assert va.base_efectiva(base, {}, repo) == base

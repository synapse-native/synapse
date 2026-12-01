#!/usr/bin/env python3
# cumple Manual 9 §6.2: el CI valida el registro y la identidad del agente.
# cumple Manual 1 §7.4: el cierre solo es válido con controles innegociables.
# ============================================================================
# verificar_agentes.py — Gate de registro y protocolo de agentes IA
# ============================================================================
# Ningún agente puede commitear sin:
#   1. Estar activo y autorizado en docs/gobernancia/agentes_registrados.json.
#   2. Identificarse con el trailer `Agent: <id>` en el mensaje de commit.
#   3. Respetar la inmutabilidad de tests: modificar/borrar un test existente
#      exige una aprobación explícita del Arquitecto en
#      docs/gobernancia/aprobaciones_tests.json.
#   4. Traer plan MTS cuando el cambio toca producción.
#
# Modos:
#   --validar-registro                 valida el JSON de agentes
#   --validar-agente <id>              valida un id contra el registro
#   --staged                           gate local (pre-commit)
#   --ci --base <ref>                  gate de servidor (PR/push)
#   --preparar-mensaje <archivo>       commit-msg: agrega/valida el trailer
# ============================================================================

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REGISTRO = RAIZ / "docs" / "gobernancia" / "agentes_registrados.json"
APROBACIONES = RAIZ / "docs" / "gobernancia" / "aprobaciones_tests.json"

RE_AGENTE = re.compile(r"^Agent:\s*([A-Za-z0-9._-]+)\s*$",
                       re.IGNORECASE | re.MULTILINE)
RE_ID = re.compile(r"^[A-Za-z0-9._-]+$")
RE_FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RE_SHA = re.compile(r"^[0-9a-fA-F]{7,40}$")

EXCLUIDOS_PRODUCCION = (
    "tests/*", "docs/*", "auditoria/*", "scripts/*", "benchmarks/*",
    "examples/*", "vscode-synapse/*", ".github/*", ".kilo/*", "vendor/*",
)
EXTENSIONES_PRODUCCION = (".syn", ".syq", ".c", ".h", ".py")


def _run(args, raiz=RAIZ):
    """Ejecuta git con UTF-8 y aislado del hook que lo invoca.

    # cumple Manual 9 §6.2: el gate no puede validar el índice o el repo
    # equivocado cuando Git exporta GIT_DIR/GIT_INDEX_FILE al pre-commit.
    """
    env = os.environ.copy()
    for clave in (
        "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_PREFIX",
        "GIT_NAMESPACE",
    ):
        env.pop(clave, None)
    res = subprocess.run(
        args, cwd=str(raiz), capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=env,
    )
    return res.returncode, (res.stdout or ""), (res.stderr or "")


def es_produccion(ruta):
    """Misma definición que el gate de lectura y MTS."""
    r = ruta.replace("\\", "/")
    if r.startswith("./"):
        r = r[2:]
    if Path(r).name.startswith("_"):
        return False
    for patron in EXCLUIDOS_PRODUCCION:
        if fnmatch.fnmatch(r, patron):
            return False
    return Path(r).suffix.lower() in EXTENSIONES_PRODUCCION


def cargar_registro(ruta=REGISTRO):
    """Carga el registro y devuelve (datos, errores). No lanza excepción."""
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, [f"registro no existe: {ruta}"]
    except json.JSONDecodeError as exc:
        return None, [f"registro JSON inválido: {exc}"]
    return datos, validar_registro(datos)


def validar_registro(datos):
    """Valida esquema, ids únicos y estados permitidos."""
    errores = []
    if not isinstance(datos, dict):
        return ["el registro debe ser un objeto JSON"]
    if datos.get("version") != 1:
        errores.append("version debe ser 1")
    desde = datos.get("desde_commit")
    if desde is not None and (not isinstance(desde, str) or not RE_SHA.match(desde)):
        errores.append("desde_commit debe ser un SHA de 7-40 hex")
    agentes = datos.get("agentes")
    if not isinstance(agentes, list) or not agentes:
        errores.append("agentes debe ser una lista no vacía")
        return errores

    ids = set()
    for i, agente in enumerate(agentes):
        pref = f"agentes[{i}]"
        if not isinstance(agente, dict):
            errores.append(f"{pref} debe ser un objeto")
            continue
        agent_id = str(agente.get("id", "")).strip()
        if not agent_id:
            errores.append(f"{pref}.id es obligatorio")
        elif not RE_ID.match(agent_id):
            errores.append(f"{pref}.id inválido: {agent_id!r}")
        elif agent_id in ids:
            errores.append(f"id duplicado: {agent_id}")
        else:
            ids.add(agent_id)

        if not str(agente.get("nombre", "")).strip():
            errores.append(f"{pref}.nombre es obligatorio")
        estado = agente.get("estado")
        if estado not in {"activo", "suspendido", "revocado", "historico"}:
            errores.append(f"{pref}.estado inválido: {estado!r}")
        autorizado = agente.get("autorizado")
        if not isinstance(autorizado, bool):
            errores.append(f"{pref}.autorizado debe ser booleano")
        if estado == "activo" and autorizado is not True:
            errores.append(f"{pref} está activo pero no autorizado")
        if estado in {"suspendido", "revocado"} and autorizado is True:
            errores.append(f"{pref} está {estado} pero autorizado=true")

    if not ids:
        errores.append("el registro no contiene ningún agente válido")
    return errores


def agentes_autorizados(datos):
    """Ids que pueden commitear: estado activo y autorizado=true."""
    if not isinstance(datos, dict):
        return set()
    return {
        str(a.get("id", "")).strip()
        for a in datos.get("agentes", [])
        if isinstance(a, dict)
        and a.get("estado") == "activo"
        and a.get("autorizado") is True
    }


def leer_agente_local(raiz=RAIZ):
    """Resuelve la identidad local: env, git config o .git/synapse_agent."""
    env = os.environ.get("SYNAPSE_AGENT_ID", "").strip()
    if env:
        return env
    rc, out, _ = _run(["git", "-C", str(raiz), "config", "--get", "synapse.agent"])
    if rc == 0 and out.strip():
        return out.strip()
    ruta = Path(raiz) / ".git" / "synapse_agent"
    if ruta.exists():
        return ruta.read_text(encoding="utf-8", errors="replace").strip()
    return ""


def extraer_agentes(mensaje):
    """Ids declarados en trailers `Agent: <id>` del mensaje."""
    return [m.group(1) for m in RE_AGENTE.finditer(mensaje or "")]


def validar_agente_id(agent_id, datos):
    """Un agente concreto debe estar activo y autorizado."""
    if not agent_id:
        return ["no hay agente local: exportá SYNAPSE_AGENT_ID o ejecutá "
                "`git config synapse.agent <id>`"]
    permitidos = agentes_autorizados(datos)
    if agent_id not in permitidos:
        return [
            f"agente no autorizado: {agent_id!r}; debe estar activo y "
            f"autorizado en {REGISTRO.name}"
        ]
    return []


def validar_mensaje(mensaje, datos):
    """Todo commit debe declarar al menos un agente registrado."""
    ids = extraer_agentes(mensaje)
    if not ids:
        return ["falta el trailer 'Agent: <id>' en el mensaje de commit"]
    permitidos = agentes_autorizados(datos)
    errores = []
    for agent_id in ids:
        if agent_id not in permitidos:
            errores.append(
                f"agente no autorizado en el commit: {agent_id!r}; "
                f"debe estar activo en {REGISTRO.name}"
            )
    return errores


def _parse_name_status(salida):
    """Convierte `git diff --name-status` en dicts con estado/ruta/origen."""
    cambios = []
    for linea in (salida or "").splitlines():
        if not linea.strip():
            continue
        partes = linea.split("\t")
        if len(partes) < 2:
            continue
        estado = partes[0].strip()
        if estado[:1] in ("R", "C") and len(partes) >= 3:
            cambios.append({
                "estado": estado[:1],
                "origen": partes[1].strip().replace("\\", "/"),
                "ruta": partes[2].strip().replace("\\", "/"),
            })
        else:
            cambios.append({
                "estado": estado[:1],
                "origen": "",
                "ruta": partes[-1].strip().replace("\\", "/"),
            })
    return cambios


def cambios_staged(raiz=RAIZ):
    rc, out, err = _run(
        ["git", "-C", str(raiz), "diff", "--cached", "--name-status"],
        raiz=raiz,
    )
    if rc != 0:
        return None, [f"git diff --cached falló: {err.strip()}"]
    return _parse_name_status(out), []


def cambios_ci(base, raiz=RAIZ):
    rc, out, err = _run(
        ["git", "-C", str(raiz), "diff", "--name-status", f"{base}...HEAD"],
        raiz=raiz,
    )
    if rc != 0:
        return None, [f"git diff {base}...HEAD falló: {err.strip()}"]
    return _parse_name_status(out), []


def cargar_aprobaciones(ruta=APROBACIONES):
    """Carga y valida aprobaciones de cambios a tests."""
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [], [f"aprobaciones de tests no existen: {ruta}"]
    except json.JSONDecodeError as exc:
        return [], [f"aprobaciones de tests JSON inválido: {exc}"]

    if not isinstance(datos, dict):
        return [], ["aprobaciones_tests.json debe ser un objeto"]
    aprobaciones = datos.get("aprobaciones")
    if not isinstance(aprobaciones, list):
        return [], ["aprobaciones debe ser una lista"]

    errores = []
    for i, aprob in enumerate(aprobaciones):
        pref = f"aprobaciones[{i}]"
        if not isinstance(aprob, dict):
            errores.append(f"{pref} debe ser un objeto")
            continue
        if str(aprob.get("aprobado_por", "")).strip() != "Arquitecto":
            errores.append(f"{pref}.aprobado_por debe ser 'Arquitecto'")
        if not RE_FECHA.match(str(aprob.get("fecha", ""))):
            errores.append(f"{pref}.fecha debe ser YYYY-MM-DD")
        if not str(aprob.get("me", "")).strip():
            errores.append(f"{pref}.me es obligatorio")
        if not str(aprob.get("motivo", "")).strip():
            errores.append(f"{pref}.motivo es obligatorio")
        archivos = aprob.get("archivos")
        if not isinstance(archivos, list) or not archivos:
            errores.append(f"{pref}.archivos debe ser una lista no vacía")
        elif not all(isinstance(a, str) and a.strip() for a in archivos):
            errores.append(f"{pref}.archivos contiene rutas inválidas")
    return aprobaciones, errores


def validar_cambios_tests(cambios, aprobaciones):
    """Tests existentes inmutables; tests nuevos permitidos.

    Se protegen M/D/R/C de cualquier archivo bajo tests/ y cualquier
    conftest.py. Un test nuevo (A) no requiere aprobación: es el oráculo que
    exige el manual.
    """
    aprobados = set()
    for aprob in aprobaciones:
        for archivo in aprob.get("archivos", []):
            aprobados.add(archivo.replace("\\", "/"))

    errores = []
    for cambio in cambios:
        estado = cambio.get("estado", "")
        ruta = cambio.get("ruta", "")
        origen = cambio.get("origen", "")
        if not ruta.startswith("tests/"):
            continue
        if estado == "A" and Path(ruta).name != "conftest.py":
            continue
        if ruta not in aprobados:
            errores.append(
                f"test protegido modificado sin aprobación: {ruta} "
                f"(estado {estado}); agregá una entrada en "
                f"docs/gobernancia/aprobaciones_tests.json"
            )
        if origen and origen not in aprobados:
            errores.append(
                f"origen de test renombrado/copiado sin aprobación: {origen}"
            )
    return errores


def validar_mts(cambios):
    """Todo cambio de producción exige un plan_ME en el mismo cambio."""
    produccion = [c["ruta"] for c in cambios if es_produccion(c["ruta"])]
    if not produccion:
        return []
    planes = [
        c["ruta"] for c in cambios
        if c["ruta"].startswith("docs/plan_ME_") and c["ruta"].endswith(".md")
    ]
    if planes:
        return []
    return [
        "cambios de producción sin docs/plan_ME_*.md (MTS): "
        + ", ".join(produccion)
    ]


def commits_entre(base, raiz=RAIZ):
    rc, out, err = _run(
        ["git", "-C", str(raiz), "rev-list", "--no-merges", f"{base}..HEAD"],
        raiz=raiz,
    )
    if rc != 0:
        return None, [f"git rev-list {base}..HEAD falló: {err.strip()}"]
    return [linea.strip() for linea in out.splitlines() if linea.strip()], []


def mensaje_commit(sha, raiz=RAIZ):
    rc, out, err = _run(
        ["git", "-C", str(raiz), "log", "-1", "--format=%B", sha],
        raiz=raiz,
    )
    if rc != 0:
        return None, [f"git log {sha} falló: {err.strip()}"]
    return out, []


def es_ancestro(sha, ref, raiz=RAIZ):
    """True si sha ya existía antes del commit de activación."""
    rc, _, _ = _run(
        ["git", "-C", str(raiz), "merge-base", "--is-ancestor", sha, ref],
        raiz=raiz,
    )
    return rc == 0


def base_efectiva(base, datos, raiz=RAIZ):
    """Piso del rango validado en CI: nunca antes de `desde_commit`.

    # cumple Manual 9 §6.2: el gate mide lo que el propio gate pudo exigir.
    Las modificaciones a tests anteriores a la activación del registro no son
    verificables retroactivamente (no existía aprobación que pedir), así que un
    `--base` anterior a `desde_commit` no puede convertirlas en brechas.

    requiere: `base` ref/SHA existente y `datos` con `desde_commit` opcional.
    garantiza: `desde_commit` cuando `base` es su ancestro; `base` en otro caso.
    """
    desde = str(datos.get("desde_commit", "")).strip()
    if desde and base and es_ancestro(base, desde, raiz):
        return desde
    return base


def validar_commits_ci(base, datos, raiz=RAIZ):
    commits, errores = commits_entre(base, raiz)
    if commits is None:
        return errores
    desde = str(datos.get("desde_commit", "")).strip()
    for sha in commits:
        # Historia previa al registro: no se reescribe. Todo commit posterior
        # a desde_commit debe llevar trailer; esto evita bloquear PRs que
        # arrastran commits legítimos anteriores a la activación.
        if desde and es_ancestro(sha, desde, raiz):
            continue
        mensaje, err = mensaje_commit(sha, raiz)
        if mensaje is None:
            errores.extend(err)
            continue
        for error in validar_mensaje(mensaje, datos):
            errores.append(f"{sha[:8]}: {error}")
    return errores


def preparar_mensaje(archivo, raiz=RAIZ):
    """commit-msg: exige identidad local y agrega el trailer si falta."""
    datos, errores = cargar_registro(Path(raiz) / "docs" / "gobernancia" /
                                     "agentes_registrados.json")
    if errores:
        return errores
    agent_id = leer_agente_local(raiz)
    errores = validar_agente_id(agent_id, datos)
    if errores:
        return errores

    ruta = Path(archivo)
    texto = ruta.read_text(encoding="utf-8", errors="replace")
    declarados = extraer_agentes(texto)
    if declarados:
        if agent_id not in declarados:
            return [
                f"el mensaje declara {declarados} pero el agente local es "
                f"{agent_id!r}; corregí el trailer"
            ]
        return []

    if not texto.endswith("\n"):
        texto += "\n"
    texto += f"\nAgent: {agent_id}\n"
    with ruta.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(texto)
    return []


def _imprimir(resultado, errores, json_salida):
    datos = {
        "resultado": "PASS" if not errores else "FAIL",
        "errores": errores,
    }
    if json_salida:
        print(json.dumps(datos, ensure_ascii=False, indent=1))
    elif errores:
        print("FALLO: gobernanza de agentes")
        for error in errores:
            print(f"  - {error}")
    else:
        print(f"OK: {resultado}")
    return 0 if not errores else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Gate de registro y protocolo de agentes IA")
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--validar-registro", action="store_true")
    grupo.add_argument("--validar-agente", metavar="ID")
    grupo.add_argument("--staged", action="store_true")
    grupo.add_argument("--ci", action="store_true")
    grupo.add_argument("--preparar-mensaje", metavar="ARCHIVO")
    parser.add_argument("--base", default="HEAD~1")
    parser.add_argument("--raiz", default=str(RAIZ))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    raiz = Path(args.raiz).resolve()
    registro = raiz / "docs" / "gobernancia" / "agentes_registrados.json"
    aprobaciones_ruta = raiz / "docs" / "gobernancia" / "aprobaciones_tests.json"

    if args.preparar_mensaje:
        errores = preparar_mensaje(args.preparar_mensaje, raiz)
        return _imprimir("commit-msg", errores, args.json)

    datos, errores = cargar_registro(registro)
    if errores:
        return _imprimir("registro", errores, args.json)

    if args.validar_registro:
        return _imprimir("registro", [], args.json)

    if args.validar_agente:
        errores = validar_agente_id(args.validar_agente.strip(), datos)
        return _imprimir("agente", errores, args.json)

    if args.staged:
        agent_id = leer_agente_local(raiz)
        errores = validar_agente_id(agent_id, datos)
        cambios, err_cambios = cambios_staged(raiz)
        errores.extend(err_cambios)
        if cambios is not None:
            aprobaciones, err_aprob = cargar_aprobaciones(aprobaciones_ruta)
            errores.extend(err_aprob)
            errores.extend(validar_cambios_tests(cambios, aprobaciones))
            errores.extend(validar_mts(cambios))
        return _imprimir("staged", errores, args.json)

    # --ci
    base = base_efectiva(args.base, datos, raiz)
    errores = validar_commits_ci(base, datos, raiz)
    cambios, err_cambios = cambios_ci(base, raiz)
    errores.extend(err_cambios)
    if cambios is not None:
        aprobaciones, err_aprob = cargar_aprobaciones(aprobaciones_ruta)
        errores.extend(err_aprob)
        errores.extend(validar_cambios_tests(cambios, aprobaciones))
        errores.extend(validar_mts(cambios))
    return _imprimir("ci", errores, args.json)


if __name__ == "__main__":
    sys.exit(main())

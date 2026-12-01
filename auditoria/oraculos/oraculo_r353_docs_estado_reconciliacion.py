#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Oráculo ME r353 — Verifica reconciliación documental
import os
import sys
import subprocess

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

def _run(cmd, cwd=RAIZ):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd, env=env)
    return r.returncode, r.stdout + r.stderr

fallos = []

# 1. Verificar que PLAN_MAESTRO_INDUSTRIAL.md §3.1/3.2 refleja estado real
print("[1] Verificando Plan Maestro §3 reconciliado...")
rc, out = _run([sys.executable, "-c", """
import sys
with open("docs/gobernancia/PLAN_MAESTRO_INDUSTRIAL.md", "r", encoding="utf-8") as f:
    lines = f.read().splitlines()

def exigir_linea(etiqueta, *fragmentos):
    for linea in lines:
        if all(frag in linea for frag in fragmentos):
            return
    print(f"FALTA: ninguna linea de la seccion 3 contiene {etiqueta}: {fragmentos}")
    sys.exit(1)

# Encabezados de frente con su estado real; el glifo debe estar en la MISMA
# linea, no en cualquier parte del documento.
exigir_linea("Frente A CERRADO", "#### Frente A", "CERRADO", "✅")
exigir_linea("Frente B 4 de 4", "#### Frente B", "4 de 4", "✅")
exigir_linea("Frente D 3 de 3", "#### Frente D", "3 de 3", "✅")
exigir_linea("r252 CERRADO", "r252_bootstrap_parity", "CERRADO", "✅")
# Criterios 1-6 reconciliados como cumplidos en su propia fila.
for n in ("1", "2", "3", "4", "5", "6"):
    exigir_linea(f"Criterio {n}", f"| {n} |", "✅")
print("Plan Maestro seccion 3 reconciliado OK")
"""])

if rc != 0:
    fallos.append(f"Plan Maestro §3 no reconciliado: {out}")

# 2. Verificar 4 reportes creados
print("[2] Verificando reportes R299b, R323b, R333, R334...")
for reporte in ["R299b.md", "R323b.md", "R333.md", "R334.md"]:
    ruta = os.path.join(RAIZ, "docs", "reportes", reporte)
    if not os.path.exists(ruta):
        fallos.append(f"Reporte faltante: {reporte}")

# 3. Verificar r335 archivado
print("[3] Verificando r335 archivado...")
if os.path.exists(os.path.join(RAIZ, "docs", "plan_ME_r335_suite_reparacion.md")):
    fallos.append("r335 no archivado (sigue en docs/)")
if not os.path.exists(os.path.join(RAIZ, "docs", "historial", "plan_ME_r335_suite_reparacion.md")):
    fallos.append("r335 no encontrado en docs/historial/")

# 4. Verificar verificar_manuales.py --todo PASS
print("[4] Ejecutando verificar_manuales.py --todo...")
rc, out = _run([sys.executable, "auditoria/verificar_manuales.py", "--todo"])
if rc != 0:
    fallos.append(f"verificar_manuales.py --todo falló: {out}")

# 5. Verificar plan_maestro_deudas.md actualizado
print("[5] Verificando plan_maestro_deudas.md...")
rc, out = _run([sys.executable, "-c", """
import sys
with open("docs/plan_maestro_deudas.md", "r", encoding="utf-8") as f:
    content = f.read()
checks = ["R335 / ME r335_suite_reparacion (ARCHIVADO", "R299b.md`:", "R323b.md`:", "R333.md`:", "R334.md`:"]
for check in checks:
    if check not in content:
        print(f"FALTA en plan_maestro_deudas.md: {check}")
        sys.exit(1)
print("plan_maestro_deudas.md actualizado OK")
"""])

if rc != 0:
    fallos.append(f"plan_maestro_deudas.md no actualizado: {out}")

# 6. Verificar que MEMORIA_PROYECTO.md cerro r353 con el hash real (sin `xxx`)
print("[6] Verificando MEMORIA_PROYECTO.md (hash real de r353)...")
rc, out = _run([sys.executable, "-c", """
import re
import sys
with open("MEMORIA_PROYECTO.md", "r", encoding="utf-8") as f:
    lineas = f.read().splitlines()
halladas = [l for l in lineas if "r353_docs_estado_reconciliacion" in l]
if not halladas:
    print("FALTA: MEMORIA no contiene la entrada r353_docs_estado_reconciliacion")
    sys.exit(1)
linea = halladas[0]
if "`xxx`" in linea:
    print("MEMORIA conserva el placeholder `xxx` en r353")
    sys.exit(1)
if not re.search(r"r353_docs_estado_reconciliacion` CERRADO \u2014 commit `[0-9a-f]{7,40}`", linea):
    print("MEMORIA no declara el hash de commit de r353")
    sys.exit(1)
print("MEMORIA r353 con hash real OK")
"""])

if rc != 0:
    fallos.append(f"MEMORIA_PROYECTO.md no cerro r353: {out}")

if fallos:
    for f in fallos:
        print(f"[FAIL] {f}")
    print("FAIL")
    sys.exit(1)

print("[OK] r353: Plan Maestro reconciliado, 4 reportes creados, r335 archivado, manuales PASS, deudas actualizadas, memoria cerrada")
sys.exit(0)
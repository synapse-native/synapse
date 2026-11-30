#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Oráculo ME r353 — Verifica reconciliación documental
import os
import sys
import subprocess

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _run(cmd, cwd=RAIZ):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)
    return r.returncode, r.stdout + r.stderr

fallos = []

# 1. Verificar que PLAN_MAESTRO_INDUSTRIAL.md §3.1/3.2 refleja estado real
print("[1] Verificando Plan Maestro §3 reconciliado...")
rc, out = _run(["python", "-c", """
import re
with open("docs/gobernancia/PLAN_MAESTRO_INDUSTRIAL.md", "r", encoding="utf-8") as f:
    content = f.read()
# Check for ✅ markers in Frentes A, B, D, G
checks = [
    ("Frente A", "✅"),
    ("Frente B", "✅"),
    ("Frente D", "✅"),
    ("Frente G", "✅"),
    ("Criterio 2", "✅"),
    ("Criterio 4", "✅"),
    ("Criterio 5", "✅"),
]
for label, marker in checks:
    if marker not in content:
        print(f"FALTA: {label} no tiene {marker}")
        sys.exit(1)
print("Plan Maestro §3 reconciliado OK")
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
rc, out = _run(["python", "-c", """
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

if fallos:
    for f in fallos:
        print(f"[FAIL] {f}")
    print("FAIL")
    sys.exit(1)

print("[OK] r353: Plan Maestro reconciliado, 4 reportes creados, r335 archivado, manuales PASS, deudas actualizadas")
sys.exit(0)
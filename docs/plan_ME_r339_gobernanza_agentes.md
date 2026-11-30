# Plan ME r339 — Registro obligatorio y gates de agentes IA

## Objetivo

Convertir la gobernanza de agentes en un gate ejecutable: ningún agente de IA
puede commitear sin id activo, trailer `Agent: <id>`, tests protegidos con
aprobación explícita y plan MTS cuando toca producción. No se modifica
producción ni se reescriben tests existentes.

## Requisitos

requisito: Manual 9 §6.2
texto: "El pipeline de CI/CD ejecuta automáticamente:"
implementacion: Se agrega el job `gobernanza-agentes` a `.github/workflows/ci-tests.yml`; valida el registro, los trailers `Agent:` de los commits del PR y la inmutabilidad de tests. `pre-commit` y `commit-msg` aplican el mismo gate en local.
oraculo: tests/auditoria/test_verificar_agentes.py

requisito: Manual 1 §7.4
texto: "Para considerar cualquier nuevo módulo, característica o refactorización como **completada y lista para producción**, el código debe superar los siguientes controles innegociables:"
implementacion: `auditoria/verificar_agentes.py` falla cerrado si falta registro, trailer, aprobación de tests o plan MTS. `scripts/enable_branch_protection.ps1` exige `gobernanza-agentes` y elimina el bypass de administradores en `main` y `release/**`.
oraculo: tests/auditoria/test_verificar_agentes.py

criterio_cierre: `pytest tests/auditoria/test_verificar_agentes.py -q` verde; `python auditoria/verificar_agentes.py --validar-registro` PASS; `python auditoria/contrastar.py --plan docs/plan_ME_r339_gobernanza_agentes.md` PASS; `python auditoria/alineacion.py --verificar --me r339_gobernanza_agentes` sin brechas; `python auditoria/verificar_alineacion.py` 0 brechas.

produccion_modificada: ninguna. Este ME solo agrega gates, registro, hooks, CI y documentación de gobernanza. No toca `nucleo/`, `runtime/`, `opensyn/` ni tests existentes.

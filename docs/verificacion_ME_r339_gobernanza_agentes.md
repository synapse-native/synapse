# Verificación ME r339 — Registro obligatorio y gates de agentes IA

## Resultado

**CUMPLE.**

Manual 9 §6.2 — R1 CUMPLE (job `gobernanza-agentes` en CI, hooks locales
  `pre-commit`/`commit-msg`, y `auditoria/verificar_agentes.py` con 21 tests
  verdes; el oráculo se ejecutó en release, no se declaró).

Manual 1 §7.4 — R2 CUMPLE (el gate falla cerrado ante agente no registrado,
  trailer ausente, test existente sin aprobación y producción sin plan MTS;
  branch protection exige `gobernanza-agentes` y no admite bypass).

## Requisitos verificados

| Requisito | Implementación | Oráculo | Resultado |
|---|---|---|---|
| Manual 9 §6.2 — “El pipeline de CI/CD ejecuta automáticamente:” | Job `gobernanza-agentes` en `.github/workflows/ci-tests.yml`; `pre-commit` y `commit-msg` en local | `tests/auditoria/test_verificar_agentes.py` | PASS |
| Manual 1 §7.4 — cierre solo con controles innegociables | `auditoria/verificar_agentes.py` falla cerrado; branch protection exige `gobernanza-agentes` | `tests/auditoria/test_verificar_agentes.py` | PASS |

## Evidencia ejecutada

Worktree limpio en `b50cac2` con solo los archivos de r339 (el worktree
principal tiene cambios staged de r293 de otro agente; no se tocaron):

```text
pytest tests/auditoria/test_verificar_agentes.py -q
21 passed

python auditoria/verificar_agentes.py --validar-registro
OK: registro

python auditoria/verificar_agentes.py --validar-agente opencode
OK: agente

python auditoria/verificar_agentes.py --staged
OK: staged

python auditoria/verificar_agentes.py --ci --base b50cac2ef711687e8cc4cca64fa108d50ca64c65
OK: ci

python auditoria/contrastar.py --plan docs/plan_ME_r339_gobernanza_agentes.md
Evaluando 2 requisitos...
Oráculo ejecutado (release): tests/auditoria/test_verificar_agentes.py
Todos los chequeos de contrastar pasaron correctamente.

python auditoria/alineacion.py --verificar --me r339_gobernanza_agentes
[OK] sin cambios que verificar

python auditoria/verificar_alineacion.py
RESULTADO: SIN BRECHAS — trazabilidad verificada

python auditoria/verificar_manuales.py --todo
[OK] manuales: encoding, nombres, indice, citas e informativos verificados
```

## Cobertura del gate

- Registro obligatorio: id activo y autorizado en
  `docs/gobernancia/agentes_registrados.json`.
- Identidad: trailer `Agent: <id>` en cada commit posterior a `desde_commit`.
- Tests: `M/D/R/C` bajo `tests/` y cualquier `conftest.py` requieren aprobación
  del Arquitecto; un test nuevo `A` no la requiere.
- MTS: cambios de producción exigen `docs/plan_ME_*.md` en el mismo cambio.
- CI: PR a `main`, `develop` y `release/**`; base calculada con
  `github.base_ref`, no con `origin/main` fijo.
- Branch protection: `scripts/enable_branch_protection.ps1` corregido
  (`$null`, `bypass_actors: []`, `main` + `release/**`, `gobernanza-agentes`
  entre los checks requeridos).

## Observación de worktree compartido

En el worktree principal hay cambios staged de r293 de otro agente. Al ejecutar
`verificar_agentes.py --staged` allí, el gate bloquea correctamente los tests
`tests/opensyn/test_installer.py`, `test_memoria_cifrada_comportamiento.py`,
`test_pipeline_multiagente_comportamiento.py` y
`test_validation_loop_comportamiento.py` porque están modificados sin
aprobación. No se tocaron esos archivos: es el gate funcionando, no un fallo de
r339.

## Estado operativo

- Ruleset `governance-protection` id `28359918` aplicado en `main` y
  `release/**`: `enforcement=active`, `bypass_actors=[]`,
  `current_user_can_bypass=never`, 30 checks requeridos, PR con 1 aprobación,
  code owner review, última push aprobada y rama lineal.
- `.github/CODEOWNERS` apunta al Arquitecto `@gedeon1972-svg`; ya no queda el
  placeholder `@synapse-architect`.
- La observación del worktree compartido quedó resuelta cuando r293 se integró
  con su aprobación de tests; el gate bloqueó correctamente mientras faltaba.

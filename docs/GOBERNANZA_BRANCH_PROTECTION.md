# BRANCH PROTECTION — Cierre del bypass por push directo (H3)

## Problema

Todos los gates locales se pueden saltar con `--no-verify`, y el CI solo
bloquea en `pull_request` → `main`. Un push directo a `main` o `release/*`
integra código sin que NINGÚN gate corra de forma bloqueante sobre él.
`CODEOWNERS` existe pero es consultivo sin branch protection con revisión
requerida.

## Configuración requerida (GitHub → Settings → Branches → Add rule)

Aplicar a `main` y a `release/**`:

| Regla | Valor |
|-------|-------|
| Require a pull request before merging | ✅ (o, mínimo, los checks de abajo como requeridos) |
| Require review from Code Owners | ✅ (usa `.github/CODEOWNERS`: auditoria/, tests/, manuales/, gobernancia/, workflows/, hooks/, AGENTS.md, MEMORIA) |
| Require status checks to pass | ✅ |
| Checks requeridos | `lint-and-check`, `test (os, py)` (9 combinaciones), `suite-rapida (shard)` (6), `bootstrap (3.11)`, `suite-ratchet`, `matriz-compilacion`, `fuzz`, `benchmark`, `calidad-tests`, `trazabilidad-codigo`, `manuales-integridad`, `lectura-previa`, `gobernanza-agentes`, `auditoria`, `contratos`, `mts-contraste`, `alineacion` |
| Require branches to be up to date | ✅ |
| Do not allow bypassing the settings | ✅ (`bypass_actors: []`, sin excepción para administradores) |
| Restrict force pushes / deletions | ✅ |
| Require linear history | ✅ |

## Aplicación automatizada

`scripts/enable_branch_protection.ps1` ya existe en el repo; verificar que:
1. Usa `X-GitHub-Api-Version: 2022-11-28` (error 400 si no — MEMORIA §2.3).
2. Declara TODOS los checks de la tabla como `required_status_checks.context`.
3. Usa `bypass_actors: []` y `enforcement: active` — sin esto, un administrador
   puede reabrir el hueco H3.
4. Incluye `deletion`, `non_fast_forward` y `required_linear_history`.

## Estado aplicado (2026-11-29)

Ruleset `governance-protection` id `28359918`, `enforcement: active`, target
`main` + `release/**`, `bypass_actors: []` y `current_user_can_bypass: never`.
Incluye 30 checks requeridos, PR con 1 aprobación, revisión de code owner,
`require_last_push_approval`, `required_linear_history`, `deletion` y
`non_fast_forward`. Aplicado con `gh` admin y verificado por API.

## Cadena resultante (defensa en profundidad)

```
commit local      → pre-commit (alineación + agente + tests + MTS)
                    commit-msg (trailer Agent: <id>)
push / PR         → CI bloqueante: test + fuzz + gobernanza-agentes + gates MTS
merge             → branch protection: checks requeridos + CODEOWNERS + sin bypass
```

Con las tres capas activas no existe vía de integración sin verificación:
`--no-verify` lo cubre el CI, y el push directo lo cubre el branch protection.

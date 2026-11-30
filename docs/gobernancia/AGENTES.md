# REGISTRO Y PROTOCOLO DE AGENTES IA

> Documento informativo. La fuente de verdad es `docs/manuales/`.

Este documento mecaniza una regla de gobernanza: **ningún agente de IA puede
trabajar en este repositorio sin estar registrado, identificado y sujeto a los
mismos gates que un humano**. No crea requisitos de lenguaje ni de producto;
hace cumplir los manuales, el MTS y las reglas de tests.

## 1. Regla única

Un agente de IA solo puede leer, proponer cambios o commitear si cumple las
cuatro condiciones:

1. Está listado en `docs/gobernancia/agentes_registrados.json` con
   `estado: activo` y `autorizado: true`.
2. Se identifica en cada commit con el trailer `Agent: <id>`.
3. Ejecuta el protocolo de `AGENTS.md` y el MTS (`docs/gobernancia/METODO_TRABAJO.md`):
   plan, lectura registrada, expediente, oráculos, gates y documentación.
4. No modifica tests existentes sin una aprobación explícita del Arquitecto en
   `docs/gobernancia/aprobaciones_tests.json`.

Si falta cualquiera de las cuatro, el commit no entra. No hay excepción por
`--no-verify`: el CI y la protección de rama son la última palabra.

## 2. Alta, suspensión y revocación

- El registro es una fuente de verdad versionada y protegida por
  `.github/CODEOWNERS`.
- **Un agente no puede auto-registrarse.** El alta, la suspensión o la
  revocación las hace el Arquitecto o un humano autorizado mediante PR.
- Un agente `historico`, `suspendido` o `revocado` no puede commitear aunque
  tenga el trailer correcto.
- La revocación es técnica: se cambia el registro y, si hace falta, se retira
  el permiso del bot en GitHub.

## 3. Identificación local

El agente debe declarar su id de una de estas formas, en orden de prioridad:

1. Variable de entorno `SYNAPSE_AGENT_ID`.
2. Configuración local del repo: `git config synapse.agent <id>`.
3. Archivo local `.git/synapse_agent` (no versionado).

El bootstrap recomendado es:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/agent_bootstrap.ps1 -AgentId opencode
```

Ese script valida el id contra el registro, configura `synapse.agent` e instala
`core.hooksPath=scripts/githooks`. El agente sigue obligado a comprobar que su
id está activo antes de empezar.

## 4. Trailer de commit

Cada commit debe incluir una línea:

```text
Agent: <id>
```

El hook `commit-msg` la agrega automáticamente si falta, usando la identidad
local. Si el mensaje ya declara otro agente, el commit se bloquea. El CI
rechaza cualquier commit sin trailer o con un id no autorizado.

`desde_commit` en el registro marca el commit de activación (`b50cac2`). Los
commits anteriores se consideran historia y no se reescriben; **todo commit
posterior debe llevar trailer**. No es una excepción para agentes: es la
frontera de migración para no invalidar el historial ya integrado.

## 5. Tests inmutables

La regla 5 de gobernanza y el Manual 1 §7.4 exigen tests sin regresiones. El
gate distingue:

- **Test nuevo (`A`)**: permitido; es el oráculo que exige el Manual 2 §12.
- **Test existente modificado, borrado, renombrado o copiado**: bloqueado
  salvo aprobación explícita.
- **`tests/conftest.py`**: protegido siempre, incluso si es nuevo.

La aprobación se registra en `docs/gobernancia/aprobaciones_tests.json`:

```json
{
  "aprobaciones": [
    {
      "me": "r339_gobernanza_agentes",
      "fecha": "2026-11-27",
      "aprobado_por": "Arquitecto",
      "archivos": ["tests/auditoria/test_ejemplo.py"],
      "motivo": "El test afirmaba el comportamiento anterior y el manual cambió."
    }
  ]
}
```

Sin esa entrada, `verificar_agentes.py` falla. El archivo de aprobaciones está
protegido por CODEOWNERS: un agente no puede aprobarse a sí mismo.

## 6. Capas de cumplimiento

| Capa | Qué bloquea |
|---|---|
| `commit-msg` | Commit sin trailer o con agente no autorizado. |
| `pre-commit` | Agente local no registrado, tests protegidos sin aprobación, producción sin plan MTS. |
| CI `gobernanza-agentes` | Commits del PR sin trailer, tests sin aprobación, producción sin plan. |
| CI `mts-contraste` / `alineacion` | Plan sin oráculo, cita fabricada, evidencia ausente. |
| Branch protection | Merge sin checks requeridos, sin revisión de CODEOWNERS o con bypass de admin. |

## 7. Agentes registrados

| id | Nombre | Estado | Autorizado | Nota |
|---|---|---|---|---|
| `opencode` | opencode | activo | sí | Agente CLI de opencode. |
| `codebuff` | Codebuff | activo | sí | Identificado en r331 (`b61bb60`). |
| `synapse-agent` | Synapse Agent | histórico | no | Requiere reautorización del Arquitecto. |

Un agente nuevo no se agrega a esta tabla por conveniencia: se abre un PR de
gobernanza con la justificación, el alcance y la aceptación del protocolo.

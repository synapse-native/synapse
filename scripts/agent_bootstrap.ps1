# ============================================================================
# agent_bootstrap.ps1 — Identidad local obligatoria para agentes IA
# ============================================================================
# Uso:
#   powershell -ExecutionPolicy Bypass -File scripts/agent_bootstrap.ps1 -AgentId opencode
#
# Valida el id contra docs/gobernancia/agentes_registrados.json, configura
# `synapse.agent`, instala core.hooksPath=scripts/githooks y comprueba que el
# gate de agentes esté operativo. No registra agentes nuevos: el alta es una
# decisión del Arquitecto vía PR sobre el registro.
# ============================================================================

param(
    [Parameter(Mandatory = $true)]
    [string]$AgentId
)

$ErrorActionPreference = "Stop"

$RepoRoot = git rev-parse --show-toplevel 2>$null
if (-not $RepoRoot) {
    throw "No se pudo determinar la raiz del repositorio."
}
Set-Location $RepoRoot

$Python = if (Test-Path ".venv\Scripts\python.exe") {
    ".venv\Scripts\python.exe"
} else {
    "python"
}

& $Python "auditoria/verificar_agentes.py" --validar-agente $AgentId
if ($LASTEXITCODE -ne 0) {
    throw "El agente '$AgentId' no esta activo y autorizado en docs/gobernancia/agentes_registrados.json."
}

git config synapse.agent $AgentId
if ($LASTEXITCODE -ne 0) {
    throw "No se pudo configurar git config synapse.agent."
}

git config core.hooksPath scripts/githooks
if ($LASTEXITCODE -ne 0) {
    throw "No se pudo configurar core.hooksPath."
}

& $Python "auditoria/verificar_agentes.py" --validar-registro
if ($LASTEXITCODE -ne 0) {
    throw "El registro de agentes no es valido."
}

Write-Host ""
Write-Host "OK: agente '$AgentId' configurado."
Write-Host "  git config synapse.agent = $AgentId"
Write-Host "  core.hooksPath = scripts/githooks"
Write-Host "  Los commits agregaran el trailer 'Agent: $AgentId'."
Write-Host "  Protocolo: docs/gobernancia/AGENTES.md"

# Habilita branch protection en main y release/** con los checks requeridos.
#
# Usa GitHub Repository Rules API (protección de ramas moderna).
# Requiere: gh CLI autenticado (gh auth login) con permisos de admin en el repo.
#
# Uso (PowerShell):  .\scripts\enable_branch_protection.ps1

$ErrorActionPreference = "Stop"

# 0. Helper: API version constant
$API_VERSION = "2022-11-28"

# Checks requeridos. Los jobs con matrix se referencian por su nombre real de
# check run: "job (valor1, valor2)". Requerir solo "test" o "suite-rapida"
# dejaria el gate insatisfacible (el check nunca coincide).
$requiredChecks = @(
    @{ context = "lint-and-check" }
    @{ context = "suite-ratchet" }
    @{ context = "matriz-compilacion" }
    @{ context = "fuzz" }
    @{ context = "benchmark" }
    @{ context = "calidad-tests" }
    @{ context = "trazabilidad-codigo" }
    @{ context = "manuales-integridad" }
    @{ context = "lectura-previa" }
    @{ context = "gobernanza-agentes" }
    @{ context = "auditoria" }
    @{ context = "contratos" }
    @{ context = "mts-contraste" }
    @{ context = "alineacion" }
)
foreach ($runnerOs in @("ubuntu-latest", "windows-latest", "macos-latest")) {
    foreach ($pyVersion in @("3.10", "3.11", "3.12")) {
        $requiredChecks += @{ context = "test ($runnerOs, $pyVersion)" }
    }
}
foreach ($shard in @("unit", "integration", "auditoria", "opensyn", "syquex", "e2e")) {
    $requiredChecks += @{ context = "suite-rapida ($shard)" }
}
$requiredChecks += @{ context = "bootstrap (3.11)" }

# 1. Resolver el repo
$repo = gh repo view --json nameWithOwner -q .nameWithOwner
if (-not $repo) { throw "No se pudo resolver el repo (¿gh auth login?)" }
$owner, $repoName = $repo -split "/"

# 2. Listar rulesets existentes para "branch" target
$allRulesets = gh api "repos/$repo/rulesets" --method GET -H "X-GitHub-Api-Version: $API_VERSION" | ConvertFrom-Json -ErrorAction SilentlyContinue
$mainRulesetId = $null
if ($allRulesets -and $allRulesets.rulesets) {
    foreach ($rs in $allRulesets.rulesets) {
        if ($rs.source -eq $repo -and $rs.target -eq "branch") {
            $mainRulesetId = $rs.id
            break
        }
    }
}

# 3. Construir el ruleset (crea o reemplaza)
if ($mainRulesetId) {
    Write-Host "Actualizando ruleset existente (id=$mainRulesetId)..."
    $uri = "repos/$repo/rulesets/$mainRulesetId"
    $method = "PUT"
} else {
    Write-Host "Creando nuevo ruleset para main y release/**..."
    $uri = "repos/$repo/rulesets"
    $method = "POST"
}

# NOTA: La API de rulesets requiere todos los parámetros de pull_request si se envía el bloque.
#       No permite parciales. Aquí se envían todos con valores correctos.
$payload = @{
    name          = "governance-protection"
    target        = "branch"
    enforcement   = "active"
    bypass_actors = @()
    conditions    = @{
        ref_name = @{
            include = @("refs/heads/main", "refs/heads/release/**")
            exclude = @()
        }
    }
    rules = @(
        @{
            type       = "required_status_checks"
            parameters = @{
                strict_required_status_checks_policy = $true
                required_status_checks = $requiredChecks
            }
        }
        @{
            type       = "pull_request"
            parameters = @{
                require_code_owner_review          = $true
                dismiss_stale_reviews_on_push      = $true
                required_approving_review_count     = 1
                require_last_push_approval         = $true
                required_review_thread_resolution  = $true
                allowed_merge_methods              = @("merge", "squash", "rebase")
                require_extra_approval_for_unattributed_changes = $true
                dismissal_restriction              = @{ enabled = $false; allowed_actors = @() }
                required_reviewers                 = @()
            }
        }
        @{
            type       = "non_fast_forward"
        }
        @{
            type       = "deletion"
        }
        @{
            type       = "required_linear_history"
        }
    )
} | ConvertTo-Json -Depth 10

# 4. Escribir JSON sin BOM ni escapes de PowerShell (Out-File escapa; usar WriteAllText)
$tmp = Join-Path $env:TEMP "synapse_ruleset.json"
[System.IO.File]::WriteAllText($tmp, $payload)

Write-Host "Aplicando reglas de protección a $repo (main + release/**)..."
gh api "$uri" --method $method `
    -H "Accept: application/vnd.github+json" `
    -H "X-GitHub-Api-Version: $API_VERSION" `
    --input $tmp

Write-Host "✅ Branch protection activada en main y release/** con bypass_actors vacío."
Write-Host "   Checks requeridos: lint-and-check, test (9 combinaciones), suite-rapida (6 shards),"
Write-Host "   bootstrap (3.11), suite-ratchet, matriz-compilacion, fuzz, benchmark, calidad-tests,"
Write-Host "   trazabilidad-codigo, manuales-integridad, lectura-previa, gobernanza-agentes,"
Write-Host "   auditoria, contratos, mts-contraste, alineacion."
Write-Host "   Exige 1 revisión, code owner review, última push aprobada y rama lineal."
Write-Host "⚠️  Recuerda fijar el equipo/handle real en .github/CODEOWNERS (hoy: @synapse-architect)."

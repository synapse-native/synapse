#!/usr/bin/env bash
# ============================================================================
# Instala los git hooks de auditoría (gate de alineación con los manuales).
#
# Uso:  bash scripts/githooks/instalar_hooks.sh
#
# Configura core.hooksPath=scripts/githooks para que git ejecute pre-commit y
# commit-msg en cada commit. La config es LOCAL del repo (no se comparte ni se
# sobreescribe por clones). El CI (.github/workflows/ci-tests.yml jobs
# 'auditoria' y 'gobernanza-agentes') aplica los mismos gates de forma
# infalible en cada push/PR, así que saltar el hook local con --no-verify no
# evita el cumplimiento.
# ============================================================================

set -euo pipefail
RAIZ=$(git rev-parse --show-toplevel)

for hook in pre-commit commit-msg; do
    if [ ! -f "$RAIZ/scripts/githooks/$hook" ]; then
        echo "❌ scripts/githooks/$hook no existe" >&2
        exit 1
    fi
done

git config core.hooksPath scripts/githooks

AGENTE=$(git config --get synapse.agent || true)
if [ -z "$AGENTE" ]; then
    echo ""
    echo "⚠️  Hooks instalados, pero no hay agente configurado."
    echo "   Ejecutá: powershell -File scripts/agent_bootstrap.ps1 -AgentId <id>"
    echo "   Sin identidad registrada, pre-commit y commit-msg bloquean commits."
    exit 0
fi

echo "Agente local: $AGENTE"
if bash "$RAIZ/scripts/githooks/pre-commit"; then
    echo ""
    echo "✅ Hooks instalados (core.hooksPath=scripts/githooks)."
    echo "   pre-commit: alineación + registro de agente + tests protegidos."
    echo "   commit-msg: trailer Agent: $AGENTE."
else
    echo "⚠️  Hook instalado pero la verificación de prueba detectó brechas."
    echo "   Resuélvelas antes del siguiente commit."
fi

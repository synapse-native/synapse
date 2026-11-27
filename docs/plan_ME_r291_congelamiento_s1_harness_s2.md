# Plan ME r291 — Congelamiento de S1 y harness S2

## Objetivo
Primera rebanada de H-PARIDAD-S1-S2: declarar S1 congelado y dar al harness un
resolutor canónico que use S2 por defecto, con S1 sólo por variable explícita.

## Requisitos

requisito: Manual 9 §6.2
texto: La suite debe ejecutarse contra el compilador nativo de producción.
implementacion: `resolver_compilador_canonico` y el fixture `compilador_canonico` prefieren `dist/bin/synapse.exe`/`synapse.exe`; S1 requiere `SYNAPSE_COMPILADOR=S1`.
oraculo: tests/auditoria/test_r291_compilador_canonico.py

requisito: Manual 1 §7.4
texto: La definición de terminado exige paridad y una única fuente viva.
implementacion: `AGENTS.md` y `GUIA_DE_GOBERNANZA.md` declaran el congelamiento de `compilador/*.py`.
oraculo: tests/auditoria/test_r291_compilador_canonico.py

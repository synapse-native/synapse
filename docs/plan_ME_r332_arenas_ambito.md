# Plan ME r332 — Arenas por Ámbito (D-1, Manual 4 §3)

## Objetivo
Implementar arenas por ámbito (bump allocator O(1)) en runtime C y Syquex, con contratos y tests.

## Requisito
Manual 4 §3 — Arenas por Ámbito: asignación contigua, liberación O(1) al salir del ámbito, sin fragmentación.

## Archivos
- runtime/core/arena.c (nuevo) — bump allocator, arena_create, arena_alloc, arena_free, arena_reset
- runtime/core/arena.h (nuevo) — declaraciones
- syquex/arena.syq (nuevo) — wrappers Syquex
- tests/syquex/test_arena_scope.py (nuevo) — tests de alcance y liberación

## Implementacion
Bump allocator sobre bloque contiguo; arena se libera en masa al salir del bloque. Contratos requiere/garantiza en todas las funciones públicas. Sin GC.

## Oraculo
- tests/syquex/test_arena_scope.py — 100% pass, 0 fugas
- verificar_contratos.py --estricto → 0 deuda
- alineacion.py --verificar --me r332_arenas_ambito → 0 brechas
- contrastar.py --plan docs/plan_ME_r332_arenas_ambito.md → PASS

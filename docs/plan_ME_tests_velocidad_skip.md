# Plan ME — Tests: Velocidad y Skips (Pendiente)

## Objetivo
Reducir tiempo de suite y skips (246) sin modificar tests (inmutables).

## Fases
1. Extender caché de objetos (r281) a todos los paths de test (conftest).
2. Bootstrap automático de artefactos en conftest (synapse_stage2, dist/bin).
3. Toolchain bundled completo (r236/r237) para eliminar skips por gcc.
4. CI con dependencias opcionales (wat2wasm, playwright, chromium).
5. Servidores mock para tests de IA (llama-server :8088).
6. Convertir TDD skips a pytest.fail para features en roadmap activo.
7. Integrar verificar_suite --medir en CI (H-R279-1).
8. Markers @pytest.mark.slow para separar tests de compilación.

## Gates
- verificar_suite (composición + ratchet)
- verificar_alineacion 0 brechas
- contrastar.py PASS

## Registro
Pendiente en MEMORIA_PROYECTO.md; requiere aprobación del Arquitecto para iniciar.

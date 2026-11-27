# Plan ME r337 — Smoke de release con plataforma explícita

## Objetivo
Cerrar la parte silenciosa de H-R276-2: el smoke de macOS podía pasar sin
ejecutar el binario porque el gate autodetectaba el host del runner.

## Requisitos

requisito: Manual 9 §6.1
texto: El release se verifica sobre el artefacto distribuido en cada plataforma.
implementacion: El workflow pasa `--plataforma` de la matriz al gate y el smoke deja de autodetectarse.
oraculo: tests/auditoria/test_r337_release_plataforma.py

requisito: Manual 9 §6.3
texto: Cada plataforma verifica integridad y firmas antes de publicar.
implementacion: La matriz conserva el gate y ahora ejecuta el smoke real en la plataforma declarada.
oraculo: tests/auditoria/test_r337_release_plataforma.py

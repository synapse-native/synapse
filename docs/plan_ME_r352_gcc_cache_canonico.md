# Plan ME r352 — Normalizar `_gcc_exe` para que el caché de objetos acierte

## Objetivo

Eliminar la penalización de **60× en compilación** (172s → 2s) causada porque el caché de objetos del runtime **nunca acierta** sin `SYNAPSE_GCC_PATH`. S2 resuelve gcc por cercanía (`..\\..\\toolchain_gcc12\\...`) y compara esa ruta relativa contra la ruta canónica almacenada en el sidecar SHA-256; el `strcmp` falla y cada compilación trivial recompila sqlite3 + runtime.

## Causa raíz

`nucleo/principal.syn::compilar` resuelve `_gcc_exe` con rutas relativas (líneas 706-708):
```c
const char* _rel[] = { "gcc.exe", "toolchain_gcc12\\mingw64\\bin\\gcc.exe", ..., "..\\..\\toolchain_gcc12\\mingw64\\bin\\gcc.exe", 0 };
```
La ruta encontrada (ej. `C:\\repo\\..\\..\\toolchain_gcc12\\mingw64\\bin\\gcc.exe`) se guarda en `_gcc_exe`. Luego, en la validación del caché (líneas 919-920):
```c
int _abs = !(_gcc_exe[0] == 'g' && _gcc_exe[1] == 'c' && _gcc_exe[2] == 'c');
if (!_abs || strcmp(_sc, _gcc_exe) != 0) { _cache_ok = 0; break; }
```
El sidecar `_sc` contiene la ruta **canónica absoluta**, pero `_gcc_exe` es la ruta relativa → `strcmp` falla → `_cache_ok = 0` → recompila todo.

## Requisitos (MTS)

### Requisito 1: Normalizar `_gcc_exe` a ruta canónica absoluta
requisito: Manual 9 §6.2
texto: "El pipeline de CI/CD ejecuta automáticamente: La verificación del bootstrap (diff 0 bytes). La suite de tests completa en cada target."
implementacion: Tras resolver `_gcc_exe` (líneas 706-712), llamar a `GetFullPathNameA` (Windows) o `realpath` (POSIX) para obtener la ruta absoluta normalizada sin `..` ni enlaces simbólicos. Así la comparación `strcmp(_sc, _gcc_exe)` acierta.
oraculo: auditoria/oraculos/oraculo_r352_gcc_cache_canonico.py

### Requisito 2: Verificar que la compilación trivial sea <5s sin SYNAPSE_GCC_PATH
requisito: Manual 9 §6.2
texto: "bootstrap determinista S2==S3 byte-idéntico en CI (job bootstrap)."
implementacion: El oráculo compila un .syn trivial sin `SYNAPSE_GCC_PATH` y mide que tarde <5s (antes 172s).
oraculo: auditoria/oraculos/oraculo_r352_gcc_cache_canonico.py

### Requisito 3: S2==S3 byte-idéntico tras rebootstrap
requisito: Manual 9 §6.1
texto: "Verificar el bootstrap (diff 0 bytes entre Stage 2 y Stage 3)."
implementacion: `build.py` produce S2==S3 con hash idéntico.
oraculo: auditoria/oraculos/oraculo_r252_paridad_bootstrap.py --artefactos --sellar

## Archivos

| Archivo | Cambio |
|---|---|
| `nucleo/principal.syn` | Añadir normalización de `_gcc_exe` tras resolución (líneas 708/712) |
| `auditoria/oraculos/oraculo_r352_gcc_cache_canonico.py` | Oráculo nuevo: compila trivial sin SYNAPSE_GCC_PATH, mide <5s, verifica caché acierta |
| `docs/alineacion/r352_gcc_cache_canonico.md` | Expediente de alineación |
| `docs/verificacion_ME_r352_gcc_cache_canonico.md` | Marcas CUMPLE con archivo:linea |

## Regresión existente (sin modificar)

- Ninguna — fix puramente de producción en `compilar`

## Criterio de cierre

1. `python auditoria/oraculos/oraculo_r352_gcc_cache_canonico.py` → PASS
2. `python build.py` → S2==S3 byte-idéntico
3. `python auditoria/contrastar.py --plan docs/plan_ME_r352_gcc_cache_canonico.md` → PASS
4. `python auditoria/verificar_alineacion.py` → 0 brechas
4. `python auditoria/alineacion.py --verificar --me r352_gcc_cache_canonico` → sin brechas
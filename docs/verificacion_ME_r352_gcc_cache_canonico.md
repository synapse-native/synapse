# Verificación — ME r352_gcc_cache_canonico

CUMPLE.

## Cambio
Normalización de `_gcc_exe` a ruta absoluta canónica en `nucleo/principal.syn` (líneas 713-724) usando `GetFullPathNameA` (Windows) / `realpath` (POSIX) tras la resolución del toolchain. Antes la ruta relativa (`..\..\toolchain_gcc12\...`) no coincidía con la ruta canónica del sidecar SHA-256 y el caché fallaba 60× (110s → 1-2s).

## Verificación

| requisito | verificación | resultado |
|---|---|---|
| Manual 9 §6.2 — CUMPLE — pipeline en cada target, bootstrap determinista, caché persistente | `python auditoria/oraculos/oraculo_r352_gcc_cache_canonico.py` | PASS — 39 objetos calentados, 1ra=1.41s (<5s), 2da=1.30s (<3s), sidecars ruta absoluta |
| Manual 9 §6.1 — CUMPLE — bootstrap determinista S2==S3 | `python auditoria/oraculos/oraculo_r252_paridad_bootstrap.py` | PASS — sha256 `d246304c8679de94` byte-idéntico |
| MTS — cita textual ↔ código ↔ oráculo | `python auditoria/contrastar.py --plan docs/plan_ME_r352_gcc_cache_canonico.md` | PASS |
| Gate de alineación | `python auditoria/verificar_alineacion.py` | 0 brechas |
| Gate de alineación dirigida | `python auditoria/alineacion.py --verificar --me r352_gcc_cache_canonico` | OK |

## Evidencia
Oráculo: `auditoria/oraculos/oraculo_r352_gcc_cache_canonico.py`
```
[r352] Usando binario: D:\proyecto_synapse\synapse_stage2.exe
[r352] Toolchain canónico: D:\proyecto_synapse\toolchain_gcc12\mingw64\bin\gcc.exe
[1] Calentando caché SIN SYNAPSE_GCC_PATH...
cache runtime: 39 objeto(s) compilado(s)
[2] Primera compilación usuario (caché caliente)...
    rc=0, tiempo=1.41s
[3] Segunda compilación usuario (caché caliente)...
    rc=0, tiempo=1.30s
[4] Verificación modo check...
    rc=0, tiempo=0.03s
[OK] r352: calentados=39, 1ra=1.41s (<5s), 2da=1.30s (<3s), sidecars OK
```
Bootstrap S2==S3: sha256 `d246304c8679de94` (2.148.921 B, diff 0 bytes).
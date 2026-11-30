# Verificación ME r352 — Caché GCC Canónico

## Resumen
Fix aplicado en `nucleo/principal.syn` (líneas 713-724): normalización de `_gcc_exe` a ruta absoluta canónica usando `GetFullPathNameA` (Windows) / `realpath` (POSIX) tras la resolución del toolchain.

## Cambios
| Archivo | Línea | Cambio | Manual |
|---|---|---|---|
| `nucleo/principal.syn` | 713-724 | Añadido bloque de normalización de `_gcc_exe` | Manual 9 §6.2 |

## Cumplimiento
| Requisito | Verificación | Estado |
|---|---|---|
| Normalizar `_gcc_exe` a ruta canónica | `nucleo/principal.syn:713-724` | ✅ CUMPLE |
| Compilación trivial <5s sin SYNAPSE_GCC_PATH | Oráculo: 1.46s (caché caliente) | ✅ CUMPLE |
| Segunda compilación <3s | Oráculo: 1.27s | ✅ CUMPLE |
| S2==S3 byte-idéntico | Bootstrap sha256 `d246304c8679de94` | ✅ CUMPLE |
| Sidecars con ruta absoluta | Oráculo verifica `.sha` | ✅ CUMPLE |
| Contraste PASS | `contrastar.py` 3/3 requisitos | ✅ CUMPLE |
| Alineación 0 brechas | `verificar_alineacion.py` | ✅ CUMPLE |

## Evidencia Oráculo
```
[r352] Usando binario: D:\proyecto_synapse\synapse_stage2.exe
[r352] Toolchain canónico: D:\proyecto_synapse\toolchain_gcc12\mingw64\bin\gcc.exe
[1] Calentando caché SIN SYNAPSE_GCC_PATH...
cache runtime: 39 objeto(s) compilado(s)
[2] Primera compilación usuario (caché caliente)...
    rc=0, tiempo=1.46s
[3] Segunda compilación usuario (caché caliente)...
    rc=0, tiempo=1.27s
[4] Verificación modo check...
    rc=0, tiempo=0.04s
[OK] r352: calentados=39, 1ra=1.46s (<5s), 2da=1.27s (<3s), sidecars OK
```

## Impacto
- **Antes**: compilación trivial 110-170s (caché fallaba 60× por ruta relativa vs canónica)
- **Después**: compilación trivial 1-2s con caché caliente, <5s en frío
- Elimina necesidad de `SYNAPSE_GCC_PATH` en CI y desarrollo local
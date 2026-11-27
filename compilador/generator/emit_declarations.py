# cumple Manual 1 §1: Synapse es el lenguaje de programación nativo, compilado y de grado de sistemas
# cumple Manual 2 §1.3: generación de código C para declaraciones Synapse
# cumple Manual 8 §4: toolchain de construcción
"""
Generación de código C para declaraciones: funciones, structs, variables,
declaraciones externas, asignaciones de campo, envío de canales, etc.
"""

import sys
from typing import Optional
from compilador.ast_nodes import (
    Nodo, DefinicionFuncion, DefinicionEstructura,
    DeclaracionVariable, AsignacionVariable, AsignacionCampo,
    DeclaracionExterna, ImportarC, StmtConstante,
    SentenciaEnviarCanal, SentenciaLanzar, SentenciaRecuperar,
    SentenciaRetornar, SentenciaEscuchar, SentenciaDelegar,
    BloqueInseguro, SentenciaExpr,
    ExprAsm, Identificador, LlamadaFuncion, ArgumentoTransferido,
    DeclaracionTipo, LiteralCadena,
)
from .context import GeneratorContext, MAPA_TIPOS_C, nombre_funcion_c
from .emit_expressions import (
    expr_a_c, tipo_de_expr, cadena_c_literal,
)
from .emit_selfhost import (
    emitir_volcar_ast,
)


def _es_canal_concurrencia(tipo_syn: str) -> bool:
    """F3-10: un canal de concurrencia puede aparecer como 'CanalConcurrencia*'
    (sin elemento) o 'Canal<T>' (tipado, Manual 2 L144 / Manual 5 §3)."""
    return tipo_syn == 'CanalConcurrencia*' or (
        tipo_syn.startswith('Canal<') and tipo_syn.endswith('>')
    )


# FASE A (A4.5): retirada COMPLETA del espejo _P_* — el map ya NO enruta
# tokenizar/parsear a los emisores del espejo (emitir_parsear, la última emisora
# viva, se conserva solo como referencia del harness native_puente_paridad.py;
# emitir_tokenizar fue retirado en A4 por quedar sin uso).
# Paridad con el hook ME-B7 del orquestador nativo (nucleo/generador/orquestador.syn):
#   - tokenizar: NO se intercepta — se emite el cuerpo nativo de lexer.syn
#     (A4.5 fix: la supresion dejaba el unity SIN definicion de tokenizar).
#   - parsear: wrapper NATIVO (paridad literal con gen_emitir_frontend_nativo,
#     nucleo/generador/frontend_nativo.syn) — pipeline tokenizar -> parsear_nativo
#     -> puente_construir_programa. El espejo emitir_parsear quedaba ocultando
#     bugs del frontend nativo (asignacion de campo, T_TIPO, si inline).
#   - volcar_ast: utilidad de volcado (no es el espejo; se mantiene).
# I/O y tensor functions están en synapse_rt.o y se linkean.
# (No incluirlas aquí causa multiple-definition linker errors)
def _visitar_stmt(ctx, nodo):
    """Import tardío de _visitar para evitar ciclo."""
    from . import visitar as _v
    return _v(ctx, nodo)


def _emitir_parsear_nativo(ctx: GeneratorContext, nodo: DefinicionFuncion):
    """A4.5: wrapper NATIVO de parsear (paridad gen_emitir_frontend_nativo).
    R5 (F2-2.4c): si el parser nativo marca `_pe.hay_error`, imprime el
    diagnostico (mensaje + linea/columna, derivados del token actual si el
    error no trae posicion) y senaliza `_G_parse_error` para que el pipeline
    de principal.syn aborte con rc=8 (antes: el error de sintaxis caia al
    codegen y fallaba en el linker con rc=5)."""
    ctx.write_line("int _P_ntks = 0, _P_tpos = 0, _P_p_err = 0;")
    ctx.write_line("struct Programa parsear(CadenaSegura fuente) {")
    ctx.write_line("    int _nt = tokenizar(fuente);")
    ctx.write_line("    if (_nt < 0) { struct Programa _e = {0}; return _e; }")
    ctx.write_line("    struct ParserEst _pe = {0};")
    ctx.write_line("    parsear_nativo(&_pe);")
    ctx.write_line("    if (_pe.hay_error) {")
    ctx.write_line("        int64_t _ln = _pe.error_linea, _co = _pe.error_columna;")
    ctx.write_line("        if (!_ln && _pe.posicion >= 0 && _pe.posicion < _pe.total_tokens) {")
    ctx.write_line("            _ln = _pe.tokens[_pe.posicion].linea;")
    ctx.write_line("            _co = _pe.tokens[_pe.posicion].columna;")
    ctx.write_line("        }")
    ctx.write_line('        const char* _msg = (_pe.error_mensaje.datos && _pe.error_mensaje.datos[0]) ? _pe.error_mensaje.datos : "Error de sintaxis";')
    ctx.write_line('        fprintf(stderr, "[Synapse] Error de sintaxis (linea %lld, columna %lld): %s\\n", (long long)_ln, (long long)_co, _msg);')
    ctx.write_line("        _G_parse_error = 1; struct Programa _e2 = {0}; return _e2;")
    ctx.write_line("    }")
    ctx.write_line("    struct Programa* _pr = (struct Programa*)puente_construir_programa();")
    ctx.write_line("    if (!_pr) { struct Programa _e = {0}; return _e; }")
    ctx.write_line("    return *_pr;")
    ctx.write_line("}")


_BUILTIN_EMITTER_MAP = {
    'parsear': _emitir_parsear_nativo,
    'volcar_ast': emitir_volcar_ast,
}


def _visitar_stmt(ctx, nodo):
    """Import tardío para evitar ciclo."""
    from . import visitar as _v
    return _v(ctx, nodo)


# ================================================================
# Variable / assignment
# ================================================================

def visitar_declaracion(ctx: GeneratorContext, nodo: DeclaracionVariable):
    """Genera código C para declaración de variable. F1.2c: el tipo es opcional
    (`let x = 5`); se infiere de la expresión (Manual 2 §2 L134)."""
    tipo_syn = nodo.tipo
    if not tipo_syn:
        tipo_syn = tipo_de_expr(ctx, nodo.expresion) if nodo.expresion else 'int'
    tipo_c = ctx.traducir_tipo_c(tipo_syn)
    if nodo.expresion:
        val = expr_a_c(ctx, nodo.expresion)
        # nulo -> WeakRef: ((void*)0) no inicializa struct (Manual 4 §4.2)
        if ctx._es_tipo_debil(tipo_syn) and val == 'nulo':
            val = '((WeakRef){0})'
        ctx.write_line(f"{tipo_c} {nodo.nombre} = {val};")
    else:
        ctx.write_line(f"{tipo_c} {nodo.nombre} = {{0}};")
    ctx._variables[nodo.nombre] = tipo_syn  # Store Synapse type (consistent)
    if _es_canal_concurrencia(tipo_syn):
        ctx._canal_vars_concurrencia.add(nodo.nombre)
    elif tipo_syn == 'Canal':
        ctx._canal_vars.add(nodo.nombre)
    elif tipo_syn == 'Tensor':
        ctx._tensor_vars.add(nodo.nombre)
    elif ctx._tipo_tiene_destructor(tipo_syn):
        if ctx._scope_stack:
            ctx._scope_stack[-1][nodo.nombre] = tipo_syn


def visitar_delegar(ctx: GeneratorContext, nodo: SentenciaDelegar):
    """F1.2c: `delegar expr` == `retornar err(expr)` (Manual 2 §2 L132, Manual 3
    §7). Emite el patrón `?` de Resultado: si el tag es err, propaga el valor;
    si es ok, continúa (el valor se descarta)."""
    val = expr_a_c(ctx, nodo.expresion)
    ctx.write_line("{")
    ctx.write_line(f"    Resultado _del = {val};")
    ctx.write_line("    if (_del.tag == 1) return _del;")
    ctx.write_line("}")



def visitar_asignacion(ctx: GeneratorContext, nodo: AsignacionVariable):
    """Genera código C para asignación (con/sin declaración implícita)."""
    tipo_syn = tipo_de_expr(ctx, nodo.expresion)  # Synapse type
    tipo_c = ctx.traducir_tipo_c(tipo_syn)  # C type for output
    val = expr_a_c(ctx, nodo.expresion)
    desde_llamada = isinstance(nodo.expresion, type(None)) is False and hasattr(
        nodo.expresion, 'nombre'
    )
    if nodo.nombre not in ctx._variables:
        ctx._variables[nodo.nombre] = tipo_syn  # Store Synapse type
        ctx.write_line(f"{tipo_c} {nodo.nombre} = {val};")
        if tipo_syn == 'Tensor':
            ctx._tensor_vars.add(nodo.nombre)
        elif tipo_syn == 'Canal':
            ctx._canal_vars.add(nodo.nombre)
        elif _es_canal_concurrencia(tipo_syn):
            ctx._canal_vars_concurrencia.add(nodo.nombre)
        else:
            ctx.register_var(nodo.nombre, tipo_syn, desde_llamada)
    else:
        old_tipo = ctx._variables.get(nodo.nombre)
        if old_tipo and ctx._tipo_tiene_destructor(old_tipo):
            # FIX R144c: Evaluar la expresión en un temporal ANTES de liberar
            # el valor viejo. Sin esto, `sys = concat(sys, ctx)` primero
            # libera sys y luego concat lee memoria liberada (use-after-free).
            ctx._contador_tmp += 1
            tmp_name = f"_syn_tmp_{nodo.nombre}_{ctx._contador_tmp}"
            ctx.write_line(f"{tipo_c} {tmp_name} = {val};")
            dtor, arg, guard = ctx._destructor_para_tipo(old_tipo, nodo.nombre)
            if dtor:
                if guard:
                    ctx.write_line(f"if ({guard}) {dtor}({arg});")
                else:
                    ctx.write_line(f"{dtor}({arg});")
            ctx.unregister_var(nodo.nombre)
            ctx.write_line(f"{nodo.nombre} = {tmp_name};")
        else:
            if nodo.nombre in ctx._tensor_vars and tipo_syn == 'Tensor':
                ctx.write_line(f"{ctx.syn_free(f'{nodo.nombre}.datos')};")
            if _es_canal_concurrencia(tipo_syn):
                ctx._canal_vars_concurrencia.add(nodo.nombre)
            elif ctx._tipo_tiene_destructor(tipo_syn):
                if ctx._scope_stack:
                    ctx._scope_stack[-1][nodo.nombre] = tipo_syn
            ctx.write_line(f"{nodo.nombre} = {val};")


# ================================================================
# Struct definition
# ================================================================

def visitar_estructura(ctx: GeneratorContext, nodo: DefinicionEstructura):
    """Genera código C para definición de estructura.
    Skopea solo los 4 tipos ya definidos en el header (Token, Nodo, ListaNodo, Programa).
    El resto de tipos OO necesitan definiciones completas para sizeof() y
    declaraciones de variables en el código C auto-hospedado.
    """
    # cumple Manual 2 §2 (33.4b): estructura generica `estructura Caja(T):`
    # (declaracion_estructura M2 §2). Se registra la PLANTILLA (param + campos)
    # y NO se emite typedef: T no tiene tipo C hasta la instanciación, que se
    # monomorfiza por inferencia HM (M2 §8.2, algoritmo W) en emit_expressions.
    param_gen = getattr(nodo, 'param_generico', '')
    if param_gen:
        ctx._genericas[nodo.nombre] = {
            'param': param_gen,
            'campos': [(c.nombre, c.tipo) for c in nodo.campos],
        }
        return
    campos_pointer = set()
    for c in nodo.campos:
        if c.tipo in ctx._estructuras or c.tipo == nodo.nombre:
            campos_pointer.add(c.nombre)
    es_adt = any(
        c.nombre == 'tag' and c.tipo in ('entero', 'int')
        for c in nodo.campos
    )
    ctx._estructuras[nodo.nombre] = {
        'campos': [(c.nombre, c.tipo) for c in nodo.campos],
        'campos_pointer': campos_pointer,
        'es_adt': es_adt,
    }
    # Solo skipear los 4 tipos con definición completa en el header
    if nodo.nombre in ctx._HEADER_DEFINED_TYPES:
        return
    ctx.write_line(f"typedef struct {nodo.nombre} {{")
    ctx.inc_indent()
    if es_adt:
        for c in nodo.campos:
            if c.nombre == 'tag' and c.tipo in ('entero', 'int'):
                ctx.write_line("int tag;")
                break
        ctx.write_line("union {")
        ctx.inc_indent()
        for c in nodo.campos:
            if c.nombre == 'tag' and c.tipo in ('entero', 'int'):
                continue
            if c.nombre in campos_pointer:
                ctx.write_line(f"struct {c.tipo}* {c.nombre};")
            else:
                tipo_c = MAPA_TIPOS_C.get(c.tipo)
                if tipo_c is not None:
                    ctx.write_line(f"{tipo_c} {c.nombre};")
                else:
                    ctx.write_line(f"struct {c.tipo}* {c.nombre};")
        ctx.dec_indent()
        ctx.write_line("} dato;")
    else:
        for c in nodo.campos:
            if c.nombre in campos_pointer:
                ctx.write_line(f"struct {c.tipo}* {c.nombre};")
            elif c.nombre in ctx._ARRAY_OVERRIDE_FIELDS:
                arr_base, arr_size = ctx._ARRAY_OVERRIDE_FIELDS[c.nombre]
                ctx.write_line(f"{arr_base} {c.nombre}[{arr_size}];")
            else:
                tipo_c = ctx.traducir_tipo_c(c.tipo)
                ctx.write_line(f"{tipo_c} {c.nombre};")
    ctx.dec_indent()
    ctx.write_line(f"}} {nodo.nombre};")
    ctx.write_line("")


# ================================================================
# Type declaration (Manual 2 §2 declaracion_tipo / §4.2)
# ================================================================

def _volcar_typedefs_genericos(ctx: GeneratorContext):
    """cumple Manual 2 §2 (33.4b): emite los typedefs de TODAS las instancias
    de estructuras genéricas de usuario monomorfizadas (`Caja_T`) registradas
    a fecha de hoy (pre-scan de generator.py + instanciaciones durante la
    emisión) que aún no estén emitidas. Orden alfabético (determinismo, M1
    §7.1). Se invoca en el pre-bloque de declaraciones y antes de cada
    función, para que cualquier uso posterior vea el tipo completo."""
    nuevas = [n for n in ctx._instancias_genericas
              if n not in ctx._typedefs_genericos_emitidos]
    if not nuevas:
        return
    for nombre_inst in sorted(nuevas):
        info = ctx._instancias_genericas.get(nombre_inst)
        if not info:
            continue
        ctx.write_line(f"typedef struct {nombre_inst} {{")
        ctx.inc_indent()
        for campo, tipo in info['campos']:
            tipo_c = ctx.traducir_tipo_c(tipo)
            ctx.write_line(f"{tipo_c} {campo};")
        ctx.dec_indent()
        ctx.write_line(f"}} {nombre_inst};")
        ctx.write_line("")
        ctx._typedefs_genericos_emitidos.add(nombre_inst)


def _emitir_typedefs_instancias(ctx: GeneratorContext):
    """R17 (D-2): emite los typedefs de TODAS las instanciaciones de ADT
    genéricos en un pre-bloque ANTES de estructuras/funciones.

    Antes se emitían dentro de visitar_declaracion_tipo (por base, en el
    punto alfabético del ADT genérico) — un campo de estructura que
    referencia una instancia emitida después rompía el C (`Resultado_T` /
    unknown type). Al emitirlas primero, ordenadas por PROFUNDIDAD de
    anidamiento (las internas `Resultado<entero,texto>` antes que el
    contenedor anidado que las referencia como campo), cualquier
    struct/función las ve ya resueltas. Paridad con el scan nativo
    (orquestador.syn, registro post-orden + pre-bloque).
    """
    if not ctx._instancias_adt:
        return

    def _prof_inst(kv):
        return (sum(a.count('<') for a in kv[0][1]), kv[0][0], kv[0][1])

    for (base, args), inst in sorted(ctx._instancias_adt.items(),
                                     key=_prof_inst):
        partes_i = []
        for ctor, t_syn in inst['campos']:
            t_c = ctx.traducir_tipo_c(t_syn)
            if t_c.startswith('struct '):
                t_c += '*'
            # H-R90-12: 'void' no es válido como miembro de union en C.
            # para nulo/void (p.ej. Resultado<nulo, texto>.ok()), usar
            # 'char' como placeholder (Manual 3 §5.1 L175: nulo es void/nulo).
            if t_c in ('void', 'nulo'):
                t_c = 'char'
            partes_i.append(f"{t_c} {ctor};")
        if not partes_i:
            partes_i.append("int _unidad;")
        td_i = (f"typedef struct {inst['nombre_c']} {{ int64_t tag; "
                f"union {{ {' '.join(partes_i)} }} dato; }} {inst['nombre_c']};")
        if td_i not in ctx._emitted_typedefs:
            ctx._emitted_typedefs.add(td_i)
            ctx.write_line(td_i)
            ctx.write_line("")


def visitar_declaracion_tipo(ctx: GeneratorContext, nodo: DeclaracionTipo):
    """F1.2: emite el typedef de una declaración de tipo.
    - Alias simple (`tipo X = entero`): `typedef <c> X;`
    - Tipo algebraico (`tipo X = ok(entero) | err(texto)`): tagged union
      `typedef struct X { int64_t tag; union {...} dato; } X;` compatible con
      visitar_coincidir (switch sobre .tag + TAG_*) y ExprAccesoCampo (.dato.).
    El registro de ctx._tipo_aliases / ctx._estructuras lo hace el pre-pass
    de GeneradorC.generar() (antes de prototipos/uso).
    """
    if nodo.constructores:
        partes = []
        for c in nodo.constructores:
            if not c.tipos:
                continue
            tipo_campo = c.tipos[0]
            # placeholder para parámetros de tipo no instanciados (T, E)
            if tipo_campo in nodo.parametros_tipo:
                tipo_campo = 'puntero'
            tipo_c = ctx.traducir_tipo_c(tipo_campo)
            if tipo_c.startswith('struct '):
                tipo_c += '*'
            # H-R90-12: 'void' no es válido como miembro de union en C
            if tipo_c in ('void', 'nulo'):
                tipo_c = 'char'
            partes.append(f"{tipo_c} {c.nombre};")
        if not partes:
            partes.append("int _unidad;")
        td = (f"typedef struct {nodo.nombre} {{ int64_t tag; "
              f"union {{ {' '.join(partes)} }} dato; }} {nodo.nombre};")
        if td not in ctx._emitted_typedefs:
            ctx._emitted_typedefs.add(td)
            ctx.write_line(td)
            ctx.write_line("")
        # R17 (D-2): los typedefs de instanciaciones `Base<A,B>` se emiten en
        # un PRE-BLOQUE (ver _emitir_typedefs_instancias) ANTES de las
        # estructuras: un campo de estructura que referencia una instancia
        # emitida aquí (orden alfabético del ADT genérico) rompía el C.
    elif nodo.tipo_base:
        td = f"typedef {ctx.traducir_tipo_c(nodo.tipo_base)} {nodo.nombre};"
        if td not in ctx._emitted_typedefs:
            ctx._emitted_typedefs.add(td)
            ctx.write_line(td)
            ctx.write_line("")


# ================================================================
# Import, extern, constants
# ================================================================

def visitar_import_c(ctx: GeneratorContext, nodo: ImportarC):
    """Genera código C para #include."""
    if nodo.es_sistema:
        ctx.write_line(f'#include <{nodo.ruta}>')
        if nodo.ruta == 'winsock2.h':
            ctx._linker_libs.add('ws2_32')
    else:
        ctx.write_line(f'#include "{nodo.ruta}"')


def visitar_externa(ctx: GeneratorContext, nodo: DeclaracionExterna):
    """Genera código C para declaración externa de función."""
    ctx._externas[nodo.nombre] = [p.tipo for p in nodo.parametros]
    if not ctx._in_function_scope:
        if nodo.tipo_retorno == "__extern_struct":
            ctx.write_line(f"extern struct {nodo.nombre};")
            return
        # Skip extern declaration for C builtin functions already declared
        # in C headers (e.g. strlen in string.h). The declaration is provided
        # by the included header — emitting our own conflicts with libc types.
        if nodo.nombre in ctx._C_FUNCTIONS_NEED_DATOS:
            return
        tipo_ret_c = (
            ctx.traducir_tipo_c(nodo.tipo_retorno.replace('*', ''))
            + ('*' if '*' in nodo.tipo_retorno else '')
        )
        params_c_parts = []
        for p in nodo.parametros:
            base_tipo = p.tipo.replace('*', '')
            es_puntero = '*' in p.tipo
            tipo_c = ctx.traducir_tipo_c(base_tipo)
            if es_puntero:
                tipo_c += '*'
            params_c_parts.append(f"{tipo_c} {p.nombre}")
        params_c = ", ".join(params_c_parts) if params_c_parts else "void"
        ctx.write_line(f"extern {tipo_ret_c} {nodo.nombre}({params_c});")


def _es_inicializador_constante(n: Optional[Nodo]) -> bool:
    """R5 (ME nativa_rc5_familia): True si el árbol es expresión constante
    pura (literales y aritmética entre literales) — apta como inicializador
    estático C. Identificador/llamadas/indexado → False (quedan como macro
    heredada: una llamada NO es inicializador estático válido)."""
    if n is None:
        return False
    tn = type(n).__name__
    if tn in ('LiteralNumero', 'LiteralBooleano', 'LiteralDecimal'):
        return True
    if tn == 'UnaryMinus':
        return _es_inicializador_constante(getattr(n, 'operando', None))
    if tn == 'OpBinaria':
        return (_es_inicializador_constante(getattr(n, 'izquierdo', None))
                and _es_inicializador_constante(getattr(n, 'derecho', None)))
    return False


def visitar_constante(ctx: GeneratorContext, nodo: StmtConstante):
    """Genera código C para constante (enum/objeto const; const local en función)."""
    valor_c = expr_a_c(ctx, nodo.valor)
    tipo_inferido = nodo.tipo if nodo.tipo else tipo_de_expr(ctx, nodo.valor)
    tipo_c = ctx.traducir_tipo_c(tipo_inferido or 'int')
    if not ctx._in_function_scope:
        # cumple Manual 2 §2 (ME nativa_rc5_familia R5): la constante de módulo
        # NO se emite como #define — el macro se expande DENTRO de firmas y
        # locales que la sombrean (R9: el parámetro X sombrea la constante X y
        # gcc rechazaba `int64_t calcular(int64_t (5LL))`, rc=5). Se emite como
        # constante C real: enum para enteros/booleanos literales (constante
        # verdadera: vale en case/asm/inicializadores y la sombra es legal) u
        # objeto const para el resto. Guarda contra la doble emisión del header
        # compartido (_emitir_constantes_programa).
        # ABI v1 (F22/R85): los nombres T_*/NODO_*/ERR_*/_-prefijados son el
        # espejo de ast_nodos.h/encabezado (parser_constantes.syn) — se emiten
        # como ANTES (#define) porque un enum colisionaría con el #define del
        # header (expected identifier before '(').
        if nodo.nombre.startswith(('T_', 'NODO_', 'ERR_', '_')):
            ctx.write_line(f"#define {nodo.nombre} ({valor_c})")
            ctx._const_types[nodo.nombre] = tipo_inferido or 'int'
            return
        _guard = f"_SYN_CSTDECL_{nodo.nombre}"
        ctx.write_line(f"#ifndef {_guard}")
        _v = getattr(nodo.valor, 'valor', None)
        if isinstance(_v, bool):
            ctx.write_line(f"enum {{ {nodo.nombre} = {1 if _v else 0} }};")
        elif isinstance(_v, int) and -2147483648 <= _v <= 2147483647:
            ctx.write_line(f"enum {{ {nodo.nombre} = {_v} }};")
        elif isinstance(nodo.valor, LiteralCadena):
            # Texto: literal compuesto con longitud CONSTANTE (sizeof-1, no
            # strlen) para que sea inicializador estático válido (C99).
            _lit = cadena_c_literal(nodo.valor.valor)
            ctx.write_line(
                f"static const CadenaSegura {nodo.nombre} = "
                f"(CadenaSegura){{ .longitud = (int)(sizeof(\"{_lit}\") - 1),"
                f" .datos = \"{_lit}\" }};"
            )
        else:
            # Otros inicializadores: objeto const SOLO si el árbol es una
            # expresión constante pura (literales/aritmética entre literales);
            # lo demás (llamadas, identificadores, nulo) queda como macro
            # heredada — una llamada NO es inicializador estático válido.
            if _es_inicializador_constante(nodo.valor):
                ctx.write_line(f"static const {tipo_c} {nodo.nombre} = {valor_c};")
            else:
                ctx.write_line(f"#define {nodo.nombre} ({valor_c})")
        ctx.write_line(f"#define {_guard}")
        ctx.write_line("#endif")
    else:
        ctx.write_line(f"const {tipo_c} {nodo.nombre} = {valor_c};")
    # Store Synapse type for consistency with tipo_de_expr
    ctx._const_types[nodo.nombre] = tipo_inferido or 'int'


# ================================================================
# Field assignment
# ================================================================

def visitar_asignacion_campo(ctx: GeneratorContext, nodo: AsignacionCampo):
    """Genera código C para asignación a campo de struct."""
    if not ctx._in_function_scope:
        raise SyntaxError(
            f"Asignación de campo fuera de ámbito global (linea {nodo.linea})"
        )
    obj = expr_a_c(ctx, nodo.objeto)
    val = expr_a_c(ctx, nodo.expresion)
    # cumple Manual 4 §3.3 (ME r198_cesion_struct, H-R197-1): asignar un
    # `texto` local/parámetro a un campo de struct TRANSFIERE la propiedad al
    # campo (el padro es quien queda dueño del buffer). El cleanup RAII del
    # scope de la función (pop_scope) NO debe liberar el ORIGEN: antes emitía
    # `_syn_texto_liberar(p)` tras la cesión — el slab TLS recicla el buffer y
    # el siguiente concat escribe encima — corrompiendo el campo (config.toml
    # `ruta` corrupta, repro determinista del E2E como usuario 2026-10-25).
    # Marcar el origen CONSUMIDO (move semantics, paridad con los
    # ArgumentoTransferido del canal H-R182c-1).
    # cumple Manual 2 §5.1: la sesión RAII del scope respeta la cesión de
    # propiedad — el origen Transferido sale del cleanup sin liberarse.
    if isinstance(nodo.expresion, Identificador):
        _rhs_tipo = tipo_de_expr(ctx, nodo.expresion)
        if _rhs_tipo in ('texto', 'cadena', 'CadenaSegura'):
            ctx._consumed_vars.add(nodo.expresion.nombre)
    obj_tipo = tipo_de_expr(ctx, nodo.objeto)
    es_puntero = obj_tipo.endswith('*')
    nombre_struct = ''
    if not es_puntero and obj_tipo.startswith('struct '):
        nombre_struct = obj_tipo[7:]
    sep = '->' if es_puntero else '.'
    es_adt = bool(ctx._estructuras.get(nombre_struct, {}).get('es_adt'))
    campo_es_tag = (nodo.nombre_campo == 'tag' and es_adt)
    if es_adt and not campo_es_tag:
        ctx.write_line(f"{obj}{sep}dato.{nodo.nombre_campo} = {val};")
    else:
        ctx.write_line(f"{obj}{sep}{nodo.nombre_campo} = {val};")


# ================================================================
# Channel send
# ================================================================

def visitar_enviar_canal(ctx: GeneratorContext, nodo: SentenciaEnviarCanal):
    """Genera código C para envío a canal."""
    canal = expr_a_c(ctx, nodo.canal)
    valor = expr_a_c(ctx, nodo.valor)
    tipo_valor = tipo_de_expr(ctx, nodo.valor)
    if tipo_valor == 'int':
        ctx.write_line(f"canal_enviar({canal}, {ctx.prim_int_to_ptr(valor)});")
    elif tipo_valor == 'float':
        ctx.write_line(
            f"canal_enviar({canal}, {ctx.prim_float_to_ptr(valor)});"
        )
    elif tipo_valor in ('texto', 'cadena', 'CadenaSegura'):
        # F4-6 (Manual 5 §3.4/§4.2): CadenaSegura (16 bytes) no cabe en void*:
        # el runtime provee el par canal_enviar_texto/canal_recibir_texto que
        # copia el struct a heap y viaja el puntero. Antes el struct se
        # reinterpretaba (void*)(struct) — al recibirlo se desreferenciaba
        # el campo .datos como puntero (basura/segfault).
        ctx.write_line(f"canal_enviar_texto({canal}, {valor});")
    else:
        ctx.write_line(f"canal_enviar({canal}, (void*)({valor}));")
    if (
        isinstance(nodo.valor, Identificador)
        and ctx._tipo_tiene_destructor(tipo_valor)
    ):
        # Ownership transfer: el receptor libera (canal_recibir_texto hace
        # free de la copia heap; el .datos lo libera el consumidor).
        ctx.write_line(f"{valor} = ({{0}});")
        ctx.unregister_var(nodo.valor.nombre)


# ================================================================
# Function definition (main visitor)
# ================================================================

def visitar_funcion(ctx: GeneratorContext, nodo: DefinicionFuncion):
    """Genera código C para definición de función."""
    if nodo.nombre in ctx._funciones_emitidas:
        return
    ctx._funciones_emitidas.add(nodo.nombre)

    # Builtins: emitir implementación C inline
    # Check emitter map FIRST (includes self-hosting emitters)
    if nodo.nombre in _BUILTIN_EMITTER_MAP:
        _BUILTIN_EMITTER_MAP[nodo.nombre](ctx, nodo)
        return
    # Skip runtime builtins (linked from synapse_rt.o), pero SOBREESCRIBEN funciones
    # de usuario (H-R90-13b: `suma`/`producto` builtins no enmascaran defs usuario)
    if nodo.nombre in ctx._RUNTIME_BUILTINS and nodo.nombre not in ctx._funciones_usuario:
        return

    ctx._in_function_scope = True
    ctx._variables = {}
    ctx._tensor_vars = set()
    ctx._tensor_vars_transferidas = set()
    ctx._canal_vars = set()
    ctx._canal_vars_cerradas = set()
    ctx._canal_vars_concurrencia = set()
    ctx._strings_heap = set()
    ctx._consumed_vars = set()

    # Register parameters (store Synapse type for consistency with tipo_de_expr)
    for p in nodo.parametros:
        if p.tipo in ctx._POINTER_TYPES:
            ctx._variables[p.nombre] = p.tipo + '*'
        else:
            ctx._variables[p.nombre] = p.tipo
    # F4: self is passed by pointer for methods — store pointer type so
    # tipo_de_expr returns 'Struct*' and ExprAccesoCampo uses '->'
    if nodo.nombre in ctx._metodos_self:
        ctx._variables[nodo.parametros[0].nombre] = nodo.parametros[0].tipo + '*'

    ctx._current_func_return_type = nodo.tipo_retorno
    tipo = ctx.traducir_tipo_c(nodo.tipo_retorno)
    # F4: métodos pasan self por puntero (struct X* self) para mutaciones persistentes
    if nodo.nombre in ctx._metodos_self:
        param_list = list(nodo.parametros)
        first_tipo = ctx.traducir_tipo_c(param_list[0].tipo)
        first_param = f"{first_tipo}* {param_list[0].nombre}"
        rest_params = ", ".join(
            f"{ctx.traducir_tipo_c(p.tipo)}{'*' if p.tipo in ctx._POINTER_TYPES else ''} {p.nombre}"
            for p in param_list[1:]
        ) if len(param_list) > 1 else ""
        params = (first_param + ", " + rest_params) if rest_params else first_param
    else:
        params = ", ".join(
            f"{ctx.traducir_tipo_c(p.tipo)}{'*' if p.tipo in ctx._POINTER_TYPES else ''} {p.nombre}"
            for p in nodo.parametros
        ) if nodo.parametros else "void"
    # Rename 'principal' to '_principal_impl' to avoid conflict with C main()
    # cumple Manual 2 §5.1 (ME r184_r185_e2e, H-R181-4): función usuario cuyo
    # nombre colisiona con stdlib.h (abs/min/max/exit/...) se emite como
    # `_syn_usuario_<n>` (prototipo y definición en paridad; ver context.py).
    c_name = '_principal_impl' if nodo.nombre == 'principal' else nombre_funcion_c(nodo.nombre)
    # cumple Manual 2 §1.3 (r321): comentario de línea en la emisión.
    # cumple Manual 2 §5.1 (r321): la firma generada mantiene contratos y c_name.
    # cumple Manual 9 §6.2 (r321): el ld64 de macOS no acepta
    # --allow-multiple-definition y el C emitido redefine helpers que ya viven
    # en el runtime (p.ej. _escribir_linea en io.c, _str_eq en sistema.c). En
    # darwin la definición se emite weak y el linker toma la primera, igual que
    # hace GNU ld con el flag; en Windows/ELF el C emitido no cambia.
    weak = " __attribute__((weak))" if sys.platform == "darwin" else ""
    ctx.write_line(f"{tipo}{weak} {c_name}({params}) {{")
    ctx.inc_indent()
    ctx.push_scope()

    # Register parameters with destructors (transfer + rc/arc/débil)
    # cumple Manual 4 §3.3 (ME r184_r185_e2e, H-R188-1): parámetro cuyo
    # destructor es de ownership (NodoToml/NodoJson) NO se consume en el
    # callee — el paso por valor es copia superficial y liberarlo aquí cuelga
    # el objeto del llamador (doble free al llamar obtener_campo(seccion,..)
    # 3 veces con el mismo handle). Préstamo por defecto; solo `transfer`
    # explícito transfiere propiedad (§3.3).
    # cumple Manual 4 §5.2 (ME r184_r185_e2e, H-R188-1): el cleanup del
    # objeto vivo ocurre en el ÁMBITO del llamador (cleanup blocks con
    # liveness), no en cada callee que lo recibió prestado. texto conserva
    # su RAII en callee (H-R181-1: el llamador duplica literales al pool);
    # rc/arc/débil decrementan refcount (no transfieren ownership).
    for p in nodo.parametros:
        if p.es_transferencia or (
            ctx._tipo_tiene_destructor(p.tipo)
            and not ctx._es_destructor_ownership(p.tipo)
        ):
            ctx._scope_stack[-1][p.nombre] = p.tipo

    # cumple Manual 2 §5.1 (ME r192_deuda_barrido): requiere se evalúa antes
    # de la primera instrucción → asserts al inicio del cuerpo (paridad with
    # nucleo/generador/funciones.syn L233-253: macro assert_contrato + guard
    # NDEBUG implícito de assert.h — cumple Manual 2 §5.3: en release la aserción se elimina (costo cero).
    # La emisión anterior (ME-27_T3) estaba deshabilitada sin ratificación
    # D-*: desviación corregida hacia el manual (bitácora H-r192-1).
    for _req_expr in nodo.requiere:
        _req_c = expr_a_c(ctx, _req_expr)
        ctx.write_line(f'assert_contrato({_req_c}, "Fallo en contrato: requiere");')

    ctx._garantizas_actuales = nodo.garantiza

    # Pre-pass: hoist variable declarations
    _explicit_vars = set()
    _auto_vars = []  # (nombre, tipo_syn) - variables auto-declaradas izadas al scope funcion
    def _collect_vars(stmts):
        for s in stmts:
            if isinstance(s, DeclaracionVariable):
                _explicit_vars.add(s.nombre)
            elif (
                isinstance(s, AsignacionVariable)
                and s.nombre not in ctx._variables
                and s.nombre not in _explicit_vars
            ):
                t_syn = tipo_de_expr(ctx, s.expresion)  # Synapse type
                # Hoist ALL auto-declared variables to function scope
                _auto_vars.append((s.nombre, t_syn))
                ctx._variables[s.nombre] = t_syn
            # H-R90-14: recoger cuerpo_critico/cuerpo_atrapar de SentenciaRecuperar
            if isinstance(s, SentenciaRecuperar):
                if s.variable_excepcion and s.variable_excepcion not in _explicit_vars:
                    if s.variable_excepcion not in ctx._variables:
                        _auto_vars.append((s.variable_excepcion, 'texto'))
                        ctx._variables[s.variable_excepcion] = 'texto'
                if s.cuerpo_critico:
                    _collect_vars(s.cuerpo_critico)
                if s.cuerpo_atrapar:
                    _collect_vars(s.cuerpo_atrapar)
            if isinstance(s, BloqueInseguro):
                _collect_vars(s.cuerpo)
            elif hasattr(s, 'cuerpo') and isinstance(
                getattr(s, 'cuerpo'), list
            ):
                _collect_vars(s.cuerpo)
            if hasattr(s, 'cuerpo_sino') and s.cuerpo_sino:
                _collect_vars(s.cuerpo_sino)

    _collect_vars(nodo.cuerpo)
    for vn, vt_syn in _auto_vars:
        vt_c = ctx.traducir_tipo_c(vt_syn)  # C type for output
        # Zero-initialize if type has destructor (evita liberar garbage)
        if ctx._tipo_tiene_destructor(vt_syn):
            if vt_c == 'void*':
                ctx.write_line(f"{vt_c} {vn} = NULL;")
            else:
                ctx.write_line(f"{vt_c} {vn} = {{0}};")
            ctx._scope_stack[-1][vn] = vt_syn
        else:
            ctx.write_line(f"{vt_c} {vn};")

    # Inyectar _simd_detectar() al inicio de principal() para diagnóstico SIMD
    if nodo.nombre == 'principal' and not ctx.is_no_std():
        ctx.write_line("_simd_detectar();")

    for s in nodo.cuerpo:
        _visitar_stmt(ctx, s)

    # Garantiza assertions deshabilitados en S1 (redundantes con runtime)
    # Fix ME-27_T3: S1 codegen no traduce correctamente resultado/longitud() a C.
    ctx._garantizas_actuales = []

    # Tensor cleanup
    for var in ctx._tensor_vars:
        if var not in ctx._tensor_vars_transferidas:
            ctx.write_line(
                f"if (!{var}.es_mapeado) "
                f"{{ {ctx.syn_pool_free(f'{var}.datos')}; }}"
            )
    # Canal cleanup (IO struct)
    for var in ctx._canal_vars:
        if var not in ctx._canal_vars_cerradas:
            ctx.write_line(
                f"if ({var}.stream) {{ fclose({var}.stream); "
                f"{var}.es_valido = 0; }}"
            )
    # cumple Manual 2 §1.3: el comentario de línea documenta el fix R182c.
    # cumple Manual 2 §4.1: el canal es un handle int64; destruirlo con la
    # fibra viva era use-after-free.
    # cumple Manual 5 §2.6: CanalConcurrencia cleanup — la fibra es la dueña
    # del canal cedido; el contexto no lo destruye.
    # R182c: los canales
    # cedidos a una fibra/listener (M5 §2.6) NO se destruyen aqui — la fibra
    # es la dueña de su ciclo de vida; destruirlos producía use-after-free
    # (garbage + segfault en el programa canónico M3 §8.1 de canales).
    for var in ctx._canal_vars_concurrencia:
        if var not in ctx._canal_vars_cedidas:
            ctx.write_line(f"canal_destruir({var});")

    ctx.pop_scope()
    ctx._tensor_vars.clear()
    ctx._tensor_vars_transferidas.clear()
    ctx._canal_vars.clear()
    ctx._canal_vars_cerradas.clear()
    ctx._canal_vars_concurrencia.clear()
    ctx._canal_vars_cedidas.clear()
    ctx._garantizas_actuales = []
    ctx._in_function_scope = False
    ctx.dec_indent()
    ctx.write_line("}")
    ctx.write_line("")


# ================================================================
# Statements: return, spawn, recover, listen
# ================================================================

def visitar_retornar(ctx: GeneratorContext, nodo: SentenciaRetornar):
    """Genera código C para return, con variable temporal + destructores.
    Usa el tipo de retorno declarado de la función actual (_current_func_return_type)
    en vez del tipo inferido de la expresión (más robusto para self-hosting).
    """
    excl = ''
    if nodo.expr and isinstance(nodo.expr, Identificador):
        excl = nodo.expr.nombre
        ctx._tensor_vars_transferidas.add(excl)

    # Manual 2 §5.1: garantiza se evalúa inmediatamente antes de cada
    # `retornar`, con `_resultado_` conteniendo el valor que se va a retornar.
    if ctx._garantizas_actuales and nodo.expr:
        ret_tipo_syn = ctx._current_func_return_type  # Use declared return type
        ret_tipo_c = ctx.traducir_tipo_c(ret_tipo_syn)  # C type for output
        ret_expr = expr_a_c(ctx, nodo.expr)
        # Fix: Canal es struct, no int — 0 debe ser {0} (Manual 4 §6)
        if ret_tipo_c == "Canal" and ret_expr.strip() in ("0", "0LL", "0ll"):
            ret_expr = "{0}"
        ctx.write_line(f"{ret_tipo_c} _resultado_ = {ret_expr};")
        # cumple Manual 2 §5.1 (ME r192_deuda_barrido): garantiza se evalúa
        # con _resultado_ ya asignado y ANTES del return (paridad con
        # nucleo/generador/nodos_flujo.syn L361-374, mensaje de paridad).
        # Registrar el tipo de _resultado_ para que funciones builtin de la
        # cláusula (longitud/validaciones) resuelvan en expr_a_c (M2 §5.1).
        ctx._variables['_resultado_'] = ret_tipo_syn
        for _gz_expr in ctx._garantizas_actuales:
            _gz_c = expr_a_c(ctx, _gz_expr)
            ctx.write_line(f'assert_contrato({_gz_c}, "Fallo en contrato: garantiza");')
        ctx.emit_all_destructors(exclude_var=excl)
        if nodo.es_transferencia:
            ctx.write_line("return ->_resultado_;")
        else:
            ctx.write_line("return _resultado_;")
        return

    # cumple Manual 2 §5.1 (ME r192_deuda_barrido): garantiza se evalúa en
    # CADA `retornar` (regla M2 §5.1, no solo el primero). En funciones void
    # sin _resultado_ los asserts se emiten igual (paridad
    # nucleo/generador/funciones.syn
    # L445-461, "garantiza (final)"); verificador_formal prohíbe _resultado_
    # en garantiza de funciones void (Manual 2 §5.2).
    if ctx._garantizas_actuales and not nodo.expr:
        for _gz_expr in ctx._garantizas_actuales:
            _gz_c = expr_a_c(ctx, _gz_expr)
            ctx.write_line(f'assert_contrato({_gz_c}, "Fallo en contrato: garantiza");')

    if nodo.expr:
        ret_tipo_syn = ctx._current_func_return_type  # Use declared return type
        ret_tipo_c = ctx.traducir_tipo_c(ret_tipo_syn)  # C type for output
        ret_expr = expr_a_c(ctx, nodo.expr)
        # Fix: Canal struct no se puede retornar como 0LL
        if ret_tipo_c == "Canal" and ret_expr.strip() in ("0", "0LL", "0ll"):
            ret_expr = "(Canal){0}"
        if nodo.es_transferencia:
            temp = f"_ret_{nodo.linea or 0}"
            # Fix Canal en transferencia también
            if ret_tipo_c == "Canal" and ret_expr.strip() == "(Canal){0}":
                ctx.write_line(f"{ret_tipo_c} {temp} = {ret_expr};")
            else:
                ctx.write_line(f"{ret_tipo_c} {temp} = {ret_expr};")
            ctx.emit_all_destructors(exclude_var=excl)
            ctx.write_line(f"return ->{temp};")
        else:
            # cumple Manual 2 §9.1 (r153, clase H-R146-1/H-R113): evaluar la
            # expresión de retorno en un temporal ANTES de inyectar los
            # destructores. La liberación RAII es al cierre del scope, jamás
            # antes de leer el recurso: `return concat(a, b)` liberaba los
            # locales y DESPUÉS los leía (use-after-free verificado en fmt).
            ctx._contador_tmp += 1
            temp = f"_ret_{nodo.linea or 0}_{ctx._contador_tmp}"
            ctx.write_line(f"{ret_tipo_c} {temp} = {ret_expr};")
            ctx.emit_all_destructors(exclude_var=excl)
            ctx.write_line(f"return {temp};")
    else:
        ctx.emit_all_destructors(exclude_var=excl)
        # cumple Manual 2 §5.1: un `retornar` sin expresión en función no-void
        # devuelve el valor cero del tipo declarado (antes emitía `return;`,
        # que GCC rechaza con -Wreturn-mismatch).
        ret_tipo_c = ctx.traducir_tipo_c(ctx._current_func_return_type)
        if ret_tipo_c in ("", "void"):
            ctx.write_line("return;")
        else:
            ctx.write_line(f"return ({ret_tipo_c}){{0}};")


# cumple Manual 6 §3.1 y Manual 2 §4.1 (R182c): `lanzar` passa el canal
# Concurrencia (CanalConcurrencia*) a la fibra — el ownership del handle
# debitsio a la fibra; el scope contenedor NO lo destruye.
def visitar_lanzar(ctx: GeneratorContext, nodo: SentenciaLanzar):
    """Genera código C para lanzar con FIBRAS M:N (Manual 5 §2.6) con ownership transfer.

    F4.4: `lanzar` crea una fibra del scheduler (fibra_crear) en vez de un
    pthread (synapse_lanzar_hilo, pre-F4.4). El trampolín de fibra firma
    `void func(void*)`, así que el wrapper es static void (no void*).
    El wrapper se emite como funcion static al final del archivo via
    _deferred_wrappers (paridad con la estructura pre-F4.4).
    """
    ctx._contador_thread += 1
    tid = ctx._contador_thread

    if isinstance(nodo.llamada, LlamadaFuncion):
        fn_name = nodo.llamada.nombre
        args = nodo.llamada.argumentos

        if args:
            # Construir struct args + wrapper top-level
            arg_type_names = []
            arg_c_exprs = []
            for i, arg in enumerate(args):
                if isinstance(arg, ArgumentoTransferido) and isinstance(arg.expr, Identificador):
                    var_name = arg.expr.nombre
                    arg_t = ctx._variables.get(var_name, 'void*')
                    arg_type_names.append(ctx.traducir_tipo_c(arg_t))
                    arg_c_exprs.append(var_name)
                    ctx.unregister_var(var_name)
                else:
                    arg_expr_c = expr_a_c(ctx, arg)
                    arg_t = tipo_de_expr(ctx, arg)
                    # R182c: si la fibra recibe un canal CONCURRENCIA (M3 §8.1:
                    # `lanzar trabajador(1, c)`), la dueña del ciclo de vida
                    # pasa a ser la fibra — el scope contenedor no debe
                    # emitir canal_destruir al final (M5 §2.6).
                    if (isinstance(arg, Identificador)
                            and arg.nombre in ctx._canal_vars_concurrencia):
                        ctx._canal_vars_cedidas.add(arg.nombre)
                    arg_type_names.append(ctx.traducir_tipo_c(arg_t))
                    arg_c_exprs.append(arg_expr_c)

            args_type_name = f"_args_{tid}_t"
            wrapper_name = f"_wrap_{tid}"

            # Typedef (emitido antes del cuerpo de la funcion actual)
            # Evitar duplicados via _emitted_typedefs
            fields_str = " ".join(f"{tn} v{i};" for i, tn in enumerate(arg_type_names))
            typedef_line = f"typedef struct {{ {fields_str} }} {args_type_name};"
            if typedef_line not in ctx._emitted_typedefs:
                ctx._deferred_typedefs.append(typedef_line)
                ctx._emitted_typedefs.add(typedef_line)

            # Forward declaration del wrapper (evitar duplicados)
            wrap_decl = f"static void {wrapper_name}(void* arg);"
            if wrap_decl not in ctx._emitted_wrap_decls:
                ctx._deferred_wrap_decls.append(wrap_decl)
                ctx._emitted_wrap_decls.add(wrap_decl)

            # Wrapper body: liberar ARGS inmediatamente despues de desempaquetar
            # y ANTES de ejecutar el bloque logico de usuario (propiedad estricta).
            # Se usa pool_alloc/pool_free para mantener compatibilidad con el runtime.
            # F4.4: wrapper void (firma del trampolin de fibra), sin return NULL —
            # al retornar, la trampolina llama fibra_terminar.
            wrap_lines = [f"static void {wrapper_name}(void* _arg) {{"]
            wrap_lines.append(f"    {args_type_name}* _a = ({args_type_name}*)_arg;")
            wrap_lines.append(f"    {ctx.syn_pool_free('_arg')};")
            unpacked = ", ".join(f"_a->v{i}" for i in range(len(args)))
            wrap_lines.append(f"    {fn_name}({unpacked});")
            wrap_lines.append(f"}}")
            ctx._deferred_wrappers.append("\n".join(wrap_lines))

            # Call-site: usar pool_alloc con tamaño exacto (pool_alloc ahora acepta
            # size_t size y deriva a malloc si el tamaño excede el bloque del pool).
            ctx.write_line(f"{args_type_name}* _args_{tid} = ({args_type_name}*){ctx.syn_pool_alloc(f'sizeof({args_type_name})')};")
            for i, expr_c in enumerate(arg_c_exprs):
                ctx.write_line(f"_args_{tid}->v{i} = {expr_c};")
            ctx.write_line(f"fibra_crear({wrapper_name}, _args_{tid}, 0);")
        else:
            # Sin argumentos: pasar funcion directamente (firma de fibra void(void*))
            ctx.write_line(
                f"fibra_crear("
                f"(void(*)(void*)){fn_name}, NULL, 0);"
            )
    else:
        # No es LlamadaFuncion (expresion directa)
        fn = expr_a_c(ctx, nodo.llamada)
        ctx.write_line(
            f"fibra_crear("
            f"(void(*)(void*)){fn}, NULL, 0);"
        )


def visitar_recuperar(ctx: GeneratorContext, nodo: SentenciaRecuperar):
    """Genera código C para try/recover.

    Soporte para dos formas:
    1. S1 expr recuperar expr2 (accion_critica/plan_b) → if (accion != 0) { plan_b; }
    2. SyQuex intentar/atrapar e: (cuerpo_critico/cuerpo_atrapar) → bloques
       anidados (Manual 3 §7.3 L347). El catch se ejecuta si el runtime
       establece _synapse_ultimo_error (FFI panics).
    """
    if nodo.cuerpo_critico:
        # SyQuex intentar/atrapar
        # Emitir cuerpo_critico directamente (vars hoisteadas al scope función)
        for s in nodo.cuerpo_critico:
            _visitar_stmt(ctx, s)
        if nodo.cuerpo_atrapar:
            # Emitir atapar directamente (vars hoisteadas al scope función)
            for s in nodo.cuerpo_atrapar:
                _visitar_stmt(ctx, s)
    else:
        # S1 expr recuperar expr2
        accion = expr_a_c(ctx, nodo.accion_critica)
        plan_b = expr_a_c(ctx, nodo.plan_b)
        ctx.write_line("{")
        ctx.inc_indent()
        ctx.write_line(f"if ({accion} != 0) {{ {plan_b}; }}")
        ctx.dec_indent()
        ctx.write_line("}")


def visitar_escuchar(ctx: GeneratorContext, nodo: SentenciaEscuchar):
    """Genera C para `escuchar` (Manual 2 L113 / Manual 5 §4.2).

    F3-7: gramatica alineada al manual — `escuchar canal:` + INDENT bloque
    DEDENT. La forma antigua `escuchar canal -> callback` NO existe en el
    manual y se elimina. Semantica (Manual 5 §4.1): "procesa mensajes de un
    canal de forma continua, ejecutando un bloque por cada mensaje recibido
    hasta que el canal se cierra". El bloque recibe con `canal ->` (que emite
    canal_recibir(_canal)); el cierre lo detecta canal_recibir devolviendo
    NULL y el bloque lo maneja (p. ej. `si v == nulo: romper`).
    F4.4: el listener se lanza como FIBRA (fibra_crear, Manual 5 §2.6)
    pasando el canal por arg — firma void (trampolin de fibra), no void*.
    """
    ctx._contador_listener += 1
    listener_name = f"_listener_{ctx._contador_listener}"
    canal = expr_a_c(ctx, nodo.canal)

    # Generar el cuerpo del bloque en un buffer temporal con el modo escuchar
    # activo: dentro del bloque, ExprRecibirCanal del canal escuchado emite
    # `canal_recibir(_canal)` (no la variable local del contenedor).
    prev_lineas = ctx.lineas
    prev_modo = getattr(ctx, '_escuchar_modo', None)
    ctx.lineas = []
    ctx._escuchar_modo = True
    try:
        for s in nodo.cuerpo:
            _visitar_stmt(ctx, s)
    finally:
        ctx._escuchar_modo = prev_modo
    cuerpo_lines = ctx.lineas
    ctx.lineas = prev_lineas

    cuerpo_c = "\n".join(cuerpo_lines) if cuerpo_lines else "        (void)0;"

    # F3-7: el listener es una funcion C separada — las variables asignadas en
    # el bloque del `escuchar` no son visibles alli (el hoisting del S1 las
    # declara en la funcion contenedora). Se declaran al inicio del listener
    # con su tipo inferido (patron _col_vars_local de generator.py).
    decls = []
    def _scan_body(stmts):
        for st in stmts:
            if isinstance(st, DeclaracionVariable):
                if st.expresion:
                    t_syn = tipo_de_expr(ctx, st.expresion)
                elif st.tipo:
                    t_syn = st.tipo
                else:
                    continue
                decls.append((st.nombre, t_syn))
            elif isinstance(st, AsignacionVariable):
                if st.nombre and not any(n == st.nombre for n, _ in decls):
                    t_syn = tipo_de_expr(ctx, st.expresion)
                    decls.append((st.nombre, t_syn))
            if hasattr(st, 'cuerpo') and isinstance(getattr(st, 'cuerpo'), list):
                _scan_body(st.cuerpo)
    _scan_body(nodo.cuerpo)
    decl_c = "\n".join(f"    {ctx.traducir_tipo_c(t)} {n};" for n, t in decls)
    if decl_c:
        decl_c += "\n"

    decl_c = decl_c.rstrip('\n')
    body_parts = [f"    while (1) {{", cuerpo_c, f"    }}"]
    if decl_c:
        body_parts = [decl_c] + body_parts
    # F4.4: listener void (firma del trampolin de fibra); al salir del while
    # (canal cerrado -> romper) retorna y la trampolina llama fibra_terminar.
    # F4-6: _cerrado recibe el out-param de canal_recibir (Manual 5 §3.4); el
    # statement-expression del receive rompe el while cuando el canal se cierra
    # (Manual 5 §4.3), distinguiendo el valor 0 del cierre.
    listener_lines = [
        f"void {listener_name}(void* arg) {{",
        f"    (void)arg;",
        f"    CanalConcurrencia* _canal = (CanalConcurrencia*)arg;",
        f"    bool _cerrado = false;",
    ] + body_parts + [
        f"}}",
    ]
    ctx._listener_funciones.append("\n".join(listener_lines))

    # F3-7 (fix de vida util): el bloque del escuchar se emite en un BUFFER
    # temporal con el MISMO ctx — visitar_declaracion registraba 'mensaje' en
    # ctx._variables y en el scope actual de la funcion contenedora, y su
    # destructor (_syn_texto_liberar) se emitia AL SALIR de la contenedora
    # ("_syn_texto_liberar(mensaje)" en _principal_impl, variable inexistente
    # alli). El listener es la unica dueña del ciclo de vida: al terminar el
    # buffer, se retiran las variables del bloque del scope contenedor.
    tocadas = []
    for st in nodo.cuerpo:
        if isinstance(st, DeclaracionVariable):
            t_syn = st.tipo or (tipo_de_expr(ctx, st.expresion) if st.expresion else 'int')
            tocadas.append((st.nombre, t_syn))
    for nombre_v, _t in tocadas:
        ctx.unregister_var(nombre_v)
        ctx._variables.pop(nombre_v, None)

    ctx.write_line(
        f"fibra_crear("
        f"(void(*)(void*)){listener_name}, (void*)({canal}), 0);"
    )
    # R182c: el canal escuchado queda en manos de la fibra listener
    # — cumple Manual 5 §2.6 (fibras dueñas del ciclo de vida)
    # — el scope contenedor no debe destruirlo al salir.
    if nodo.canal and getattr(nodo.canal, 'nombre', None):
        ctx._canal_vars_cedidas.add(nodo.canal.nombre)

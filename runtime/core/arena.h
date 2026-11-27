// cumple Manual 4 §2.1
// cumple Manual 2 §5.1
// runtime/core/arena.h — Arenas por ámbito (bump allocator O(1))
// Manual 4 §2.1 — Sin GC, liberación en masa al salir del ámbito.
#ifndef ARENA_H
#define ARENA_H

#include <stddef.h>

typedef struct Arena {
    char *base;      // bloque contiguo
    size_t capacity; // tamaño total
    size_t used;     // bytes usados (bump pointer)
    struct Arena *parent; // arena padre (anidamiento)
} Arena;

// Crea una arena de capacidad bytes. Retorna NULL si falla.
Arena *arena_create(size_t capacity);

// Asigna size bytes en la arena (bump). Retorna NULL si no hay espacio.
void *arena_alloc(Arena *a, size_t size);

// Libera toda la arena y sus hijas en cascada.
void arena_free(Arena *a);

// Reinicia la arena (used = 0) sin liberar el bloque.
void arena_reset(Arena *a);

// Crea una arena hija anidada.
Arena *arena_child(Arena *parent, size_t capacity);

#endif // ARENA_H

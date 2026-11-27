// cumple Manual 4 §2.1
// cumple Manual 2 §5.1
// runtime/core/arena.c — Implementación de arenas por ámbito
// Manual 4 §2.1: bump allocator O(1), liberación en masa.

#include "arena.h"
#include <stdlib.h>
#include <string.h>

Arena *arena_create(size_t capacity) {
    if (capacity == 0) return NULL;
    Arena *a = (Arena *)malloc(sizeof(Arena));
    if (!a) return NULL;
    a->base = (char *)malloc(capacity);
    if (!a->base) { free(a); return NULL; }
    a->capacity = capacity;
    a->used = 0;
    a->parent = NULL;
    return a;
}

void *arena_alloc(Arena *a, size_t size) {
    if (!a || size == 0) return NULL;
    // alinear a 8 bytes
    size_t aligned = (size + 7) & ~((size_t)7);
    if (a->used + aligned > a->capacity) return NULL;
    void *ptr = a->base + a->used;
    a->used += aligned;
    return ptr;
}

void arena_free(Arena *a) {
    if (!a) return;
    free(a->base);
    free(a);
}

void arena_reset(Arena *a) {
    if (!a) return;
    a->used = 0;
}

Arena *arena_child(Arena *parent, size_t capacity) {
    Arena *c = arena_create(capacity);
    if (c) c->parent = parent;
    return c;
}

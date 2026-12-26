#include <stddef.h>
#include <stdint.h>

#include "print.h"
#include "semihost.h"

#define BLOCK_SIZE  64
#define BLOCK_COUNT 4

/* 同じ大きさの箱を、最初から決めた数だけ用意する */
static uint8_t pool[BLOCK_COUNT][BLOCK_SIZE];
static uint8_t used[BLOCK_COUNT];

static void *pool_alloc(void)
{
  for (int i = 0; i < BLOCK_COUNT; i++) {
    if (!used[i]) {
      used[i] = 1;
      return pool[i];
    }
  }
  return NULL; /* 空きがない。呼んだ側が必ず確かめる */
}

static void pool_free(void *p)
{
  for (int i = 0; i < BLOCK_COUNT; i++) {
    if (p == (void *)pool[i]) {
      used[i] = 0;
    }
  }
}

static void try_alloc(void **slot)
{
  *slot = pool_alloc();
  uart_puts(*slot != NULL ? "alloc ok\n" : "alloc failed\n");
}

int main(void)
{
  uart_init();

  void *p[BLOCK_COUNT + 1];
  for (int i = 0; i < BLOCK_COUNT + 1; i++) {
    try_alloc(&p[i]);
  }

  uart_puts("free 1\n");
  pool_free(p[1]);
  try_alloc(&p[1]);

  semihost_exit();
}

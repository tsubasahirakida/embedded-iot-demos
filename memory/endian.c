#include <stdint.h>

#include "print.h"
#include "semihost.h"

/* 32ビットの値を、上の桁から順に4バイトへ詰める（ビッグエンディアン） */
static void put_be32(uint8_t *out, uint32_t v)
{
  out[0] = (uint8_t)(v >> 24);
  out[1] = (uint8_t)(v >> 16);
  out[2] = (uint8_t)(v >> 8);
  out[3] = (uint8_t)v;
}

static void dump(const char *name, const volatile uint8_t *p)
{
  uart_puts(name);
  for (int i = 0; i < 4; i++) {
    uart_putc(' ');
    put_hex(p[i], 2);
  }
  uart_putc('\n');
}

int main(void)
{
  uart_init();

  static volatile uint32_t value = 0x12345678u;
  static uint8_t packet[4];

  dump("memory    :", (const volatile uint8_t *)&value);

  put_be32(packet, value);
  dump("big endian:", packet);

  semihost_exit();
}

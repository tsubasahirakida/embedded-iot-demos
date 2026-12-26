#include <stdint.h>

#include "uart.h"

/* 標準ライブラリの printf がないので、数の表示を自分で用意する */
static inline void uart_init(void)
{
  UART_BAUDDIV(UART0) = 16;
  UART_CTRL(UART0) = CTRL_TXEN;
}

static inline void put_u32(uint32_t v)
{
  char buf[10];
  int n = 0;

  do {
    buf[n++] = (char)('0' + v % 10);
    v /= 10;
  } while (v != 0);

  while (n > 0) {
    uart_putc(buf[--n]);
  }
}

/* 16進数を digits 桁で表示する */
static inline void put_hex(uint32_t v, int digits)
{
  for (int i = digits - 1; i >= 0; i--) {
    uart_putc("0123456789abcdef"[(v >> (i * 4)) & 0xF]);
  }
}

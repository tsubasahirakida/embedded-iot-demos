#include <stdint.h>

#include "semihost.h"

#define UART0_DATA    (*(volatile uint32_t *)0x40004000u)
#define UART0_STATE   (*(volatile uint32_t *)0x40004004u)
#define UART0_CTRL    (*(volatile uint32_t *)0x40004008u)
#define UART0_BAUDDIV (*(volatile uint32_t *)0x40004010u)

uint32_t board_id = 7;   /* 初期値がある変数 */
uint32_t sent_count;     /* 初期値がない変数（0 で始まる） */

static void uart_putc(char c)
{
  while (UART0_STATE & 1u) {}
  UART0_DATA = (uint32_t)c;
  sent_count++;
}

static void uart_puts(const char *s)
{
  while (*s) {
    uart_putc(*s++);
  }
}

int main(void)
{
  UART0_BAUDDIV = 16;
  UART0_CTRL = 1;

  uart_puts("boot board=");
  uart_putc((char)('0' + board_id));
  uart_putc('\n');

  semihost_exit();
}

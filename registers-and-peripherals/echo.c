#include "semihost.h"
#include "uart.h"

static char uart_getc(void)
{
  while (!(UART_STATE(UART0) & STATE_RXFULL)) {} /* 届くまで待つ */
  return (char)UART_DATA(UART0);
}

int main(void)
{
  UART_BAUDDIV(UART0) = 16;
  UART_CTRL(UART0) = CTRL_TXEN | CTRL_RXEN;

  uart_puts("type> ");
  for (;;) {
    char c = uart_getc();
    if (c == '\r' || c == '\n') {
      break;
    }
    if (c >= 'a' && c <= 'z') {
      c = (char)(c - 'a' + 'A');
    }
    uart_putc(c);
  }
  uart_putc('\n');

  semihost_exit();
}

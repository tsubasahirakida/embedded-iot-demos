#include "semihost.h"
#include "uart.h"

static void show(const char *label)
{
  static const char hex[] = "0123456789ABCDEF";
  uint32_t v = UART_CTRL(UART1);

  uart_puts(label);
  uart_puts(" -> 0x");
  uart_putc(hex[(v >> 4) & 0xFu]);
  uart_putc(hex[v & 0xFu]);
  uart_putc('\n');
}

int main(void)
{
  UART_BAUDDIV(UART0) = 16;
  UART_CTRL(UART0) = CTRL_TXEN;

  /* 画面に使っていない UART1 の CTRL で実験する */
  UART_BAUDDIV(UART1) = 16;
  UART_CTRL(UART1) = 0;
  show("start       ");

  UART_CTRL(UART1) |= CTRL_TXEN;
  show("|= TXEN     ");

  UART_CTRL(UART1) |= CTRL_RXEN;
  show("|= RXEN     ");

  UART_CTRL(UART1) &= ~CTRL_TXEN;
  show("&= ~TXEN    ");

  UART_CTRL(UART1) |= CTRL_TXEN;
  show("|= TXEN     ");

  UART_CTRL(UART1) = CTRL_RXINTEN;
  show("=  RXINTEN  ");

  semihost_exit();
}

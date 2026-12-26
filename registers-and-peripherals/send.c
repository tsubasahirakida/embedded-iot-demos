#include "semihost.h"
#include "uart.h"

int main(void)
{
  UART_BAUDDIV(UART0) = 16;
#ifndef SKIP_TX_ENABLE
  UART_CTRL(UART0) = CTRL_TXEN;
#endif

  uart_puts("hello, uart\n");

  semihost_exit();
}

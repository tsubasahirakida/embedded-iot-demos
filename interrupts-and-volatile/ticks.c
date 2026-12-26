#include "semihost.h"
#include "systick.h"
#include "uart.h"

/* make run-novolatile では、FLAG_QUAL を空にして volatile を外す */
#ifndef FLAG_QUAL
#define FLAG_QUAL volatile
#endif

static FLAG_QUAL uint32_t ticks;

/* 1ミリ秒ごとに、ハードウェアがこの関数を呼ぶ */
void SysTick_Handler(void)
{
  ticks++;
}

int main(void)
{
  UART_BAUDDIV(UART0) = 16;
  UART_CTRL(UART0) = CTRL_TXEN;
  uart_puts("boot\n");

  systick_start(25000); /* 25 MHz で 25000 クロック = 1 ミリ秒 */

  for (uint32_t i = 1; i <= 3; i++) {
    while (ticks < i * 100u) {} /* ticks が増えるのを待つ */
    uart_puts("100ms passed\n");
  }
  uart_puts("done\n");

  semihost_exit();
}

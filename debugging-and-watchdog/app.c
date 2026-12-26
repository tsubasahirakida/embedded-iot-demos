#include <stdint.h>

#include "print.h"
#include "semihost.h"
#include "systick.h"

static volatile uint32_t ticks; /* 起動からのミリ秒 */

void SysTick_Handler(void)
{
  ticks++;
}

int main(void)
{
  uart_init();
  uart_puts("boot\n");
  systick_start(25000); /* 1 ミリ秒ごと */

  uint32_t total = 0;
  for (uint32_t step = 1; step <= 3; step++) {
    while (ticks < step * 100u) {}
    total += step;
    uart_puts("step ");
    put_u32(step);
    uart_putc('\n');
  }

  uart_puts("total=");
  put_u32(total);
  uart_putc('\n');
  semihost_exit();
}

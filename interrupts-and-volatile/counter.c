#include "semihost.h"
#include "systick.h"
#include "uart.h"

#define LOOPS 10000000u /* main が counter を増やす回数 */

static volatile uint32_t counter;  /* main と割り込みハンドラの両方が増やす */
static volatile uint32_t irqs;     /* 割り込みの回数（ハンドラだけが増やす） */

void SysTick_Handler(void)
{
  irqs++;
  counter++;
}

static void puts_u32(const char *label, uint32_t v)
{
  char buf[11];
  int i = 10;

  buf[i] = '\0';
  do {
    buf[--i] = (char)('0' + v % 10u);
    v /= 10u;
  } while (v != 0);

  uart_puts(label);
  uart_puts(&buf[i]);
  uart_putc('\n');
}

int main(void)
{
  UART_BAUDDIV(UART0) = 16;
  UART_CTRL(UART0) = CTRL_TXEN;

  systick_start(1000); /* 1000 クロック = 40 マイクロ秒ごと */

  for (uint32_t i = 0; i < LOOPS; i++) {
#ifdef PROTECT
    __asm__ volatile("cpsid i" ::: "memory"); /* 割り込みを禁止 */
    counter++;
    __asm__ volatile("cpsie i" ::: "memory"); /* 割り込みを許可 */
#else
    counter++;
#endif
  }

  systick_stop();

  uint32_t expected = LOOPS + irqs;
  puts_u32("interrupts: ", irqs);
  puts_u32("expected  : ", expected);
  puts_u32("counter   : ", counter);
  puts_u32("lost      : ", expected - counter);

  semihost_exit();
}

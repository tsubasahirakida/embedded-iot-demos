#include <stdint.h>

#include "print.h"
#include "semihost.h"

/* 再帰とは何の関係もない2つの変数 */
static volatile uint8_t history[8192]; /* 測定値の記録 */
static volatile uint32_t max_temp;     /* 上限の温度 */

static uint32_t lowest; /* いちばん深い所で使ったスタックの番地 */

/* 呼ぶたびに 256 バイトの配列をスタックに置いて、自分を呼ぶ */
__attribute__((noinline)) static uint32_t dive(uint32_t depth)
{
  volatile uint8_t frame[256];

  for (uint32_t i = 0; i < sizeof(frame); i++) {
    frame[i] = 0x55;
  }
  lowest = (uint32_t)&frame[0];

  if (depth > 1) {
    dive(depth - 1);
  }
  return frame[0]; /* 呼んだあとにも使うので、ループに置き換えられない */
}

static uint32_t count_broken(void)
{
  uint32_t n = 0;
  for (uint32_t i = 0; i < sizeof(history); i++) {
    if (history[i] != 0) {
      n++;
    }
  }
  return n;
}

static void report(uint32_t depth)
{
  lowest = 0;
  dive(depth);

  uart_puts("depth ");
  put_u32(depth);
  uart_puts(": lowest=0x");
  put_hex(lowest, 8);
  uart_puts(" max_temp=");
  put_u32(max_temp);
  uart_puts(" broken=");
  put_u32(count_broken());
  uart_putc('\n');
}

#ifndef NO_SP_RESET
/* スタックの位置を一番大きい番地に戻してから、C の関数へ移る */
__attribute__((naked)) void HardFault_Handler(void)
{
  __asm__ volatile("ldr sp, =_estack\n"
                   "b hardfault_report\n");
}
#else
void HardFault_Handler(void); /* スタックを戻さない版 */
#endif

__attribute__((used)) void hardfault_report(void)
{
  volatile uint32_t *cfsr = (volatile uint32_t *)0xE000ED28u; /* 原因 */
  volatile uint32_t *bfar = (volatile uint32_t *)0xE000ED38u; /* 番地 */

  uart_puts("HardFault: CFSR=0x");
  put_hex(*cfsr, 8);
  uart_puts(" BFAR=0x");
  put_hex(*bfar, 8);
  uart_putc('\n');
  semihost_exit();
}

#ifdef NO_SP_RESET
void HardFault_Handler(void)
{
  hardfault_report();
}
#endif

int main(void)
{
  uart_init();

  max_temp = 80;

  uart_puts("history=0x");
  put_hex((uint32_t)&history[0], 8);
  uart_puts("-0x");
  put_hex((uint32_t)&history[sizeof(history) - 1], 8);
  uart_puts(" max_temp=0x");
  put_hex((uint32_t)&max_temp, 8);
  uart_putc('\n');

  report(20);
  report(40);
  report(62);
  report(70);

  uart_puts("done\n");
  semihost_exit();
}

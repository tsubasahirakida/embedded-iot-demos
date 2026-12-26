#include <stdint.h>

#include "print.h"
#include "semihost.h"
#include "systick.h"

/* mps2-an385 のウォッチドッグ（CMSDK APB Watchdog）のレジスタ */
#define WDOG_LOAD    REG32(0x40008000u) /* 数え下ろす最初の値 */
#define WDOG_CONTROL REG32(0x40008008u) /* 有効化 */
#define WDOG_INTCLR  REG32(0x4000800Cu) /* 何か書くと、数え直す */

#define WDOG_INTEN (1u << 0) /* 数え始めて、0 で割り込む */
#define WDOG_RESEN (1u << 1) /* 2回目の 0 でリセットする */

#define MAGIC 0x57A7C4EDu

/* .noinit に置くと、起動の準備で 0 にされず、リセットの後も残る */
#define NOINIT __attribute__((section(".noinit")))
NOINIT static volatile uint32_t magic;      /* 記録が入っている印 */
NOINIT static volatile uint32_t boot_count; /* 起動した回数 */
NOINIT static volatile uint32_t last_step;  /* 最後に終えた作業の番号 */
NOINIT static volatile uint32_t wdog_fired; /* ウォッチドッグが鳴った印 */

static volatile uint32_t ticks;

static void kick(void)
{
  WDOG_INTCLR = 1;
}

void SysTick_Handler(void)
{
  ticks++;
#ifdef KICK_IN_TICK
  kick(); /* まちがった入れ方 */
#endif
}

/* 1回目の時間切れで呼ばれる。原因を記録する */
void NMI_Handler(void)
{
  wdog_fired = 1;
  uart_puts("watchdog: timeout\n");
}

static void report_boot(void)
{
  if (magic != MAGIC) { /* 電源を入れた直後 */
    magic = MAGIC;
    boot_count = 0;
    wdog_fired = 0;
  }
  boot_count++;

  uart_puts("boot #");
  put_u32(boot_count);
  if (wdog_fired) {
    uart_puts(" (reset by watchdog, last step ");
    put_u32(last_step);
    uart_putc(')');
    wdog_fired = 0;
  }
  uart_putc('\n');
}

int main(void)
{
  uart_init();
  report_boot();

  WDOG_LOAD = 25000000; /* 25 MHz で 1 秒 */
  WDOG_CONTROL = WDOG_INTEN | WDOG_RESEN;
  systick_start(25000);

  for (uint32_t step = 1; step <= 5; step++) {
    while (ticks < step * 300u) {} /* 300 ミリ秒かかる作業のつもり */

    if (step == 3 && boot_count == 1) {
      uart_puts("hang\n");
      for (;;) {} /* 不具合で固まったつもり */
    }

    last_step = step;
    uart_puts("step ");
    put_u32(step);
    uart_putc('\n');
#ifndef KICK_IN_TICK
    kick(); /* 作業が1つ進むたびに知らせる */
#endif
  }

  uart_puts("done\n");
  semihost_exit();
}

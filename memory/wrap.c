#include <stdbool.h>
#include <stdint.h>

#include "print.h"
#include "semihost.h"
#include "systick.h"

/* 起動してから約49.7日後のつもりで、回り込む 50 ミリ秒前から数え始める */
static volatile uint32_t now_ms = 0xFFFFFFFFu - 49u;

void SysTick_Handler(void)
{
  now_ms++;
}

static bool expired_wrong(uint32_t start, uint32_t timeout)
{
  return now_ms > start + timeout;
}

static bool expired_right(uint32_t start, uint32_t timeout)
{
  return now_ms - start >= timeout;
}

static void measure(const char *name, bool (*expired)(uint32_t, uint32_t))
{
  now_ms = 0xFFFFFFFFu - 49u;
  uint32_t start = now_ms;

  while (!expired(start, 100)) {}

  uint32_t end = now_ms;
  uart_puts(name);
  uart_puts(": start=0x");
  put_hex(start, 8);
  uart_puts(" end=0x");
  put_hex(end, 8);
  uart_puts(" waited=");
  put_u32(end - start);
  uart_puts(" ms\n");
}

int main(void)
{
  uart_init();

  uint8_t count = 253;
  uart_puts("uint8_t:");
  for (int i = 0; i < 5; i++) {
    uart_putc(' ');
    put_u32(count);
    count++;
  }
  uart_putc('\n');

  systick_start(25000); /* 1 ミリ秒ごと */

  measure("wrong", expired_wrong);
  measure("right", expired_right);

  systick_stop();
  semihost_exit();
}

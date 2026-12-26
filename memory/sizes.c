#include <stdint.h>

#include "print.h"
#include "semihost.h"

/* BUF を付けると 1KB の配列を足す。BUF_INIT なら初期値も付ける */
#if defined(BUF_INIT)
static volatile uint8_t buf[1024] = {1};
#elif defined(BUF)
static volatile uint8_t buf[1024];
#endif

int main(void)
{
  uart_init();

#if defined(BUF) || defined(BUF_INIT)
  uart_puts("buf[0]=");
  put_u32(buf[0]);
  uart_putc('\n');
#else
  uart_puts("no buf\n");
#endif

  semihost_exit();
}

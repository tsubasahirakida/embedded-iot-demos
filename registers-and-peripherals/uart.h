#include <stdint.h>

/* 番地を「32ビットの変数」として読み書きするためのマクロ */
#define REG32(addr) (*(volatile uint32_t *)(addr))

/* CMSDK APB UART のレジスタ。base はその UART の先頭の番地 */
#define UART_DATA(base)    REG32((base) + 0x00u)
#define UART_STATE(base)   REG32((base) + 0x04u)
#define UART_CTRL(base)    REG32((base) + 0x08u)
#define UART_BAUDDIV(base) REG32((base) + 0x10u)

#define UART0 0x40004000u
#define UART1 0x40005000u

#define STATE_TXFULL (1u << 0) /* 送信バッファに文字が残っている */
#define STATE_RXFULL (1u << 1) /* 受信した文字がある */

#define CTRL_TXEN    (1u << 0) /* 送信を有効にする */
#define CTRL_RXEN    (1u << 1) /* 受信を有効にする */
#define CTRL_RXINTEN (1u << 3) /* 受信の割り込みを有効にする */

static inline void uart_putc(char c)
{
  while (UART_STATE(UART0) & STATE_TXFULL) {}
  UART_DATA(UART0) = (uint32_t)c;
}

static inline void uart_puts(const char *s)
{
  while (*s) {
    uart_putc(*s++);
  }
}
